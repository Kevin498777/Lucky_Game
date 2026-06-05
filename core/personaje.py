# =============================================================================
# core/personaje.py — Clase Personaje (refactorizada desde Game.py)
# =============================================================================

from __future__ import annotations
import random
import math
from dataclasses import dataclass, field
from typing import Optional

from config import (
    Elemento, STATS_ELEMENTO,
    SUERTE_INICIAL_MIN, SUERTE_INICIAL_MAX,
    DINERO_INICIAL, XP_POR_NIVEL, MEJORA_STAT_NIVEL,
    NOMBRES_RIVALES,
)


@dataclass
class Personaje:
    """
    Representa a un personaje jugador o rival.

    Atributos de combate calculados en `inicializar()` según el elemento.
    Los '*_max' son los topes actuales (suben con mejoras de tienda/nivel).
    Los valores 'actuales' (vitalidad, defensa) se consumen en combate.
    """

    # ── Identidad ─────────────────────────────────────────────────────────────
    nombre:   str = ""
    elemento: str = Elemento.FUEGO

    # ── Stats de combate ──────────────────────────────────────────────────────
    fuerza:        float = 0.0
    vitalidad:     float = 0.0
    vitalidad_max: float = 0.0
    defensa:       float = 0.0
    defensa_max:   float = 0.0
    suerte:        int   = 0

    # ── Progresión ────────────────────────────────────────────────────────────
    nivel:  int   = 1
    xp:     int   = 0
    xp_max: int   = XP_POR_NIVEL   # XP para el siguiente nivel

    # ── Economía ──────────────────────────────────────────────────────────────
    dinero: int = DINERO_INICIAL

    # ── Estado de combate (temporal, se resetea entre batallas) ──────────────
    en_combate:  bool = False
    quemadura:   int  = 0   # turnos restantes de quemadura (Fuego)
    ralentizado: int  = 0   # turnos restantes de ralentización (Agua)

    # ── Inventario de ítems ───────────────────────────────────────────────────
    items: list[dict] = field(default_factory=list)

    # ─────────────────────────────────────────────────────────────────────────
    # INICIALIZACIÓN
    # ─────────────────────────────────────────────────────────────────────────

    def inicializar(self) -> None:
        """Asigna stats aleatorios según el elemento. Llama después de fijar nombre y elemento."""
        stats = STATS_ELEMENTO[self.elemento]

        self.fuerza       = float(random.randint(*stats["fuerza"]))
        self.vitalidad    = float(random.randint(*stats["vitalidad"]))
        self.vitalidad_max = self.vitalidad
        self.defensa      = float(random.randint(*stats["defensa"]))
        self.defensa_max  = self.defensa
        self.suerte       = random.randint(SUERTE_INICIAL_MIN, SUERTE_INICIAL_MAX)
        self.dinero       = DINERO_INICIAL

    def modo_shadow(self) -> None:
        """Personaje de testeo con stats máximos."""
        self.elemento      = Elemento.FUEGO
        self.fuerza        = 498.0
        self.vitalidad     = 498.0
        self.vitalidad_max = 498.0
        self.defensa       = 498.0
        self.defensa_max   = 498.0
        self.suerte        = 498
        self.dinero        = 498

    @classmethod
    def crear_jugador(cls, nombre: str) -> "Personaje":
        """Crea el personaje del jugador con nombre dado."""
        p = cls(nombre=nombre)
        if nombre.lower() == "shadow":
            p.modo_shadow()
            return p
        p.elemento = random.choice(list(Elemento))
        p.inicializar()
        return p

    @classmethod
    def crear_rival(cls, nombre: Optional[str] = None) -> "Personaje":
        """Crea un rival aleatorio."""
        p = cls(nombre=nombre or random.choice(NOMBRES_RIVALES))
        p.elemento = random.choice(list(Elemento))
        p.inicializar()
        return p

    # ─────────────────────────────────────────────────────────────────────────
    # COMBATE — helpers
    # ─────────────────────────────────────────────────────────────────────────

    @property
    def vivo(self) -> bool:
        return self.vitalidad > 0

    @property
    def vida_pct(self) -> float:
        """Porcentaje de vida (0.0 → 1.0)."""
        return max(0.0, self.vitalidad / self.vitalidad_max) if self.vitalidad_max > 0 else 0.0

    @property
    def suerte_pct(self) -> float:
        """Porcentaje de barra de suerte hacia el burst (0.0 → 1.0)."""
        from config import SUERTE_BURST
        return min(1.0, self.suerte / SUERTE_BURST)

    @property
    def maldito(self) -> bool:
        from config import SUERTE_MALDICION
        return self.suerte < SUERTE_MALDICION

    def recibir_daño(self, cantidad: float) -> float:
        """Aplica daño real y devuelve la cantidad recibida (mínimo 0)."""
        cantidad = max(0.0, round(cantidad, 1))
        self.vitalidad = max(0.0, round(self.vitalidad - cantidad, 1))
        return cantidad

    def curar(self, cantidad: float) -> float:
        """Cura sin superar vitalidad_max. Devuelve cantidad curada real."""
        antes = self.vitalidad
        self.vitalidad = min(self.vitalidad_max, round(self.vitalidad + cantidad, 1))
        return round(self.vitalidad - antes, 1)

    def restaurar_vida(self) -> None:
        self.vitalidad = self.vitalidad_max

    def restaurar_defensa(self) -> None:
        self.defensa = self.defensa_max

    def resetear_combate(self) -> None:
        """Restaura estado temporal entre batallas."""
        self.en_combate  = False
        self.quemadura   = 0
        self.ralentizado = 0

    # ─────────────────────────────────────────────────────────────────────────
    # PROGRESIÓN
    # ─────────────────────────────────────────────────────────────────────────

    def ganar_xp(self, cantidad: int) -> bool:
        """Añade XP. Devuelve True si sube de nivel."""
        self.xp += cantidad
        if self.xp >= self.xp_max:
            self._subir_nivel()
            return True
        return False

    def _subir_nivel(self) -> None:
        self.xp     -= self.xp_max
        self.nivel  += 1
        self.xp_max  = XP_POR_NIVEL * self.nivel

        m = MEJORA_STAT_NIVEL
        self.fuerza       = round(self.fuerza       * (1 + m), 1)
        self.vitalidad_max = round(self.vitalidad_max * (1 + m), 1)
        self.vitalidad     = self.vitalidad_max     # cura al subir nivel
        self.defensa_max   = round(self.defensa_max  * (1 + m), 1)
        self.defensa       = self.defensa_max

    # ─────────────────────────────────────────────────────────────────────────
    # TIENDA — mejoras de stats
    # ─────────────────────────────────────────────────────────────────────────

    def mejorar_fuerza(self) -> None:
        self.fuerza = round(self.fuerza * 1.10, 1)

    def mejorar_vitalidad_max(self) -> None:
        self.vitalidad_max = round(self.vitalidad_max * 1.10, 1)
        self.vitalidad     = self.vitalidad_max

    def mejorar_defensa_max(self) -> None:
        self.defensa_max = round(self.defensa_max * 1.10, 1)
        self.defensa     = self.defensa_max

    def coste_mejora_fuerza(self) -> int:
        from config import PRECIO_BASE_TIENDA, ALPHA_COSTE
        return math.ceil(PRECIO_BASE_TIENDA * (self.fuerza / 10) ** ALPHA_COSTE)

    # ─────────────────────────────────────────────────────────────────────────
    # DISPLAY
    # ─────────────────────────────────────────────────────────────────────────

    def resumen(self) -> dict:
        """Diccionario con stats listos para mostrar en UI."""
        return {
            "nombre":       self.nombre,
            "elemento":     self.elemento,
            "nivel":        self.nivel,
            "fuerza":       round(self.fuerza, 1),
            "vitalidad":    round(self.vitalidad, 1),
            "vitalidad_max": round(self.vitalidad_max, 1),
            "defensa":      round(self.defensa, 1),
            "defensa_max":  round(self.defensa_max, 1),
            "suerte":       self.suerte,
            "dinero":       self.dinero,
            "xp":           self.xp,
            "xp_max":       self.xp_max,
            "maldito":      self.maldito,
        }

    def __repr__(self) -> str:
        return (
            f"<Personaje {self.nombre!r} [{self.elemento}] "
            f"Nv{self.nivel} HP:{self.vitalidad:.0f}/{self.vitalidad_max:.0f} "
            f"FZA:{self.fuerza:.0f} DEF:{self.defensa:.0f} SUE:{self.suerte}>"
        )
