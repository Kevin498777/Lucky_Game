# =============================================================================
# ui/pantallas/tienda.py — Tienda visual del Santuario
# =============================================================================

from __future__ import annotations
import pygame
import math

from config import (
    ANCHO, ALTO, Color, Pantalla,
    COLOR_ELEMENTO, COLOR_ELEMENTO_OSC,
)
from core.estado import GameState
from core.tienda import Tienda, CATALOGO
from ui.componentes.tarjeta import TarjetaPersonaje


# ─────────────────────────────────────────────────────────────────────────────
# Tarjeta de ítem
# ─────────────────────────────────────────────────────────────────────────────

class TarjetaItem:
    ANCHO = 210
    ALTO  = 130

    def __init__(self, x: int, y: int, datos: dict) -> None:
        self.rect   = pygame.Rect(x, y, self.ANCHO, self.ALTO)
        self.datos  = datos          # dict de catalogo_con_precios()
        self.hover  = False
        self._escala = 1.0
        self._font_nombre = None
        self._font_desc   = None
        self._font_precio = None

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Devuelve True si fue clickeado y el ítem es asequible."""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.datos["asequible"]:
                return True
        return False

    def actualizar(self, dt: float) -> None:
        obj = 1.04 if self.hover else 1.0
        self._escala += (obj - self._escala) * 10 * dt

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()
        cx, cy = self.rect.centerx, self.rect.centery
        w = int(self.rect.width  * self._escala)
        h = int(self.rect.height * self._escala)
        r = pygame.Rect(cx - w//2, cy - h//2, w, h)

        asequible = self.datos["asequible"]

        # Fondo
        if not asequible:
            fondo = (25, 28, 35)
        elif self.hover:
            fondo = (35, 45, 35)
        else:
            fondo = Color.PANEL
        pygame.draw.rect(surface, fondo, r, border_radius=10)

        # Borde — dorado si asequible y hover, verde si asequible, gris si no
        if self.hover and asequible:
            borde = Color.SANTUARIO
            borde_w = 2
        elif asequible:
            borde = Color.VERDE
            borde_w = 1
        else:
            borde = Color.BORDE
            borde_w = 1
        pygame.draw.rect(surface, borde, r, width=borde_w, border_radius=10)

        # Icono grande
        icono_surf = pygame.font.SysFont("Segoe UI Emoji", 28).render(
            self.datos["icono"], True, Color.BLANCO
        )
        surface.blit(icono_surf, (r.x + 10, r.y + 10))

        # Nombre
        col_nombre = Color.TEXTO if asequible else Color.TEXTO_DIM
        n_surf = self._font_nombre.render(self.datos["nombre"], True, col_nombre)
        surface.blit(n_surf, (r.x + 50, r.y + 12))

        # Descripción (wrap manual simple)
        desc = self.datos["descripcion"]
        if len(desc) > 30:
            mitad = desc.rfind(" ", 0, 30)
            lineas = [desc[:mitad], desc[mitad+1:]]
        else:
            lineas = [desc]
        for i, linea in enumerate(lineas):
            d_surf = self._font_desc.render(linea, True, Color.TEXTO_DIM)
            surface.blit(d_surf, (r.x + 10, r.y + 55 + i * 18))

        # Precio
        precio_color = Color.SANTUARIO if asequible else Color.ROJO
        p_surf = self._font_precio.render(
            f"💰 {self.datos['precio']} monedas", True, precio_color
        )
        surface.blit(p_surf, (r.x + 10, r.y + self.ALTO - 28))

        # Overlay de "no asequible"
        if not asequible:
            ov = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 80))
            surface.blit(ov, r.topleft)

    def _init_fonts(self) -> None:
        if self._font_nombre is None:
            self._font_nombre = pygame.font.SysFont("Arial", 15, bold=True)
            self._font_desc   = pygame.font.SysFont("Arial", 12)
            self._font_precio = pygame.font.SysFont("Arial", 13, bold=True)


# ─────────────────────────────────────────────────────────────────────────────
# Pantalla de Tienda
# ─────────────────────────────────────────────────────────────────────────────

class PantallaTienda:
    """
    Layout:
    ┌───────────────────────────────────────────┐
    │  🏪 TIENDA DEL SANTUARIO                   │
    │                                            │
    │  [Item1] [Item2] [Item3]  │  TarjetaJug.  │
    │  [Item4] [Item5] [Item6]  │               │
    │  [Item7]                  │  💰 Dinero    │
    │                                            │
    │  [Mensaje feedback]                        │
    │                                            │
    │  [🎰 RULETA]           [◀ VOLVER]         │
    └───────────────────────────────────────────┘
    """

    COLS    = 3
    PAD     = 18
    GRID_X  = 20
    GRID_Y  = 90

    def __init__(self, estado: GameState) -> None:
        self.estado  = estado
        self._tienda = Tienda()

        self._tarjeta_j: TarjetaPersonaje | None = None
        self._tarjetas_item: list[TarjetaItem] = []

        # Feedback de compra
        self._feedback_msg   = ""
        self._feedback_color = Color.VERDE
        self._feedback_timer = 0.0

        # Animación de fondo
        self._timer = 0.0

        # Botones
        self._btn_ruleta = pygame.Rect(20,      ALTO - 70, 220, 50)
        self._btn_volver = pygame.Rect(ANCHO - 240, ALTO - 70, 220, 50)
        self._btn_hover  = None

        self._font_titulo = None
        self._font_sub    = None
        self._font_dinero = None
        self._font_boton  = None

    # ─────────────────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        """Reconstruye la UI al entrar."""
        j = self.estado.jugador
        if j is None:
            return

        # Tarjeta del jugador (derecha)
        self._tarjeta_j = TarjetaPersonaje(
            ANCHO - 20 - TarjetaPersonaje.ANCHO, 80,
            j, es_jugador=True, mostrar_xp=True
        )

        self._reconstruir_items()

    def _reconstruir_items(self) -> None:
        j = self.estado.jugador
        if j is None:
            return
        catalogo = self._tienda.catalogo_con_precios(j)
        self._tarjetas_item = []
        for i, datos in enumerate(catalogo):
            fila = i // self.COLS
            col  = i %  self.COLS
            x = self.GRID_X + col * (TarjetaItem.ANCHO + self.PAD)
            y = self.GRID_Y + fila * (TarjetaItem.ALTO + self.PAD)
            self._tarjetas_item.append(TarjetaItem(x, y, datos))

    # ─────────────────────────────────────────────────────────────────────────

    def handle_events(self, events: list) -> None:
        for event in events:
            # Hover de botones inferiores
            if event.type == pygame.MOUSEMOTION:
                if   self._btn_ruleta.collidepoint(event.pos): self._btn_hover = "ruleta"
                elif self._btn_volver.collidepoint(event.pos): self._btn_hover = "volver"
                else: self._btn_hover = None

            # Clic en botones
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._btn_ruleta.collidepoint(event.pos):
                    self.estado.cambiar_pantalla(Pantalla.RULETA)
                elif self._btn_volver.collidepoint(event.pos):
                    self.estado.cambiar_pantalla(Pantalla.MUNDO)

            # Clic en ítems
            for tarjeta in self._tarjetas_item:
                if tarjeta.handle_event(event):
                    self._comprar(tarjeta.datos["id"])

    def _comprar(self, item_id: str) -> None:
        j = self.estado.jugador
        if j is None:
            return
        from core.tienda import ResultadoCompra
        resultado = self._tienda.comprar(item_id, j)
        self._feedback_msg   = resultado.mensaje
        self._feedback_timer = 2.5
        if resultado.resultado == ResultadoCompra.OK:
            self._feedback_color = Color.VERDE
        else:
            self._feedback_color = Color.ROJO
        # Reconstruir ítems con precios/asequibilidad actualizados
        self._reconstruir_items()
        # Actualizar tarjeta del jugador
        if j:
            self._tarjeta_j = TarjetaPersonaje(
                ANCHO - 20 - TarjetaPersonaje.ANCHO, 80,
                j, es_jugador=True, mostrar_xp=True
            )

    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        self._timer += dt
        if self._feedback_timer > 0:
            self._feedback_timer -= dt
        if self._tarjeta_j:
            self._tarjeta_j.actualizar(dt)
        for t in self._tarjetas_item:
            t.actualizar(dt)

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()
        surface.fill(Color.FONDO)

        # ── Fondo: partículas doradas sutiles ─────────────────────────────────
        self._draw_fondo(surface)

        # ── Cabecera ──────────────────────────────────────────────────────────
        pygame.draw.rect(surface, (20, 24, 32), pygame.Rect(0, 0, ANCHO, 80))
        pygame.draw.line(surface, Color.SANTUARIO, (0, 78), (ANCHO, 78), 2)

        titulo = self._font_titulo.render("🏪  TIENDA DEL SANTUARIO", True, Color.SANTUARIO)
        surface.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 20))

        # Dinero del jugador
        j = self.estado.jugador
        if j:
            dinero_surf = self._font_dinero.render(
                f"💰  {j.dinero} monedas", True, Color.SANTUARIO
            )
            surface.blit(dinero_surf, (ANCHO - 20 - dinero_surf.get_width(), 28))

        # ── Grid de ítems ──────────────────────────────────────────────────────
        for t in self._tarjetas_item:
            t.draw(surface)

        # ── Tarjeta del jugador ────────────────────────────────────────────────
        if self._tarjeta_j:
            self._tarjeta_j.draw(surface)
            # Label
            lbl = self._font_sub.render("Tu personaje", True, Color.TEXTO_DIM)
            surface.blit(lbl, (
                ANCHO - 20 - TarjetaPersonaje.ANCHO + (TarjetaPersonaje.ANCHO - lbl.get_width())//2,
                362
            ))

        # ── Separador ─────────────────────────────────────────────────────────
        pygame.draw.line(surface, Color.BORDE,
                         (20, ALTO - 90), (ANCHO - 20, ALTO - 90))

        # ── Botones ───────────────────────────────────────────────────────────
        self._draw_boton(surface, self._btn_ruleta, "🎰  Ruleta de Suerte",
                         Color.SANTUARIO, self._btn_hover == "ruleta")
        self._draw_boton(surface, self._btn_volver, "◀  Volver",
                         Color.AZUL, self._btn_hover == "volver")

        # ── Feedback ──────────────────────────────────────────────────────────
        if self._feedback_timer > 0:
            alpha = min(255, int(255 * self._feedback_timer))
            fb_surf = self._font_sub.render(self._feedback_msg, True, self._feedback_color)
            fb_surf.set_alpha(alpha)
            surface.blit(fb_surf, (ANCHO//2 - fb_surf.get_width()//2, ALTO - 95))

    def _draw_fondo(self, surface: pygame.Surface) -> None:
        """Partículas doradas muy sutiles."""
        import random
        # Se dibuja de forma estática (semilla fija por frame) para no necesitar lista
        rng = __import__("random").Random(42)
        for _ in range(25):
            x = int(rng.uniform(0, ANCHO))
            y = int(rng.uniform(80, ALTO - 90))
            r = int(rng.uniform(1, 3))
            alpha = int(30 + 20 * math.sin(self._timer * rng.uniform(0.5, 2.0) + rng.uniform(0, 6)))
            surf = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
            pygame.draw.circle(surf, (240, 192, 64, max(0, alpha)), (r, r), r)
            surface.blit(surf, (x - r, y - r))

    def _draw_boton(
        self, surface: pygame.Surface, rect: pygame.Rect,
        texto: str, color: tuple, hover: bool
    ) -> None:
        c = tuple(min(255, v + 30) for v in color) if hover else color
        pygame.draw.rect(surface, c, rect, border_radius=8)
        pygame.draw.rect(surface, Color.BORDE, rect, width=1, border_radius=8)
        txt = self._font_boton.render(texto, True, Color.BLANCO)
        surface.blit(txt, (rect.centerx - txt.get_width()//2,
                           rect.centery - txt.get_height()//2))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 28, bold=True)
            self._font_sub    = pygame.font.SysFont("Arial", 15)
            self._font_dinero = pygame.font.SysFont("Arial", 18, bold=True)
            self._font_boton  = pygame.font.SysFont("Arial", 17, bold=True)