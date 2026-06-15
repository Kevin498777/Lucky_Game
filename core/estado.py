# =============================================================================
# core/estado.py — GameState centralizado (reemplaza variables globales)
# =============================================================================

from __future__ import annotations
import json
import os
from dataclasses import dataclass, field
from typing import Optional

from config import Pantalla, XP_POR_VICTORIA
from core.personaje import Personaje


@dataclass
class GameState:
    """
    Estado global del juego.
    Una sola instancia vive en main.py y se pasa por referencia a cada pantalla.
    Nunca usar variables globales sueltas — todo vive aquí.
    """

    # ── Personajes activos ────────────────────────────────────────────────────
    jugador:       Optional[Personaje] = None
    rival:         Optional[Personaje] = None

    # ── Navegación ────────────────────────────────────────────────────────────
    pantalla_actual: Pantalla = Pantalla.LOGIN
    pantalla_previa: Optional[Pantalla] = None   # para volver atrás

    # ── Sesión de combate ─────────────────────────────────────────────────────
    turno:           int  = 0
    ronda:           int  = 1
    combate_activo:  bool = False
    log_combate:     list[str] = field(default_factory=list)  # historial de mensajes
    ultimo_resultado: Optional[str] = None  # "victoria" | "derrota" | "empate"

    # ── Mundo ─────────────────────────────────────────────────────────────────
    pos_jugador_x:  int = 0    # posición en tiles del mapa
    pos_jugador_y:  int = 0
    bioma_actual:   str = ""   # "Fuego" | "Agua" | "Tierra" | "Aire" | "Santuario"

    # ── Estadísticas de partida ───────────────────────────────────────────────
    victorias:      int = 0
    derrotas:       int = 0
    combates_total: int = 0
    tiempo_inicio:  float = 0.0   # timestamp unix al iniciar partida

    # ── Flags de UI ──────────────────────────────────────────────────────────
    musica_activa:  bool = True
    sfx_activo:     bool = True
    mostrar_fps:    bool = False

    # ─────────────────────────────────────────────────────────────────────────
    # NAVEGACIÓN
    # ─────────────────────────────────────────────────────────────────────────

    def cambiar_pantalla(self, nueva: Pantalla) -> None:
        self.pantalla_previa = self.pantalla_actual
        self.pantalla_actual = nueva

    def volver_pantalla(self) -> None:
        if self.pantalla_previa is not None:
            self.pantalla_actual, self.pantalla_previa = (
                self.pantalla_previa, self.pantalla_actual
            )

    # ─────────────────────────────────────────────────────────────────────────
    # COMBATE
    # ─────────────────────────────────────────────────────────────────────────

    def iniciar_combate(self, rival: Personaje) -> None:
        self.rival          = rival
        self.turno          = 0
        self.ronda          = 1
        self.combate_activo = True
        self.log_combate    = [f"⚔️  {self.jugador.nombre} vs {rival.nombre}"]
        self.ultimo_resultado = None
        if self.jugador:
            self.jugador.resetear_combate()
        rival.resetear_combate()

    def registrar_evento(self, mensaje: str) -> None:
        """Añade una línea al log de combate (máx 20 líneas visibles)."""
        self.log_combate.append(mensaje)
        if len(self.log_combate) > 50:
            self.log_combate.pop(0)

    def finalizar_combate(self, resultado: str) -> None:
        """resultado: 'victoria' | 'derrota' | 'empate'"""
        self.combate_activo   = False
        self.ultimo_resultado = resultado
        self.combates_total  += 1

        if resultado == "victoria":
            self.victorias += 1
            if self.jugador:
                self.jugador.dinero += 10
                subio = self.jugador.ganar_xp(XP_POR_VICTORIA)
                if subio:
                    self.registrar_evento(
                        f"⬆️  ¡{self.jugador.nombre} subió al nivel {self.jugador.nivel}!"
                    )
        elif resultado == "derrota":
            self.derrotas += 1

    # ─────────────────────────────────────────────────────────────────────────
    # NUEVO RIVAL
    # ─────────────────────────────────────────────────────────────────────────

    def generar_nuevo_rival(self, bioma: Optional[str] = None) -> Personaje:
        """
        Crea un rival nuevo. Si se pasa bioma, el elemento coincide con el bioma
        (más difícil jugar en el bioma contrario a tu elemento).
        """
        from config import Elemento
        if bioma and bioma in list(Elemento):
            rival = Personaje.crear_rival()
            rival.elemento = bioma
            rival.inicializar()
        else:
            rival = Personaje.crear_rival()
        self.rival = rival
        return rival

    # ─────────────────────────────────────────────────────────────────────────
    # GUARDADO / CARGA (JSON simple)
    # ─────────────────────────────────────────────────────────────────────────

    SAVE_PATH = os.path.join(os.path.dirname(__file__), "..", "save.json")

    def guardar(self) -> bool:
        """Serializa el estado mínimo a save.json. Devuelve True si OK."""
        if not self.jugador:
            return False
        datos = {
            "jugador": self.jugador.resumen(),
            "victorias": self.victorias,
            "derrotas":  self.derrotas,
            "combates":  self.combates_total,
            "pos_x":     self.pos_jugador_x,
            "pos_y":     self.pos_jugador_y,
        }
        try:
            with open(self.SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False

    def cargar(self) -> bool:
        """Carga save.json si existe. Devuelve True si OK."""
        if not os.path.exists(self.SAVE_PATH):
            return False
        try:
            with open(self.SAVE_PATH, "r", encoding="utf-8") as f:
                datos = json.load(f)
            j = datos["jugador"]
            p = Personaje(
                nombre        = j["nombre"],
                elemento      = j["elemento"],
                nivel         = j["nivel"],
                fuerza        = j["fuerza"],
                vitalidad     = j["vitalidad"],
                vitalidad_max = j["vitalidad_max"],
                defensa       = j["defensa"],
                defensa_max   = j["defensa_max"],
                suerte        = j["suerte"],
                dinero        = j["dinero"],
                xp            = j["xp"],
                xp_max        = j["xp_max"],
            )
            self.jugador       = p
            self.victorias     = datos.get("victorias", 0)
            self.derrotas      = datos.get("derrotas",  0)
            self.combates_total = datos.get("combates", 0)
            self.pos_jugador_x = datos.get("pos_x", 0)
            self.pos_jugador_y = datos.get("pos_y", 0)
            return True
        except (OSError, KeyError, json.JSONDecodeError):
            return False

    # ─────────────────────────────────────────────────────────────────────────
    # UTILIDADES
    # ─────────────────────────────────────────────────────────────────────────

    def resetear_partida(self) -> None:
        """Limpia todo para una partida nueva."""
        self.jugador        = None
        self.rival          = None
        self.turno          = 0
        self.ronda          = 1
        self.combate_activo = False
        self.log_combate    = []
        self.ultimo_resultado = None
        self.victorias      = 0
        self.derrotas       = 0
        self.combates_total = 0
        self.pos_jugador_x  = 0
        self.pos_jugador_y  = 0
        self.bioma_actual   = ""

    def __repr__(self) -> str:
        j = self.jugador.nombre if self.jugador else "—"
        return (
            f"<GameState pantalla={self.pantalla_actual.name} "
            f"jugador={j!r} V:{self.victorias} D:{self.derrotas}>"
        )
