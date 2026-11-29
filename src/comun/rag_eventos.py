"""Motores de RAG Documental (+0,5 pts) y GraphRAG (+1,0 pt) para la Productora de Eventos.

1. RAG Documental:
   - Carga los documentos oficiales `.md` de `datos/documentos_productora/`.
   - Divide cada documento en fragmentos (chunks) por sección.
   - Recupera los fragmentos más relevantes según la pregunta del usuario, devolviendo
     los fragmentos textuales, el documento fuente y su puntaje de relevancia.

2. GraphRAG:
   - Modela y carga un grafo de conocimiento con nodos y relaciones dirigidas que conectan:
     Tipos de Evento <-> Salones <-> Equipamiento Técnico <-> Banquetería/Postres <-> Música <-> Restricciones/Clima.
   - Ejecuta búsqueda y recorrido de relaciones (BFS / caminos conectados) y devuelve
     el recorrido explícito de nodos y relaciones para sustentar la respuesta del agente.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_RAIZ_PROYECTO = Path(__file__).resolve().parent.parent.parent
_CARPETA_DOCS = _RAIZ_PROYECTO / "datos" / "documentos_productora"

# =====================================================================
# 1. MOTOR DE RAG DOCUMENTAL (+0,5 PUNTOS PAUTA)
# =====================================================================

_STOPWORDS_ES = {
    "de", "la", "el", "en", "y", "a", "los", "del", "se", "las", "por", "un",
    "para", "con", "no", "una", "su", "al", "lo", "como", "mas", "más", "pero",
    "sus", "le", "ya", "o", "este", "si", "sí", "porque", "esta", "entre",
    "cuando", "muy", "sin", "sobre", "tambien", "también", "me", "hasta", "hay",
    "donde", "quien", "desde", "todo", "nos", "durante", "todos", "uno", "les",
    "ni", "contra", "otros", "ese", "eso", "ante", "ellos", "e", "esto", "mi",
    "antes", "algunos", "que", "qué", "cual", "cuál", "cuales", "cuáles", "cuanto",
    "cuánto", "cuantos", "cuántos", "es", "son", "tiene", "tienen", "pasa",
}


def _tokenizar(texto: str) -> list[str]:
    limpio = (texto or "").lower()
    reemplazos = str.maketrans("áéíóúü", "aeiouu")
    limpio = limpio.translate(reemplazos)
    palabras = re.findall(r"[a-z0-9]{3,}", limpio)
    return [p for p in palabras if p not in _STOPWORDS_ES]


def cargar_fragmentos_documentales() -> list[dict[str, Any]]:
    """Lee los archivos .md de `datos/documentos_productora/` y los divide en fragmentos con su fuente."""
    fragmentos: list[dict[str, Any]] = []
    if not _CARPETA_DOCS.exists():
        return fragmentos

    for archivo in sorted(_CARPETA_DOCS.glob("*.md")):
        contenido = archivo.read_text(encoding="utf-8")
        secciones = re.split(r"\n(?=##\s+)", contenido)
        for idx, seccion in enumerate(secciones, start=1):
            texto_sec = seccion.strip()
            if not texto_sec:
                continue
            primera_linea = texto_sec.splitlines()[0].lstrip("#").strip()
            fragmentos.append(
                {
                    "id_fragmento": f"{archivo.stem}#sec-{idx}",
                    "fuente": archivo.name,
                    "titulo_seccion": primera_linea,
                    "contenido": texto_sec,
                    "tokens": set(_tokenizar(texto_sec)),
                }
            )
    return fragmentos


def recuperar_documentos_rag(pregunta: str, top_k: int = 3) -> dict[str, Any]:
    """Recupera los fragmentos documentales más relevantes y sus fuentes para respaldar la respuesta."""
    fragmentos = cargar_fragmentos_documentales()
    if not fragmentos:
        return {
            "pregunta": pregunta,
            "fragmentos": [],
            "fuentes": [],
            "texto_formateado": "No se encontraron documentos cargados en datos/documentos_productora/.",
        }

    tokens_pregunta = set(_tokenizar(pregunta))
    puntuados: list[tuple[float, dict[str, Any]]] = []

    for frag in fragmentos:
        interseccion = tokens_pregunta.intersection(frag["tokens"])
        puntaje = float(len(interseccion))
        # Bonificación si palabras clave están en el título de la sección
        tokens_titulo = set(_tokenizar(frag["titulo_seccion"]))
        puntaje += 1.5 * len(tokens_pregunta.intersection(tokens_titulo))
        puntuados.append((puntaje, frag))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    mejores = [f for p, f in puntuados[:top_k] if p > 0]
    if not mejores:
        mejores = [f for _, f in puntuados[:2]]

    fuentes_unicas = []
    bloques_texto = []
    lista_salida = []

    for frag in mejores:
        if frag["fuente"] not in fuentes_unicas:
            fuentes_unicas.append(frag["fuente"])
        lista_salida.append(
            {
                "id_fragmento": frag["id_fragmento"],
                "fuente": frag["fuente"],
                "titulo_seccion": frag["titulo_seccion"],
                "contenido": frag["contenido"],
            }
        )
        bloques_texto.append(
            f"📄 [Fuente: {frag['fuente']} | Fragmento: {frag['id_fragmento']} — {frag['titulo_seccion']}]\n"
            f"{frag['contenido']}"
        )

    texto_final = (
        f"[RAG Documental - Fragmentos Recuperados para: '{pregunta}']\n"
        f"Fuentes utilizadas: {', '.join(fuentes_unicas)}\n\n"
        + "\n\n---\n\n".join(bloques_texto)
    )
    return {
        "pregunta": pregunta,
        "fragmentos": lista_salida,
        "fuentes": fuentes_unicas,
        "texto_formateado": texto_final,
    }


# =====================================================================
# 2. MOTOR DE GRAPHRAG (+1,0 PUNTO PAUTA)
# =====================================================================

# Grafo de conocimiento de la Productora de Eventos: Nodos y Relaciones dirigidas
NODOS_GRAFO: dict[str, dict[str, str]] = {
    # Tipos de Evento
    "evt_gala_corporativa": {
        "tipo": "TipoEvento",
        "nombre": "Gala Corporativa / Aniversario Empresa",
        "atributos": "Aforo típico 60 a 200 personas, formal, requiere proyección, audio discursos y cena o cóctel premium.",
    },
    "evt_matrimonio": {
        "tipo": "TipoEvento",
        "nombre": "Matrimonio / Boda Civil",
        "atributos": "Aforo típico 80 a 180 personas, recepción romántica, cena formal, torta de novios y fiesta bailable.",
    },
    "evt_fiesta_tematica": {
        "tipo": "TipoEvento",
        "nombre": "Fiesta de Cumpleaños / Fiesta Ochentera o Bailable",
        "atributos": "Aforo típico 30 a 150 personas, pista de baile LED, cóctel finger food, barra de coctelería y DJ.",
    },
    "evt_lanzamiento_ejecutivo": {
        "tipo": "TipoEvento",
        "nombre": "Lanzamiento de Producto / Workshop Ejecutivo",
        "atributos": "Aforo típico 20 a 60 personas, formato boutique, pantalla 4K, coffee/cóctel y música lounge.",
    },
    # Salones
    "sal_gran_imperial": {
        "tipo": "Salon",
        "nombre": "Salón Gran Imperial (Cerrado Climatizado, máx. 200 personas, $850.000 CLP)",
        "atributos": "Climatización invierno/verano, escenario, aislamiento acústico hasta 95 dB hasta las 04:00 AM.",
    },
    "sal_terraza_jardin": {
        "tipo": "Salon",
        "nombre": "Terraza Jardín Botánico (Aire Libre, máx. 150 personas, $680.000 CLP)",
        "atributos": "Jardines y pérgola, ideal primavera/verano; en invierno/lluvia requiere Carpa Climatizada (+$220.000 CLP).",
    },
    "sal_lounge_ejecutivo": {
        "tipo": "Salon",
        "nombre": "Club Lounge Ejecutivo (Boutique Cerrado, máx. 60 personas, $420.000 CLP)",
        "atributos": "Pantalla 4K 98 pulgadas, audio Bose, barra integrada para eventos corporativos o íntimos.",
    },
    # Equipamiento Técnico y Clima
    "eq_line_array_led": {
        "tipo": "Equipamiento",
        "nombre": "Sistema Line Array + Iluminación Robótica LED + Proyección ($250.000 CLP)",
        "atributos": "Cobertura acústica uniforme para discursos, bandas o DJ de fiesta.",
    },
    "eq_carpa_climatizada": {
        "tipo": "Equipamiento",
        "nombre": "Carpa Estructural Climatizada Impermeable (+$220.000 CLP)",
        "atributos": "Obligatoria cuando se usa Terraza Jardín Botánico en temporada de invierno o pronóstico de lluvia.",
    },
    # Banquetería y Restricciones Alimentarias
    "banq_cena_formal": {
        "tipo": "Banqueteria",
        "nombre": "Cena Formal Lomo Vetado y Risotto ($26.000 CLP/persona) + Maridaje Vinos ($11.000 CLP/persona)",
        "atributos": "Servicio a la mesa con 1 garzón cada 15 invitados + mesa de postres (Torta de chocolate / Cheesecake).",
    },
    "banq_coctel_finger": {
        "tipo": "Banqueteria",
        "nombre": "Cóctel Finger Food ($14.500 CLP/persona) + Brownies/Pie de Limón + Barra Mocktails ($6.500 CLP/persona)",
        "atributos": "Formato dinámico de pie con bocados salados, estación dulce escalada en base 8 porciones y bebidas sin alcohol.",
    },
    "banq_linea_alergenos": {
        "tipo": "ProtocoloAlimentario",
        "nombre": "Estación Separada Sin Gluten / Sin Lactosa / Vegana ($22.000 CLP/persona)",
        "atributos": "Usa premezcla sin gluten, leche vegetal/crema de coco y sustituto de linaza o aceite de coco sin contaminación cruzada.",
    },
    # Ambientación Musical
    "mus_recepcion_jazz": {
        "tipo": "Musica",
        "nombre": "Playlist Recepción Jazz & Bossa Nova (Frank Sinatra, Stan Getz)",
        "atributos": "Volumen moderado (65 dB) ideal para bienvenida, networking y cóctel.",
    },
    "mus_cena_romantica": {
        "tipo": "Musica",
        "nombre": "Playlist Cena Romántica / Baladas Inglés y Español (Ed Sheeran, Luis Miguel, Madonna, Soda Stereo)",
        "atributos": "Acompañamiento cálido durante la cena principal o brindis.",
    },
    "mus_fiesta_bailable": {
        "tipo": "Musica",
        "nombre": "Playlist Fiesta Bailable Multigénero y Clásicos 80s (Michael Jackson, Bruno Mars, Marc Anthony, Depeche Mode)",
        "atributos": "Alta energía para pista de baile en inglés y español (pop, synth-pop, salsa, rock).",
    },
}

# Aristas del grafo: (nodo_origen, relacion, nodo_destino)
RELACIONES_GRAFO: list[tuple[str, str, str]] = [
    # Gala Corporativa
    ("evt_gala_corporativa", "SE_REALIZA_OPTIMAMENTE_EN", "sal_gran_imperial"),
    ("evt_gala_corporativa", "REQUIERE_PRODUCCION_TECNICA", "eq_line_array_led"),
    ("evt_gala_corporativa", "RECOMIENDA_GASTRONOMIA", "banq_cena_formal"),
    ("evt_gala_corporativa", "INICIA_AMBIENTACION_CON", "mus_recepcion_jazz"),
    ("evt_gala_corporativa", "CIERRA_FIESTA_CON", "mus_fiesta_bailable"),
    # Matrimonio
    ("evt_matrimonio", "SE_REALIZA_EN_INTERIOR", "sal_gran_imperial"),
    ("evt_matrimonio", "SE_REALIZA_AL_AIRE_LIBRE_EN", "sal_terraza_jardin"),
    ("sal_terraza_jardin", "SI_ES_INVIERNO_O_LLUVIA_EXIGE", "eq_carpa_climatizada"),
    ("evt_matrimonio", "REQUIERE_PRODUCCION_TECNICA", "eq_line_array_led"),
    ("evt_matrimonio", "RECOMIENDA_GASTRONOMIA", "banq_cena_formal"),
    ("evt_matrimonio", "AMBIENTA_CENA_CON", "mus_cena_romantica"),
    ("evt_matrimonio", "ACTIVA_PISTA_BAILE_CON", "mus_fiesta_bailable"),
    # Fiesta Temática / Cumpleaños
    ("evt_fiesta_tematica", "SE_REALIZA_AL_AIRE_LIBRE_EN", "sal_terraza_jardin"),
    ("evt_fiesta_tematica", "SE_REALIZA_EN_INTERIOR", "sal_gran_imperial"),
    ("evt_fiesta_tematica", "REQUIERE_PRODUCCION_TECNICA", "eq_line_array_led"),
    ("evt_fiesta_tematica", "RECOMIENDA_GASTRONOMIA", "banq_coctel_finger"),
    ("evt_fiesta_tematica", "ACTIVA_PISTA_BAILE_CON", "mus_fiesta_bailable"),
    # Lanzamiento Ejecutivo
    ("evt_lanzamiento_ejecutivo", "SE_REALIZA_OPTIMAMENTE_EN", "sal_lounge_ejecutivo"),
    ("evt_lanzamiento_ejecutivo", "RECOMIENDA_GASTRONOMIA", "banq_coctel_finger"),
    ("evt_lanzamiento_ejecutivo", "INICIA_AMBIENTACION_CON", "mus_recepcion_jazz"),
    # Conexiones de Alérgenos (Celíacos, Sin Lactosa, Veganos)
    ("banq_cena_formal", "SI_HAY_INVITADOS_ALERGENOS_CONECTA_CON", "banq_linea_alergenos"),
    ("banq_coctel_finger", "SI_HAY_INVITADOS_ALERGENOS_CONECTA_CON", "banq_linea_alergenos"),
]


def _detectar_nodos_semilla(pregunta: str) -> list[str]:
    """Identifica los nodos de partida en el grafo según las entidades mencionadas en la consulta."""
    t = (pregunta or "").lower()
    semillas: list[str] = []

    if any(p in t for p in ("gala", "corporativ", "empresa", "aniversario")):
        semillas.append("evt_gala_corporativa")
    if any(p in t for p in ("matrimonio", "boda", "novios", "casamiento")):
        semillas.append("evt_matrimonio")
    if any(p in t for p in ("fiesta", "cumpleaños", "cumpleanos", "ochenter", "80", "bailable")):
        semillas.append("evt_fiesta_tematica")
    if any(p in t for p in ("lanzamiento", "ejecutivo", "workshop", "taller", "pequeño", "boutique")):
        semillas.append("evt_lanzamiento_ejecutivo")
    if any(p in t for p in ("aire libre", "terraza", "jardin", "jardín", "lluvia", "invierno")):
        if "sal_terraza_jardin" not in semillas:
            semillas.append("sal_terraza_jardin")
    if any(p in t for p in ("celiac", "celíac", "gluten", "lactosa", "vegan", "alerg", "alérg")):
        if "banq_linea_alergenos" not in semillas:
            semillas.append("banq_linea_alergenos")

    if not semillas:
        semillas = ["evt_gala_corporativa", "evt_matrimonio"]
    return semillas


def consultar_grafo_graphrag(pregunta: str) -> dict[str, Any]:
    """Recorre el grafo de relaciones de la Productora y devuelve el camino de nodos y aristas recuperado."""
    semillas = _detectar_nodos_semilla(pregunta)
    recorridos: list[str] = []
    nodos_visitados: dict[str, dict[str, str]] = {}

    for id_semilla in semillas:
        if id_semilla in NODOS_GRAFO:
            nodos_visitados[id_semilla] = NODOS_GRAFO[id_semilla]

        # Nivel 1 de relaciones salientes
        for origen, relacion, destino in RELACIONES_GRAFO:
            if origen == id_semilla or destino == id_semilla:
                n_orig = NODOS_GRAFO[origen]["nombre"]
                n_dest = NODOS_GRAFO[destino]["nombre"]
                paso_1 = f"[{n_orig}] --({relacion})--> [{n_dest}]"
                if paso_1 not in recorridos:
                    recorridos.append(paso_1)
                nodos_visitados[origen] = NODOS_GRAFO[origen]
                nodos_visitados[destino] = NODOS_GRAFO[destino]

                # Nivel 2 de relaciones encadenadas (2 saltos en el grafo)
                for orig_2, rel_2, dest_2 in RELACIONES_GRAFO:
                    if orig_2 == destino:
                        n_dest_2 = NODOS_GRAFO[dest_2]["nombre"]
                        paso_2 = f"[{n_orig}] --({relacion})--> [{n_dest}] --({rel_2})--> [{n_dest_2}]"
                        if paso_2 not in recorridos:
                            recorridos.append(paso_2)
                        nodos_visitados[dest_2] = NODOS_GRAFO[dest_2]

    resumen_nodos = [
        f"• ({datos['tipo']}) {datos['nombre']}: {datos['atributos']}"
        for datos in nodos_visitados.values()
    ]

    texto_respuesta = (
        f"[GraphRAG - Recorrido del Grafo de Conocimiento de la Productora]\n"
        f"Pregunta analizada: '{pregunta}'\n"
        f"Nodos semilla conectados: {', '.join(semillas)}\n\n"
        f"🔗 Recorrido de Relaciones Recuperado ({len(recorridos)} conexiones):\n"
        + "\n".join(f"  {i}. {r}" for i, r in enumerate(recorridos, start=1))
        + "\n\n📌 Detalle de Nodos Conectados para Sustentar la Recomendación:\n"
        + "\n".join(resumen_nodos)
    )

    return {
        "pregunta": pregunta,
        "nodos_semilla": semillas,
        "recorrido_relaciones": recorridos,
        "nodos_conectados": list(nodos_visitados.values()),
        "texto_formateado": texto_respuesta,
    }
