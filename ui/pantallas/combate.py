# =============================================================================
# ui/pantallas/combate.py — Pantalla de batalla manual con habilidades
# =============================================================================

from __future__ import annotations
import pygame
import math
import random
from typing import Optional

from config import (
    ANCHO, ALTO, Color, Pantalla,
    COLOR_ELEMENTO, COLOR_ELEMENTO_OSC,
    Elemento, SUERTE_BURST,
)
from core.estado import GameState
from core.combate import MotorCombate, TipoEvento, CombateEvento, HABILIDADES
from ui.componentes.tarjeta import TarjetaPersonaje
from ui.componentes.barras import LogCombate


# ─────────────────────────────────────────────────────────────────────────────
# Partícula de efecto visual
# ─────────────────────────────────────────────────────────────────────────────

class EfectoParticula:
    def __init__(self, x: float, y: float, color: tuple, tipo: str = "normal") -> None:
        self.x     = x + random.uniform(-30, 30)
        self.y     = y + random.uniform(-20, 20)
        self.color = color
        self.tipo  = tipo
        self.vx    = random.uniform(-80, 80)
        self.vy    = random.uniform(-140, -40)
        self.vida  = random.uniform(0.5, 1.2)
        self.vida_max = self.vida
        self.radio = random.uniform(3, 9)

    @property
    def vivo(self) -> bool:
        return self.vida > 0

    def actualizar(self, dt: float) -> None:
        self.x    += self.vx * dt
        self.y    += self.vy * dt
        self.vy   += 90 * dt
        self.vida -= dt

    def draw(self, surface: pygame.Surface) -> None:
        pct   = max(0.0, self.vida / self.vida_max)
        alpha = max(0, min(255, int(255 * pct)))
        r     = max(1, int(self.radio * pct))
        c     = (max(0,min(255,int(self.color[0]))),
                 max(0,min(255,int(self.color[1]))),
                 max(0,min(255,int(self.color[2]))),
                 alpha)
        surf  = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
        pygame.draw.circle(surf, c, (r, r), r)
        surface.blit(surf, (int(self.x) - r, int(self.y) - r))


# ─────────────────────────────────────────────────────────────────────────────
# Número flotante de daño
# ─────────────────────────────────────────────────────────────────────────────

