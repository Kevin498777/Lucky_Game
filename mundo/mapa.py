# =============================================================================
# mundo/mapa.py — Mapa de biomas, tiles, cámara y enemigos
# =============================================================================

from __future__ import annotations
import pygame
import random
import math
from dataclasses import dataclass, field
from typing import Optional

from config import (
    ANCHO, ALTO, TILE_SIZE, Color,
    COLOR_ELEMENTO, COLOR_ELEMENTO_OSC, Elemento,
)


# ─────────────────────────────────────────────────────────────────────────────
# Definición de biomas
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Bioma:
    nombre:    str
    color_sue: tuple   # color del suelo
    color_bor: tuple   # color de borde/detalle
    enemigo_elem: str  # elemento de los enemigos de este bioma


BIOMAS: dict[str, Bioma] = {
    Elemento.FUEGO:  Bioma("Volcán",    (60, 20, 10),   (180, 60, 20),  Elemento.FUEGO),
    Elemento.AGUA:   Bioma("Abismo",    (5,  20, 50),   (20, 80, 160),  Elemento.AGUA),
    Elemento.TIERRA: Bioma("Bosque",    (10, 35, 10),   (40, 120, 40),  Elemento.TIERRA),
    Elemento.AIRE:   Bioma("Nubes",     (25, 25, 55),   (100, 100, 200),Elemento.AIRE),
    "Santuario":     Bioma("Santuario", (30, 25, 15),   (200, 160, 40), "Santuario"),
}


# ─────────────────────────────────────────────────────────────────────────────
# Tile
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Tile:
    bioma:    str
    solido:   bool = False   # obstáculo (piedra, árbol, etc.)
    decorado: int  = 0       # tipo de decoración (0 = sin decoración)


# ─────────────────────────────────────────────────────────────────────────────
# Enemigo del mundo
# ─────────────────────────────────────────────────────────────────────────────

