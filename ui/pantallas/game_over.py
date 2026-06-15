# =============================================================================
# ui/pantallas/game_over.py — Pantalla de derrota / fin de partida
# =============================================================================

from __future__ import annotations
import pygame
import math
import random

from config import ANCHO, ALTO, Color, Pantalla
from core.estado import GameState


# ─────────────────────────────────────────────────────────────────────────────
# Partícula oscura de fondo
# ─────────────────────────────────────────────────────────────────────────────

class CenizaParticula:
    def __init__(self) -> None:
        self.x    = random.uniform(0, ANCHO)
        self.y    = random.uniform(0, ALTO)
        self.vx   = random.uniform(-15, 15)
        self.vy   = random.uniform(-30, -5)
        self.radio = random.uniform(1, 3)
        self.vida  = random.uniform(2, 5)
        self.vida_max = self.vida
        self.color = random.choice([
            (80, 40, 40), (60, 60, 60), (100, 30, 30)
        ])

    def actualizar(self, dt: float) -> None:
        self.x   += self.vx * dt
        self.y   += self.vy * dt
        self.vida -= dt
        if self.vida <= 0 or self.y < -10:
            self.__init__()

    def draw(self, surface: pygame.Surface) -> None:
        alpha = max(0, min(255, int(180 * max(0.0, self.vida / self.vida_max))))
        r     = max(1, int(self.radio))
        c     = (max(0,min(255,int(self.color[0]))),
                 max(0,min(255,int(self.color[1]))),
                 max(0,min(255,int(self.color[2]))),
                 alpha)
        surf  = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
        pygame.draw.circle(surf, c, (r, r), r)
        surface.blit(surf, (int(self.x)-r, int(self.y)-r))


# ─────────────────────────────────────────────────────────────────────────────
# Pantalla Game Over
# ─────────────────────────────────────────────────────────────────────────────

