# =============================================================================
# core/combate.py — Motor de combate desacoplado de la UI
# =============================================================================
from __future__ import annotations
import random
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from config import (
    Elemento, VENTAJA_ELEMENTAL,
    SUERTE_BURST, SUERTE_POR_TURNO_MIN, SUERTE_POR_TURNO_MAX,
    SUERTE_CRIT_BASE, SUERTE_CRIT_ESCALA, SUERTE_MALDICION,
    ESQUIVA_AIRE_CHANCE, ESQUIVA_AIRE_DIVISOR,
    ROMPE_ESCUDO_NORMAL, ROMPE_ESCUDO_AIRE, UMBRAL_ROMPE_ESCUDO,
    BLOQUEO_TIERRA_PCT, BURST_MULT,
)
from core.personaje import Personaje


class TipoEvento(Enum):
    ATAQUE        = auto()
    ESQUIVA       = auto()
    ROMPE_ESCUDO  = auto()
    BURST         = auto()
    BLOQUEO       = auto()
    CRITICO       = auto()
    QUEMADURA     = auto()
    CURACION_AGUA = auto()
    TURNO_EXTRA   = auto()
    EVENTO_SUERTE = auto()
    MALDICION     = auto()
    MUERTE        = auto()
    SUBIR_SUERTE  = auto()
    HABILIDAD     = auto()


@dataclass
class CombateEvento:
    tipo:     TipoEvento
    fuente:   str
    objetivo: str   = ""
    valor:    float = 0.0
    mensaje:  str   = ""
    extra:    dict  = field(default_factory=dict)


@dataclass
class ResultadoTurno:
    eventos:     list[CombateEvento] = field(default_factory=list)
    fin_combate: bool = False
    ganador:     Optional[str] = None

    def añadir(self, ev: CombateEvento) -> None:
        self.eventos.append(ev)


# ─────────────────────────────────────────────────────────────────────────────
# Habilidades por elemento
# ─────────────────────────────────────────────────────────────────────────────

HABILIDADES: dict[str, list[dict]] = {
    Elemento.FUEGO: [
        {"id": "golpe_rapido", "nombre": "Golpe Rápido",  "icono": "🔥",
         "desc": "Ataque rápido. Puede quemar.",        "coste_suerte": 0,  "mult_daño": 1.0, "efecto": "quemar"},
        {"id": "llamarada",    "nombre": "Llamarada",     "icono": "💥",
         "desc": "Golpe fuerte. +30% daño.",            "coste_suerte": 5,  "mult_daño": 1.3, "efecto": None},
        {"id": "explosion",    "nombre": "Explosión",     "icono": "🌋",
         "desc": "Daño masivo. Requiere suerte.",       "coste_suerte": 12, "mult_daño": 2.0, "efecto": "quemar_fuerte"},
    ],
    Elemento.AGUA: [
        {"id": "oleada",    "nombre": "Oleada",   "icono": "💧",
         "desc": "Ataque y cúrate un poco.",          "coste_suerte": 0,  "mult_daño": 0.9, "efecto": "curar_leve"},
        {"id": "torrente",  "nombre": "Torrente", "icono": "🌊",
         "desc": "Ralentiza al rival 2 turnos.",      "coste_suerte": 6,  "mult_daño": 1.1, "efecto": "ralentizar"},
        {"id": "tsunami",   "nombre": "Tsunami",  "icono": "🌀",
         "desc": "Gran daño + curación propia.",      "coste_suerte": 14, "mult_daño": 1.8, "efecto": "curar_fuerte"},
    ],
    Elemento.TIERRA: [
        {"id": "roca",       "nombre": "Lanzar Roca", "icono": "🪨",
         "desc": "Golpe sólido. Reduce defensa rival.", "coste_suerte": 0,  "mult_daño": 1.0, "efecto": "romper_escudo"},
        {"id": "terremoto",  "nombre": "Terremoto",   "icono": "🌿",
         "desc": "Daño + 20% defensa propia.",          "coste_suerte": 7,  "mult_daño": 1.2, "efecto": "subir_defensa"},
        {"id": "avalancha",  "nombre": "Avalancha",   "icono": "⛰",
         "desc": "Daño enorme y aturde rival.",         "coste_suerte": 15, "mult_daño": 2.2, "efecto": "ralentizar_fuerte"},
    ],
    Elemento.AIRE: [
        {"id": "rafaga",      "nombre": "Ráfaga",      "icono": "🌪",
         "desc": "Ataque veloz. Puede esquivar.",     "coste_suerte": 0,  "mult_daño": 0.8, "efecto": "esquivar"},
        {"id": "cortaviento", "nombre": "Cortaviento", "icono": "💨",
         "desc": "Corta escudo y ataca x2.",          "coste_suerte": 5,  "mult_daño": 1.0, "efecto": "romper_escudo_fuerte"},
        {"id": "ciclon",      "nombre": "Ciclón",      "icono": "⚡",
         "desc": "Triple golpe rápido.",              "coste_suerte": 10, "mult_daño": 0.7, "efecto": "triple_hit"},
    ],
}