class NumeroFlotante:
    def __init__(self, x: float, y: float, texto: str, color: tuple) -> None:
        self.x     = x
        self.y     = y
        self.texto = texto
        self.color = color
        self.vida  = 1.6
        self.vida_max = self.vida
        self._font = None

    @property
    def vivo(self) -> bool:
        return self.vida > 0

    def actualizar(self, dt: float) -> None:
        self.y    -= 60 * dt
        self.vida -= dt

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            self._font = pygame.font.SysFont("Arial", 24, bold=True)
        alpha = max(0, min(255, int(255 * min(1.0, self.vida / self.vida_max))))
        surf  = self._font.render(self.texto, True, self.color)
        surf.set_alpha(alpha)
        surface.blit(surf, (int(self.x) - surf.get_width()//2, int(self.y)))


# ─────────────────────────────────────────────────────────────────────────────
# Botón de habilidad
# ─────────────────────────────────────────────────────────────────────────────

class BotonHabilidad:
    W = 210
    H = 72

    def __init__(self, x: int, y: int, hab: dict, idx: int) -> None:
        self.rect  = pygame.Rect(x, y, self.W, self.H)
        self.hab   = hab
        self.idx   = idx
        self.hover = False
        self._escala = 1.0
        self._font_nombre = None
        self._font_desc   = None
        self._font_costo  = None

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def actualizar(self, dt: float) -> None:
        obj = 1.03 if self.hover else 1.0
        self._escala += (obj - self._escala) * 12 * dt

    def draw(self, surface: pygame.Surface, disponible: bool, suerte_actual: int) -> None:
        self._init_fonts()
        cx, cy = self.rect.centerx, self.rect.centery
        w = int(self.rect.width  * self._escala)
        h = int(self.rect.height * self._escala)
        r = pygame.Rect(cx - w//2, cy - h//2, w, h)

        coste = self.hab["coste_suerte"]

        # Fondo
        if not disponible:
            fondo = (20, 22, 30)
        elif self.hover:
            fondo = (35, 40, 55)
        else:
            fondo = (25, 30, 45)
        pygame.draw.rect(surface, fondo, r, border_radius=10)

        # Borde de progreso de suerte (si tiene coste)
        if coste > 0:
            pct = min(1.0, suerte_actual / coste)
            borde_w = int(r.width * pct)
            borde_col = Color.SANTUARIO if disponible else (80, 70, 30)
            if borde_w > 0:
                barra_r = pygame.Rect(r.x, r.bottom - 5, borde_w, 5)
                pygame.draw.rect(surface, borde_col, barra_r, border_radius=3)

        # Borde principal
        borde = Color.SANTUARIO if disponible and self.hover else (Color.VERDE if disponible else Color.BORDE)
        pygame.draw.rect(surface, borde, r, width=2 if self.hover else 1, border_radius=10)

        # Icono + nombre
        icono_col = Color.TEXTO if disponible else Color.TEXTO_DIM
        nombre_surf = self._font_nombre.render(
            f"{self.hab['icono']}  {self.hab['nombre']}", True, icono_col
        )
        surface.blit(nombre_surf, (r.x + 10, r.y + 8))

        # Descripción
        desc_surf = self._font_desc.render(self.hab["desc"], True, Color.TEXTO_DIM)
        surface.blit(desc_surf, (r.x + 10, r.y + 30))

        # Costo de suerte
        if coste == 0:
            costo_txt = "Sin coste"
            costo_col = Color.VERDE
        else:
            costo_txt = f"✨ {coste} suerte"
            costo_col = Color.SANTUARIO if disponible else Color.ROJO
        costo_surf = self._font_costo.render(costo_txt, True, costo_col)
        surface.blit(costo_surf, (r.right - costo_surf.get_width() - 8, r.y + 8))

        # Tecla rápida
        key_surf = self._font_costo.render(f"[{self.idx + 1}]", True, Color.TEXTO_DIM)
        surface.blit(key_surf, (r.right - key_surf.get_width() - 8, r.bottom - 20))

    def _init_fonts(self) -> None:
        if self._font_nombre is None:
            self._font_nombre = pygame.font.SysFont("Arial", 15, bold=True)
            self._font_desc   = pygame.font.SysFont("Arial", 12)
            self._font_costo  = pygame.font.SysFont("Arial", 12, bold=True)


# ─────────────────────────────────────────────────────────────────────────────
# Pantalla de combate
# ─────────────────────────────────────────────────────────────────────────────

class PantallaCombate:
    """
    Layout:
    ┌──────────────────────────────────────────────────────────────┐
    │  [TarjetaJugador]       [Arena VS]       [TarjetaRival]      │
    │                                                              │
    │  [Hab 1]  [Hab 2]  [Hab 3]   │  Barra suerte  │  [BURST]   │
    │                                                              │
    │              [ Log de combate ]                              │
    │                          [◀ Menú]                           │
    └──────────────────────────────────────────────────────────────┘
    """

    TARJETA_J_X = 10
    TARJETA_J_Y = 10
    TARJETA_R_X = ANCHO - 10 - TarjetaPersonaje.ANCHO
    TARJETA_R_Y = 10
    ARENA_X     = TarjetaPersonaje.ANCHO + 20
    ARENA_Y     = 10
    ARENA_W     = ANCHO - 2 * TarjetaPersonaje.ANCHO - 40
    ARENA_H     = 290

    # Zona de habilidades
    HAB_Y       = 310
    HAB_PAD     = 12
    LOG_Y       = 395
    LOG_H       = 220

    def __init__(self, estado: GameState) -> None:
        self.estado = estado
        self.motor: Optional[MotorCombate] = None

        self._tarjeta_j: Optional[TarjetaPersonaje] = None
        self._tarjeta_r: Optional[TarjetaPersonaje] = None
        self._log = LogCombate(10, self.LOG_Y, ANCHO - 20, self.LOG_H)

        self._particulas: list[EfectoParticula] = []
        self._numeros:    list[NumeroFlotante]  = []

        # Estado de la fase (jugador elige / rival atacando / post-combate)
        self._fase: str = "jugador"   # "jugador" | "rival_anim" | "fin"
        self._rival_anim_timer: float = 0.0   # pausa antes de que ataque el rival

        # Bloqueo de input durante animación del rival
        self._input_bloqueado: bool = False

        # Post-combate
        self._post_timer:   float = 0.0
        self._post_destino: Optional[Pantalla] = None

        # Botones de habilidad (se crean en iniciar())
        self._botones_hab: list[BotonHabilidad] = []

        # Botón BURST
        self._btn_burst = pygame.Rect(ANCHO - 170, self.HAB_Y, 160, 72)
        self._burst_hover = False

        # Botón Menú / huir
        self._btn_menu = pygame.Rect(ANCHO - 170, ALTO - 50, 160, 40)
        self._menu_hover = False

        # Barra de suerte visual (zona central de habilidades)
        self._suerte_x = TarjetaPersonaje.ANCHO + 20 + 3 * (BotonHabilidad.W + self.HAB_PAD) + 15

        # Arena animada
        self._arena_timer = 0.0

        # Banner
        self._banner_texto = ""
        self._banner_timer = 0.0

        # Shake de pantalla al recibir daño
        self._shake_timer  = 0.0
        self._shake_offset = (0, 0)

        self._font_titulo = None
        self._font_ronda  = None
        self._font_boton  = None
        self._font_hint   = None

    # ── Inicialización ────────────────────────────────────────────────────────

    def iniciar(self) -> None:
        j = self.estado.jugador
        r = self.estado.rival
        if j is None or r is None:
            return

        self.motor = MotorCombate(j, r)

        self._tarjeta_j = TarjetaPersonaje(
            self.TARJETA_J_X, self.TARJETA_J_Y, j, es_jugador=True, mostrar_xp=True
        )
        self._tarjeta_r = TarjetaPersonaje(
            self.TARJETA_R_X, self.TARJETA_R_Y, r, es_jugador=False, mostrar_xp=False
        )

        self._log.limpiar()
        self._log.añadir(
            f"⚔  {j.nombre} [{j.elemento}]  VS  {r.nombre} [{r.elemento}]",
            Color.SANTUARIO
        )
        self._log.añadir("— Tu turno. Elige una habilidad —", Color.TEXTO_DIM)

        self._construir_botones_hab(j)

        self._fase             = "jugador"
        self._input_bloqueado  = False
        self._banner_texto     = ""
        self._post_timer       = 0.0
        self._post_destino     = None
        self._particulas.clear()
        self._numeros.clear()

        self.estado.iniciar_combate(r)

    def _construir_botones_hab(self, j) -> None:
        habs = HABILIDADES.get(j.elemento, [])
        self._botones_hab = []
        x0 = self.TARJETA_J_X
        for i, hab in enumerate(habs):
            x = x0 + i * (BotonHabilidad.W + self.HAB_PAD)
            self._botones_hab.append(BotonHabilidad(x, self.HAB_Y, hab, i))

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_events(self, events: list) -> None:
        if self._input_bloqueado or self._fase != "jugador":
            return
        if self.motor is None or self.motor.terminado:
            return

        for event in events:
            # Hover burst / menú
            if event.type == pygame.MOUSEMOTION:
                self._burst_hover = self._btn_burst.collidepoint(event.pos)
                self._menu_hover  = self._btn_menu.collidepoint(event.pos)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Botón menú
                if self._btn_menu.collidepoint(event.pos):
                    self.estado.cambiar_pantalla(Pantalla.MENU)
                    return
                # Burst
                if self._btn_burst.collidepoint(event.pos):
                    if self.motor.puede_burst():
                        self._ejecutar_accion("burst")
                    return
                # Habilidades
                for btn in self._botones_hab:
                    if btn.handle_event(event):
                        if self.motor.puede_usar_habilidad(btn.idx):
                            self._ejecutar_accion(btn.idx)
                        else:
                            self._log.añadir(
                                f"⚠️ Necesitas {btn.hab['coste_suerte']} de suerte para {btn.hab['nombre']}.",
                                Color.ROJO
                            )
                        return

            # Teclas 1/2/3 para habilidades, B para burst
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1 and self.motor.puede_usar_habilidad(0):
                    self._ejecutar_accion(0)
                elif event.key == pygame.K_2 and self.motor.puede_usar_habilidad(1):
                    self._ejecutar_accion(1)
                elif event.key == pygame.K_3 and self.motor.puede_usar_habilidad(2):
                    self._ejecutar_accion(2)
                elif event.key == pygame.K_b and self.motor.puede_burst():
                    self._ejecutar_accion("burst")
                elif event.key == pygame.K_ESCAPE:
                    self.estado.cambiar_pantalla(Pantalla.MENU)

    def _ejecutar_accion(self, accion) -> None:
        """Procesa turno del jugador, luego encola el turno del rival."""
        resultado = self.motor.turno_jugador(accion)
        self._procesar_resultado(resultado, es_jugador=True)

        if self.motor.terminado:
            self._cerrar_combate(resultado)
            return

        # Bloquear input y esperar 0.9 s antes de que ataque el rival
        self._input_bloqueado = True
        self._fase = "rival_anim"
        self._rival_anim_timer = 0.9

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        self._arena_timer += dt

        if self._tarjeta_j: self._tarjeta_j.actualizar(dt)
        if self._tarjeta_r: self._tarjeta_r.actualizar(dt)
        self._log.actualizar(dt)

        self._particulas = [p for p in self._particulas if p.vivo]
        self._numeros    = [n for n in self._numeros    if n.vivo]
        for p in self._particulas: p.actualizar(dt)
        for n in self._numeros:    n.actualizar(dt)

        if self._banner_timer > 0:
            self._banner_timer -= dt

        # Shake
        if self._shake_timer > 0:
            self._shake_timer -= dt
            self._shake_offset = (
                random.randint(-4, 4) if self._shake_timer > 0 else 0,
                random.randint(-3, 3) if self._shake_timer > 0 else 0,
            )
        else:
            self._shake_offset = (0, 0)

        for btn in self._botones_hab:
            btn.actualizar(dt)

        # Turno del rival tras pausa
        if self._fase == "rival_anim":
            self._rival_anim_timer -= dt
            if self._rival_anim_timer <= 0:
                self._fase = "rival"
                resultado_rival = self.motor.turno_rival()
                self._procesar_resultado(resultado_rival, es_jugador=False)
                if self.motor.terminado:
                    self._cerrar_combate(resultado_rival)
                else:
                    self._input_bloqueado = False
                    self._fase = "jugador"
                    self._log.añadir("— Tu turno —", Color.TEXTO_DIM)

        # Navegación post-combate
        if self._post_destino and self._post_timer > 0:
            self._post_timer -= dt
            if self._post_timer <= 0:
                self.estado.cambiar_pantalla(self._post_destino)
                self._post_destino = None

    def _procesar_resultado(self, resultado: any, es_jugador: bool) -> None:
        j = self.estado.jugador
        r = self.estado.rival
        if j is None or r is None:
            return

        cx_j = self.TARJETA_J_X + TarjetaPersonaje.ANCHO // 2
        cx_r = self.TARJETA_R_X + TarjetaPersonaje.ANCHO // 2
        cy   = self.TARJETA_J_Y + 130

        for ev in resultado.eventos:
            # Solo mostrar en log eventos relevantes (no suerte trivial)
            if ev.tipo != TipoEvento.SUBIR_SUERTE:
                self._log.añadir(ev.mensaje, self._color_evento(ev))

            # Efectos visuales
            es_fuente_jugador = (ev.fuente == j.nombre)
            cx_obj = cx_r if es_fuente_jugador else cx_j
            col_elem = COLOR_ELEMENTO.get(j.elemento if es_fuente_jugador else r.elemento, Color.TEXTO)

            if ev.tipo in (TipoEvento.ATAQUE, TipoEvento.CRITICO, TipoEvento.HABILIDAD):
                n_part = 15 if ev.tipo == TipoEvento.CRITICO else 8
                for _ in range(n_part):
                    self._particulas.append(EfectoParticula(cx_obj, cy, col_elem))
                if ev.valor > 0:
                    col_num = Color.AMARILLO if ev.tipo == TipoEvento.CRITICO else Color.ROJO
                    pref = "💥 " if ev.tipo == TipoEvento.CRITICO else ""
                    self._numeros.append(NumeroFlotante(
                        cx_obj, cy - 40, f"{pref}-{ev.valor:.0f}", col_num
                    ))
                # Flash en la tarjeta que recibe daño
                if es_fuente_jugador and self._tarjeta_r:
                    self._tarjeta_r.activar_flash_daño()
                elif not es_fuente_jugador and self._tarjeta_j:
                    self._tarjeta_j.activar_flash_daño()
                    self._shake_timer = 0.25

            elif ev.tipo == TipoEvento.BURST:
                for _ in range(25):
                    self._particulas.append(EfectoParticula(cx_obj, cy, Color.SANTUARIO, "burst"))
                self._numeros.append(NumeroFlotante(
                    cx_obj, cy - 60, f"✨ BURST! -{ev.valor:.0f}", Color.SANTUARIO
                ))
                if es_fuente_jugador and self._tarjeta_r:
                    self._tarjeta_r.activar_flash_daño()
                else:
                    if self._tarjeta_j:
                        self._tarjeta_j.activar_flash_daño()
                    self._shake_timer = 0.4

            elif ev.tipo == TipoEvento.CURACION_AGUA and ev.valor > 0:
                cx_cur = cx_j if es_fuente_jugador else cx_r
                self._numeros.append(NumeroFlotante(
                    cx_cur, cy - 40, f"+{ev.valor:.0f} HP", Color.AGUA
                ))

            elif ev.tipo == TipoEvento.ESQUIVA:
                cx_esq = cx_j if ev.fuente == j.nombre else cx_r
                self._numeros.append(NumeroFlotante(cx_esq, cy - 40, "ESQUIVA!", Color.AIRE))

    def _cerrar_combate(self, resultado) -> None:
        ganador = resultado.ganador
        j = self.estado.jugador
        if ganador == (j.nombre if j else ""):
            self.estado.finalizar_combate("victoria")
            self._mostrar_banner("🏆 ¡VICTORIA!")
            self._post_timer   = 2.8
            self._post_destino = Pantalla.MUNDO
        elif ganador is None:
            self.estado.finalizar_combate("empate")
            self._mostrar_banner("🤝 EMPATE")
            self._post_timer   = 2.8
            self._post_destino = Pantalla.MUNDO
        else:
            self.estado.finalizar_combate("derrota")
            self._mostrar_banner("💀 DERROTA")
            self._post_timer   = 2.8
            self._post_destino = Pantalla.GAME_OVER
        self._fase = "fin"
        self._input_bloqueado = True

    def _color_evento(self, ev: CombateEvento) -> tuple:
        match ev.tipo:
            case TipoEvento.BURST:           return Color.SANTUARIO
            case TipoEvento.CRITICO:         return Color.AMARILLO
            case TipoEvento.ESQUIVA:         return Color.AIRE
            case TipoEvento.CURACION_AGUA:   return Color.AGUA
            case TipoEvento.QUEMADURA:       return Color.FUEGO
            case TipoEvento.EVENTO_SUERTE:   return Color.SANTUARIO
            case TipoEvento.MALDICION:       return Color.ROJO
            case TipoEvento.MUERTE:          return Color.ROJO
            case TipoEvento.HABILIDAD:       return Color.VERDE
            case _:                          return Color.TEXTO

    def _mostrar_banner(self, texto: str) -> None:
        self._banner_texto = texto
        self._banner_timer = 5.0

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()

        # Aplicar shake
        ox, oy = self._shake_offset
        if ox != 0 or oy != 0:
            canvas = pygame.Surface((ANCHO, ALTO))
            canvas.fill(Color.FONDO)
            self._draw_todo(canvas)
            surface.blit(canvas, (ox, oy))
        else:
            surface.fill(Color.FONDO)
            self._draw_todo(surface)

    def _draw_todo(self, surface: pygame.Surface) -> None:
        self._draw_arena(surface)

        if self._tarjeta_j: self._tarjeta_j.draw(surface)
        if self._tarjeta_r: self._tarjeta_r.draw(surface)

        # Ronda
        if self.motor:
            fase_txt = "Tu turno" if self._fase == "jugador" else ("Rival atacando..." if self._fase == "rival_anim" else "")
            ronda_surf = self._font_ronda.render(
                f"Ronda {self.motor.ronda}  |  {fase_txt}", True, Color.TEXTO_DIM
            )
            surface.blit(ronda_surf, (ANCHO//2 - ronda_surf.get_width()//2, 295))

        for p in self._particulas: p.draw(surface)
        for n in self._numeros:    n.draw(surface)

        # Zona de habilidades
        self._draw_zona_habilidades(surface)

        self._log.draw(surface)

        # Botón menú
        col_menu = tuple(min(255,c+30) for c in Color.AZUL) if self._menu_hover else Color.AZUL
        pygame.draw.rect(surface, col_menu, self._btn_menu, border_radius=8)
        pygame.draw.rect(surface, Color.BORDE, self._btn_menu, width=1, border_radius=8)
        men_t = self._font_boton.render("🗺 Menú / Huir", True, Color.BLANCO)
        surface.blit(men_t, (self._btn_menu.centerx - men_t.get_width()//2,
                              self._btn_menu.centery - men_t.get_height()//2))

        if self._banner_timer > 0:
            self._draw_banner(surface)

    def _draw_zona_habilidades(self, surface: pygame.Surface) -> None:
        if self.motor is None:
            return
        j = self.estado.jugador
        if j is None:
            return

        suerte = j.suerte
        bloqueado = self._input_bloqueado or self._fase != "jugador"

        # ── Botones de habilidad ──────────────────────────────────────────────
        for btn in self._botones_hab:
            disponible = (not bloqueado) and self.motor.puede_usar_habilidad(btn.idx)
            btn.draw(surface, disponible, suerte)

        # ── Barra de suerte central ───────────────────────────────────────────
        barra_x = self.TARJETA_J_X + 3 * (BotonHabilidad.W + self.HAB_PAD) + 8
        barra_y = self.HAB_Y
        barra_w = 120
        barra_h = 72

        panel = pygame.Surface((barra_w, barra_h), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        surface.blit(panel, (barra_x, barra_y))
        pygame.draw.rect(surface, Color.BORDE, (barra_x, barra_y, barra_w, barra_h), 1, border_radius=8)

        # Texto suerte
        sue_t = self._font_hint.render("✨ SUERTE", True, Color.SANTUARIO)
        surface.blit(sue_t, (barra_x + barra_w//2 - sue_t.get_width()//2, barra_y + 6))

        sue_v = self._font_boton.render(str(suerte), True, Color.BLANCO)
        surface.blit(sue_v, (barra_x + barra_w//2 - sue_v.get_width()//2, barra_y + 22))

        # Mini barra de progreso hacia burst
        pct_burst = min(1.0, suerte / SUERTE_BURST)
        pb_y = barra_y + 46
        pygame.draw.rect(surface, (30, 30, 30), (barra_x + 8, pb_y, barra_w - 16, 10), border_radius=4)
        if pct_burst > 0:
            col_bar = Color.SANTUARIO if pct_burst >= 1.0 else (180, 140, 40)
            pygame.draw.rect(surface, col_bar,
                             (barra_x + 8, pb_y, int((barra_w - 16) * pct_burst), 10), border_radius=4)
        burst_lbl = self._font_hint.render(f"Burst: {int(pct_burst*100)}%", True, Color.TEXTO_DIM)
        surface.blit(burst_lbl, (barra_x + barra_w//2 - burst_lbl.get_width()//2, pb_y + 12))

        # ── Botón BURST ───────────────────────────────────────────────────────
        puede_burst = (not bloqueado) and self.motor.puede_burst()
        pulso = abs(math.sin(self._arena_timer * 3)) if puede_burst else 0
        col_burst = (
            tuple(min(255, int(c + 40 * pulso)) for c in Color.SANTUARIO)
            if puede_burst else (40, 38, 30)
        )
        if self._burst_hover and puede_burst:
            col_burst = tuple(min(255, c + 50) for c in Color.SANTUARIO)

        pygame.draw.rect(surface, col_burst, self._btn_burst, border_radius=10)
        pygame.draw.rect(surface, Color.SANTUARIO if puede_burst else Color.BORDE,
                         self._btn_burst, width=2 if puede_burst else 1, border_radius=10)

        burst_t = self._font_boton.render("💥 BURST", True, Color.BLANCO if puede_burst else Color.TEXTO_DIM)
        burst_sub = self._font_hint.render(f"(B)  Necesita {SUERTE_BURST}✨", True,
                                            Color.SANTUARIO if puede_burst else Color.TEXTO_DIM)
        surface.blit(burst_t,   (self._btn_burst.centerx - burst_t.get_width()//2,
                                  self._btn_burst.y + 14))
        surface.blit(burst_sub, (self._btn_burst.centerx - burst_sub.get_width()//2,
                                  self._btn_burst.y + 40))

        # Hint de teclas
        hint = self._font_hint.render("[1][2][3] habilidades  |  [B] burst  |  [ESC] menú",
                                       True, Color.TEXTO_DIM)
        surface.blit(hint, (10, self.LOG_Y - 18))

    def _draw_arena(self, surface: pygame.Surface) -> None:
        arena_rect = pygame.Rect(self.ARENA_X, self.ARENA_Y, self.ARENA_W, self.ARENA_H)
        pygame.draw.rect(surface, (15, 18, 26), arena_rect, border_radius=12)

        pulso = int(abs(math.sin(self._arena_timer * 2)) * 25)
        cx    = arena_rect.centerx
        line_col = (25 + pulso, 30 + pulso, 45 + pulso)
        pygame.draw.line(surface, line_col,
                         (cx, arena_rect.y + 10), (cx, arena_rect.bottom - 10), 2)

        if self._font_titulo:
            vs = self._font_titulo.render("VS", True, (35 + pulso, 40 + pulso, 60 + pulso))
            surface.blit(vs, (cx - vs.get_width()//2, arena_rect.centery - vs.get_height()//2))

        # Elemento rival arriba del VS
        r = self.estado.rival
        if r:
            from config import COLOR_ELEMENTO
            col_r = COLOR_ELEMENTO.get(r.elemento, Color.TEXTO_DIM)
            elem_t = self._font_hint.render(f"[{r.elemento}]", True, col_r)
            surface.blit(elem_t, (cx - elem_t.get_width()//2, arena_rect.y + 15))

        pygame.draw.rect(surface, Color.BORDE, arena_rect, width=1, border_radius=12)

    def _draw_banner(self, surface: pygame.Surface) -> None:
        alpha = min(255, int(255 * min(1.0, self._banner_timer / 0.5)))
        font  = pygame.font.SysFont("Arial", 56, bold=True)
        surf  = font.render(self._banner_texto, True, Color.SANTUARIO)
        surf.set_alpha(alpha)
        bg = pygame.Surface((surf.get_width() + 60, surf.get_height() + 24), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 170))
        bx = ANCHO//2 - bg.get_width()//2
        by = ALTO//2  - bg.get_height()//2
        surface.blit(bg, (bx, by))
        surface.blit(surf, (ANCHO//2 - surf.get_width()//2, by + 12))

    def _init_fonts(self) -> None:
        if self._font_titulo is None:
            self._font_titulo = pygame.font.SysFont("Arial", 34, bold=True)
            self._font_ronda  = pygame.font.SysFont("Arial", 15)
            self._font_boton  = pygame.font.SysFont("Arial", 16, bold=True)
            self._font_hint   = pygame.font.SysFont("Arial", 12)
