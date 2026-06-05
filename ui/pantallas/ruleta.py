# =============================================================================
# ui/pantallas/ruleta.py — Ruleta de Suerte animada
# =============================================================================

from __future__ import annotations
import pygame
import math
import random

from config import ANCHO, ALTO, Color, Pantalla
from core.estado import GameState
from core.tienda import Ruleta, SECTORES_RULETA


# ─────────────────────────────────────────────────────────────────────────────
# Colores por tipo de sector
# ─────────────────────────────────────────────────────────────────────────────

COLOR_SECTOR = {
    "positivo": (39, 174, 96),    # verde
    "negativo": (192, 57, 43),    # rojo
    "neutro":   (52, 73, 94),     # gris azulado
}

COLOR_SECTOR_BORDE = {
    "positivo": (63, 185, 80),
    "negativo": (231, 76, 60),
    "neutro":   (88, 100, 120),
}

# ─────────────────────────────────────────────────────────────────────────────
# Partícula de celebración
# ─────────────────────────────────────────────────────────────────────────────

class Confeti:
    def __init__(self, cx: float, cy: float, color: tuple) -> None:
        angulo = random.uniform(0, math.pi * 2)
        vel    = random.uniform(100, 300)
        self.x   = cx + random.uniform(-20, 20)
        self.y   = cy + random.uniform(-20, 20)
        self.vx  = math.cos(angulo) * vel
        self.vy  = math.sin(angulo) * vel - 150
        self.color = color
        self.vida  = random.uniform(1.0, 2.0)
        self.vida_max = self.vida
        self.w   = random.randint(6, 14)
        self.h   = random.randint(4, 8)
        self.rot = random.uniform(0, 360)
        self.rot_vel = random.uniform(-180, 180)

    @property
    def vivo(self) -> bool:
        return self.vida > 0

    def actualizar(self, dt: float) -> None:
        self.x   += self.vx * dt
        self.y   += self.vy * dt
        self.vy  += 300 * dt
        self.rot += self.rot_vel * dt
        self.vida -= dt

    def draw(self, surface: pygame.Surface) -> None:
        alpha = max(0, min(255, int(255 * max(0.0, self.vida / self.vida_max))))
        c     = (max(0,min(255,int(self.color[0]))),
                 max(0,min(255,int(self.color[1]))),
                 max(0,min(255,int(self.color[2]))),
                 alpha)
        surf  = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        pygame.draw.rect(surf, c, (0, 0, self.w, self.h))
        rotado = pygame.transform.rotate(surf, self.rot)
        surface.blit(rotado, (int(self.x), int(self.y)))


# ─────────────────────────────────────────────────────────────────────────────
# Pantalla Ruleta
# ─────────────────────────────────────────────────────────────────────────────

