# =============================================================================
# ui/componentes/tarjeta.py — Tarjeta visual de personaje
# =============================================================================

from __future__ import annotations
import pygame
from config import Color, COLOR_ELEMENTO, COLOR_ELEMENTO_OSC, Elemento
from core.personaje import Personaje
from ui.componentes.barras import BarraHP, BarraSuerte, BarraXP


# Iconos emoji por elemento (fallback si no hay sprite)
ICONO_ELEMENTO = {
    Elemento.FUEGO:  "🔥",
    Elemento.AGUA:   "💧",
    Elemento.TIERRA: "🌿",
    Elemento.AIRE:   "🌪",
}


class TarjetaPersonaje:
    """
    Panel completo con:
    - Cabecera de color según elemento
    - Nombre + nivel
    - Barra de HP
    - Barra de Suerte
    - Stats clave (fuerza, defensa, dinero)
    - Barra de XP (solo jugador)
    - Indicador de maldición si suerte < 5
    """

    ANCHO  = 220
    ALTO   = 280

    def __init__(
        self,
        x: int,
        y: int,
        personaje: Personaje,
        es_jugador: bool = True,
        mostrar_xp: bool = True,
    ) -> None:
        self.rect       = pygame.Rect(x, y, self.ANCHO, self.ALTO)
        self.personaje  = personaje
        self.es_jugador = es_jugador
        self.mostrar_xp = mostrar_xp

        # Fuentes (se inicializan en primer draw)
        self._font_titulo  = None
        self._font_stats   = None
        self._font_icono   = None

        # Barras
        bx = x + 10
        self.barra_hp     = BarraHP(bx, y + 70, self.ANCHO - 20, 14)
        self.barra_suerte = BarraSuerte(bx, y + 100, self.ANCHO - 20, 10)
        self.barra_xp     = BarraXP(bx, y + self.ALTO - 14, self.ANCHO - 20, 6)

        # Estado de animación de daño (parpadeo rojo)
        self._daño_flash  = 0.0   # timer en segundos

    # ─────────────────────────────────────────────────────────────────────────

    def activar_flash_daño(self) -> None:
        self._daño_flash = 0.25   # dura 0.25 s

    def actualizar(self, dt: float) -> None:
        p = self.personaje
        self.barra_hp.actualizar(p.vida_pct, dt)
        self.barra_suerte.actualizar(p.suerte_pct, dt)
        if self.mostrar_xp:
            xp_pct = p.xp / p.xp_max if p.xp_max > 0 else 0.0
            self.barra_xp.actualizar(xp_pct, dt)
        if self._daño_flash > 0:
            self._daño_flash -= dt

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()
        p   = self.personaje
        col = COLOR_ELEMENTO.get(p.elemento, Color.TEXTO)
        osc = COLOR_ELEMENTO_OSC.get(p.elemento, Color.PANEL)

        # ── Fondo general ────────────────────────────────────────────────────
        flash = self._daño_flash > 0
        fondo_color = (80, 20, 20) if flash else Color.PANEL
        pygame.draw.rect(surface, fondo_color, self.rect, border_radius=10)

        # ── Cabecera coloreada ────────────────────────────────────────────────
        cabecera = pygame.Rect(self.rect.x, self.rect.y, self.ANCHO, 50)
        pygame.draw.rect(surface, osc, cabecera, border_radius=10)
        # Línea de acento inferior de la cabecera
        linea = pygame.Rect(self.rect.x, self.rect.y + 46, self.ANCHO, 4)
        pygame.draw.rect(surface, col, linea)

        # ── Nombre + nivel ────────────────────────────────────────────────────
        nombre_surf = self._font_titulo.render(
            f"{p.nombre}  Nv.{p.nivel}", True, col
        )
        surface.blit(nombre_surf, (self.rect.x + 10, self.rect.y + 10))

        # ── Elemento ─────────────────────────────────────────────────────────
        elem_surf = self._font_stats.render(
            f"[ {p.elemento} ]", True, col
        )
        surface.blit(elem_surf, (self.rect.x + 10, self.rect.y + 30))

        # ── Labels de barras ─────────────────────────────────────────────────
        self._label(surface, "HP", self.rect.x + 10, self.rect.y + 56)
        self._label(surface, f"{p.vitalidad:.0f} / {p.vitalidad_max:.0f}",
                    self.rect.x + 110, self.rect.y + 56, align="right")
        self.barra_hp.draw(surface)

        self._label(surface, "SUERTE", self.rect.x + 10, self.rect.y + 87)
        self._label(surface, f"{p.suerte} / 30",
                    self.rect.x + 110, self.rect.y + 87, align="right")
        self.barra_suerte.draw(surface)

        # ── Stats ─────────────────────────────────────────────────────────────
        sep_y = self.rect.y + 120
        pygame.draw.line(surface, Color.BORDE,
                         (self.rect.x + 10, sep_y),
                         (self.rect.right - 10, sep_y))

        stats = [
            ("⚔  Fuerza",  f"{p.fuerza:.1f}"),
            ("🛡  Defensa", f"{p.defensa:.0f} / {p.defensa_max:.0f}"),
            ("💰 Dinero",   str(p.dinero)),
        ]
        y_stat = sep_y + 8
        for label, valor in stats:
            self._label(surface, label, self.rect.x + 12, y_stat)
            self._label(surface, valor, self.rect.right - 12, y_stat, align="right")
            y_stat += 22

        # ── Indicador de maldición ────────────────────────────────────────────
        if p.maldito:
            mal_surf = self._font_stats.render("💀 MALDITO", True, Color.ROJO)
            surface.blit(mal_surf, (self.rect.x + 10, y_stat + 4))

        # ── XP (solo jugador) ─────────────────────────────────────────────────
        if self.mostrar_xp:
            self._label(surface, f"XP  {p.xp}/{p.xp_max}",
                        self.rect.x + 10, self.rect.bottom - 24)
            self.barra_xp.draw(surface)

        # ── Borde exterior ────────────────────────────────────────────────────
        pygame.draw.rect(surface, col, self.rect, width=2, border_radius=10)

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _label(
        self, surface: pygame.Surface, texto: str, x: int, y: int,
        align: str = "left", color: tuple = None
    ) -> None:
        color = color or Color.TEXTO_DIM
        surf  = self._font_stats.render(texto, True, color)
        if align == "right":
            x -= surf.get_width()
        surface.blit(surf, (x, y))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 15, bold=True)
            self._font_stats  = pygame.font.SysFont("Arial", 13)
