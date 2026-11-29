"""Servidor A2A del Agente Productor y Gestor de Eventos."""

from __future__ import annotations

import os

from dotenv import load_dotenv

from src.comun.servidor import crear_app
from src.comun.tarjeta import crear_tarjeta

from .graph import responder

load_dotenv(override=True)

URL_EVENTOS = (
    os.getenv("URL_EVENTOS")
    or os.getenv("URL_INNOVACION")
    or "http://127.0.0.1:8004"
)

tarjeta = crear_tarjeta(
    "Agente de Eventos",
    "Productor Ejecutivo y Gestor de Eventos: administra salones, verifica aforos legales "
    "(máx. 200 personas), calcula presupuestos logísticos (salón, guardias OS-10, garzones, "
    "sonido/carpa), registra cotizaciones en SQLite entregando los datos de transferencia de "
    "la Productora, responde sobre contratos y políticas con RAG Documental y conecta "
    "recomendaciones integrales de eventos con GraphRAG.",
    URL_EVENTOS,
    [
        (
            "salones_presupuesto_y_reservas",
            "Salones, aforo legal, cotización y reserva de eventos",
            "Consulta salones disponibles, calcula presupuesto con guardias y garzones, registra la reserva en SQLite y entrega los datos bancarios de la Productora.",
            "cotizar el Salón Gran Imperial para una gala de 100 invitados",
        ),
        (
            "reglamento_rag_documental",
            "Contratos, políticas de cancelación, pagos y descorche (RAG Documental)",
            "Recupera fragmentos exactos y fuentes de los reglamentos oficiales de la Productora.",
            "cuál es la política de cancelación 15 días antes y cuánto cuesta el descorche",
        ),
        (
            "compatibilidad_eventos_graphrag",
            "Recomendación conectada de eventos (GraphRAG)",
            "Recorre el grafo de relaciones conectando tipo de evento, salón, clima, equipamiento técnico, banquetería/alérgenos y música.",
            "qué salón, equipo técnico, menú y música se conectan para una gala corporativa en invierno con invitados celíacos",
        ),
    ],
)

app = crear_app(tarjeta, responder)
