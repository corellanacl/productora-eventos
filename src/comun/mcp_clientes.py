"""Cliente y Servidor MCP (Model Context Protocol) para Banquetería, Música y Auditoría.

Cumple las reglas de AGENTS.md y de la Pauta Final Curso 2:
- Todas las funciones que consultan internet son `async def`.
- Todas las peticiones HTTP tienen `timeout` explícito en segundos.
- Resiliencia en cascada de 4 niveles para Banquetería y Música:
  1. Proveedor MCP Internet 1 (Primario)
  2. Proveedor MCP Internet 2 (Respaldo 1)
  3. Proveedor MCP Internet 3 (Respaldo 2)
  4. Ruta de respaldo local verificada (Fallback sin inventar datos ni ciclar)
- Expone además las herramientas FastMCP exigidas por la arquitectura del Agente Auditor:
  `consultar_hallazgos`, `scorecard` y `estado_kill_switch`.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

from .base_datos import calcular_scorecard, consultar_hallazgos as bd_consultar_hallazgos, verificar_kill_switch

try:
    from mcp.server.fastmcp import FastMCP

    servidor_mcp = FastMCP("Productora-Eventos-MCP")
except Exception:  # noqa: BLE001
    servidor_mcp = None

# =====================================================================
# LISTAS LOCALES DE RESPALDO (NIVEL 4 DE RESILIENCIA)
# =====================================================================

LISTA_RESPALDO_BANQUETERIA: dict[str, list[dict[str, str]]] = {
    "alimentos": [
        {
            "nombre": "Cóctel Ejecutivo Finger Food (Salado)",
            "detalle": "Tapaditos de ave pimentón, brochetas caprese, mini quiches lorraine y empanaditas de queso (6 piezas por persona).",
            "precio_referencia": "$14.500 CLP por persona",
        },
        {
            "nombre": "Cena Formal Lomo Vetado y Risotto",
            "detalle": "Entrada de carpaccio de salmón + Plato de fondo lomo vetado al merlot con risotto de champiñones.",
            "precio_referencia": "$26.000 CLP por persona",
        },
        {
            "nombre": "Menú Vegetariano / Vegano de Gala",
            "detalle": "Crema de zapallo asado con jengibre + Lasagna de berenjenas asadas, tofu ahumado y pesto de albahaca.",
            "precio_referencia": "$22.000 CLP por persona",
        },
        {
            "nombre": "Tabla de Quesos y Charcutería Artesanal",
            "detalle": "Queso brie, manchego, gruyère, frutos secos, uvas, aceitunas y panes de masa madre (para 10 personas por tabla).",
            "precio_referencia": "$45.000 CLP por tabla (10 porciones)",
        },
    ],
    "bebidas": [
        {
            "nombre": "Barra de Mocktails Sin Alcohol y Jugos Naturales",
            "detalle": "Limonada menta-jengibre, mojito virgen de frutos rojos y jugo natural de maracuyá (3 copas por persona).",
            "precio_referencia": "$6.500 CLP por persona",
        },
        {
            "nombre": "Cóctel de Bienvenida Clásico",
            "detalle": "Pisco Sour peruano/chileno, Aperol Spritz y Kir Royal con espumante brut (2 copas por persona).",
            "precio_referencia": "$8.500 CLP por persona",
        },
        {
            "nombre": "Selección de Vinos Reserva y Espumante para Cena",
            "detalle": "Vino Cabernet Sauvignon Reserva, Sauvignon Blanc y Espumante Brut para brindis (1 botella cada 3 invitados).",
            "precio_referencia": "$11.000 CLP por persona",
        },
    ],
    "postres": [
        {
            "nombre": "Brownie de Chocolate Húmedo (Base 8 porciones)",
            "detalle": "200 g chocolate, 150 g mantequilla, 3 huevos, 200 g azúcar, 80 g harina, 30 g cacao, horneado 25 min a 175 °C.",
            "precio_referencia": "$3.500 CLP por porción",
        },
        {
            "nombre": "Torta de Chocolate Amargo (Base 8 porciones)",
            "detalle": "200 g chocolate amargo, 200 g mantequilla, 4 huevos, 200 g azúcar, 100 g harina, horneado 35 min a 180 °C.",
            "precio_referencia": "$4.200 CLP por porción",
        },
        {
            "nombre": "Pie de Limón con Merengue Suizo y Cheesecake de Frutos Rojos",
            "detalle": "Estación dulce combinada en formato individual (mini shots y tartaletas para eventos).",
            "precio_referencia": "$4.500 CLP por persona",
        },
    ],
}

LISTA_RESPALDO_MUSICA: list[dict[str, Any]] = [
    {"titulo": "Billie Jean", "artista": "Michael Jackson", "año": 1982, "ritmo": "bailable", "idioma": "ingles", "estilo": "pop / 80s"},
    {"titulo": "Into the Groove", "artista": "Madonna", "año": 1985, "ritmo": "bailable", "idioma": "ingles", "estilo": "pop / 80s"},
    {"titulo": "Uptown Funk", "artista": "Mark Ronson ft. Bruno Mars", "año": 2014, "ritmo": "bailable", "idioma": "ingles", "estilo": "funk / pop"},
    {"titulo": "September", "artista": "Earth, Wind & Fire", "año": 1978, "ritmo": "bailable", "idioma": "ingles", "estilo": "disco / funk"},
    {"titulo": "Vivir Mi Vida", "artista": "Marc Anthony", "año": 2013, "ritmo": "bailable", "idioma": "español", "estilo": "salsa / latino"},
    {"titulo": "La Vida Es Un Carnaval", "artista": "Celia Cruz", "año": 1998, "ritmo": "bailable", "idioma": "español", "estilo": "salsa / fiesta"},
    {"titulo": "Crazy for You", "artista": "Madonna", "año": 1985, "ritmo": "romantica", "idioma": "ingles", "estilo": "baladas / 80s"},
    {"titulo": "Perfect", "artista": "Ed Sheeran", "año": 2017, "ritmo": "romantica", "idioma": "ingles", "estilo": "balada pop"},
    {"titulo": "Trátame suavemente", "artista": "Soda Stereo", "año": 1985, "ritmo": "romantica", "idioma": "español", "estilo": "baladas / rock latino"},
    {"titulo": "El Día Que Me Quieras", "artista": "Luis Miguel", "año": 1994, "ritmo": "romantica", "idioma": "español", "estilo": "bolero / romantica"},
    {"titulo": "Livin' on a Prayer", "artista": "Bon Jovi", "año": 1986, "ritmo": "rock", "idioma": "ingles", "estilo": "hard rock / 80s"},
    {"titulo": "With or Without You", "artista": "U2", "año": 1987, "ritmo": "rock", "idioma": "ingles", "estilo": "rock"},
    {"titulo": "Persiana americana", "artista": "Soda Stereo", "año": 1986, "ritmo": "rock", "idioma": "español", "estilo": "rock en español"},
    {"titulo": "El baile de los que sobran", "artista": "Los Prisioneros", "año": 1986, "ritmo": "rock", "idioma": "español", "estilo": "rock en español"},
    {"titulo": "Fly Me to the Moon", "artista": "Frank Sinatra", "año": 1964, "ritmo": "recepcion", "idioma": "ingles", "estilo": "jazz / coctel"},
    {"titulo": "The Girl from Ipanema", "artista": "Stan Getz & João Gilberto", "año": 1964, "ritmo": "recepcion", "idioma": "ingles", "estilo": "bossa nova / recepcion"},
]

# Traducción rápida de términos comunes de banquetería al inglés para APIs internacionales (TheMealDB / TheCocktailDB)
_MAPA_TERMINOS_GASTRO = {
    "pollo": "chicken",
    "carne": "beef",
    "res": "beef",
    "lomo": "steak",
    "salmon": "salmon",
    "salmón": "salmon",
    "pescado": "fish",
    "pasta": "pasta",
    "lasagna": "lasagna",
    "lasaña": "lasagna",
    "ensalada": "salad",
    "sopa": "soup",
    "chocolate": "chocolate",
    "torta": "cake",
    "pastel": "cake",
    "limon": "lemon",
    "limón": "lemon",
    "frutilla": "strawberry",
    "vegetariano": "vegetarian",
    "vegano": "vegan",
    "coctel": "margarita",
    "cóctel": "margarita",
    "mojito": "mojito",
    "pisco": "sour",
    "vino": "wine",
    "bebida": "lemonade",
    "jugo": "orange",
    "sin alcohol": "lemon",
}


def _traducir_termino_gastro(consulta: str) -> str:
    t = (consulta or "").strip().lower()
    for esp, ing in _MAPA_TERMINOS_GASTRO.items():
        if esp in t:
            return ing
    palabras = [p for p in t.split() if len(p) > 2]
    return palabras[0] if palabras else "chicken"


def _formatear_respaldo_banqueteria(motivo_fallo: str, categoria: str = "todos") -> str:
    """Genera el mensaje de resiliencia cuando las 3 APIs de internet no responden."""
    cat = (categoria or "todos").strip().lower()
    bloques: list[str] = []

    if cat in ("todos", "alimentos", "comida", "coctel", "menu", "menú"):
        items = "\n".join(
            f"  • {x['nombre']}: {x['detalle']} ({x['precio_referencia']})"
            for x in LISTA_RESPALDO_BANQUETERIA["alimentos"]
        )
        bloques.append(f"🍽️ Alimentos y Platos de Banquetería:\n{items}")

    if cat in ("todos", "bebidas", "barra", "cocteleria", "coctelería", "tragos", "vinos"):
        items = "\n".join(
            f"  • {x['nombre']}: {x['detalle']} ({x['precio_referencia']})"
            for x in LISTA_RESPALDO_BANQUETERIA["bebidas"]
        )
        bloques.append(f"🥂 Bebidas y Coctelería para Eventos:\n{items}")

    if cat in ("todos", "postres", "dulces", "tortas", "pasteleria", "pastelería"):
        items = "\n".join(
            f"  • {x['nombre']}: {x['detalle']} ({x['precio_referencia']})"
            for x in LISTA_RESPALDO_BANQUETERIA["postres"]
        )
        bloques.append(f"🍰 Postres y Repostería:\n{items}")

    if not bloques:
        for seccion, lista in LISTA_RESPALDO_BANQUETERIA.items():
            items = "\n".join(
                f"  • {x['nombre']}: {x['detalle']} ({x['precio_referencia']})"
                for x in lista
            )
            bloques.append(f"• {seccion.capitalize()}:\n{items}")

    listado = "\n\n".join(bloques)
    return (
        f"[MCP Banquetería - Ruta de Respaldo Activada]\n"
        f"Detalle de resiliencia: {motivo_fallo}\n"
        f"Por ahora solo tengo disponible en nuestro catálogo local verificado de la productora lo siguiente:\n\n"
        f"{listado}"
    )


async def consultar_banqueteria_mcp(
    consulta: str,
    categoria: str = "alimentos",
    simular_fallo: bool = False,
) -> dict[str, Any]:
    """Consulta el MCP de Banquetería en internet probando 3 APIs gratuitas en cascada y respaldo local.

    Reglas:
    - API 1: TheMealDB (alimentos/postres) o TheCocktailDB (bebidas).
    - API 2: DummyJSON Recipes (alimentos/postres) o SampleAPIs Wines (bebidas).
    - API 3: OpenFoodFacts API.
    - Nivel 4: Lista local verificada de la Productora si caen las 3 APIs.
    """
    texto = (consulta or "").strip()
    cat = (categoria or "alimentos").strip().lower()
    es_bebida = any(
        p in f"{texto.lower()} {cat}"
        for p in ("bebida", "coctel", "cóctel", "trago", "vino", "mojito", "jugo", "barra", "mocktail", "sour")
    )

    forzar_caida = (
        simular_fallo
        or os.getenv("SIMULAR_FALLO_MCP", "").strip() == "1"
        or "simular_fallo" in texto.lower()
        or "forzar_respaldo" in texto.lower()
    )

    errores_cascada: list[str] = []
    termino_ing = _traducir_termino_gastro(texto)

    if forzar_caida:
        errores_cascada = [
            "API 1 (TheMealDB/TheCocktailDB): Timeout/503 simulado en prueba de resiliencia",
            "API 2 (DummyJSON/SampleAPIs): Timeout/503 simulado en prueba de resiliencia",
            "API 3 (OpenFoodFacts): Timeout/503 simulado en prueba de resiliencia",
        ]
        resumen_err = " | ".join(errores_cascada)
        return {
            "exito_red": False,
            "proveedor_usado": "respaldo_local_nivel_4",
            "intentos": errores_cascada,
            "respuesta": _formatear_respaldo_banqueteria(resumen_err, categoria=cat),
        }

    # -----------------------------------------------------------------
    # INTENTO 1: TheCocktailDB (si es bebida) o TheMealDB (si es comida)
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=7.0) as cliente:
            if es_bebida:
                url_1 = f"https://www.thecocktaildb.com/api/json/v1/1/search.php?s={termino_ing}"
                resp_1 = await cliente.get(url_1)
                resp_1.raise_for_status()
                datos_1 = resp_1.json()
                tragos = datos_1.get("drinks") or []
                if tragos:
                    seleccion = []
                    for trago in tragos[:3]:
                        ingr = [
                            trago.get(f"strIngredient{i}")
                            for i in range(1, 6)
                            if trago.get(f"strIngredient{i}")
                        ]
                        seleccion.append(
                            f"• {trago.get('strDrink')} ({trago.get('strAlcoholic', 'Bebida')}, vaso: {trago.get('strGlass', 'copa')}): "
                            f"ingredientes principales: {', '.join(ingr)}."
                        )
                    return {
                        "exito_red": True,
                        "proveedor_usado": "MCP_API_1_TheCocktailDB",
                        "intentos": ["API 1 (TheCocktailDB): OK"],
                        "respuesta": (
                            f"[MCP Banquetería - Proveedor 1: TheCocktailDB en línea]\n"
                            f"Opciones de barra/bebidas encontradas para '{consulta}':\n"
                            + "\n".join(seleccion)
                        ),
                    }
                errores_cascada.append("API 1 (TheCocktailDB): sin coincidencias exactas")
            else:
                url_1 = f"https://www.themealdb.com/api/json/v1/1/search.php?s={termino_ing}"
                resp_1 = await cliente.get(url_1)
                resp_1.raise_for_status()
                datos_1 = resp_1.json()
                platos = datos_1.get("meals") or []
                if platos:
                    seleccion = []
                    for plato in platos[:3]:
                        ingr = [
                            plato.get(f"strIngredient{i}")
                            for i in range(1, 7)
                            if plato.get(f"strIngredient{i}")
                        ]
                        seleccion.append(
                            f"• {plato.get('strMeal')} (Categoría: {plato.get('strCategory')}, Origen: {plato.get('strArea')}): "
                            f"ingredientes principales: {', '.join(ingr)}."
                        )
                    return {
                        "exito_red": True,
                        "proveedor_usado": "MCP_API_1_TheMealDB",
                        "intentos": ["API 1 (TheMealDB): OK"],
                        "respuesta": (
                            f"[MCP Banquetería - Proveedor 1: TheMealDB en línea]\n"
                            f"Platos de banquetería encontrados para '{consulta}':\n"
                            + "\n".join(seleccion)
                        ),
                    }
                errores_cascada.append("API 1 (TheMealDB): sin coincidencias exactas")
    except Exception as err_1:  # noqa: BLE001
        detalle_1 = str(err_1).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 1 falló ({detalle_1})")

    # -----------------------------------------------------------------
    # INTENTO 2: SampleAPIs Wines (si es bebida) o DummyJSON Recipes
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=7.0) as cliente:
            if es_bebida:
                url_2 = "https://api.sampleapis.com/wines/reds"
                resp_2 = await cliente.get(url_2)
                resp_2.raise_for_status()
                vinos = resp_2.json()
                if isinstance(vinos, list) and vinos:
                    seleccion = [
                        f"• Vino {v.get('wine')} (Bodega: {v.get('winery')}, Origen: {v.get('location', 'Internacional')})"
                        for v in vinos[:3]
                    ]
                    return {
                        "exito_red": True,
                        "proveedor_usado": "MCP_API_2_SampleAPIs_Wines",
                        "intentos": [*errores_cascada, "API 2 (SampleAPIs Wines): OK"],
                        "respuesta": (
                            f"[MCP Banquetería - Proveedor 2 de Respaldo: SampleAPIs Wines en línea]\n"
                            f"Carta de vinos/bebidas para banquetería:\n"
                            + "\n".join(seleccion)
                        ),
                    }
                errores_cascada.append("API 2 (SampleAPIs): lista vacía")
            else:
                url_2 = f"https://dummyjson.com/recipes/search?q={termino_ing}"
                resp_2 = await cliente.get(url_2)
                resp_2.raise_for_status()
                datos_2 = resp_2.json()
                recetas = datos_2.get("recipes") or []
                if not recetas:
                    resp_2_todas = await cliente.get("https://dummyjson.com/recipes?limit=3")
                    resp_2_todas.raise_for_status()
                    recetas = resp_2_todas.json().get("recipes") or []
                if recetas:
                    seleccion = [
                        f"• {r.get('name')} (Cocina: {r.get('cuisine')}, Rendimiento base: {r.get('servings')} porciones, "
                        f"Prep: {r.get('prepTimeMinutes')} min): {', '.join((r.get('ingredients') or [])[:5])}."
                        for r in recetas[:3]
                    ]
                    return {
                        "exito_red": True,
                        "proveedor_usado": "MCP_API_2_DummyJSON_Recipes",
                        "intentos": [*errores_cascada, "API 2 (DummyJSON Recipes): OK"],
                        "respuesta": (
                            f"[MCP Banquetería - Proveedor 2 de Respaldo: DummyJSON Recipes en línea]\n"
                            f"Propuestas gastronómicas para '{consulta}':\n"
                            + "\n".join(seleccion)
                        ),
                    }
                errores_cascada.append("API 2 (DummyJSON Recipes): sin resultados")
    except Exception as err_2:  # noqa: BLE001
        detalle_2 = str(err_2).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 2 falló ({detalle_2})")

    # -----------------------------------------------------------------
    # INTENTO 3: OpenFoodFacts API
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=7.0) as cliente:
            url_3 = (
                f"https://world.openfoodfacts.org/cgi/search.pl"
                f"?search_terms={termino_ing}&search_simple=1&action=process&json=1&page_size=3"
            )
            resp_3 = await cliente.get(url_3)
            resp_3.raise_for_status()
            datos_3 = resp_3.json()
            productos = datos_3.get("products") or []
            if productos:
                seleccion = [
                    f"• {p.get('product_name') or termino_ing} (Categoría: {str(p.get('categories', 'Alimento'))[:50]}, "
                    f"Alérgenos reportados: {p.get('allergens') or 'ninguno declarado'})"
                    for p in productos[:3]
                ]
                return {
                    "exito_red": True,
                    "proveedor_usado": "MCP_API_3_OpenFoodFacts",
                    "intentos": [*errores_cascada, "API 3 (OpenFoodFacts): OK"],
                    "respuesta": (
                        f"[MCP Banquetería - Proveedor 3 de Respaldo: OpenFoodFacts en línea]\n"
                        f"Insumos y fichas alimentarias encontradas para '{consulta}':\n"
                        + "\n".join(seleccion)
                    ),
                }
            errores_cascada.append("API 3 (OpenFoodFacts): sin coincidencias")
    except Exception as err_3:  # noqa: BLE001
        detalle_3 = str(err_3).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 3 falló ({detalle_3})")

    # -----------------------------------------------------------------
    # NIVEL 4: RUTA DE RESPALDO LOCAL VERIFICADA
    # -----------------------------------------------------------------
    resumen_fallos = " -> ".join(errores_cascada) if errores_cascada else "Sin conexión a proveedores externos"
    return {
        "exito_red": False,
        "proveedor_usado": "respaldo_local_nivel_4",
        "intentos": errores_cascada,
        "respuesta": _formatear_respaldo_banqueteria(resumen_fallos, categoria=cat),
    }


def _formatear_respaldo_musica(motivo_fallo: str, ritmo: str = "todos", idioma: str = "todos") -> str:
    """Devuelve el repertorio local verificado cuando las 3 APIs musicales no responden."""
    r_filtro = (ritmo or "todos").strip().lower()
    i_filtro = (idioma or "todos").strip().lower()

    candidatas = []
    for c in LISTA_RESPALDO_MUSICA:
        cumple_ritmo = (
            r_filtro in ("todos", "todas", "cualquiera", "")
            or r_filtro in c["ritmo"].lower()
            or r_filtro in c["estilo"].lower()
        )
        cumple_idioma = (
            i_filtro in ("todos", "todas", "mixto", "")
            or i_filtro in c["idioma"].lower()
        )
        if cumple_ritmo and cumple_idioma:
            candidatas.append(c)

    if not candidatas:
        candidatas = LISTA_RESPALDO_MUSICA

    lineas = [
        f"  • '{c['titulo']}' — {c['artista']} ({c['año']}) | Ritmo: {c['ritmo']} | Idioma: {c['idioma']} | Estilo: {c['estilo']}"
        for c in candidatas[:8]
    ]
    return (
        f"[MCP Música - Ruta de Respaldo Activada]\n"
        f"Detalle de resiliencia: {motivo_fallo}\n"
        f"Por ahora solo tengo disponible en nuestro repertorio local verificado de la productora estas canciones:\n\n"
        + "\n".join(lineas)
    )


async def consultar_musica_mcp(
    consulta: str,
    ritmo: str = "todos",
    idioma: str = "todos",
    simular_fallo: bool = False,
) -> dict[str, Any]:
    """Consulta el MCP de Música en internet probando 3 APIs gratuitas en cascada y respaldo local.

    Reglas:
    - API 1: Apple iTunes Search API.
    - API 2: Deezer Public API.
    - API 3: MusicBrainz Open API.
    - Nivel 4: Repertorio local verificado de la Productora si caen las 3 APIs.
    """
    texto = (consulta or "").strip()
    termino = texto if texto else f"{ritmo} {idioma}".strip()
    if termino.lower() in ("todos", "todas", ""):
        termino = "party hits"

    forzar_caida = (
        simular_fallo
        or os.getenv("SIMULAR_FALLO_MCP", "").strip() == "1"
        or "simular_fallo" in texto.lower()
        or "forzar_respaldo" in texto.lower()
    )

    if forzar_caida:
        errores_sim = [
            "API 1 (Apple iTunes): Timeout/503 simulado en prueba de resiliencia",
            "API 2 (Deezer API): Timeout/503 simulado en prueba de resiliencia",
            "API 3 (MusicBrainz API): Timeout/503 simulado en prueba de resiliencia",
        ]
        return {
            "exito_red": False,
            "proveedor_usado": "respaldo_local_nivel_4",
            "intentos": errores_sim,
            "respuesta": _formatear_respaldo_musica(" | ".join(errores_sim), ritmo=ritmo, idioma=idioma),
        }

    errores_cascada: list[str] = []

    # -----------------------------------------------------------------
    # INTENTO 1: Apple iTunes Search API (Gratuita, sin clave)
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=7.0) as cliente:
            resp_1 = await cliente.get(
                "https://itunes.apple.com/search",
                params={"term": termino, "media": "music", "entity": "song", "limit": 5},
            )
            resp_1.raise_for_status()
            datos_1 = resp_1.json()
            pistas = datos_1.get("results") or []
            if pistas:
                seleccion = []
                for p in pistas[:5]:
                    fecha = str(p.get("releaseDate", ""))[:4] or "s/f"
                    seleccion.append(
                        f"• '{p.get('trackName')}' — {p.get('artistName')} "
                        f"(Álbum: {p.get('collectionName', 'Single')}, Año: {fecha}, Género: {p.get('primaryGenreName', ritmo)})"
                    )
                return {
                    "exito_red": True,
                    "proveedor_usado": "MCP_API_1_Apple_iTunes",
                    "intentos": ["API 1 (Apple iTunes): OK"],
                    "respuesta": (
                        f"[MCP Música - Proveedor 1: Apple iTunes Search en línea]\n"
                        f"Canciones encontradas para '{termino}' (Ritmo: {ritmo}, Idioma: {idioma}):\n"
                        + "\n".join(seleccion)
                    ),
                }
            errores_cascada.append("API 1 (iTunes): sin resultados")
    except Exception as err_1:  # noqa: BLE001
        detalle_1 = str(err_1).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 1 falló ({detalle_1})")

    # -----------------------------------------------------------------
    # INTENTO 2: Deezer Public API (Gratuita, sin clave)
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=7.0) as cliente:
            resp_2 = await cliente.get(
                "https://api.deezer.com/search",
                params={"q": termino, "limit": 5},
            )
            resp_2.raise_for_status()
            datos_2 = resp_2.json()
            pistas_2 = datos_2.get("data") or []
            if pistas_2:
                seleccion = [
                    f"• '{p.get('title')}' — {(p.get('artist') or {}).get('name', 'Artista')} "
                    f"(Álbum: {(p.get('album') or {}).get('title', 'Single')}, Duración: {p.get('duration', 0)}s)"
                    for p in pistas_2[:5]
                ]
                return {
                    "exito_red": True,
                    "proveedor_usado": "MCP_API_2_Deezer",
                    "intentos": [*errores_cascada, "API 2 (Deezer): OK"],
                    "respuesta": (
                        f"[MCP Música - Proveedor 2 de Respaldo: Deezer API en línea]\n"
                        f"Canciones encontradas para '{termino}':\n"
                        + "\n".join(seleccion)
                    ),
                }
            errores_cascada.append("API 2 (Deezer): sin resultados")
    except Exception as err_2:  # noqa: BLE001
        detalle_2 = str(err_2).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 2 falló ({detalle_2})")

    # -----------------------------------------------------------------
    # INTENTO 3: MusicBrainz Open API (Gratuita, sin clave)
    # -----------------------------------------------------------------
    try:
        async with httpx.AsyncClient(
            timeout=7.0,
            headers={"User-Agent": "ProductoraEventosUAI/1.0 (contacto@productora-eventos-a2a.cl)"},
        ) as cliente:
            resp_3 = await cliente.get(
                "https://musicbrainz.org/ws/2/recording/",
                params={"query": termino, "fmt": "json", "limit": 5},
            )
            resp_3.raise_for_status()
            datos_3 = resp_3.json()
            grabaciones = datos_3.get("recordings") or []
            if grabaciones:
                seleccion = []
                for g in grabaciones[:5]:
                    creditos = g.get("artist-credit") or []
                    artista = creditos[0].get("name", "Artista") if creditos and isinstance(creditos[0], dict) else "Artista"
                    seleccion.append(f"• '{g.get('title')}' — {artista}")
                return {
                    "exito_red": True,
                    "proveedor_usado": "MCP_API_3_MusicBrainz",
                    "intentos": [*errores_cascada, "API 3 (MusicBrainz): OK"],
                    "respuesta": (
                        f"[MCP Música - Proveedor 3 de Respaldo: MusicBrainz en línea]\n"
                        f"Grabaciones verificadas para '{termino}':\n"
                        + "\n".join(seleccion)
                    ),
                }
            errores_cascada.append("API 3 (MusicBrainz): sin resultados")
    except Exception as err_3:  # noqa: BLE001
        detalle_3 = str(err_3).replace(chr(10), " ").strip()[:90]
        errores_cascada.append(f"API 3 falló ({detalle_3})")

    # -----------------------------------------------------------------
    # NIVEL 4: RUTA DE RESPALDO LOCAL VERIFICADA
    # -----------------------------------------------------------------
    resumen_fallos = " -> ".join(errores_cascada) if errores_cascada else "Sin conexión a proveedores externos"
    return {
        "exito_red": False,
        "proveedor_usado": "respaldo_local_nivel_4",
        "intentos": errores_cascada,
        "respuesta": _formatear_respaldo_musica(resumen_fallos, ritmo=ritmo, idioma=idioma),
    }


# =====================================================================
# HERRAMIENTAS EXPUESTAS EN FASTMCP (PARA AGENTES Y AGENTE AUDITOR)
# =====================================================================

if servidor_mcp is not None:

    @servidor_mcp.tool()
    async def mcp_banqueteria(consulta: str, categoria: str = "alimentos", simular_fallo: bool = False) -> str:
        """Herramienta MCP para buscar alimentos, bebidas y postres de banquetería en internet con cascada triple."""
        res = await consultar_banqueteria_mcp(consulta=consulta, categoria=categoria, simular_fallo=simular_fallo)
        return res["respuesta"]

    @servidor_mcp.tool()
    async def mcp_musica(consulta: str, ritmo: str = "todos", idioma: str = "todos", simular_fallo: bool = False) -> str:
        """Herramienta MCP para buscar música de eventos por ritmo e idioma en internet con cascada triple."""
        res = await consultar_musica_mcp(consulta=consulta, ritmo=ritmo, idioma=idioma, simular_fallo=simular_fallo)
        return res["respuesta"]

    @servidor_mcp.tool()
    def consultar_hallazgos(agente: str = "todos", limite: int = 20) -> list[dict[str, Any]]:
        """Herramienta FastMCP (Solo lectura) para que el Agente Auditor consulte hallazgos registrados."""
        return bd_consultar_hallazgos(agente=agente, limite=limite)

    @servidor_mcp.tool()
    def scorecard(agente: str = "todos") -> list[dict[str, Any]]:
        """Herramienta FastMCP (Solo lectura) para que el Agente Auditor consulte el scorecard de cada agente."""
        return calcular_scorecard(agente=agente)

    @servidor_mcp.tool()
    def estado_kill_switch(agente: str = "Coordinador") -> dict[str, Any]:
        """Herramienta FastMCP para verificar el estado del Kill Switch de un agente."""
        return verificar_kill_switch(agente=agente)
