"""Herramientas del Agente Musical y DJ de Eventos (Multigénero, Ritmos, Idiomas y MCP).

Conserva íntegro el catálogo clásico de los años 80 y lo amplía a todos los ritmos y momentos
de una Productora de Eventos (bailables, románticas, recepción/jazz, rock, pop, latino,
solo inglés o solo español), además de conexión MCP en cascada a 3 APIs musicales en internet.
"""

from __future__ import annotations

from langchain_core.tools import tool

from src.comun.mcp_clientes import consultar_musica_mcp

# Información de los artistas del catálogo.
ARTISTAS: dict[str, dict[str, str]] = {
    "Michael Jackson": {"pais": "Estados Unidos", "estilo": "pop / bailable", "idioma": "ingles", "actividad_80s": "1979-1989"},
    "Madonna": {"pais": "Estados Unidos", "estilo": "pop / bailable", "idioma": "ingles", "actividad_80s": "1982-1989"},
    "Prince": {"pais": "Estados Unidos", "estilo": "pop / funk", "idioma": "ingles", "actividad_80s": "1978-1989"},
    "The Police": {"pais": "Reino Unido", "estilo": "new wave / rock", "idioma": "ingles", "actividad_80s": "1977-1986"},
    "Duran Duran": {"pais": "Reino Unido", "estilo": "new wave / synth-pop", "idioma": "ingles", "actividad_80s": "1978-1989"},
    "Depeche Mode": {"pais": "Reino Unido", "estilo": "synth-pop", "idioma": "ingles", "actividad_80s": "1980-1989"},
    "U2": {"pais": "Irlanda", "estilo": "rock", "idioma": "ingles", "actividad_80s": "1976-1989"},
    "Queen": {"pais": "Reino Unido", "estilo": "rock", "idioma": "ingles", "actividad_80s": "1970-1989"},
    "Bon Jovi": {"pais": "Estados Unidos", "estilo": "hard rock", "idioma": "ingles", "actividad_80s": "1983-1989"},
    "Metallica": {"pais": "Estados Unidos", "estilo": "metal", "idioma": "ingles", "actividad_80s": "1981-1989"},
    "Los Prisioneros": {"pais": "Chile", "estilo": "rock en español / new wave", "idioma": "español", "actividad_80s": "1983-1989"},
    "Soda Stereo": {"pais": "Argentina", "estilo": "rock en español", "idioma": "español", "actividad_80s": "1982-1989"},
    "Bruno Mars": {"pais": "Estados Unidos", "estilo": "pop / funk / bailable", "idioma": "ingles", "actividad_80s": "2010-presente"},
    "Ed Sheeran": {"pais": "Reino Unido", "estilo": "baladas / romantica / pop", "idioma": "ingles", "actividad_80s": "2011-presente"},
    "Luis Miguel": {"pais": "México", "estilo": "romantica / boleros / pop latino", "idioma": "español", "actividad_80s": "1982-presente"},
    "Marc Anthony": {"pais": "Estados Unidos / Puerto Rico", "estilo": "salsa / bailable latino", "idioma": "español", "actividad_80s": "1991-presente"},
    "Frank Sinatra": {"pais": "Estados Unidos", "estilo": "jazz / recepcion / coctel", "idioma": "ingles", "actividad_80s": "1940-1995"},
    "Coldplay": {"pais": "Reino Unido", "estilo": "pop rock / alternativo", "idioma": "ingles", "actividad_80s": "1998-presente"},
}

