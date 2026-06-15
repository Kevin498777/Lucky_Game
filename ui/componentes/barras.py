# =============================================================================
# ui/componentes/barras.py — Barras animadas de HP, suerte y XP
# =============================================================================

from __future__ import annotations
import pygame
from config import Color


class BarraHP:
    """
    Barra de vida con animación suave (lerp) y color dinámico según porcentaje.
    Verde > 60% | Amarillo > 30% | Rojo <= 30%
    """

    def __init__(self, x: int, y: int, ancho: int, alto: int = 14) -> None:
        self.rect  = pygame.Rect(x, y, ancho, alto)
        self._pct_visual = 1.0   # valor suavizado (lerp hacia pct_real)
        self.pct_real    = 1.0

    def actualizar(self, pct: float, dt: float) -> None:
        self.pct_real = max(0.0, min(1.0, pct))
        velocidad = 4.0   # qué tan rápido sigue el valor real
        self._pct_visual += (self.pct_real - self._pct_visual) * velocidad * dt
        self._pct_visual = max(0.0, min(1.0, self._pct_visual))

    def draw(self, surface: pygame.Surface) -> None:
        # Fondo
        pygame.draw.rect(surface, Color.BARRA_BG, self.rect, border_radius=6)

        # Relleno con color dinámico
        relleno_w = int(self.rect.width * self._pct_visual)
        if relleno_w > 0:
            relleno = pygame.Rect(self.rect.x, self.rect.y, relleno_w, self.rect.height)
            color = self._color_segun_pct(self._pct_visual)
            pygame.draw.rect(surface, color, relleno, border_radius=6)

        # Borde
        pygame.draw.rect(surface, Color.BORDE, self.rect, width=1, border_radius=6)

    @staticmethod
    def _color_segun_pct(pct: float) -> tuple:
        if pct > 0.60:
            return Color.VIDA_LLENA
        elif pct > 0.30:
            return Color.VIDA_MEDIA
        return Color.VIDA_BAJA


class BarraSuerte:
    """
    Barra de suerte dorada con efecto de brillo pulsante al acercarse al burst.
    """

    def __init__(self, x: int, y: int, ancho: int, alto: int = 10) -> None:
        self.rect        = pygame.Rect(x, y, ancho, alto)
        self._pct_visual = 0.0
        self.pct_real    = 0.0
        self._pulso      = 0.0   # timer para animación de brillo

    def actualizar(self, pct: float, dt: float) -> None:
        self.pct_real = max(0.0, min(1.0, pct))
        self._pct_visual += (self.pct_real - self._pct_visual) * 3.0 * dt
        self._pct_visual = max(0.0, min(1.0, self._pct_visual))
        self._pulso += dt * 4.0   # frecuencia del brillo

    def draw(self, surface: pygame.Surface) -> None:
        # Fondo
        pygame.draw.rect(surface, Color.BARRA_BG, self.rect, border_radius=5)

        relleno_w = int(self.rect.width * self._pct_visual)
        if relleno_w > 0:
            # Color base dorado con brillo pulsante si >80%
            import math
            if self._pct_visual > 0.80:
                brillo = int(abs(math.sin(self._pulso)) * 40)
                color = (
                    min(255, Color.SANTUARIO[0] + brillo),
                    min(255, Color.SANTUARIO[1] + brillo),
                    min(255, Color.SANTUARIO[2] - brillo),
                )
            else:
                color = Color.SANTUARIO

            relleno = pygame.Rect(self.rect.x, self.rect.y, relleno_w, self.rect.height)
            pygame.draw.rect(surface, color, relleno, border_radius=5)

        pygame.draw.rect(surface, Color.BORDE, self.rect, width=1, border_radius=5)


class BarraXP:
    """Barra de experiencia delgada, azul."""

    def __init__(self, x: int, y: int, ancho: int, alto: int = 6) -> None:
        self.rect        = pygame.Rect(x, y, ancho, alto)
        self._pct_visual = 0.0
        self.pct_real    = 0.0

    def actualizar(self, pct: float, dt: float) -> None:
        self.pct_real = max(0.0, min(1.0, pct))
        self._pct_visual += (self.pct_real - self._pct_visual) * 5.0 * dt

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, Color.BARRA_BG, self.rect, border_radius=3)
        relleno_w = int(self.rect.width * self._pct_visual)
        if relleno_w > 0:
            relleno = pygame.Rect(self.rect.x, self.rect.y, relleno_w, self.rect.height)
            pygame.draw.rect(surface, Color.AZUL, relleno, border_radius=3)
        pygame.draw.rect(surface, Color.BORDE, self.rect, width=1, border_radius=3)


class LogCombate:
    """
    Feed de texto del combate con scroll automático y fade-in por línea.
    Muestra las últimas N líneas, la más nueva arriba.
    """

    LINEAS_VISIBLES = 10
    FUENTE_TAM      = 15

    def __init__(self, x: int, y: int, ancho: int, alto: int) -> None:
        self.rect    = pygame.Rect(x, y, ancho, alto)
        self._font   = None   # se inicializa en el primer draw (requiere pygame.init)
        self._lineas: list[dict] = []   # {"texto": str, "alpha": float, "color": tuple}

    def añadir(self, texto: str, color: tuple = None) -> None:
        color = color or Color.TEXTO
        self._lineas.insert(0, {"texto": texto, "alpha": 0.0, "color": color})
        if len(self._lineas) > 50:
            self._lineas.pop()

    def limpiar(self) -> None:
        self._lineas.clear()

    def actualizar(self, dt: float) -> None:
        for linea in self._lineas:
            linea["alpha"] = min(255.0, linea["alpha"] + 600 * dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            self._font = pygame.font.SysFont("Consolas", self.FUENTE_TAM)

        # Fondo semitransparente
        bg = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        bg.fill((13, 17, 23, 200))
        surface.blit(bg, self.rect.topleft)
        pygame.draw.rect(surface, Color.BORDE, self.rect, width=1, border_radius=4)

        visible = self._lineas[:self.LINEAS_VISIBLES]
        y = self.rect.y + self.rect.height - self.FUENTE_TAM - 8

        for linea in reversed(visible):
            txt_surf = self._font.render(linea["texto"], True, linea["color"])
            # Aplicar alpha
            txt_surf.set_alpha(int(linea["alpha"]))
            surface.blit(txt_surf, (self.rect.x + 8, y))
            y -= self.FUENTE_TAM + 3
            if y < self.rect.y:
                break
