# =============================================================================
# core/tienda.py — Lógica de tienda y ruleta de suerte
# =============================================================================

from __future__ import annotations
import random
import math
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

from config import PRECIO_BASE_TIENDA, ALPHA_COSTE
from core.personaje import Personaje


# ─────────────────────────────────────────────────────────────────────────────
# Catálogo de ítems
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Item:
    id:          str
    nombre:      str
    descripcion: str
    precio:      int
    icono:       str   # emoji para el log

# Ítems disponibles en la tienda
CATALOGO: list[Item] = [
    Item("pocion_vida",    "Poción de Vida",    "Restaura toda la vida al máximo.",           3,  "🧪"),
    Item("pocion_escudo",  "Poción de Escudo",  "Restaura toda la defensa al máximo.",        3,  "🛡️"),
    Item("elixir_vida",    "Elixir de Vida",    "Aumenta la vida máxima un 10%.",             7,  "❤️"),
    Item("elixir_escudo",  "Elixir de Escudo",  "Aumenta la defensa máxima un 10%.",          7,  "🔰"),
    # fuerza: coste dinámico, calculado en el momento
    Item("mejora_fuerza",  "Runa de Fuerza",    "Aumenta la fuerza un 10%.",                  0,  "💪"),
    Item("amuleto_suerte", "Amuleto de Suerte", "Añade +10 de suerte permanentemente.",        8,  "🍀"),
    Item("resurreccion",   "Fénix",             "Revive con el 50% de vida si caes.",         15, "🔥"),
]


# ─────────────────────────────────────────────────────────────────────────────
# Resultado de transacción
# ─────────────────────────────────────────────────────────────────────────────

class ResultadoCompra(Enum):
    OK              = auto()
    DINERO_INSUF    = auto()
    REQUISITO_FALLO = auto()   # ej.: "restaura la vida antes de mejorarla"
    ITEM_NO_EXISTE  = auto()


@dataclass
class TransaccionResultado:
    resultado:  ResultadoCompra
    mensaje:    str
    item:       Optional[Item] = None


# ─────────────────────────────────────────────────────────────────────────────
# Motor de tienda
# ─────────────────────────────────────────────────────────────────────────────