# ─────────────────────────────────────────────────────────────────────────────
# Motor de combate
# ─────────────────────────────────────────────────────────────────────────────

class MotorCombate:
    def __init__(self, p1: Personaje, p2: Personaje) -> None:
        self.p1 = p1
        self.p2 = p2
        self.ronda     = 1
        self.terminado = False
        self.ganador: Optional[Personaje] = None
        self._fase = "jugador"

    # ── API pública ───────────────────────────────────────────────────────────

    @property
    def fase(self) -> str:
        return self._fase

    def habilidades_jugador(self) -> list[dict]:
        return HABILIDADES.get(self.p1.elemento, [])

    def puede_usar_habilidad(self, idx: int) -> bool:
        habs = self.habilidades_jugador()
        if idx >= len(habs):
            return False
        return self.p1.suerte >= habs[idx]["coste_suerte"]

    def puede_burst(self) -> bool:
        return self.p1.suerte >= SUERTE_BURST

    def turno_jugador(self, accion) -> ResultadoTurno:
        res = ResultadoTurno()
        if self.terminado or self._fase != "jugador":
            return res

        self._aplicar_efectos_estado(self.p1, self.p2, res)
        if not self.p1.vivo:
            self._verificar_fin(res)
            return res

        if accion == "burst":
            self._resolver_burst(self.p1, self.p2, res)
        else:
            idx  = int(accion)
            habs = self.habilidades_jugador()
            if idx < len(habs):
                self._resolver_habilidad(self.p1, self.p2, habs[idx], res)
            else:
                self._resolver_ataque_base(self.p1, self.p2, res)

        self._subir_suerte(self.p1, res)
        self._verificar_fin(res)
        if not self.terminado:
            self._fase = "rival"
        return res

    def turno_rival(self) -> ResultadoTurno:
        res = ResultadoTurno()
        if self.terminado or self._fase != "rival":
            return res

        self._aplicar_efectos_estado(self.p2, self.p1, res)
        if not self.p2.vivo:
            self._verificar_fin(res)
            self._avanzar_ronda(res)
            if not self.terminado:
                self._fase = "jugador"
            return res

        if self.p2.suerte >= SUERTE_BURST:
            self._resolver_burst(self.p2, self.p1, res)
        else:
            habs_rival = HABILIDADES.get(self.p2.elemento, [])
            elegida = None
            for h in reversed(habs_rival):
                if self.p2.suerte >= h["coste_suerte"]:
                    elegida = h
                    break
            if elegida:
                self._resolver_habilidad(self.p2, self.p1, elegida, res)
            else:
                self._resolver_ataque_base(self.p2, self.p1, res)

        self._subir_suerte(self.p2, res)

        if self.p2.elemento == Elemento.AIRE and self.p2.vivo:
            if random.randint(1, 10) == 1:
                res.añadir(CombateEvento(TipoEvento.TURNO_EXTRA, self.p2.nombre,
                    mensaje=f"💨 ¡{self.p2.nombre} actúa dos veces!"))
                self._resolver_ataque_base(self.p2, self.p1, res)

        self._verificar_fin(res)
        self._avanzar_ronda(res)
        if not self.terminado:
            self._fase = "jugador"
        return res

    # Alias legacy
    def siguiente_turno(self) -> ResultadoTurno:
        r1 = self.turno_jugador(0)
        if self.terminado:
            return r1
        r2 = self.turno_rival()
        r1.eventos.extend(r2.eventos)
        r1.fin_combate = r2.fin_combate
        r1.ganador     = r2.ganador
        return r1

    # ── Lógica interna ────────────────────────────────────────────────────────

    def _avanzar_ronda(self, res: ResultadoTurno) -> None:
        if self.ronda % 5 == 0:
            self._evento_suerte_global(res)
        self.ronda += 1

    def _resolver_habilidad(
        self, atacante: Personaje, defensor: Personaje,
        hab: dict, res: ResultadoTurno
    ) -> None:
        if not atacante.vivo:
            return

        coste = hab["coste_suerte"]
        if atacante.suerte < coste:
            res.añadir(CombateEvento(TipoEvento.ATAQUE, atacante.nombre,
                mensaje=f"Sin suerte para {hab['nombre']}. Ataque normal."))
            self._resolver_ataque_base(atacante, defensor, res)
            return

        atacante.suerte = max(0, atacante.suerte - coste)
        efecto = hab.get("efecto")

        if efecto == "triple_hit":
            for i in range(3):
                self._resolver_ataque_base(atacante, defensor, res,
                                           mult=hab["mult_daño"], silencioso=(i > 0))
            res.añadir(CombateEvento(TipoEvento.HABILIDAD, atacante.nombre, defensor.nombre,
                mensaje=f"⚡ {atacante.nombre} usa {hab['icono']} {hab['nombre']} (triple golpe)!"))
            return

        daño = self._calcular_daño(atacante, defensor, mult=hab["mult_daño"])
        defensor.recibir_daño(daño)

        res.añadir(CombateEvento(TipoEvento.HABILIDAD, atacante.nombre, defensor.nombre,
            valor=daño,
            mensaje=(
                f"{hab['icono']} {atacante.nombre} usa {hab['nombre']}! "
                f"{daño:.0f} daño. "
                f"({defensor.nombre} HP: {defensor.vitalidad:.0f}/{defensor.vitalidad_max:.0f})"
            )))

        if efecto == "quemar":
            if defensor.quemadura == 0 and random.random() < 0.40:
                defensor.quemadura = 3
                res.añadir(CombateEvento(TipoEvento.QUEMADURA, atacante.nombre, defensor.nombre,
                    mensaje=f"🔥 {defensor.nombre} queda en llamas (3 turnos)."))
        elif efecto == "quemar_fuerte":
            defensor.quemadura = 5
            res.añadir(CombateEvento(TipoEvento.QUEMADURA, atacante.nombre, defensor.nombre,
                mensaje=f"🌋 ¡{defensor.nombre} sufre quemadura intensa (5 turnos)!"))
        elif efecto == "curar_leve":
            cura = round(atacante.vitalidad_max * 0.08, 1)
            real = atacante.curar(cura)
            res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, atacante.nombre, valor=real,
                mensaje=f"💧 {atacante.nombre} se cura {real} HP."))
        elif efecto == "curar_fuerte":
            cura = round(atacante.vitalidad_max * 0.20, 1)
            real = atacante.curar(cura)
            res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, atacante.nombre, valor=real,
                mensaje=f"🌊 ¡{atacante.nombre} se regenera {real} HP!"))
        elif efecto == "ralentizar":
            defensor.ralentizado = 2
            res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, atacante.nombre, defensor.nombre,
                mensaje=f"🌊 {defensor.nombre} ralentizado (2 turnos)."))
        elif efecto == "ralentizar_fuerte":
            defensor.ralentizado = 4
            res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, atacante.nombre, defensor.nombre,
                mensaje=f"⛰ ¡{defensor.nombre} aturdido (4 turnos)!"))
        elif efecto == "romper_escudo":
            red = ROMPE_ESCUDO_NORMAL * 2
            defensor.defensa = max(0.0, defensor.defensa - red)
            res.añadir(CombateEvento(TipoEvento.ROMPE_ESCUDO, atacante.nombre, defensor.nombre,
                valor=red, mensaje=f"🪨 Rompe Escudo! -{red} defensa a {defensor.nombre}."))
        elif efecto == "romper_escudo_fuerte":
            red = ROMPE_ESCUDO_AIRE * 2
            defensor.defensa = max(0.0, defensor.defensa - red)
            res.añadir(CombateEvento(TipoEvento.ROMPE_ESCUDO, atacante.nombre, defensor.nombre,
                valor=red, mensaje=f"💨 Cortaviento! -{red} defensa a {defensor.nombre}."))
        elif efecto == "subir_defensa":
            bonus = round(atacante.defensa_max * 0.20, 1)
            atacante.defensa = min(atacante.defensa_max, atacante.defensa + bonus)
            res.añadir(CombateEvento(TipoEvento.HABILIDAD, atacante.nombre, valor=bonus,
                mensaje=f"🌿 {atacante.nombre} refuerza su defensa (+{bonus:.0f})."))
        elif efecto == "esquivar":
            atacante._esquiva_garantizada = True
            res.añadir(CombateEvento(TipoEvento.ESQUIVA, atacante.nombre,
                mensaje=f"🌪 {atacante.nombre} entra en postura de esquiva."))

    def _resolver_ataque_base(
        self, atacante: Personaje, defensor: Personaje, res: ResultadoTurno,
        mult: float = 1.0, silencioso: bool = False
    ) -> None:
        if not atacante.vivo:
            return

        if atacante.ralentizado > 0:
            atacante.ralentizado -= 1
            if random.random() < 0.5:
                if not silencioso:
                    res.añadir(CombateEvento(TipoEvento.ATAQUE, atacante.nombre,
                        defensor.nombre, valor=0,
                        mensaje=f"🌊 {atacante.nombre} está ralentizado y falla."))
                return

        if hasattr(atacante, '_esquiva_garantizada') and atacante._esquiva_garantizada:
            atacante._esquiva_garantizada = False

        if defensor.elemento == Elemento.AIRE:
            if random.randint(1, ESQUIVA_AIRE_DIVISOR) == ESQUIVA_AIRE_CHANCE:
                if not silencioso:
                    res.añadir(CombateEvento(TipoEvento.ESQUIVA, defensor.nombre,
                        atacante.nombre,
                        mensaje=f"💨 ¡{defensor.nombre} esquiva el ataque!"))
                return

        daño = self._calcular_daño(atacante, defensor, mult=mult)
        defensor.recibir_daño(daño)
        self._aplicar_pasiva_al_golpear(atacante, defensor, res)

        prob_crit = SUERTE_CRIT_BASE + atacante.suerte * SUERTE_CRIT_ESCALA
        es_crit   = random.random() < prob_crit
        if es_crit:
            bonus = round(daño * 0.5, 1)
            defensor.recibir_daño(bonus)
            daño += bonus

        if not silencioso:
            tipo   = TipoEvento.CRITICO if es_crit else TipoEvento.ATAQUE
            prefix = "💥 ¡CRÍTICO! " if es_crit else ""
            res.añadir(CombateEvento(tipo, atacante.nombre, defensor.nombre, valor=daño,
                mensaje=(
                    f"{prefix}⚔  {atacante.nombre} golpea por {daño:.0f}. "
                    f"({defensor.nombre} HP: {defensor.vitalidad:.0f}/{defensor.vitalidad_max:.0f})"
                )))

    def _calcular_daño(
        self, atacante: Personaje, defensor: Personaje, mult: float = 1.0
    ) -> float:
        ataque = random.randint(1, max(1, int(atacante.fuerza))) * mult
        if VENTAJA_ELEMENTAL.get(atacante.elemento) == defensor.elemento:
            ataque *= 1.20
        if atacante.maldito:
            ataque *= 0.80
        if ataque >= atacante.fuerza * UMBRAL_ROMPE_ESCUDO:
            red = ROMPE_ESCUDO_AIRE if atacante.elemento == Elemento.AIRE else ROMPE_ESCUDO_NORMAL
            defensor.defensa = max(0.0, defensor.defensa - red)
        return round(max(1.0, ataque - defensor.defensa), 1)

    def _aplicar_pasiva_al_golpear(
        self, atacante: Personaje, defensor: Personaje, res: ResultadoTurno
    ) -> None:
        if atacante.elemento == Elemento.FUEGO:
            if defensor.quemadura == 0 and random.random() < 0.25:
                defensor.quemadura = 3
                res.añadir(CombateEvento(TipoEvento.QUEMADURA, atacante.nombre, defensor.nombre,
                    mensaje=f"🔥 {defensor.nombre} queda en llamas."))
        elif atacante.elemento == Elemento.AGUA:
            if defensor.ralentizado == 0 and random.random() < 0.20:
                defensor.ralentizado = 2
                res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, atacante.nombre, defensor.nombre,
                    mensaje=f"🌊 {defensor.nombre} ralentizado."))

    def _aplicar_efectos_estado(
        self, personaje: Personaje, otro: Personaje, res: ResultadoTurno
    ) -> None:
        if personaje.quemadura > 0:
            daño = max(1.0, round(personaje.vitalidad_max * 0.05, 1))
            personaje.recibir_daño(daño)
            personaje.quemadura -= 1
            res.añadir(CombateEvento(TipoEvento.QUEMADURA, otro.nombre, personaje.nombre,
                valor=daño,
                mensaje=(
                    f"🔥 {personaje.nombre} sufre {daño} por quemadura "
                    f"({personaje.quemadura} turnos restantes)."
                )))
        if personaje.elemento == Elemento.AGUA and personaje.vitalidad < personaje.vitalidad_max:
            cura = round(personaje.vitalidad_max * 0.03, 1)
            real = personaje.curar(cura)
            if real > 0:
                res.añadir(CombateEvento(TipoEvento.CURACION_AGUA, personaje.nombre, valor=real,
                    mensaje=f"💧 {personaje.nombre} se cura {real} HP (pasiva Agua)."))

    def _subir_suerte(self, personaje: Personaje, res: ResultadoTurno) -> None:
        ganancia = random.randint(SUERTE_POR_TURNO_MIN, SUERTE_POR_TURNO_MAX)
        personaje.suerte += ganancia
        res.añadir(CombateEvento(TipoEvento.SUBIR_SUERTE, personaje.nombre, valor=ganancia,
            mensaje=f"🍀 {personaje.nombre} +{ganancia} suerte ({personaje.suerte})"))

    def _resolver_burst(
        self, atacante: Personaje, defensor: Personaje, res: ResultadoTurno
    ) -> None:
        if atacante.suerte < SUERTE_BURST or not atacante.vivo:
            return
        rango = BURST_MULT.get(atacante.elemento, (1, 4))
        mult  = random.randint(*rango)
        daño_burst = round(max(1.0, atacante.fuerza * 0.5) * mult, 1)
        if defensor.elemento == Elemento.TIERRA:
            daño_burst = max(0.0, daño_burst - int(defensor.defensa * BLOQUEO_TIERRA_PCT))
            res.añadir(CombateEvento(TipoEvento.BLOQUEO, defensor.nombre,
                mensaje=f"🛡 {defensor.nombre} bloquea parte del burst."))
        defensor.recibir_daño(daño_burst)
        atacante.suerte = 1
        res.añadir(CombateEvento(TipoEvento.BURST, atacante.nombre, defensor.nombre,
            valor=daño_burst,
            mensaje=(
                f"💥✨ ¡{atacante.nombre} activa BURST x{mult}! "
                f"{daño_burst:.0f} de daño. "
                f"({defensor.nombre} HP: {defensor.vitalidad:.0f}/{defensor.vitalidad_max:.0f})"
            )))

    def _evento_suerte_global(self, res: ResultadoTurno) -> None:
        random.choice([
            self._evento_doble_daño, self._evento_curacion_sorpresa,
            self._evento_enemigo_confundido, self._evento_lluvia_de_monedas,
            self._evento_niebla_de_suerte,
        ])(res)

    def _evento_doble_daño(self, res: ResultadoTurno) -> None:
        self.p1.fuerza *= 2
        res.añadir(CombateEvento(TipoEvento.EVENTO_SUERTE, "Mundo",
            mensaje="🎲 ¡Evento! TODOS hacen el doble de daño este turno."))
        self.p1.fuerza /= 2

    def _evento_curacion_sorpresa(self, res: ResultadoTurno) -> None:
        cura = round(self.p1.vitalidad_max * 0.20, 1)
        self.p1.curar(cura)
        res.añadir(CombateEvento(TipoEvento.EVENTO_SUERTE, "Mundo", valor=cura,
            mensaje=f"🎲 ¡Curación sorpresa! {self.p1.nombre} recupera {cura} HP."))

    def _evento_enemigo_confundido(self, res: ResultadoTurno) -> None:
        self.p2.ralentizado = 2
        res.añadir(CombateEvento(TipoEvento.EVENTO_SUERTE, "Mundo",
            mensaje=f"🎲 ¡{self.p2.nombre} confundido! Ralentizado 2 turnos."))

    def _evento_lluvia_de_monedas(self, res: ResultadoTurno) -> None:
        self.p1.dinero += 3
        res.añadir(CombateEvento(TipoEvento.EVENTO_SUERTE, "Mundo", valor=3,
            mensaje=f"🎲 ¡Lluvia de monedas! {self.p1.nombre} +3 monedas."))

    def _evento_niebla_de_suerte(self, res: ResultadoTurno) -> None:
        bonus = random.randint(5, 10)
        self.p1.suerte += bonus
        res.añadir(CombateEvento(TipoEvento.EVENTO_SUERTE, "Mundo", valor=bonus,
            mensaje=f"🎲 ¡Niebla de suerte! {self.p1.nombre} +{bonus} suerte."))

    def _verificar_fin(self, res: ResultadoTurno) -> None:
        p1_vivo = self.p1.vivo
        p2_vivo = self.p2.vivo
        if not p1_vivo and not p2_vivo:
            self.terminado  = True
            res.fin_combate = True
            res.ganador     = None
            res.añadir(CombateEvento(TipoEvento.MUERTE, "Ambos",
                mensaje="🤝 ¡Empate! Ambos cayeron al mismo tiempo."))
        elif not p2_vivo:
            self.terminado  = True
            res.fin_combate = True
            res.ganador     = self.p1.nombre
            res.añadir(CombateEvento(TipoEvento.MUERTE, self.p1.nombre, self.p2.nombre,
                mensaje=f"🏆 ¡{self.p1.nombre} gana la batalla!"))
        elif not p1_vivo:
            self.terminado  = True
            res.fin_combate = True
            res.ganador     = self.p2.nombre
            res.añadir(CombateEvento(TipoEvento.MUERTE, self.p2.nombre, self.p1.nombre,
                mensaje=f"💀 ¡{self.p2.nombre} gana la batalla!"))
