"""Servidor A2A del Agente Musical y DJ de Eventos."""

from __future__ import annotations

import os

from dotenv import load_dotenv

from src.comun.servidor import crear_app
from src.comun.tarjeta import crear_tarjeta

from .graph import responder

load_dotenv(override=True)

URL_MUSICA = os.getenv("URL_MUSICA", "http://127.0.0.1:8003")

tarjeta = crear_tarjeta(
    "Agente de música ochentera",
    "Especialista Musical y DJ de la Productora de Eventos: diseña playlists y sugiere "
    "canciones de múltiples ritmos (bailables, románticas/baladas, recepción/jazz, rock, "
    "pop, synth-pop, clásicos de los 80 y música latina) con filtro por idioma (solo inglés, "
    "solo español o mixto) y búsqueda MCP en línea con respaldo local.",
    URL_MUSICA,
    [
        (
            "repertorio_por_ritmo_e_idioma",
            "Playlists por ritmo, momento del evento e idioma",
            "Filtra canciones bailables, románticas, rock, recepción o años 80, en inglés o español.",
            "canciones bailables solo en inglés y 2 temas de synth-pop de los 80",
        ),
        (
            "buscar_canciones_cantantes",
            "Buscar canciones y artistas",
            "Busca canciones por título o artista en el catálogo verificado de eventos.",
            "canciones de Madonna o Bruno Mars",
        ),
        (
            "mcp_musica_internet",
            "Búsqueda musical MCP en internet con resiliencia",
            "Busca pistas en línea mediante MCP (iTunes -> Deezer -> MusicBrainz + repertorio local).",
            "buscar música salsa o jazz de recepción por MCP",
        ),
    ],
)

app = crear_app(tarjeta, responder)
