"""Servidor A2A del Agente de Banquetería y Pastelería."""

from __future__ import annotations

import os

from dotenv import load_dotenv

from src.comun.servidor import crear_app
from src.comun.tarjeta import crear_tarjeta

from .graph import responder

load_dotenv(override=True)

URL_PASTELERO = os.getenv("URL_PASTELERO", "http://127.0.0.1:8002")

tarjeta = crear_tarjeta(
    "Agente pastelero",
    "Soy Gloria, chef ejecutiva de Banquetería, Pastelería y Bebidas para eventos: "
    "respondo sobre recetas dulces, escalado exacto de porciones, sustitutos alimentarios "
    "(sin gluten, vegano, sin lactosa), menús salados de banquetería (cóctel finger food, "
    "cenas formales, tablas) y barra de bebidas (mocktails sin alcohol, cócteles y vinos) "
    "con búsqueda MCP en línea y respaldo local.",
    URL_PASTELERO,
    [
        (
            "catalogo_postres",
            "Catálogo de postres y pastelería",
            "Entrega recetas dulces, ingredientes en gramos, tiempos, temperaturas y escalado de porciones.",
            "escalar la receta de brownie para 16 porciones",
        ),
        (
            "banqueteria_y_bebidas",
            "Banquetería salada y barra de bebidas",
            "Menús de cóctel, cenas formales, opciones vegetarianas/veganas y bebidas con/sin alcohol para eventos.",
            "menú de cóctel y bebidas sin alcohol para 50 invitados",
        ),
        (
            "mcp_banqueteria_internet",
            "Búsqueda gastronómica MCP en internet con resiliencia",
            "Busca platos y bebidas en línea mediante MCP (3 APIs en cascada + lista local de respaldo).",
            "buscar platos con salmón o cóctel mojito por MCP",
        ),
    ],
)

app = crear_app(tarjeta, responder)