class PantallaGameOver:
    """
    Se muestra cuando el jugador pierde y no tiene dinero para resucitar.
    Opciones:
      [1] Resucitar (costo 10 monedas) — solo si alcanza
      [2] Nueva partida
    """

    COSTO_RESURRECCION = 10

    def __init__(self, estado: GameState) -> None:
        self.estado = estado
        self._particulas = [CenizaParticula() for _ in range(50)]
        self._timer      = 0.0
        self._entrada    = 0.0    # animación de entrada (0→1)

        self._btn_resucitar   = pygame.Rect(ANCHO//2 - 200, 460, 180, 55)
        self._btn_nueva       = pygame.Rect(ANCHO//2 + 20,  460, 180, 55)
        self._btn_hover       = None

        self._font_titulo  = None
        self._font_sub     = None
        self._font_stat    = None
        self._font_boton   = None

    # ─────────────────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        self._entrada = 0.0
        self._timer   = 0.0

    def handle_events(self, events: list) -> None:
        for event in events:
            if event.type == pygame.MOUSEMOTION:
                if   self._btn_resucitar.collidepoint(event.pos): self._btn_hover = "res"
                elif self._btn_nueva.collidepoint(event.pos):     self._btn_hover = "nueva"
                else: self._btn_hover = None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._btn_resucitar.collidepoint(event.pos):
                    self._intentar_resucitar()
                elif self._btn_nueva.collidepoint(event.pos):
                    self._nueva_partida()

    def _intentar_resucitar(self) -> None:
        j = self.estado.jugador
        if j and j.dinero >= self.COSTO_RESURRECCION:
            j.dinero   -= self.COSTO_RESURRECCION
            j.vitalidad = j.vitalidad_max * 0.5
            j.restaurar_defensa()
            # Generar nuevo rival
            self.estado.generar_nuevo_rival()
            self.estado.cambiar_pantalla(Pantalla.MENU)

    def _nueva_partida(self) -> None:
        self.estado.resetear_partida()
        self.estado.cambiar_pantalla(Pantalla.LOGIN)

    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        self._timer   += dt
        self._entrada  = min(1.0, self._entrada + dt * 1.5)
        for p in self._particulas: p.actualizar(dt)

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()

        # Fondo oscuro
        surface.fill((8, 5, 5))
        for p in self._particulas: p.draw(surface)

        # Overlay rojo pulsante muy sutil
        pulso = int(15 * abs(math.sin(self._timer * 1.5)))
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        overlay.fill((180, 0, 0, pulso))
        surface.blit(overlay, (0, 0))

        # ── Título animado (cae desde arriba) ────────────────────────────────
        ease = self._ease_out(self._entrada)
        titulo_y = int(-80 + ease * (ALTO//2 - 230))

        titulo = self._font_titulo.render("💀  DERROTA", True, Color.ROJO)
        surface.blit(titulo, (ANCHO//2 - titulo.get_width()//2, titulo_y))

        # Línea decorativa
        line_w = int(600 * ease)
        pygame.draw.line(surface, Color.ROJO,
                         (ANCHO//2 - line_w//2, titulo_y + 68),
                         (ANCHO//2 + line_w//2, titulo_y + 68), 2)

        # ── Nombre del rival ──────────────────────────────────────────────────
        rival = self.estado.rival
        if rival:
            sub = self._font_sub.render(
                f"{rival.nombre} [{rival.elemento}] te ha derrotado.", True, Color.TEXTO_DIM
            )
            sub.set_alpha(int(255 * ease))
            surface.blit(sub, (ANCHO//2 - sub.get_width()//2, titulo_y + 82))

        # ── Stats de la partida ────────────────────────────────────────────────
        stats_y = titulo_y + 140
        stats   = [
            ("Victorias",      str(self.estado.victorias)),
            ("Derrotas",       str(self.estado.derrotas)),
            ("Total combates", str(self.estado.combates_total)),
        ]
        j = self.estado.jugador
        if j:
            stats += [
                ("Nivel alcanzado", str(j.nivel)),
                ("Monedas",        str(j.dinero)),
                ("Suerte final",   str(j.suerte)),
            ]

        for i, (label, valor) in enumerate(stats):
            alpha = int(255 * min(1.0, (ease - i * 0.05)))
            l_surf = self._font_stat.render(f"{label}:", True, Color.TEXTO_DIM)
            v_surf = self._font_stat.render(valor, True, Color.TEXTO)
            l_surf.set_alpha(max(0, alpha))
            v_surf.set_alpha(max(0, alpha))
            y = stats_y + i * 28
            surface.blit(l_surf, (ANCHO//2 - 180, y))
            surface.blit(v_surf, (ANCHO//2 + 80,  y))

        pygame.draw.line(surface, Color.BORDE,
                         (ANCHO//2 - 200, 440), (ANCHO//2 + 200, 440))

        # ── Botones ────────────────────────────────────────────────────────────
        puede_res = j and j.dinero >= self.COSTO_RESURRECCION
        color_res = Color.SANTUARIO if puede_res else (50, 50, 60)
        self._draw_boton(
            surface, self._btn_resucitar,
            f"🔥 Resucitar\n{self.COSTO_RESURRECCION} monedas",
            color_res, self._btn_hover == "res" and puede_res
        )
        self._draw_boton(
            surface, self._btn_nueva,
            "🔄 Nueva partida",
            Color.AZUL, self._btn_hover == "nueva"
        )

        # ── Hint ──────────────────────────────────────────────────────────────
        if not puede_res:
            hint = pygame.font.SysFont("Arial", 13).render(
                "Sin monedas suficientes para resucitar", True, Color.ROJO
            )
            surface.blit(hint, (ANCHO//2 - hint.get_width()//2, 526))

    def _draw_boton(
        self, surface, rect, texto, color, hover
    ) -> None:
        c = tuple(min(255, v+25) for v in color) if hover else color
        pygame.draw.rect(surface, c, rect, border_radius=8)
        pygame.draw.rect(surface, Color.BORDE, rect, width=1, border_radius=8)
        lineas = texto.split("\n")
        for i, linea in enumerate(lineas):
            txt = self._font_boton.render(linea, True, Color.BLANCO)
            y   = rect.centery - (len(lineas) * 10) + i * 22
            surface.blit(txt, (rect.centerx - txt.get_width()//2, y))

    @staticmethod
    def _ease_out(t: float) -> float:
        return 1 - (1 - t) ** 3

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 58, bold=True)
            self._font_sub    = pygame.font.SysFont("Arial", 18)
            self._font_stat   = pygame.font.SysFont("Arial", 16)
            self._font_boton  = pygame.font.SysFont("Arial", 16, bold=True)
