# =============================================================================
# config.py — Constantes globales de Elementary Lucky
# =============================================================================

from enum import Enum, auto

# ── Ventana ───────────────────────────────────────────────────────────────────
TITULO         = "Elementary Lucky"
ANCHO          = 1024
ALTO           = 768
FPS            = 60
ESCALA_TILES   = 2        # multiplicador de tiles del mapa (16px → 32px)
TILE_SIZE      = 32       # tamaño final de cada tile en pantalla

# ── Rutas de assets ───────────────────────────────────────────────────────────
import os
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR     = os.path.join(BASE_DIR, "assets")
IMG_DIR        = os.path.join(ASSETS_DIR, "imagenes")
FONT_DIR       = os.path.join(ASSETS_DIR, "fuentes")
SFX_DIR        = os.path.join(ASSETS_DIR, "sonidos")
MAP_DIR        = os.path.join(ASSETS_DIR, "mapas")

# ── Paleta de colores ─────────────────────────────────────────────────────────
class Color:
    # UI general
    FONDO          = (13,  17,  23)
    PANEL          = (22,  27,  34)
    BORDE          = (48,  54,  61)
    TEXTO          = (230, 237, 243)
    TEXTO_DIM      = (139, 148, 158)

    # Elementos
    FUEGO          = (255, 107,  53)
    FUEGO_OSCURO   = ( 61,  26,  10)
    AGUA           = ( 79, 179, 247)
    AGUA_OSCURO    = ( 10,  31,  61)
    TIERRA         = (123, 198, 126)
    TIERRA_OSCURO  = ( 15,  42,  10)
    AIRE           = (192, 132, 252)
    AIRE_OSCURO    = ( 26,  26,  46)
    SANTUARIO      = (240, 192,  64)
    SANTUARIO_OSC  = ( 26,  21,  16)

    # UI de combate
    VIDA_LLENA     = ( 63, 185,  80)
    VIDA_MEDIA     = (255, 196,  12)
    VIDA_BAJA      = (231,  76,  60)
    SUERTE         = (240, 192,  64)
    BARRA_BG       = ( 33,  38,  45)

    # Acciones
    VERDE          = ( 63, 185,  80)
    ROJO           = (231,  76,  60)
    AMARILLO       = (240, 192,  64)
    AZUL           = ( 88, 166, 255)
    BLANCO         = (255, 255, 255)
    NEGRO          = (  0,   0,   0)
    TRANSPARENTE   = (  0,   0,   0,   0)

# ── Elementos ─────────────────────────────────────────────────────────────────
class Elemento(str, Enum):
    FUEGO  = "Fuego"
    AGUA   = "Agua"
    TIERRA = "Tierra"
    AIRE   = "Aire"

# Ventaja elemental: clave golpea a valor con +20% daño
VENTAJA_ELEMENTAL: dict[str, str] = {
    Elemento.FUEGO:  Elemento.AIRE,
    Elemento.AGUA:   Elemento.FUEGO,
    Elemento.TIERRA: Elemento.AGUA,
    Elemento.AIRE:   Elemento.TIERRA,
}

# Color de UI por elemento
COLOR_ELEMENTO: dict[str, tuple] = {
    Elemento.FUEGO:  Color.FUEGO,
    Elemento.AGUA:   Color.AGUA,
    Elemento.TIERRA: Color.TIERRA,
    Elemento.AIRE:   Color.AIRE,
}

COLOR_ELEMENTO_OSC: dict[str, tuple] = {
    Elemento.FUEGO:  Color.FUEGO_OSCURO,
    Elemento.AGUA:   Color.AGUA_OSCURO,
    Elemento.TIERRA: Color.TIERRA_OSCURO,
    Elemento.AIRE:   Color.AIRE_OSCURO,
}

# ── Stats base por elemento ───────────────────────────────────────────────────
STATS_ELEMENTO: dict[str, dict] = {
    Elemento.FUEGO: {
        "fuerza":    (5, 15),
        "vitalidad": (30, 60),
        "defensa":   (1, 10),
        "desc":      "Alto daño, bajo escudo. Burst poderoso.",
    },
    Elemento.AGUA: {
        "fuerza":    (3, 12),
        "vitalidad": (40, 90),
        "defensa":   (1, 10),
        "desc":      "Alta vida, cura pasiva por turno.",
    },
    Elemento.TIERRA: {
        "fuerza":    (2, 10),
        "vitalidad": (20, 40),
        "defensa":   (15, 25),
        "desc":      "Alta defensa, bloquea bursts enemigos.",
    },
    Elemento.AIRE: {
        "fuerza":    (1, 7),
        "vitalidad": (10, 70),
        "defensa":   (1, 6),
        "desc":      "Esquiva ataques, corta escudo, turno extra.",
    },
}

# ── Sistema de suerte ─────────────────────────────────────────────────────────
SUERTE_INICIAL_MIN   = 1
SUERTE_INICIAL_MAX   = 20
SUERTE_BURST         = 30      # suerte necesaria para activar ataque especial
SUERTE_MALDICION     = 5       # por debajo de esto: penalizaciones
SUERTE_POR_TURNO_MIN = 1
SUERTE_POR_TURNO_MAX = 5
SUERTE_CRIT_BASE     = 0.05    # 5% base de crítico
SUERTE_CRIT_ESCALA   = 0.002   # +0.2% por punto de suerte

# ── Economía ──────────────────────────────────────────────────────────────────
DINERO_INICIAL       = 6
DINERO_VICTORIA      = 10
PRECIO_BASE_TIENDA   = 5
ALPHA_COSTE          = 0.8     # coste_mejora = ceil(base * (stat/10)^alpha)

# ── Progresión ────────────────────────────────────────────────────────────────
XP_POR_VICTORIA      = 25
XP_POR_NIVEL         = 100     # XP necesaria para subir de nivel (se multiplica por nivel)
MEJORA_STAT_NIVEL    = 0.10    # +10% de stats base al subir nivel

# ── Combate ───────────────────────────────────────────────────────────────────
ESQUIVA_AIRE_CHANCE  = 1       # 1 en N probabilidad (1 en 5 = 20%)
ESQUIVA_AIRE_DIVISOR = 5
ROMPE_ESCUDO_NORMAL  = 2
ROMPE_ESCUDO_AIRE    = 5
UMBRAL_ROMPE_ESCUDO  = 0.9     # ataque >= fuerza * 0.9 activa rompe escudo
BLOQUEO_TIERRA_PCT   = 0.10    # Tierra bloquea 10% de la defensa en ataques especiales

# Multiplicadores de burst por elemento
BURST_MULT: dict[str, tuple] = {
    Elemento.FUEGO:  (2, 6),
    Elemento.AIRE:   (2, 6),
    Elemento.AGUA:   (1, 4),
    Elemento.TIERRA: (1, 4),
}

# ── Estados de pantalla ───────────────────────────────────────────────────────
class Pantalla(Enum):
    LOGIN      = auto()
    MENU       = auto()
    MUNDO      = auto()
    COMBATE    = auto()
    TIENDA     = auto()
    RULETA     = auto()
    GAME_OVER  = auto()
    VICTORIA   = auto()

# ── Nombres aleatorios para rivales ──────────────────────────────────────────
NOMBRES_RIVALES = [
    "Arkan", "Zephyr", "Nyra", "Thorne", "Eira",
    "Kael",  "Liora",  "Draven", "Seleste", "Orion",
    "Colosus", "Vex",  "Mira",  "Bran",   "Seraph",
    "Ignis", "Torva",  "Sylph", "Petros", "Gale",
]