class Tienda:
    """
    Gestiona las compras del jugador.
    No tiene estado propio — opera directamente sobre el Personaje recibido.
    """

    def precio_item(self, item_id: str, personaje: Personaje) -> int:
        """Devuelve el precio real de un ítem (fuerza es dinámico)."""
        if item_id == "mejora_fuerza":
            return math.ceil(PRECIO_BASE_TIENDA * (personaje.fuerza / 10) ** ALPHA_COSTE)
        item = self._buscar(item_id)
        if item is None:
            return 0
        # Descuento si la suerte es alta (>15): -1 moneda por cada 5 puntos sobre 15
        descuento = max(0, (personaje.suerte - 15) // 5)
        return max(1, item.precio - descuento)

    def comprar(self, item_id: str, personaje: Personaje) -> TransaccionResultado:
        item = self._buscar(item_id)
        if item is None:
            return TransaccionResultado(
                ResultadoCompra.ITEM_NO_EXISTE, f"Ítem '{item_id}' no existe."
            )

        precio = self.precio_item(item_id, personaje)

        if personaje.dinero < precio:
            return TransaccionResultado(
                ResultadoCompra.DINERO_INSUF,
                f"💸 Dinero insuficiente ({personaje.dinero} / {precio}).",
                item
            )

        # Validaciones de requisito
        if item_id == "elixir_vida" and personaje.vitalidad < personaje.vitalidad_max:
            return TransaccionResultado(
                ResultadoCompra.REQUISITO_FALLO,
                "Restaura la vida al máximo antes de mejorarla.", item
            )
        if item_id == "elixir_escudo" and personaje.defensa < personaje.defensa_max:
            return TransaccionResultado(
                ResultadoCompra.REQUISITO_FALLO,
                "Restaura la defensa al máximo antes de mejorarla.", item
            )

        # Aplicar efecto
        personaje.dinero -= precio
        self._aplicar_efecto(item_id, personaje)

        return TransaccionResultado(
            ResultadoCompra.OK,
            f"{item.icono} {item.nombre} aplicado. Quedan {personaje.dinero} monedas.",
            item
        )

    def _aplicar_efecto(self, item_id: str, personaje: Personaje) -> None:
        match item_id:
            case "pocion_vida":
                personaje.restaurar_vida()
            case "pocion_escudo":
                personaje.restaurar_defensa()
            case "elixir_vida":
                personaje.mejorar_vitalidad_max()
            case "elixir_escudo":
                personaje.mejorar_defensa_max()
            case "mejora_fuerza":
                personaje.mejorar_fuerza()
            case "amuleto_suerte":
                personaje.suerte += 10
            case "resurreccion":
                personaje.items.append({"id": "resurreccion", "activo": True})

    def catalogo_con_precios(self, personaje: Personaje) -> list[dict]:
        """Devuelve lista de ítems con precio real calculado, lista para la UI."""
        resultado = []
        for item in CATALOGO:
            precio = self.precio_item(item.id, personaje)
            resultado.append({
                "id":          item.id,
                "nombre":      item.nombre,
                "descripcion": item.descripcion,
                "precio":      precio,
                "icono":       item.icono,
                "asequible":   personaje.dinero >= precio,
            })
        return resultado

    @staticmethod
    def _buscar(item_id: str) -> Optional[Item]:
        return next((i for i in CATALOGO if i.id == item_id), None)


# ─────────────────────────────────────────────────────────────────────────────
# Ruleta de suerte
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class ResultadoRuleta:
    sector:   int         # índice del sector donde cayó
    tipo:     str         # "positivo" | "negativo" | "neutro"
    mensaje:  str
    efecto:   str         # descripción del efecto aplicado

# Definición de sectores (12 sectores como un reloj)
SECTORES_RULETA = [
    {"tipo": "positivo", "nombre": "+5 Suerte",         "efecto": "suerte",     "valor": 5},
    {"tipo": "negativo", "nombre": "-3 Suerte",         "efecto": "suerte",     "valor": -3},
    {"tipo": "positivo", "nombre": "+5 Monedas",        "efecto": "dinero",     "valor": 5},
    {"tipo": "negativo", "nombre": "-2 Monedas",        "efecto": "dinero",     "valor": -2},
    {"tipo": "positivo", "nombre": "Vida al máximo",    "efecto": "curar",      "valor": 0},
    {"tipo": "negativo", "nombre": "-10% Vida max",     "efecto": "vida_max",   "valor": -0.10},
    {"tipo": "positivo", "nombre": "+15% Fuerza",       "efecto": "fuerza",     "valor": 0.15},
    {"tipo": "negativo", "nombre": "-10% Defensa",      "efecto": "defensa",    "valor": -0.10},
    {"tipo": "positivo", "nombre": "+8 Suerte",         "efecto": "suerte",     "valor": 8},
    {"tipo": "neutro",   "nombre": "Sin efecto",        "efecto": "nada",       "valor": 0},
    {"tipo": "positivo", "nombre": "+10 Monedas",       "efecto": "dinero",     "valor": 10},
    {"tipo": "negativo", "nombre": "Maldición -5 Suer", "efecto": "suerte",     "valor": -5},
]


class Ruleta:
    """
    Ruleta de suerte del Santuario.
    El resultado es ponderado por la suerte del jugador:
    más suerte → más probabilidad de caer en sector positivo.
    """

    COSTO_GIRO = 2   # monedas por girar

    def puede_girar(self, personaje: Personaje) -> bool:
        return personaje.dinero >= self.COSTO_GIRO

    def girar(self, personaje: Personaje) -> Optional[ResultadoRuleta]:
        if not self.puede_girar(personaje):
            return None

        personaje.dinero -= self.COSTO_GIRO

        # Ponderación: suerte alta sesga hacia sectores positivos
        suerte_factor = min(2.0, max(0.5, personaje.suerte / 15))
        pesos = []
        for s in SECTORES_RULETA:
            if s["tipo"] == "positivo":
                pesos.append(2.0 * suerte_factor)
            elif s["tipo"] == "negativo":
                pesos.append(1.0 / suerte_factor)
            else:
                pesos.append(1.0)

        sector_idx = random.choices(range(len(SECTORES_RULETA)), weights=pesos, k=1)[0]
        sector = SECTORES_RULETA[sector_idx]

        efecto_desc = self._aplicar(sector, personaje)

        return ResultadoRuleta(
            sector=sector_idx,
            tipo=sector["tipo"],
            mensaje=f"🎰 ¡La ruleta cae en: {sector['nombre']}!",
            efecto=efecto_desc,
        )

    @staticmethod
    def _aplicar(sector: dict, p: Personaje) -> str:
        match sector["efecto"]:
            case "suerte":
                p.suerte = max(0, p.suerte + sector["valor"])
                return f"Suerte ahora: {p.suerte}"
            case "dinero":
                p.dinero = max(0, p.dinero + int(sector["valor"]))
                return f"Dinero ahora: {p.dinero}"
            case "curar":
                p.restaurar_vida()
                return "Vida restaurada al máximo."
            case "vida_max":
                p.vitalidad_max = max(1, round(p.vitalidad_max * (1 + sector["valor"]), 1))
                p.vitalidad = min(p.vitalidad, p.vitalidad_max)
                return f"Vida máxima ahora: {p.vitalidad_max:.0f}"
            case "fuerza":
                p.fuerza = round(p.fuerza * (1 + sector["valor"]), 1)
                return f"Fuerza ahora: {p.fuerza:.1f}"
            case "defensa":
                p.defensa_max = max(0, round(p.defensa_max * (1 + sector["valor"]), 1))
                p.defensa = min(p.defensa, p.defensa_max)
                return f"Defensa máx ahora: {p.defensa_max:.0f}"
            case _:
                return "Sin cambios."