# Catálogo ampliado de canciones para eventos (solo metadatos verificados, sin letras ni enlaces piratas).
CANCIONES: list[dict] = [
    # Pop (Inglés)
    {"titulo": "Billie Jean", "artista": "Michael Jackson", "año": 1982, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Thriller", "artista": "Michael Jackson", "año": 1982, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Beat It", "artista": "Michael Jackson", "año": 1982, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Like a Virgin", "artista": "Madonna", "año": 1984, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Material Girl", "artista": "Madonna", "año": 1984, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Purple Rain", "artista": "Prince", "año": 1984, "categoria": "pop", "ritmo": "romantica", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "When Doves Cry", "artista": "Prince", "año": 1984, "categoria": "pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    # Baladas / Románticas (Inglés y Español)
    {"titulo": "Crazy for You", "artista": "Madonna", "año": 1985, "categoria": "baladas", "ritmo": "romantica", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Human Nature", "artista": "Michael Jackson", "año": 1982, "categoria": "baladas", "ritmo": "romantica", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Who Wants to Live Forever", "artista": "Queen", "año": 1986, "categoria": "baladas", "ritmo": "romantica", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Trátame suavemente", "artista": "Soda Stereo", "año": 1985, "categoria": "baladas", "ritmo": "romantica", "idioma": "español", "pais": "Argentina"},
    {"titulo": "Perfect", "artista": "Ed Sheeran", "año": 2017, "categoria": "romantica", "ritmo": "romantica", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Thinking Out Loud", "artista": "Ed Sheeran", "año": 2014, "categoria": "romantica", "ritmo": "romantica", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "El Día Que Me Quieras", "artista": "Luis Miguel", "año": 1994, "categoria": "romantica", "ritmo": "romantica", "idioma": "español", "pais": "México"},
    {"titulo": "Hasta Que Me Olvides", "artista": "Luis Miguel", "año": 1993, "categoria": "romantica", "ritmo": "romantica", "idioma": "español", "pais": "México"},
    # Bailable / Fiesta (Inglés y Español)
    {"titulo": "Into the Groove", "artista": "Madonna", "año": 1985, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Wanna Be Startin' Somethin'", "artista": "Michael Jackson", "año": 1982, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "1999", "artista": "Prince", "año": 1982, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Uptown Funk", "artista": "Bruno Mars", "año": 2014, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "24K Magic", "artista": "Bruno Mars", "año": 2016, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "September", "artista": "Earth, Wind & Fire", "año": 1978, "categoria": "bailable", "ritmo": "bailable", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Vivir Mi Vida", "artista": "Marc Anthony", "año": 2013, "categoria": "bailable", "ritmo": "bailable", "idioma": "español", "pais": "Estados Unidos"},
    {"titulo": "Valió la Pena", "artista": "Marc Anthony", "año": 2004, "categoria": "bailable", "ritmo": "bailable", "idioma": "español", "pais": "Estados Unidos"},
    {"titulo": "La Vida Es Un Carnaval", "artista": "Celia Cruz", "año": 1998, "categoria": "bailable", "ritmo": "bailable", "idioma": "español", "pais": "Cuba"},
    {"titulo": "Suavemente", "artista": "Elvis Crespo", "año": 1998, "categoria": "bailable", "ritmo": "bailable", "idioma": "español", "pais": "Puerto Rico"},
    # New wave
    {"titulo": "Don't Stand So Close to Me", "artista": "The Police", "año": 1980, "categoria": "new wave", "ritmo": "rock", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Every Little Thing She Does Is Magic", "artista": "The Police", "año": 1981, "categoria": "new wave", "ritmo": "pop", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Hungry Like the Wolf", "artista": "Duran Duran", "año": 1982, "categoria": "new wave", "ritmo": "bailable", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Rio", "artista": "Duran Duran", "año": 1982, "categoria": "new wave", "ritmo": "bailable", "idioma": "ingles", "pais": "Reino Unido"},
    # Synth-pop
    {"titulo": "Just Can't Get Enough", "artista": "Depeche Mode", "año": 1981, "categoria": "synth-pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "People Are People", "artista": "Depeche Mode", "año": 1984, "categoria": "synth-pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Never Let Me Down Again", "artista": "Depeche Mode", "año": 1987, "categoria": "synth-pop", "ritmo": "bailable", "idioma": "ingles", "pais": "Reino Unido"},
    # Rock (Inglés)
    {"titulo": "With or Without You", "artista": "U2", "año": 1987, "categoria": "rock", "ritmo": "rock", "idioma": "ingles", "pais": "Irlanda"},
    {"titulo": "Sunday Bloody Sunday", "artista": "U2", "año": 1983, "categoria": "rock", "ritmo": "rock", "idioma": "ingles", "pais": "Irlanda"},
    {"titulo": "Radio Ga Ga", "artista": "Queen", "año": 1984, "categoria": "rock", "ritmo": "rock", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "I Want to Break Free", "artista": "Queen", "año": 1984, "categoria": "rock", "ritmo": "rock", "idioma": "ingles", "pais": "Reino Unido"},
    {"titulo": "Viva la Vida", "artista": "Coldplay", "año": 2008, "categoria": "rock", "ritmo": "rock", "idioma": "ingles", "pais": "Reino Unido"},
    # Hard rock y metal
    {"titulo": "Livin' on a Prayer", "artista": "Bon Jovi", "año": 1986, "categoria": "hard rock y metal", "ritmo": "rock", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "You Give Love a Bad Name", "artista": "Bon Jovi", "año": 1986, "categoria": "hard rock y metal", "ritmo": "rock", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "Master of Puppets", "artista": "Metallica", "año": 1986, "categoria": "hard rock y metal", "ritmo": "rock", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "One", "artista": "Metallica", "año": 1988, "categoria": "hard rock y metal", "ritmo": "rock", "idioma": "ingles", "pais": "Estados Unidos"},
    # Rock en español
    {"titulo": "La voz de los '80", "artista": "Los Prisioneros", "año": 1984, "categoria": "rock en español", "ritmo": "rock", "idioma": "español", "pais": "Chile"},
    {"titulo": "El baile de los que sobran", "artista": "Los Prisioneros", "año": 1986, "categoria": "rock en español", "ritmo": "rock", "idioma": "español", "pais": "Chile"},
    {"titulo": "Nada personal", "artista": "Soda Stereo", "año": 1985, "categoria": "rock en español", "ritmo": "rock", "idioma": "español", "pais": "Argentina"},
    {"titulo": "Persiana americana", "artista": "Soda Stereo", "año": 1986, "categoria": "rock en español", "ritmo": "rock", "idioma": "español", "pais": "Argentina"},
    {"titulo": "De Música Ligera", "artista": "Soda Stereo", "año": 1990, "categoria": "rock en español", "ritmo": "rock", "idioma": "español", "pais": "Argentina"},
    # Recepción / Cóctel / Jazz / Bossa Nova
    {"titulo": "Fly Me to the Moon", "artista": "Frank Sinatra", "año": 1964, "categoria": "recepcion", "ritmo": "recepcion", "idioma": "ingles", "pais": "Estados Unidos"},
    {"titulo": "The Girl from Ipanema", "artista": "Stan Getz & João Gilberto", "año": 1964, "categoria": "recepcion", "ritmo": "recepcion", "idioma": "ingles", "pais": "Brasil / EE.UU."},
    {"titulo": "What a Wonderful World", "artista": "Louis Armstrong", "año": 1967, "categoria": "recepcion", "ritmo": "recepcion", "idioma": "ingles", "pais": "Estados Unidos"},
]


def _normalizar(texto: str) -> str:
    return (texto or "").strip().lower()


@tool
def buscar_canciones(consulta: str) -> list[dict]:
    """Busca canciones por título o artista en el catálogo de la productora.

    consulta: texto a buscar (título o artista). Devuelve una lista de
    canciones con metadatos. Si no hay coincidencias, devuelve lista vacía.
    """
    clave = _normalizar(consulta)
    if not clave:
        return []
    resultados: list[dict] = []
    for cancion in CANCIONES:
        titulo = _normalizar(cancion["titulo"])
        artista = _normalizar(cancion["artista"])
        if clave in titulo or clave in artista or titulo in clave or artista in clave:
            resultados.append(dict(cancion))
    return resultados


@tool
def buscar_artista(nombre: str) -> dict:
    """Devuelve la ficha del artista y sus canciones del catálogo.

    nombre: nombre del artista. Si no está en el catálogo, devuelve un
    diccionario vacío.
    """
    clave = _normalizar(nombre)
    if not clave:
        return {}
    artista_encontrado = None
    for nombre_artista, datos in ARTISTAS.items():
        if clave in _normalizar(nombre_artista) or _normalizar(nombre_artista) in clave:
            artista_encontrado = (nombre_artista, datos)
            break
    if artista_encontrado is None:
        return {}
    nombre_artista, datos = artista_encontrado
    canciones = [dict(c) for c in CANCIONES if _normalizar(c["artista"]) == _normalizar(nombre_artista)]
    return {
        "nombre": nombre_artista,
        "pais": datos["pais"],
        "estilo": datos["estilo"],
        "actividad_80s": datos["actividad_80s"],
        "canciones": canciones,
    }


@tool
def listar_por_categoria(categoria: str, cantidad: int = 5) -> list[dict]:
    """Lista canciones de una categoría o ritmo, hasta la cantidad solicitada.

    categoria: categoría (pop, rock, new wave, synth-pop, baladas, romantica,
    hard rock y metal, bailable, rock en español, recepcion).
    cantidad: máximo de canciones a devolver.
    """
    cat = _normalizar(categoria)
    try:
        limite = int(cantidad)
    except (TypeError, ValueError):
        limite = 5
    if limite <= 0 or not cat:
        return []
    resultados: list[dict] = []
    for cancion in CANCIONES:
        if (
            _normalizar(cancion["categoria"]) == cat
            or _normalizar(cancion.get("ritmo", "")) == cat
            or cat in _normalizar(cancion["categoria"])
        ):
            resultados.append(dict(cancion))
            if len(resultados) >= limite:
                break
    return resultados


@tool
def filtrar_musica_evento(ritmo: str = "todos", idioma: str = "todos", cantidad: int = 5) -> list[dict]:
    """Filtra canciones para un evento según el ritmo/momento y el idioma deseado.

    ritmo: 'bailable', 'romantica', 'baladas', 'rock', 'pop', 'synth-pop', 'recepcion', '80s', 'todos'.
    idioma: 'ingles' (solo inglés), 'español' (solo español/latino) o 'todos' (mixto).
    cantidad: número de canciones a sugerir.
    """
    r = _normalizar(ritmo)
    i = _normalizar(idioma)
    if "ingles" in i or "inglés" in i:
        i = "ingles"
    elif "español" in i or "espanol" in i or "latino" in i:
        i = "español"
    else:
        i = "todos"

    try:
        limite = max(1, int(cantidad))
    except Exception:
        limite = 5

    resultados: list[dict] = []
    for c in CANCIONES:
        cat_c = _normalizar(c["categoria"])
        rit_c = _normalizar(c.get("ritmo", ""))
        idi_c = _normalizar(c.get("idioma", ""))
        es_80s = 1980 <= int(c.get("año", 0)) <= 1989

        cumple_idioma = i == "todos" or i == idi_c
        if not cumple_idioma:
            continue

        if r in ("todos", "todas", "cualquiera", ""):
            resultados.append(dict(c))
        elif r in ("80", "80s", "ochentera", "años 80") and es_80s:
            resultados.append(dict(c))
        elif r in ("romantica", "románticas", "romanticas", "balada", "baladas") and (
            rit_c == "romantica" or cat_c in ("baladas", "romantica")
        ):
            resultados.append(dict(c))
        elif r in ("bailable", "bailables", "fiesta", "bailar", "salsa") and (
            rit_c == "bailable" or cat_c == "bailable"
        ):
            resultados.append(dict(c))
        elif r in ("recepcion", "recepción", "coctel", "cóctel", "jazz", "bossa") and (
            rit_c == "recepcion" or cat_c == "recepcion"
        ):
            resultados.append(dict(c))
        elif r in cat_c or r in rit_c:
            resultados.append(dict(c))

        if len(resultados) >= limite:
            break

    return resultados


@tool
def sugerir_cancion(interes: str) -> list[dict]:
    """Sugiere canciones adecuadas al interés, ritmo o idioma solicitado por el cliente.

    interes: texto libre con el gusto o interés (ej. 'bailable en inglés', 'romántica para cena', 'synth-pop').
    """
    texto = _normalizar(interes)
    if not texto:
        return []

    # Si menciona un artista del catálogo, priorizar sus canciones.
    for nombre_artista in ARTISTAS:
        if _normalizar(nombre_artista) in texto:
            return [dict(c) for c in CANCIONES if _normalizar(c["artista"]) == _normalizar(nombre_artista)][:4]

    idioma = "todos"
    if "ingles" in texto or "inglés" in texto:
        idioma = "ingles"
    elif "español" in texto or "espanol" in texto or "latino" in texto or "salsa" in texto:
        idioma = "español"

    mapa_categoria = [
        ("synth", "synth-pop"),
        ("new wave", "new wave"),
        ("metal", "hard rock y metal"),
        ("hard rock", "hard rock y metal"),
        ("balada", "romantica"),
        ("romantica", "romantica"),
        ("romántica", "romantica"),
        ("recepcion", "recepcion"),
        ("recepción", "recepcion"),
        ("jazz", "recepcion"),
        ("coctel", "recepcion"),
        ("bailable", "bailable"),
        ("bailar", "bailable"),
        ("fiesta", "bailable"),
        ("salsa", "bailable"),
        ("rock en español", "rock en español"),
        ("rock", "rock"),
        ("pop", "pop"),
    ]

    ritmo_destino = "todos"
    for palabra, cat in mapa_categoria:
        if palabra in texto:
            ritmo_destino = cat
            break

    candidatos = filtrar_musica_evento.invoke(
        {"ritmo": ritmo_destino, "idioma": idioma, "cantidad": 4}
    )
    return candidatos[:3]


@tool
async def buscar_musica_internet_mcp(
    consulta: str,
    ritmo: str = "todos",
    idioma: str = "todos",
) -> str:
    """Consulta mediante protocolo MCP las 3 APIs gratuitas de música en internet (iTunes -> Deezer -> MusicBrainz + respaldo local).

    consulta: artista, género, ritmo o canción a buscar (ej. 'salsa bailable', 'Coldplay', 'jazz reception', 'simular_fallo').
    ritmo: 'bailable', 'romantica', 'rock', 'pop', 'recepcion', 'todos'.
    idioma: 'ingles', 'español' o 'todos'.
    """
    resultado = await consultar_musica_mcp(consulta=consulta, ritmo=ritmo, idioma=idioma)
    return str(resultado["respuesta"])
