# =============================================================================
# ui/pantallas/login.py — Pantalla de bienvenida y creación de personaje
# =============================================================================

from __future__ import annotations
import pygame
import math
import random

from config import (
    ANCHO, ALTO, Color, Elemento,
    COLOR_ELEMENTO, COLOR_ELEMENTO_OSC, Pantalla,
)
from core.personaje import Personaje
from core.estado import GameState


# ─────────────────────────────────────────────────────────────────────────────
# Partículas de fondo
# ─────────────────────────────────────────────────────────────────────────────

class Particula:
    def __init__(self, color: tuple) -> None:
        self.reset(color)

    def reset(self, color: tuple) -> None:
        self.x     = random.uniform(0, ANCHO)
        self.y     = random.uniform(0, ALTO)
        self.vx    = random.uniform(-20, 20)
        self.vy    = random.uniform(-40, -10)
        self.radio = random.uniform(1.5, 4.0)
        self.vida  = random.uniform(1.0, 3.0)
        self.vida_max = self.vida
        self.color = color

    def actualizar(self, dt: float, color: tuple) -> None:
        self.x    += self.vx * dt
        self.y    += self.vy * dt
        self.vida -= dt
        if self.vida <= 0 or self.x < -10 or self.x > ANCHO + 10:
            self.reset(color)

    def draw(self, surface: pygame.Surface) -> None:
        pct   = max(0.0, min(1.0, self.vida / self.vida_max))
        alpha = max(0, min(255, int(200 * pct)))
        r     = max(1, int(self.radio))
        c     = (max(0,min(255,int(self.color[0]))),
                 max(0,min(255,int(self.color[1]))),
                 max(0,min(255,int(self.color[2]))),
                 alpha)
        surf  = pygame.Surface((r * 2 + 1, r * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(surf, c, (r, r), r)
        surface.blit(surf, (int(self.x) - r, int(self.y) - r))


# ─────────────────────────────────────────────────────────────────────────────
# Botón de elemento
# ─────────────────────────────────────────────────────────────────────────────

class BotonElemento:
    ANCHO = 170
    ALTO  = 80

    DESCRIPCIONES = {
        Elemento.FUEGO:  "Alto daño · Quemadura · Burst x6",
        Elemento.AGUA:   "Alta vida · Cura pasiva · Ralentiza",
        Elemento.TIERRA: "Alta defensa · Bloquea bursts",
        Elemento.AIRE:   "Esquiva · Turno extra · Corta escudo",
    }

    ICONOS = {
        Elemento.FUEGO:  "🔥",
        Elemento.AGUA:   "💧",
        Elemento.TIERRA: "🌿",
        Elemento.AIRE:   "🌪",
    }

    def __init__(self, x: int, y: int, elemento: str) -> None:
        self.rect     = pygame.Rect(x, y, self.ANCHO, self.ALTO)
        self.elemento = elemento
        self.hover    = False
        self.seleccionado = False
        self._escala  = 1.0
        self._font_t  = None
        self._font_d  = None

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Devuelve True si fue clickeado."""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def actualizar(self, dt: float) -> None:
        objetivo = 1.05 if (self.hover or self.seleccionado) else 1.0
        self._escala += (objetivo - self._escala) * 10 * dt

    def draw(self, surface: pygame.Surface) -> None:
        if self._font_t is None:
            self._font_t = pygame.font.SysFont("Arial", 18, bold=True)
            self._font_d = pygame.font.SysFont("Arial", 12)

        col = COLOR_ELEMENTO.get(self.elemento, Color.TEXTO)
        osc = COLOR_ELEMENTO_OSC.get(self.elemento, Color.PANEL)

        # Rect escalado centrado
        cx, cy = self.rect.centerx, self.rect.centery
        w = int(self.rect.width  * self._escala)
        h = int(self.rect.height * self._escala)
        rect_draw = pygame.Rect(cx - w//2, cy - h//2, w, h)

        # Fondo
        bg_color = col if self.seleccionado else osc
        pygame.draw.rect(surface, bg_color, rect_draw, border_radius=10)

        # Borde
        borde_color = Color.BLANCO if self.seleccionado else col
        borde_w     = 3 if self.seleccionado else 1
        pygame.draw.rect(surface, borde_color, rect_draw, width=borde_w, border_radius=10)

        # Icono + nombre
        icono = self.ICONOS.get(self.elemento, "")
        texto_color = Color.FONDO if self.seleccionado else col
        t_surf = self._font_t.render(f"{icono}  {self.elemento}", True, texto_color)
        surface.blit(t_surf, (rect_draw.x + 10, rect_draw.y + 10))

        # Descripción
        desc = self.DESCRIPCIONES.get(self.elemento, "")
        d_surf = self._font_d.render(desc, True, texto_color)
        surface.blit(d_surf, (rect_draw.x + 10, rect_draw.y + 46))


# ─────────────────────────────────────────────────────────────────────────────
# Pantalla de Login
# ─────────────────────────────────────────────────────────────────────────────

class PantallaLogin:
    """
    Flujo:
      1. Escribir nombre → Enter
      2. Seleccionar elemento (clic en uno de los 4 botones)
      3. Botón "¡Comenzar!" → crea jugador y cambia a MENU
    """

    def __init__(self, estado: GameState) -> None:
        self.estado = estado

        # Fuentes
        self._font_titulo  = None
        self._font_sub     = None
        self._font_input   = None
        self._font_boton   = None

        # Input de nombre
        self._nombre_texto  = ""
        self._cursor_timer  = 0.0
        self._cursor_visible = True
        self._input_activo  = True

        # Elemento seleccionado
        self._elemento_sel: str | None = None

        # Botones de elemento (se posicionan en inicializar)
        self._botones: list[BotonElemento] = []
        self._inicializar_botones()

        # Partículas de fondo
        self._particulas: list[Particula] = [
            Particula(Color.SANTUARIO) for _ in range(40)
        ]

        # Timer de animación de título
        self._titulo_timer = 0.0

        # Estado del botón "Comenzar"
        self._btn_comenzar = pygame.Rect(ANCHO//2 - 120, ALTO - 90, 240, 50)
        self._btn_hover    = False

        # Mensaje de error
        self._error_msg   = ""
        self._error_timer = 0.0

    def _inicializar_botones(self) -> None:
        elementos = [Elemento.FUEGO, Elemento.AGUA, Elemento.TIERRA, Elemento.AIRE]
        total_w   = len(elementos) * BotonElemento.ANCHO + (len(elementos) - 1) * 16
        start_x   = ANCHO // 2 - total_w // 2
        y         = ALTO // 2 - 20

        for i, elem in enumerate(elementos):
            x = start_x + i * (BotonElemento.ANCHO + 16)
            self._botones.append(BotonElemento(x, y, elem))

    # ─────────────────────────────────────────────────────────────────────────

    def handle_events(self, events: list) -> None:
        for event in events:
            # Input de texto
            if event.type == pygame.KEYDOWN and self._input_activo:
                if event.key == pygame.K_BACKSPACE:
                    self._nombre_texto = self._nombre_texto[:-1]
                elif event.key == pygame.K_RETURN:
                    self._input_activo = False
                elif len(self._nombre_texto) < 16 and event.unicode.isprintable():
                    self._nombre_texto += event.unicode

            # Botones de elemento
            for btn in self._botones:
                if btn.handle_event(event):
                    self._elemento_sel = btn.elemento
                    for b in self._botones:
                        b.seleccionado = (b.elemento == self._elemento_sel)

            # Botón "Comenzar"
            if event.type == pygame.MOUSEMOTION:
                self._btn_hover = self._btn_comenzar.collidepoint(event.pos)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._btn_comenzar.collidepoint(event.pos):
                    self._intentar_comenzar()

    def _intentar_comenzar(self) -> None:
        nombre = self._nombre_texto.strip()
        if not nombre:
            self._mostrar_error("Escribe un nombre para tu personaje.")
            return
        if self._elemento_sel is None and nombre.lower() != "shadow":
            self._mostrar_error("Selecciona un elemento.")
            return

        # Crear jugador
        if nombre.lower() == "shadow":
            jugador = Personaje.crear_jugador("shadow")
        else:
            jugador = Personaje(nombre=nombre, elemento=self._elemento_sel)
            jugador.inicializar()

        self.estado.jugador = jugador
        self.estado.generar_nuevo_rival()
        self.estado.cambiar_pantalla(Pantalla.MENU)

    def _mostrar_error(self, msg: str) -> None:
        self._error_msg   = msg
        self._error_timer = 2.5

    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        self._titulo_timer += dt
        self._cursor_timer += dt
        if self._cursor_timer >= 0.5:
            self._cursor_timer  = 0.0
            self._cursor_visible = not self._cursor_visible

        if self._error_timer > 0:
            self._error_timer -= dt

        color_particulas = (
            COLOR_ELEMENTO.get(self._elemento_sel, Color.SANTUARIO)
            if self._elemento_sel else Color.SANTUARIO
        )
        for p in self._particulas:
            p.actualizar(dt, color_particulas)

        for btn in self._botones:
            btn.actualizar(dt)

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()

        # ── Fondo ─────────────────────────────────────────────────────────────
        surface.fill(Color.FONDO)
        for p in self._particulas:
            p.draw(surface)

        # ── Título animado ─────────────────────────────────────────────────────
        offset_y = int(math.sin(self._titulo_timer * 1.5) * 6)
        titulo   = self._font_titulo.render("⚡ Elementary Lucky", True, Color.SANTUARIO)
        surface.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 60 + offset_y))

        sub = self._font_sub.render("Un juego donde todo depende de la suerte", True, Color.TEXTO_DIM)
        surface.blit(sub, (ANCHO//2 - sub.get_width()//2, 115))

        # ── Input de nombre ───────────────────────────────────────────────────
        label = self._font_sub.render("Nombre del personaje:", True, Color.TEXTO)
        surface.blit(label, (ANCHO//2 - 200, ALTO//2 - 120))

        input_rect = pygame.Rect(ANCHO//2 - 200, ALTO//2 - 96, 400, 42)
        borde_color = Color.SANTUARIO if self._input_activo else Color.BORDE
        pygame.draw.rect(surface, Color.PANEL, input_rect, border_radius=8)
        pygame.draw.rect(surface, borde_color, input_rect, width=2, border_radius=8)

        texto_mostrar = self._nombre_texto
        if self._input_activo and self._cursor_visible:
            texto_mostrar += "|"
        txt_surf = self._font_input.render(texto_mostrar, True, Color.BLANCO)
        surface.blit(txt_surf, (input_rect.x + 10, input_rect.y + 9))

        if not self._input_activo and self._nombre_texto:
            hint = self._font_sub.render("✅ Nombre guardado — selecciona elemento", True, Color.VERDE)
            surface.blit(hint, (ANCHO//2 - hint.get_width()//2, ALTO//2 - 46))

        # ── Botones de elemento ───────────────────────────────────────────────
        elem_label = self._font_sub.render("Elige tu elemento:", True, Color.TEXTO)
        surface.blit(elem_label, (ANCHO//2 - elem_label.get_width()//2, ALTO//2 - 28))

        for btn in self._botones:
            btn.draw(surface)

        # ── Botón Comenzar ────────────────────────────────────────────────────
        listo = bool(self._nombre_texto.strip()) and (
            self._elemento_sel is not None or self._nombre_texto.lower() == "shadow"
        )
        btn_color = Color.SANTUARIO if listo else Color.BORDE
        btn_text_color = Color.FONDO if listo else Color.TEXTO_DIM
        if self._btn_hover and listo:
            btn_color = Color.BLANCO

        pygame.draw.rect(surface, btn_color, self._btn_comenzar, border_radius=10)
        boton_txt = self._font_boton.render("¡Comenzar la aventura!", True, btn_text_color)
        surface.blit(boton_txt, (
            self._btn_comenzar.centerx - boton_txt.get_width()//2,
            self._btn_comenzar.centery - boton_txt.get_height()//2,
        ))

        # ── Error ─────────────────────────────────────────────────────────────
        if self._error_timer > 0:
            err_surf = self._font_sub.render(f"⚠  {self._error_msg}", True, Color.ROJO)
            surface.blit(err_surf, (ANCHO//2 - err_surf.get_width()//2, ALTO - 130))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 46, bold=True)
            self._font_sub    = pygame.font.SysFont("Arial", 18)
            self._font_elem   = pygame.font.SysFont("Arial", 14)
            self._font_hint   = pygame.font.SysFont("Arial", 13)
            self._font_input  = pygame.font.SysFont("Arial", 22)
            self._font_boton  = pygame.font.SysFont("Arial", 18, bold=True)