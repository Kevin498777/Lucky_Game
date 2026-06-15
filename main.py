# =============================================================================
# main.py — Punto de entrada de Elementary Lucky
# =============================================================================
# Ejecutar desde la carpeta lucky_game/:
#   python main.py
# =============================================================================

import sys
import os
import traceback

# Asegurar que lucky_game/ esté en el path para imports relativos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import pygame
except ImportError:
    print("❌ Pygame no encontrado.")
    print("   Instálalo con:  pip install pygame-ce")
    sys.exit(1)

from config import TITULO, ANCHO, ALTO, FPS, Pantalla, Color
from core.estado import GameState


# ─────────────────────────────────────────────────────────────────────────────
# Gestor de pantallas
# ─────────────────────────────────────────────────────────────────────────────

class GestorPantallas:
    """
    Enruta el bucle principal a la pantalla activa.
    Detecta cambios de pantalla y llama on_enter() si existe.
    """

    def __init__(self, estado: GameState, surface: pygame.Surface) -> None:
        self.estado  = estado
        self.surface = surface
        self._pantalla_anterior: Pantalla | None = None
        self._pantallas: dict = {}
        self._cargar_pantallas()

    def _cargar_pantallas(self) -> None:
        from ui.pantallas.login     import PantallaLogin
        from ui.pantallas.menu      import PantallaMenu
        from ui.pantallas.mundo     import PantallaMundo
        from ui.pantallas.combate   import PantallaCombate
        from ui.pantallas.tienda    import PantallaTienda
        from ui.pantallas.ruleta    import PantallaRuleta
        from ui.pantallas.game_over import PantallaGameOver

        self._pantallas[Pantalla.LOGIN]     = PantallaLogin(self.estado)
        self._pantallas[Pantalla.MENU]      = PantallaMenu(self.estado)
        self._pantallas[Pantalla.MUNDO]     = PantallaMundo(self.estado)
        self._pantallas[Pantalla.COMBATE]   = PantallaCombate(self.estado)
        self._pantallas[Pantalla.TIENDA]    = PantallaTienda(self.estado)
        self._pantallas[Pantalla.RULETA]    = PantallaRuleta(self.estado)
        self._pantallas[Pantalla.GAME_OVER] = PantallaGameOver(self.estado)

    def _verificar_transicion(self) -> None:
        """Detecta cambio de pantalla y llama on_enter() / iniciar() si aplica."""
        actual = self.estado.pantalla_actual
        if actual != self._pantalla_anterior:
            p = self._pantallas.get(actual)
            if p:
                if hasattr(p, "on_enter"):
                    p.on_enter()
                elif hasattr(p, "iniciar"):
                    p.iniciar()
            self._pantalla_anterior = actual

    def pantalla_activa(self):
        return self._pantallas.get(self.estado.pantalla_actual)

    def handle_events(self, events: list) -> None:
        self._verificar_transicion()
        p = self.pantalla_activa()
        if p:
            p.handle_events(events)

    def update(self, dt: float) -> None:
        p = self.pantalla_activa()
        if p:
            p.update(dt)

    def draw(self) -> None:
        p = self.pantalla_activa()
        if p:
            p.draw(self.surface)
        else:
            self.surface.fill(Color.FONDO)
            font = pygame.font.SysFont("Arial", 24)
            txt  = font.render(
                f"Pantalla no implementada: {self.estado.pantalla_actual.name}",
                True, Color.ROJO
            )
            self.surface.blit(txt, (40, 40))


# ─────────────────────────────────────────────────────────────────────────────
# Bucle principal
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    pygame.init()
    pygame.display.set_caption(TITULO)
    # SCALED estira el canvas lógico (ANCHO×ALTO) a la resolución real del monitor
    screen = pygame.display.set_mode(
        (ANCHO, ALTO),
        pygame.FULLSCREEN | pygame.SCALED
    )
    clock  = pygame.time.Clock()

    estado  = GameState()
    gestor  = GestorPantallas(estado, screen)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0   # delta time en segundos

        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        gestor.handle_events(events)
        gestor.update(dt)
        gestor.draw()

        if estado.mostrar_fps:
            fps_surf = pygame.font.SysFont("Arial", 16).render(
                f"FPS: {clock.get_fps():.0f}", True, Color.TEXTO_DIM
            )
            screen.blit(fps_surf, (8, 8))

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        input("\n❌ Error fatal. Presiona Enter para cerrar...")
