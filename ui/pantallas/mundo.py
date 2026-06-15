# =============================================================================
# ui/pantallas/mundo.py — Pantalla del mundo abierto
# =============================================================================

from __future__ import annotations
import pygame

from config import ANCHO, ALTO, Color, Pantalla, COLOR_ELEMENTO, Elemento
from core.estado import GameState
from mundo.mapa    import MapaMundo, EnemigoPauta
from mundo.jugador import JugadorMundo


class PantallaMundo:
    """
    Pantalla principal de exploración.
    El jugador se mueve con WASD por el mapa de biomas.
    Al tocar un enemigo se inicia el combate.

    HUD:
    ─ Barra de vida (arriba izquierda)
    ─ Barra de suerte (debajo de la vida)
    ─ Bioma actual (arriba centro)
    ─ Monedas (arriba derecha)
    ─ Minimapa (arriba derecha, debajo monedas)
    ─ Controles hint (abajo)
    """

    def __init__(self, estado: GameState) -> None:
        self.estado = estado
        self._mapa:    MapaMundo  | None = None
        self._jugador: JugadorMundo | None = None

        # Fonts
        self._font_hud   = None
        self._font_bioma = None
        self._font_hint  = None

        # Mensaje de transición (ej: "¡Enemigo encontrado!")
        self._msg_texto = ""
        self._msg_timer = 0.0

        # Cooldown post-combate (evita iniciar combate inmediatamente al volver)
        self._cooldown = 0.0

    # ─────────────────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        """Se llama cada vez que se navega a esta pantalla."""
        j = self.estado.jugador
        if j is None:
            return

        # Si no hay mapa creado aún, generarlo
        if self._mapa is None:
            self._mapa = MapaMundo()
            # Posición inicial: centro del mapa (Santuario)
            cx = self._mapa.w // 2
            cy = self._mapa.h // 2
            self._jugador = JugadorMundo(float(cx), float(cy), j.elemento)
        else:
            # Volvemos del combate: reactivar al rival si murió
            if self.estado.rival:
                self.estado.rival.restaurar_vida()
                self.estado.rival.restaurar_defensa()
            # Cooldown para no re-triggear combate al volver
            self._cooldown = 1.5

        # Sincronizar elemento del jugador si cambió
        if self._jugador:
            self._jugador.elemento = j.elemento

    # ─────────────────────────────────────────────────────────────────────────

    def handle_events(self, events: list) -> None:
        for event in events:
            # E o Enter = ir a tienda / santuario
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_e, pygame.K_RETURN):
                    bioma = self._bioma_actual()
                    if bioma == "Santuario":
                        self.estado.cambiar_pantalla(Pantalla.TIENDA)
                # ESC = volver al menú
                if event.key == pygame.K_ESCAPE:
                    self.estado.cambiar_pantalla(Pantalla.MENU)

    # ─────────────────────────────────────────────────────────────────────────

    def update(self, dt: float) -> None:
        if self._mapa is None or self._jugador is None:
            return

        if self._cooldown > 0:
            self._cooldown -= dt

        keys = pygame.key.get_pressed()
        self._jugador.update(dt, keys)

        # Resolver colisión con tiles sólidos
        nx, ny = self._mapa.resolver_colision(self._jugador.x, self._jugador.y)
        self._jugador.x = nx
        self._jugador.y = ny

        # Clamp dentro del mapa
        self._jugador.clamp(self._mapa.w, self._mapa.h)

        # Actualizar cámara
        self._mapa.camara.seguir(self._jugador.x, self._jugador.y)

        # Actualizar enemigos
        if self._cooldown <= 0:
            enemigo = self._mapa.update(dt, self._jugador.x, self._jugador.y)
            if enemigo:
                self._iniciar_combate(enemigo)

        # Mensaje
        if self._msg_timer > 0:
            self._msg_timer -= dt

        # Actualizar posición en GameState
        if self._mapa:
            self.estado.bioma_actual = self._bioma_actual()
            self.estado.pos_jugador_x = int(self._jugador.x)
            self.estado.pos_jugador_y = int(self._jugador.y)

    def _bioma_actual(self) -> str:
        if self._mapa and self._jugador:
            return self._mapa.bioma_en_pos(self._jugador.x, self._jugador.y)
        return ""

    def _iniciar_combate(self, enemigo: EnemigoPauta) -> None:
        """Genera un rival del elemento del bioma y arranca combate."""
        from core.personaje import Personaje
        rival = Personaje.crear_rival()
        rival.elemento = enemigo.elemento
        rival.inicializar()
        self.estado.rival = rival

        self._msg_texto = f"⚔  ¡Enemigo [{enemigo.elemento}] al ataque!"
        self._msg_timer = 1.0

        self.estado.cambiar_pantalla(Pantalla.COMBATE)

    # ─────────────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface) -> None:
        self._init_fonts()

        if self._mapa is None or self._jugador is None:
            surface.fill(Color.FONDO)
            txt = self._font_hud.render("Cargando mundo...", True, Color.TEXTO)
            surface.blit(txt, (ANCHO//2 - txt.get_width()//2, ALTO//2))
            return

        # ── Mapa ──────────────────────────────────────────────────────────────
        self._mapa.draw(surface)

        # ── Jugador ───────────────────────────────────────────────────────────
        sx, sy = self._mapa.camara.mundo_a_pantalla(self._jugador.x, self._jugador.y)
        self._jugador.draw(surface, sx, sy)

        # ── HUD ───────────────────────────────────────────────────────────────
        self._draw_hud(surface)

        # ── Minimapa ──────────────────────────────────────────────────────────
        self._mapa.draw_minimap(surface, ANCHO - 130, 10,
                                self._jugador.x, self._jugador.y)

        # ── Mensaje de combate ────────────────────────────────────────────────
        if self._msg_timer > 0:
            alpha = min(255, int(255 * self._msg_timer))
            ms = self._font_bioma.render(self._msg_texto, True, Color.SANTUARIO)
            ms.set_alpha(alpha)
            surface.blit(ms, (ANCHO//2 - ms.get_width()//2, ALTO//2 - 20))

        # ── Hint de controles ─────────────────────────────────────────────────
        bioma = self._bioma_actual()
        if bioma == "Santuario":
            hint_txt = "WASD: mover   |   E / Enter: entrar al Santuario   |   ESC: menú"
        else:
            hint_txt = "WASD: mover   |   Acércate a un enemigo para combatir   |   ESC: menú"
        hint = self._font_hint.render(hint_txt, True, Color.TEXTO_DIM)
        # Fondo sutil para la hint
        bg = pygame.Surface((hint.get_width() + 16, hint.get_height() + 6), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 120))
        bx = ANCHO//2 - bg.get_width()//2
        surface.blit(bg, (bx, ALTO - 22))
        surface.blit(hint, (bx + 8, ALTO - 19))

    def _draw_hud(self, surface: pygame.Surface) -> None:
        j = self.estado.jugador
        if j is None:
            return

        # ── Panel de vida y suerte (arriba izquierda) ─────────────────────────
        panel = pygame.Surface((210, 70), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        surface.blit(panel, (6, 6))

        # Nombre + elemento
        col = COLOR_ELEMENTO.get(j.elemento, Color.TEXTO)
        nombre = self._font_hud.render(f"{j.nombre}  Nv.{j.nivel}", True, col)
        surface.blit(nombre, (12, 10))

        # Barra de vida
        self._draw_barra(surface, 12, 32, 190, 12,
                         j.vitalidad / j.vitalidad_max if j.vitalidad_max > 0 else 0,
                         self._color_vida(j.vitalidad / j.vitalidad_max if j.vitalidad_max > 0 else 0))
        vida_txt = self._font_hint.render(
            f"HP  {j.vitalidad:.0f} / {j.vitalidad_max:.0f}", True, Color.TEXTO_DIM
        )
        surface.blit(vida_txt, (12, 46))

        # Barra de suerte
        from config import SUERTE_BURST
        self._draw_barra(surface, 12, 58, 190, 8,
                         min(1.0, j.suerte / SUERTE_BURST),
                         Color.SANTUARIO)
        sue_txt = self._font_hint.render(f"✨ {j.suerte}", True, Color.TEXTO_DIM)
        surface.blit(sue_txt, (206, 56))

        # ── Bioma actual (arriba centro) ──────────────────────────────────────
        bioma = self._bioma_actual()
        from mundo.mapa import BIOMAS
        bioma_info = BIOMAS.get(bioma)
        if bioma_info:
            bt = self._font_bioma.render(f"📍 {bioma_info.nombre}", True, Color.SANTUARIO)
            bg = pygame.Surface((bt.get_width() + 16, bt.get_height() + 6), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 130))
            bx = ANCHO//2 - bg.get_width()//2
            surface.blit(bg, (bx, 6))
            surface.blit(bt, (bx + 8, 9))

        # ── Monedas (arriba derecha, encima del minimap) ──────────────────────
        monedas = self._font_hud.render(f"💰 {j.dinero}", True, Color.SANTUARIO)
        surface.blit(monedas, (ANCHO - 130, 106))

        # ── Indicador de maldición ────────────────────────────────────────────
        if j.maldito:
            mal = self._font_hint.render("💀 MALDITO", True, Color.ROJO)
            surface.blit(mal, (12, 78))

    @staticmethod
    def _draw_barra(surface, x, y, w, h, pct, color) -> None:
        pct = max(0.0, min(1.0, pct))
        pygame.draw.rect(surface, Color.BARRA_BG, (x, y, w, h), border_radius=4)
        rw = max(0, int(w * pct))
        if rw > 0:
            pygame.draw.rect(surface, color, (x, y, rw, h), border_radius=4)
        pygame.draw.rect(surface, Color.BORDE, (x, y, w, h), width=1, border_radius=4)

    @staticmethod
    def _color_vida(pct: float) -> tuple:
        if pct > 0.6: return Color.VIDA_LLENA
        if pct > 0.3: return Color.VIDA_MEDIA
        return Color.VIDA_BAJA

    def _init_fonts(self) -> None:
        if self._font_hud is None:
            self._font_hud   = pygame.font.SysFont("Arial", 14, bold=True)
            self._font_bioma = pygame.font.SysFont("Arial", 16, bold=True)
            self._font_hint  = pygame.font.SysFont("Arial", 12)
