"""Servidor A2A del Agente Principal / Coordinador de la Productora de Eventos."""

from __future__ import annotations

import os

from dotenv import load_dotenv

from src.comun.servidor import crear_app
from src.comun.tarjeta import crear_tarjeta

from . import catalogo
from .graph import responder

load_dotenv(override=True)

URL_COORDINADOR = os.getenv("URL_COORDINADOR", "http://127.0.0.1:8007")

tarjeta = crear_tarjeta(
    "Coordinador",
    "Agente Principal (Router y Worker ReAct) de la Productora de Eventos A2A: "
    "enruta solicitudes, ejecuta su propio ciclo ReAct para logística de salones, "
    "presupuesto, contratos RAG Documental y compatibilidad GraphRAG, bloquea acciones "
    "no autorizadas y delega por protocolo A2A a los agentes de Banquetería/Pastelería y Música.",
    URL_COORDINADOR,
    [
        (
            "router_y_worker_eventos",
            "Enrutador y Productor General de Eventos (ReAct + A2A)",
            "Selecciona el flujo adecuado, ejecuta herramientas propias en ciclo ReAct o delega por A2A a Banquetería y Música integrando los resultados.",
            "cotizar salón para 100 invitados, escalar brownie a 16 porciones y 2 canciones bailables de los 80",
        ),
    ],
)

app = crear_app(tarjeta, responder)


@app.on_event("startup")
async def al_arrancar() -> None:
    await catalogo.descubrir()
    print(f"Supervisor con {len(catalogo.CATALOGO)} agentes")