class EnemigoPauta:
    """
    Enemigo que patrulla un punto. Al detectar al jugador lo persigue.
    Tamaño visual: 24×24.
    """

    RADIO_DETECCION = TILE_SIZE * 4   # píxeles
    RADIO_COMBATE   = TILE_SIZE * 1.2
    VEL_PATRULLA    = 40.0
    VEL_PERSECUCION = 90.0

    def __init__(self, x: float, y: float, elemento: str) -> None:
        self.x        = x
        self.y        = y
        self.elemento = elemento
        self.origen_x = x
        self.origen_y = y

        self.vx = 0.0
        self.vy = 0.0

        self._estado       = "patrulla"   # "patrulla" | "persiguiendo" | "vuelve"
        self._patrulla_ang = random.uniform(0, math.pi * 2)
        self._anim_timer   = 0.0
        self._anim_frame   = 0
        self._activo       = True   # False = ya inició combate, espera reset

        self._color = COLOR_ELEMENTO.get(elemento, Color.ROJO)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - 12, int(self.y) - 12, 24, 24)

    @property
    def activo(self) -> bool:
        return self._activo

    def reactivar(self) -> None:
        """Llama tras un combate para resetear el enemigo."""
        self._activo = True
        self._estado = "patrulla"

    def update(self, dt: float, jx: float, jy: float) -> bool:
        """
        Actualiza la IA. Devuelve True si debe iniciar combate con el jugador.
        """
        if not self._activo:
            return False

        dx = jx - self.x
        dy = jy - self.y
        dist = math.sqrt(dx*dx + dy*dy)

        match self._estado:
            case "patrulla":
                if dist < self.RADIO_DETECCION:
                    self._estado = "persiguiendo"
                else:
                    # Movimiento de patrulla circular
                    self._patrulla_ang += dt * 0.8
                    self.x = self.origen_x + math.cos(self._patrulla_ang) * TILE_SIZE * 1.5
                    self.y = self.origen_y + math.sin(self._patrulla_ang) * TILE_SIZE * 1.5

            case "persiguiendo":
                if dist < self.RADIO_COMBATE:
                    self._activo = False
                    return True   # ¡combate!
                if dist > self.RADIO_DETECCION * 2:
                    self._estado = "vuelve"
                else:
                    if dist > 0:
                        self.x += (dx / dist) * self.VEL_PERSECUCION * dt
                        self.y += (dy / dist) * self.VEL_PERSECUCION * dt

            case "vuelve":
                ox = self.origen_x - self.x
                oy = self.origen_y - self.y
                od = math.sqrt(ox*ox + oy*oy)
                if od < 4:
                    self._estado = "patrulla"
                else:
                    self.x += (ox / od) * self.VEL_PATRULLA * dt
                    self.y += (oy / od) * self.VEL_PATRULLA * dt

        # Animación
        self._anim_timer += dt
        if self._anim_timer >= 0.15:
            self._anim_timer = 0.0
            self._anim_frame = (self._anim_frame + 1) % 4

        return False

    def draw(self, surface: pygame.Surface, cx: int, cy: int) -> None:
        """cx, cy = posición en pantalla."""
        # Sombra
        sombra = pygame.Surface((22, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 80), (0, 0, 22, 8))
        surface.blit(sombra, (cx - 11, cy + 10))

        # Cuerpo
        color = self._color
        if self._estado == "persiguiendo":
            # Parpadeo rojo al perseguir
            if self._anim_frame % 2 == 0:
                color = (min(255, color[0]+80), max(0, color[1]-40), max(0, color[2]-40))

        r = pygame.Rect(cx - 12, cy - 12, 24, 24)
        pygame.draw.rect(surface, color, r, border_radius=6)
        pygame.draw.rect(surface, tuple(min(255, c+60) for c in color), r, width=2, border_radius=6)

        # Ojos (siempre mirando al frente)
        pygame.draw.circle(surface, Color.BLANCO, (cx - 4, cy - 2), 3)
        pygame.draw.circle(surface, Color.BLANCO, (cx + 4, cy - 2), 3)
        pygame.draw.circle(surface, Color.NEGRO,  (cx - 4, cy - 2), 1)
        pygame.draw.circle(surface, Color.NEGRO,  (cx + 4, cy - 2), 1)

        # Indicador de estado sobre la cabeza
        if self._estado == "persiguiendo":
            font = pygame.font.SysFont("Arial", 12, bold=True)
            s = font.render("!", True, Color.ROJO)
            surface.blit(s, (cx - s.get_width()//2, cy - 24))


# ─────────────────────────────────────────────────────────────────────────────
# Cámara
# ─────────────────────────────────────────────────────────────────────────────

class Camara:
    """Traduce coordenadas de mundo a coordenadas de pantalla."""

    def __init__(self, map_w: int, map_h: int) -> None:
        self.ox = 0   # offset X
        self.oy = 0   # offset Y
        self.map_w = map_w
        self.map_h = map_h

    def seguir(self, x: float, y: float) -> None:
        """Centra la cámara en (x, y) con límites de mapa."""
        self.ox = int(x - ANCHO // 2)
        self.oy = int(y - ALTO  // 2)
        self.ox = max(0, min(self.ox, self.map_w - ANCHO))
        self.oy = max(0, min(self.oy, self.map_h - ALTO))

    def mundo_a_pantalla(self, wx: float, wy: float) -> tuple[int, int]:
        return int(wx - self.ox), int(wy - self.oy)

    def pantalla_a_mundo(self, sx: int, sy: int) -> tuple[int, int]:
        return sx + self.ox, sy + self.oy


# ─────────────────────────────────────────────────────────────────────────────
# Generador de mapa
# ─────────────────────────────────────────────────────────────────────────────

class MapaMundo:
    """
    Mapa tile-based generado proceduralmente.
    Layout de biomas:
        ┌──────────┬──────────┐
        │  FUEGO   │  AIRE    │
        ├────┬─────┴──┬───────┤
        │    │  SAN.  │       │
        │AGUA│        │TIERRA │
        │    └────────┤       │
        └─────────────┴───────┘
    El Santuario está al centro.
    """

    TILES_X = 60    # ancho del mapa en tiles
    TILES_Y = 45    # alto del mapa en tiles

    def __init__(self) -> None:
        self.w = self.TILES_X * TILE_SIZE   # píxeles
        self.h = self.TILES_Y * TILE_SIZE

        self._tiles: list[list[Tile]] = []
        self._enemigos: list[EnemigoPauta] = []
        self.camara = Camara(self.w, self.h)

        self._generar()
        self._poblar_enemigos()

        # Cache de superficies de tiles para no redibujar cada frame
        self._tile_cache: dict[str, pygame.Surface] = {}

    # ─────────────────────────────────────────────────────────────────────────
    # Generación
    # ─────────────────────────────────────────────────────────────────────────

    def _bioma_en(self, tx: int, ty: int) -> str:
        """Decide qué bioma corresponde a cada tile según su posición."""
        cx = self.TILES_X // 2
        cy = self.TILES_Y // 2
        # Santuario: bloque central 12×12
        if cx - 6 <= tx <= cx + 6 and cy - 6 <= ty <= cy + 6:
            return "Santuario"
        # Cuadrantes
        if tx < cx and ty < cy:   return Elemento.FUEGO
        if tx >= cx and ty < cy:  return Elemento.AIRE
        if tx < cx and ty >= cy:  return Elemento.AGUA
        return Elemento.TIERRA

    def _generar(self) -> None:
        rng = random.Random(42)
        for ty in range(self.TILES_Y):
            fila = []
            for tx in range(self.TILES_X):
                bioma = self._bioma_en(tx, ty)
                # 8% de tiles sólidos (obstáculos) fuera del Santuario
                solido = bioma != "Santuario" and rng.random() < 0.08
                # decoración
                deco = rng.randint(0, 3) if not solido and rng.random() < 0.12 else 0
                fila.append(Tile(bioma=bioma, solido=solido, decorado=deco))
            self._tiles.append(fila)

    def _poblar_enemigos(self) -> None:
        rng = random.Random(99)
        elementos = [Elemento.FUEGO, Elemento.AGUA, Elemento.TIERRA, Elemento.AIRE]
        for _ in range(30):
            tx = rng.randint(2, self.TILES_X - 2)
            ty = rng.randint(2, self.TILES_Y - 2)
            bioma = self._bioma_en(tx, ty)
            if bioma == "Santuario":
                continue
            elem = bioma if bioma in elementos else rng.choice(elementos)
            x = (tx + 0.5) * TILE_SIZE
            y = (ty + 0.5) * TILE_SIZE
            self._enemigos.append(EnemigoPauta(x, y, elem))

    # ─────────────────────────────────────────────────────────────────────────
    # Colisiones
    # ─────────────────────────────────────────────────────────────────────────

    def es_solido(self, wx: float, wy: float) -> bool:
        tx = int(wx // TILE_SIZE)
        ty = int(wy // TILE_SIZE)
        if 0 <= tx < self.TILES_X and 0 <= ty < self.TILES_Y:
            return self._tiles[ty][tx].solido
        return True   # fuera del mapa = sólido

    def bioma_en_pos(self, wx: float, wy: float) -> str:
        tx = int(wx // TILE_SIZE)
        ty = int(wy // TILE_SIZE)
        if 0 <= tx < self.TILES_X and 0 <= ty < self.TILES_Y:
            return self._tiles[ty][tx].bioma
        return ""

    def resolver_colision(self, x: float, y: float, radio: int = 12) -> tuple[float, float]:
        """Empuja al jugador fuera de tiles sólidos."""
        for ox, oy in [(-radio, 0), (radio, 0), (0, -radio), (0, radio)]:
            if self.es_solido(x + ox, y + oy):
                if ox != 0: x -= ox * 0.5
                if oy != 0: y -= oy * 0.5
        return x, y

    # ─────────────────────────────────────────────────────────────────────────
    # Update
    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float, jx: float, jy: float) -> Optional[EnemigoPauta]:
        """Actualiza enemigos. Devuelve el enemigo que inicia combate, o None."""
        for enemigo in self._enemigos:
            if enemigo.activo:
                inicio = enemigo.update(dt, jx, jy)
                if inicio:
                    return enemigo
        return None

    # ─────────────────────────────────────────────────────────────────────────
    # Draw
    # ─────────────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface) -> None:
        ox = self.camara.ox
        oy = self.camara.oy

        # Rango de tiles visibles
        tx_min = max(0, ox // TILE_SIZE)
        ty_min = max(0, oy // TILE_SIZE)
        tx_max = min(self.TILES_X, tx_min + ANCHO // TILE_SIZE + 2)
        ty_max = min(self.TILES_Y, ty_min + ALTO  // TILE_SIZE + 2)

        for ty in range(ty_min, ty_max):
            for tx in range(tx_min, tx_max):
                tile  = self._tiles[ty][tx]
                sx    = tx * TILE_SIZE - ox
                sy    = ty * TILE_SIZE - oy
                rect  = pygame.Rect(sx, sy, TILE_SIZE, TILE_SIZE)

                bioma = BIOMAS.get(tile.bioma, BIOMAS[Elemento.FUEGO])

                # Fondo del tile
                color_tile = bioma.color_sue
                if tile.solido:
                    # Obstáculo más oscuro
                    color_tile = tuple(max(0, c - 20) for c in bioma.color_bor)
                pygame.draw.rect(surface, color_tile, rect)

                # Borde sutil entre tiles
                pygame.draw.rect(surface,
                                 tuple(max(0, c - 15) for c in color_tile),
                                 rect, width=1)

                # Decoración (puntos de detalle)
                if tile.decorado and not tile.solido:
                    dc = bioma.color_bor
                    cx_d = sx + TILE_SIZE // 2
                    cy_d = sy + TILE_SIZE // 2
                    if tile.decorado == 1:
                        pygame.draw.circle(surface, dc, (cx_d, cy_d), 3)
                    elif tile.decorado == 2:
                        pygame.draw.rect(surface, dc,
                                         (cx_d - 3, cy_d - 3, 6, 6))
                    elif tile.decorado == 3:
                        points = [(cx_d, cy_d - 4),
                                  (cx_d + 4, cy_d + 3),
                                  (cx_d - 4, cy_d + 3)]
                        pygame.draw.polygon(surface, dc, points)

        # Enemigos visibles
        for enemigo in self._enemigos:
            if not enemigo.activo:
                continue
            sx, sy = self.camara.mundo_a_pantalla(enemigo.x, enemigo.y)
            # Solo dibujar si está en pantalla
            if -30 < sx < ANCHO + 30 and -30 < sy < ALTO + 30:
                enemigo.draw(surface, sx, sy)

    def draw_minimap(self, surface: pygame.Surface, x: int, y: int,
                     jx: float, jy: float) -> None:
        """Minimapa en la esquina superior derecha."""
        MM_W, MM_H = 120, 90
        escala_x = MM_W / self.w
        escala_y = MM_H / self.h

        # Fondo semitransparente
        bg = pygame.Surface((MM_W + 4, MM_H + 4), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 160))
        surface.blit(bg, (x - 2, y - 2))

        # Tiles como bloques de color muy pequeños
        for ty in range(0, self.TILES_Y, 2):
            for tx in range(0, self.TILES_X, 2):
                tile  = self._tiles[ty][tx]
                bioma = BIOMAS.get(tile.bioma, BIOMAS[Elemento.FUEGO])
                mx = x + int(tx * TILE_SIZE * escala_x)
                my = y + int(ty * TILE_SIZE * escala_y)
                color = bioma.color_bor if tile.solido else bioma.color_sue
                pygame.draw.rect(surface, color, (mx, my, 2, 2))

        # Enemigos en el minimap
        for e in self._enemigos:
            if e.activo:
                ex = x + int(e.x * escala_x)
                ey = y + int(e.y * escala_y)
                pygame.draw.circle(surface, Color.ROJO, (ex, ey), 2)

        # Jugador
        px = x + int(jx * escala_x)
        py = y + int(jy * escala_y)
        pygame.draw.circle(surface, Color.BLANCO, (px, py), 3)
        pygame.draw.circle(surface, Color.NEGRO,  (px, py), 3, 1)

        # Borde
        pygame.draw.rect(surface, Color.SANTUARIO, (x, y, MM_W, MM_H), width=1)
