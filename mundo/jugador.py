# =============================================================================
# mundo/jugador.py — Sprite del jugador en el mundo abierto
# =============================================================================

from __future__ import annotations
import pygame
import math

from config import Color, COLOR_ELEMENTO, Elemento, TILE_SIZE


# Velocidad base de movimiento (píxeles/segundo)
VELOCIDAD_BASE = 160.0

# Tamaño visual del sprite del jugador
SPRITE_W = 28
SPRITE_H = 36

# Direcciones para la animación
DIR_DOWN  = 0
DIR_LEFT  = 1
DIR_RIGHT = 2
DIR_UP    = 3


class JugadorMundo:
    """
    Representa al jugador moviéndose por el mapa del mundo.
    Recibe inputs WASD, mueve su rect, anima el sprite.
    No contiene lógica de stats — eso vive en core/personaje.py.
    """

    def __init__(self, x: float, y: float, elemento: str) -> None:
        # Posición en píxeles del mundo (NO de pantalla)
        self.x   = float(x)
        self.y   = float(y)
        self.elemento = elemento

        # Rect de colisión (más pequeño que el sprite)
        self.hitbox = pygame.Rect(0, 0, 20, 20)
        self._sync_hitbox()

        # Movimiento
        self.vx   = 0.0
        self.vy   = 0.0
        self.speed = VELOCIDAD_BASE

        # Animación
        self._dir         = DIR_DOWN
        self._anim_timer  = 0.0
        self._anim_frame  = 0
        self._anim_frames = 4       # frames por dirección
        self._anim_fps    = 8.0     # velocidad de animación
        self._moviendose  = False

        # Flash de daño
        self._flash_timer = 0.0

        # Color del elemento
        self._color = COLOR_ELEMENTO.get(elemento, Color.BLANCO)

    # ─────────────────────────────────────────────────────────────────────────

    def _sync_hitbox(self) -> None:
        self.hitbox.centerx = int(self.x)
        self.hitbox.centery = int(self.y) + 8   # ligeramente abajo del centro

    def activar_flash(self) -> None:
        self._flash_timer = 0.3

    # ─────────────────────────────────────────────────────────────────────────
    # Update
    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        # Leer input WASD / flechas
        dx = 0.0
        dy = 0.0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1.0
            self._dir = DIR_LEFT
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1.0
            self._dir = DIR_RIGHT
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1.0
            self._dir = DIR_UP
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1.0
            self._dir = DIR_DOWN

        # Normalizar diagonal
        if dx != 0 and dy != 0:
            inv = 1.0 / math.sqrt(2)
            dx *= inv
            dy *= inv

        self._moviendose = dx != 0 or dy != 0

        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt
        self._sync_hitbox()

        # Animación
        if self._moviendose:
            self._anim_timer += dt
            if self._anim_timer >= 1.0 / self._anim_fps:
                self._anim_timer = 0.0
                self._anim_frame = (self._anim_frame + 1) % self._anim_frames
        else:
            self._anim_frame = 0

        if self._flash_timer > 0:
            self._flash_timer -= dt

    def clamp(self, map_w: int, map_h: int) -> None:
        """Limita la posición dentro del mapa."""
        margen = TILE_SIZE
        self.x = max(float(margen), min(float(map_w - margen), self.x))
        self.y = max(float(margen), min(float(map_h - margen), self.y))
        self._sync_hitbox()

    # ─────────────────────────────────────────────────────────────────────────
    # Draw  (posición en coordenadas de PANTALLA, ya traducidas por la cámara)
    # ─────────────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, screen_x: int, screen_y: int) -> None:
        """screen_x, screen_y = posición del jugador en coordenadas de pantalla."""
        flash = self._flash_timer > 0

        # Color base del elemento, más claro si flashea
        color = (255, 80, 80) if flash else self._color

        # ── Sombra ────────────────────────────────────────────────────────────
        sombra = pygame.Surface((22, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 80), (0, 0, 22, 8))
        surface.blit(sombra, (screen_x - 11, screen_y + 14))

        # ── Cuerpo (rectángulo redondeado) ────────────────────────────────────
        body_rect = pygame.Rect(screen_x - SPRITE_W//2, screen_y - SPRITE_H//2,
                                SPRITE_W, SPRITE_H)
        pygame.draw.rect(surface, color, body_rect, border_radius=8)

        # ── Oscurecer si no se mueve ──────────────────────────────────────────
        if not self._moviendose:
            darkener = pygame.Surface((SPRITE_W, SPRITE_H), pygame.SRCALPHA)
            darkener.fill((0, 0, 0, 30))
            surface.blit(darkener, body_rect.topleft)

        # ── Ojos / dirección ──────────────────────────────────────────────────
        self._draw_ojos(surface, screen_x, screen_y)

        # ── Icono de elemento (mini) ──────────────────────────────────────────
        iconos = {Elemento.FUEGO: "🔥", Elemento.AGUA: "💧",
                  Elemento.TIERRA: "🌿", Elemento.AIRE: "🌪"}
        icono = iconos.get(self.elemento, "?")
        font  = pygame.font.SysFont("Segoe UI Emoji", 11)
        surf  = font.render(icono, True, Color.BLANCO)
        surface.blit(surf, (screen_x - surf.get_width()//2, screen_y - SPRITE_H//2 - 14))

        # ── Borde ─────────────────────────────────────────────────────────────
        borde_col = Color.BLANCO if flash else tuple(min(255, c+60) for c in color)
        pygame.draw.rect(surface, borde_col, body_rect, width=2, border_radius=8)

    def _draw_ojos(self, surface: pygame.Surface, sx: int, sy: int) -> None:
        """Dibuja dos puntos blancos orientados según la dirección."""
        offsets = {
            DIR_DOWN:  [(-5, 4),  (5, 4)],
            DIR_UP:    [(-5, -4), (5, -4)],
            DIR_LEFT:  [(-7, 0),  (-2, 4)],
            DIR_RIGHT: [(7, 0),   (2, 4)],
        }
        for ox, oy in offsets.get(self._dir, [(-5, 4), (5, 4)]):
            pygame.draw.circle(surface, Color.BLANCO, (sx + ox, sy + oy), 3)
            pygame.draw.circle(surface, Color.NEGRO,  (sx + ox, sy + oy), 1)

    # ─────────────────────────────────────────────────────────────────────────

    @property
    def rect_mundo(self) -> pygame.Rect:
        """Hitbox en coordenadas del mundo."""
        return self.hitbox
