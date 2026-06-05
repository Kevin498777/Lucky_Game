# =============================================================================
# ui/pantallas/menu.py — Menú principal entre combates
# =============================================================================

from __future__ import annotations
import pygame
import math
import random

from config import (
    ANCHO, ALTO, Color, Pantalla,
    COLOR_ELEMENTO, COLOR_ELEMENTO_OSC,
)
from core.estado import GameState
from core.personaje import Personaje
from ui.componentes.tarjeta import TarjetaPersonaje


# ─────────────────────────────────────────────────────────────────────────────
# Botón genérico
# ─────────────────────────────────────────────────────────────────────────────

class Boton:
    def __init__(
        self, rect: pygame.Rect, texto: str,
        color: tuple, icono: str = ""
    ) -> None:
        self.rect   = rect
        self.texto  = texto
        self.color  = color
        self.icono  = icono
        self.hover  = False
        self._escala = 1.0
        self._font  = None

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def actualizar(self, dt: float) -> None:
        objetivo = 1.04 if self.hover else 1.0
        self._escala += (objetivo - self._escala) * 12 * dt

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            self._font = pygame.font.SysFont("Arial", 20, bold=True)

        cx, cy = self.rect.centerx, self.rect.centery
        w = int(self.rect.width  * self._escala)
        h = int(self.rect.height * self._escala)
        r = pygame.Rect(cx - w//2, cy - h//2, w, h)

        color = tuple(min(255, c + 30) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surface, color, r, border_radius=10)
        pygame.draw.rect(surface, Color.BORDE, r, width=1, border_radius=10)

        label = f"{self.icono}  {self.texto}" if self.icono else self.texto
        txt   = self._font.render(label, True, Color.BLANCO)
        surface.blit(txt, (cx - txt.get_width()//2, cy - txt.get_height()//2))


# ─────────────────────────────────────────────────────────────────────────────
# Estrella decorativa de fondo
# ─────────────────────────────────────────────────────────────────────────────

class Estrella:
    def __init__(self) -> None:
        self.x      = random.uniform(0, ANCHO)
        self.y      = random.uniform(0, ALTO)
        self.brillo = random.uniform(0, math.pi * 2)
        self.vel    = random.uniform(0.5, 2.0)
        self.radio  = random.uniform(1, 3)

    def actualizar(self, dt: float) -> None:
        self.brillo += self.vel * dt

    def draw(self, surface: pygame.Surface) -> None:
        alpha = max(0, min(255, int(120 + 100 * math.sin(self.brillo))))
        r     = max(1, int(self.radio))
        surf  = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 255, 200, alpha), (r, r), r)
        surface.blit(surf, (int(self.x) - r, int(self.y) - r))


# ─────────────────────────────────────────────────────────────────────────────
# Menú principal
# ─────────────────────────────────────────────────────────────────────────────

class PantallaMenu:
    """
    Muestra:
    - Tarjeta del jugador (izquierda)
    - Tarjeta del rival actual (derecha)
    - Botones: Combatir | Tienda | Opciones | Salir
    - Stats de sesión (victorias, derrotas)
    - Fondo estrellado animado
    """

    def __init__(self, estado: GameState) -> None:
        self.estado = estado

        self._estrellas = [Estrella() for _ in range(80)]
        self._timer     = 0.0

        self._tarjeta_j: TarjetaPersonaje | None = None
        self._tarjeta_r: TarjetaPersonaje | None = None

        # Botones
        btn_w, btn_h = 220, 55
        cx = ANCHO // 2
        self._botones = [
            Boton(pygame.Rect(cx - btn_w//2, 360, btn_w, btn_h),
                  "¡Combatir!", (180, 40, 40), "⚔"),
            Boton(pygame.Rect(cx - btn_w//2, 430, btn_w, btn_h),
                  "Tienda", (180, 140, 20), "🏪"),
            Boton(pygame.Rect(cx - btn_w//2, 500, btn_w, btn_h),
                  "Nuevo rival", (40, 100, 180), "🔄"),
            Boton(pygame.Rect(cx - btn_w//2, 570, btn_w, btn_h),
                  "Salir", (60, 60, 70), "🚪"),
        ]

        self._font_titulo = None
        self._font_stats  = None
        self._font_hint   = None

        # Mensaje de resultado del último combate
        self._resultado_msg   = ""
        self._resultado_timer = 0.0

    def on_enter(self) -> None:
        """Llamar al entrar a esta pantalla para actualizar tarjetas."""
        j = self.estado.jugador
        r = self.estado.rival

        if j:
            self._tarjeta_j = TarjetaPersonaje(
                20, 20, j, es_jugador=True, mostrar_xp=True
            )
        if r:
            self._tarjeta_r = TarjetaPersonaje(
                ANCHO - 20 - TarjetaPersonaje.ANCHO, 20, r,
                es_jugador=False, mostrar_xp=False
            )

        # Mostrar resultado del último combate
        resultado = self.estado.ultimo_resultado
        if resultado == "victoria":
            self._resultado_msg   = "🏆 ¡Victoria! +10 monedas"
            self._resultado_timer = 3.0
        elif resultado == "derrota":
            self._resultado_msg   = "💀 Derrota... Recupera fuerzas."
            self._resultado_timer = 3.0
        elif resultado == "empate":
            self._resultado_msg   = "🤝 Empate."
            self._resultado_timer = 2.0

    def handle_events(self, events: list) -> None:
        for event in events:
            for i, btn in enumerate(self._botones):
                if btn.handle_event(event):
                    self._accion_boton(i)

    def _accion_boton(self, idx: int) -> None:
        match idx:
            case 0:   # Combatir → entrar al mundo abierto
                self.estado.cambiar_pantalla(Pantalla.MUNDO)
            case 1:   # Tienda
                self.estado.cambiar_pantalla(Pantalla.TIENDA)
            case 2:   # Nuevo rival
                self.estado.generar_nuevo_rival()
                self.on_enter()
            case 3:   # Salir
                pygame.event.post(pygame.event.Event(pygame.QUIT))

    def update(self, dt: float) -> None:
        self._timer += dt
        for e in self._estrellas: e.actualizar(dt)
        for b in self._botones:   b.actualizar(dt)
        if self._tarjeta_j: self._tarjeta_j.actualizar(dt)
        if self._tarjeta_r: self._tarjeta_r.actualizar(dt)
        if self._resultado_timer > 0:
            self._resultado_timer -= dt

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()
        surface.fill(Color.FONDO)

        # Fondo estrellado
        for e in self._estrellas: e.draw(surface)

        # Título
        offset = int(math.sin(self._timer * 1.2) * 4)
        titulo = self._font_titulo.render("⚡ Elementary Lucky", True, Color.SANTUARIO)
        surface.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 10 + offset))

        # Tarjetas
        if self._tarjeta_j: self._tarjeta_j.draw(surface)
        if self._tarjeta_r: self._tarjeta_r.draw(surface)

        # "TU PERSONAJE" y "RIVAL" labels
        self._draw_label(surface, "TU PERSONAJE",
                         20 + TarjetaPersonaje.ANCHO//2, 310)
        self._draw_label(surface, "RIVAL",
                         ANCHO - 20 - TarjetaPersonaje.ANCHO//2, 310)

        # Stats de sesión
        j = self.estado.jugador
        if j:
            stats_txt = (
                f"Victorias: {self.estado.victorias}    "
                f"Derrotas: {self.estado.derrotas}    "
                f"Combates: {self.estado.combates_total}"
            )
            s = self._font_stats.render(stats_txt, True, Color.TEXTO_DIM)
            surface.blit(s, (ANCHO//2 - s.get_width()//2, 330))

        # Botones centrales
        for btn in self._botones: btn.draw(surface)

        # Mensaje de resultado
        if self._resultado_timer > 0:
            alpha = min(255, int(255 * self._resultado_timer))
            msg_surf = self._font_stats.render(self._resultado_msg, True, Color.SANTUARIO)
            msg_surf.set_alpha(alpha)
            surface.blit(msg_surf, (ANCHO//2 - msg_surf.get_width()//2, 640))

        # Hint de controles
        hint = self._font_hint.render("ESC: salir", True, Color.TEXTO_DIM)
        surface.blit(hint, (ANCHO - hint.get_width() - 10, ALTO - 20))

    def _draw_label(self, surface, texto, cx, y) -> None:
        surf = self._font_hint.render(texto, True, Color.TEXTO_DIM)
        surface.blit(surf, (cx - surf.get_width()//2, y))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 38, bold=True)
            self._font_stats  = pygame.font.SysFont("Arial", 16)
            self._font_hint   = pygame.font.SysFont("Arial", 13)