class PantallaRuleta:
    """
    Ruleta circular de 12 sectores con aguja indicadora.
    Animación de giro: aceleración instantánea → desaceleración suave.
    Al detenerse muestra el resultado con confeti si es positivo.
    """

    RADIO      = 260          # radio de la ruleta
    CX         = ANCHO // 2
    CY         = ALTO  // 2 + 20
    N_SECTORES = len(SECTORES_RULETA)   # 12
    ANG_SECTOR = 2 * math.pi / N_SECTORES

    # Estados de la ruleta
    ESTADO_IDLE      = "idle"
    ESTADO_GIRANDO   = "girando"
    ESTADO_FRENANDO  = "frenando"
    ESTADO_RESULTADO = "resultado"

    def __init__(self, estado: GameState) -> None:
        self.estado  = estado
        self._ruleta = Ruleta()

        # Ángulo actual de la ruleta (radianes, incrementa al girar)
        self._angulo      = 0.0
        self._vel_angular = 0.0     # rad/s
        self._estado      = self.ESTADO_IDLE

        # Sector donde cae (calculado antes de frenar)
        self._sector_destino: int = 0
        self._angulo_destino:  float = 0.0

        # Resultado
        self._resultado_texto  = ""
        self._resultado_efecto = ""
        self._resultado_tipo   = "neutro"
        self._resultado_timer  = 0.0

        # Confeti
        self._confeti: list[Confeti] = []

        # Animación de fondo
        self._timer = 0.0

        # Botones
        self._btn_girar  = pygame.Rect(ANCHO//2 - 120, ALTO - 70, 240, 50)
        self._btn_volver = pygame.Rect(20,              ALTO - 70, 160, 50)
        self._btn_hover  = None

        self._font_titulo   = None
        self._font_sector   = None
        self._font_resultado = None
        self._font_boton    = None
        self._font_costo    = None

    # ─────────────────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        self._estado = self.ESTADO_IDLE
        self._resultado_texto = ""
        self._confeti = []

    def handle_events(self, events: list) -> None:
        for event in events:
            if event.type == pygame.MOUSEMOTION:
                if   self._btn_girar.collidepoint(event.pos):  self._btn_hover = "girar"
                elif self._btn_volver.collidepoint(event.pos): self._btn_hover = "volver"
                else: self._btn_hover = None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._btn_girar.collidepoint(event.pos):
                    self._intentar_girar()
                elif self._btn_volver.collidepoint(event.pos):
                    self.estado.cambiar_pantalla(Pantalla.TIENDA)

    def _intentar_girar(self) -> None:
        if self._estado != self.ESTADO_IDLE:
            return
        j = self.estado.jugador
        if j is None or not self._ruleta.puede_girar(j):
            return

        # Calcular sector destino ANTES de girar (lógica en Ruleta)
        j.dinero -= self._ruleta.COSTO_GIRO
        self._sector_destino = self._elegir_sector_ponderado()

        # Ángulo destino: mínimo 3 vueltas + sector
        vueltas   = random.randint(4, 8)
        ang_final = vueltas * 2 * math.pi + self._sector_destino * self.ANG_SECTOR
        # Relativo al ángulo actual
        self._angulo_destino = self._angulo + ang_final

        self._vel_angular = 12.0  # arranque rápido
        self._estado      = self.ESTADO_GIRANDO

    def _elegir_sector_ponderado(self) -> int:
        j = self.estado.jugador
        suerte_factor = min(2.0, max(0.5, j.suerte / 15)) if j else 1.0
        pesos = []
        for s in SECTORES_RULETA:
            if   s["tipo"] == "positivo": pesos.append(2.0 * suerte_factor)
            elif s["tipo"] == "negativo": pesos.append(1.0 / suerte_factor)
            else:                         pesos.append(1.0)
        return random.choices(range(self.N_SECTORES), weights=pesos, k=1)[0]

    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        self._timer += dt
        self._confeti = [c for c in self._confeti if c.vivo]
        for c in self._confeti: c.actualizar(dt)
        if self._resultado_timer > 0:
            self._resultado_timer -= dt

        match self._estado:
            case self.ESTADO_GIRANDO:
                self._angulo += self._vel_angular * dt
                restante = self._angulo_destino - self._angulo
                if restante < 4 * math.pi:   # comienza a frenar
                    self._estado = self.ESTADO_FRENANDO

            case self.ESTADO_FRENANDO:
                restante = self._angulo_destino - self._angulo
                if restante <= 0:
                    self._angulo = self._angulo_destino
                    self._vel_angular = 0.0
                    self._aplicar_resultado()
                    self._estado = self.ESTADO_RESULTADO
                else:
                    # Desaceleración cuadrática
                    self._vel_angular = max(0.3, restante * 1.5)
                    self._angulo += self._vel_angular * dt

            case self.ESTADO_RESULTADO:
                if self._resultado_timer <= 0:
                    self._estado = self.ESTADO_IDLE

    def _aplicar_resultado(self) -> None:
        j = self.estado.jugador
        if j is None:
            return
        sector = SECTORES_RULETA[self._sector_destino]
        # Aplicar efecto directamente
        from core.tienda import Ruleta as RuletaCore
        efecto = RuletaCore._aplicar(sector, j)

        self._resultado_texto  = f"🎰  {sector['nombre']}"
        self._resultado_efecto = efecto
        self._resultado_tipo   = sector["tipo"]
        self._resultado_timer  = 3.5

        # Confeti si es positivo
        if sector["tipo"] == "positivo":
            for _ in range(60):
                color = random.choice([
                    Color.SANTUARIO, Color.VERDE, Color.AZUL, Color.BLANCO
                ])
                self._confeti.append(Confeti(self.CX, self.CY, color))

    # ─────────────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()
        surface.fill(Color.FONDO)

        self._draw_fondo(surface)
        self._draw_ruleta(surface)
        self._draw_aguja(surface)

        for c in self._confeti: c.draw(surface)

        self._draw_ui(surface)

    def _draw_fondo(self, surface: pygame.Surface) -> None:
        """Anillos concéntricos de fondo."""
        for i in range(5, 0, -1):
            r   = self.RADIO + i * 30
            alp = max(0, min(255, int(15 + 10 * math.sin(self._timer * 0.8 + i))))
            surf = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
            pygame.draw.circle(surf, (240, 192, 64, alp), (r, r), r, 2)
            surface.blit(surf, (self.CX - r, self.CY - r))

    def _draw_ruleta(self, surface: pygame.Surface) -> None:
        """Dibuja los 12 sectores de la ruleta."""
        for i, sector in enumerate(SECTORES_RULETA):
            ang_inicio = self._angulo + i * self.ANG_SECTOR - math.pi / 2
            ang_fin    = ang_inicio + self.ANG_SECTOR

            color_relleno = COLOR_SECTOR[sector["tipo"]]
            color_borde   = COLOR_SECTOR_BORDE[sector["tipo"]]

            # Dibujar sector como polígono
            puntos = [(self.CX, self.CY)]
            pasos  = max(8, int(self.ANG_SECTOR * self.RADIO / 4))
            for j in range(pasos + 1):
                a = ang_inicio + j * self.ANG_SECTOR / pasos
                puntos.append((
                    self.CX + math.cos(a) * self.RADIO,
                    self.CY + math.sin(a) * self.RADIO,
                ))
            pygame.draw.polygon(surface, color_relleno, puntos)
            pygame.draw.polygon(surface, color_borde, puntos, 2)

            # Texto del sector (en el centro del arco)
            ang_centro = ang_inicio + self.ANG_SECTOR / 2
            tx = self.CX + math.cos(ang_centro) * (self.RADIO * 0.68)
            ty = self.CY + math.sin(ang_centro) * (self.RADIO * 0.68)
            nombre = sector["nombre"]
            # Acortar si es largo
            if len(nombre) > 12:
                nombre = nombre[:11] + "…"
            txt = self._font_sector.render(nombre, True, Color.BLANCO)
            # Rotar el texto hacia el centro
            rotado = pygame.transform.rotate(txt, -math.degrees(ang_centro))
            surface.blit(rotado, (
                tx - rotado.get_width()  // 2,
                ty - rotado.get_height() // 2,
            ))

        # Círculo central
        pygame.draw.circle(surface, Color.FONDO,     (self.CX, self.CY), 38)
        pygame.draw.circle(surface, Color.SANTUARIO, (self.CX, self.CY), 38, 3)

        # Ícono central
        if self._font_titulo:
            icono = self._font_titulo.render("🍀", True, Color.SANTUARIO)
            surface.blit(icono, (self.CX - icono.get_width()//2,
                                 self.CY - icono.get_height()//2))

    def _draw_aguja(self, surface: pygame.Surface) -> None:
        """Aguja fija apuntando hacia arriba (12 en punto)."""
        tip_x  = self.CX
        tip_y  = self.CY - self.RADIO - 12
        base_l = (self.CX - 12, self.CY - self.RADIO + 20)
        base_r = (self.CX + 12, self.CY - self.RADIO + 20)
        pygame.draw.polygon(surface, Color.ROJO, [
            (tip_x, tip_y), base_l, base_r
        ])
        pygame.draw.polygon(surface, Color.BLANCO, [
            (tip_x, tip_y), base_l, base_r
        ], 2)
        pygame.draw.circle(surface, Color.ROJO, (tip_x, self.CY - self.RADIO + 20), 8)

    def _draw_ui(self, surface: pygame.Surface) -> None:
        # ── Título ────────────────────────────────────────────────────────────
        titulo = self._font_titulo.render("🎰  Ruleta de la Suerte", True, Color.SANTUARIO)
        surface.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 14))

        # ── Dinero y costo ────────────────────────────────────────────────────
        j = self.estado.jugador
        if j:
            din = self._font_costo.render(
                f"💰 {j.dinero} monedas   |   Costo: {self._ruleta.COSTO_GIRO} por giro",
                True, Color.TEXTO_DIM
            )
            surface.blit(din, (ANCHO//2 - din.get_width()//2, 52))

        # ── Resultado ─────────────────────────────────────────────────────────
        if self._resultado_timer > 0 and self._resultado_texto:
            alpha = min(255, int(255 * min(1.0, self._resultado_timer / 0.4)))
            color = COLOR_SECTOR[self._resultado_tipo]

            bg = pygame.Surface((500, 80), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 180))
            bx = ANCHO//2 - 250
            by = self.CY + self.RADIO + 20
            surface.blit(bg, (bx, by))

            r1 = self._font_resultado.render(self._resultado_texto,  True, color)
            r2 = self._font_costo.render(self._resultado_efecto, True, Color.TEXTO_DIM)
            r1.set_alpha(alpha)
            r2.set_alpha(alpha)
            surface.blit(r1, (ANCHO//2 - r1.get_width()//2, by + 8))
            surface.blit(r2, (ANCHO//2 - r2.get_width()//2, by + 46))

        # ── Estado girando ────────────────────────────────────────────────────
        if self._estado in (self.ESTADO_GIRANDO, self.ESTADO_FRENANDO):
            gir = self._font_costo.render("✨  Girando...", True, Color.SANTUARIO)
            surface.blit(gir, (ANCHO//2 - gir.get_width()//2,
                               self.CY + self.RADIO + 25))

        pygame.draw.line(surface, Color.BORDE, (20, ALTO - 86), (ANCHO - 20, ALTO - 86))

        # ── Botones ───────────────────────────────────────────────────────────
        puede = (self.estado.jugador and
                 self._ruleta.puede_girar(self.estado.jugador) and
                 self._estado == self.ESTADO_IDLE)
        color_girar = Color.VERDE if puede else Color.BORDE
        if self._btn_hover == "girar" and puede:
            color_girar = tuple(min(255, v+30) for v in Color.VERDE)
        self._draw_boton(surface, self._btn_girar,  "🎰  ¡Girar!",  color_girar)
        self._draw_boton(surface, self._btn_volver, "◀  Tienda",    Color.AZUL,
                         hover=self._btn_hover == "volver")

    def _draw_boton(
        self, surface: pygame.Surface, rect: pygame.Rect,
        texto: str, color: tuple, hover: bool = False
    ) -> None:
        c = tuple(min(255, v + 25) for v in color) if hover else color
        pygame.draw.rect(surface, c,            rect, border_radius=8)
        pygame.draw.rect(surface, Color.BORDE,  rect, width=1, border_radius=8)
        txt = self._font_boton.render(texto, True, Color.BLANCO)
        surface.blit(txt, (rect.centerx - txt.get_width()//2,
                           rect.centery - txt.get_height()//2))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo    = pygame.font.SysFont("Arial", 28, bold=True)
            self._font_sector    = pygame.font.SysFont("Arial", 10, bold=True)
            self._font_resultado = pygame.font.SysFont("Arial", 22, bold=True)
            self._font_boton     = pygame.font.SysFont("Arial", 17, bold=True)
            self._font_costo     = pygame.font.SysFont("Arial", 15)
