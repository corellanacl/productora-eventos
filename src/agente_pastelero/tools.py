"""Herramientas del Agente de Banquetería y Pastelería (Alimentos, Postres, Bebidas y MCP)."""

from __future__ import annotations

from langchain_core.tools import tool

from src.comun.mcp_clientes import consultar_banqueteria_mcp

RECETAS: dict[str, dict[str, str]] = {
    "torta de chocolate": {
        "categoria": "chocolate, tortas, horno",
        "ingredientes": (
            "200 g de chocolate amargo, 200 g de mantequilla, 4 huevos, "
            "200 g de azúcar, 100 g de harina, 1 cucharadita de polvo de hornear."
        ),
        "tiempo": "Preparación 20 min, horneado 35 min a 180 °C.",
        "tecnica": (
            "Derretir el chocolate con la mantequilla a baño maría. Batir huevos "
            "con azúcar hasta blanquear, incorporar el chocolate, luego la harina "
            "tamizada. Hornear en molde enmantequillado."
        ),
    },
    "brownie": {
        "categoria": "chocolate, pastelitos, horno",
        "ingredientes": (
            "200 g de chocolate, 150 g de mantequilla, 3 huevos, 200 g de azúcar, "
            "80 g de harina, 30 g de cacao, 1 pizca de sal."
        ),
        "tiempo": "Preparación 15 min, horneado 25 min a 175 °C.",
        "tecnica": (
            "Derretir chocolate y mantequilla. Mezclar con huevos y azúcar sin "
            "batir en exceso, agregar harina, cacao y sal. Hornear hasta que el "
            "centro esté apenas cuajado para que quede húmedo."
        ),
    },
    "mousse de chocolate": {
        "categoria": "chocolate, postres frios, sin horno",
        "ingredientes": (
            "200 g de chocolate, 3 huevos, 50 g de azúcar, 200 ml de crema de leche."
        ),
        "tiempo": "Preparación 20 min, refrigeración 4 horas.",
        "tecnica": (
            "Derretir el chocolate. Separar claras y yemas: mezclar yemas con el "
            "chocolate, batir claras a nieve con azúcar e incorporar, luego la crema "
            "batida. Refrigerar hasta cuajar."
        ),
    },
    "volcan de chocolate": {
        "categoria": "chocolate, postres calientes, horno, coulant",
        "ingredientes": (
            "150 g de chocolate semiamargo, 150 g de mantequilla, 3 huevos, "
            "3 yemas, 80 g de azúcar flor, 50 g de harina."
        ),
        "tiempo": "Preparación 15 min, horneado 10 a 12 min a 200 °C.",
        "tecnica": (
            "Fundir chocolate y mantequilla. Batir huevos, yemas y azúcar, unir "
            "con el chocolate e integrar la harina. Verter en ramequines enmantequillados "
            "y espolvoreados con cacao. Hornear hasta que los bordes estén firmes y el centro líquido."
        ),
    },
    "trufas de chocolate": {
        "categoria": "chocolate, bombones, sin horno, facil",
        "ingredientes": (
            "250 g de chocolate amargo picado, 150 ml de crema de leche espesa, "
            "20 g de mantequilla, 40 g de cacao amargo en polvo para rebozar."
        ),
        "tiempo": "Preparación 15 min, refrigeración 2 horas.",
        "tecnica": (
            "Calentar la crema hasta casi hervir y volcar sobre el chocolate picado "
            "y la mantequilla. Reposar 2 minutos y emulsionar hasta lograr una ganache "
            "lisa. Refrigerar 2 horas, formar bolitas y pasar por cacao en polvo."
        ),
    },
    "cupcake de vainilla": {
        "categoria": "vainilla, pastelitos, horno, decoracion",
        "ingredientes": (
            "125 g de mantequilla, 125 g de azúcar, 2 huevos, 125 g de harina, "
            "1 cucharadita de polvo de hornear, 1 cucharadita de esencia de vainilla, "
            "60 ml de leche."
        ),
        "tiempo": "Preparación 15 min, horneado 18 min a 180 °C.",
        "tecnica": (
            "Batir mantequilla con azúcar, agregar huevos de a uno, luego los secos "
            "alternando con la leche. Rellenar moldes hasta 2/3 y hornear."
        ),
    },
    "galletas de mantequilla": {
        "categoria": "galletas, masas dulces, horno, mantequilla",
        "ingredientes": (
            "250 g de mantequilla, 125 g de azúcar glas, 1 huevo, 350 g de harina, "
            "1 cucharadita de esencia de vainilla."
        ),
        "tiempo": "Preparación 20 min, refrigerado 30 min, horneado 12 min a 170 °C.",
        "tecnica": (
            "Batir mantequilla con azúcar glas, agregar huevo y vainilla, incorporar "
            "harina. Formar un cilindro, refrigerar, cortar en rodajas y hornear "
            "hasta los bordes dorados."
        ),
    },
    "galletas con chips de chocolate": {
        "categoria": "galletas, chocolate, masas dulces, horno",
        "ingredientes": (
            "150 g de mantequilla pomada, 100 g de azúcar rubia, 80 g de azúcar blanca, "
            "1 huevo, 1 cucharadita de vainilla, 250 g de harina, 1/2 cucharadita de bicarbonato, "
            "180 g de chips de chocolate."
        ),
        "tiempo": "Preparación 15 min, refrigerado 20 min, horneado 12 min a 180 °C.",
        "tecnica": (
            "Cremar la mantequilla con los dos azúcares, añadir el huevo y la vainilla. "
            "Incorporar harina y bicarbonato sin sobrebatir y sumar los chips de chocolate. "
            "Formar bolitas, enfriar y hornear dejando espacio entre cada galleta."
        ),
    },
    "crema pastelera": {
        "categoria": "cremas, rellenos, vainilla, bases de pasteleria",
        "ingredientes": (
            "500 ml de leche, 4 yemas, 100 g de azúcar, 40 g de maicena, "
            "1 vaina de vainilla."
        ),
        "tiempo": "Preparación 15 min, cocción 10 min.",
        "tecnica": (
            "Hervir la leche con vainilla. Mezclar yemas, azúcar y maicena; verter "
            "la leche caliente, cocinar revolviendo hasta espesar. Enfriar con film "
            "en contacto."
        ),
    },
    "pie de limon": {
        "categoria": "frutas, citricos, limon, tartas, merengue, horno",
        "ingredientes": (
            "Base: 200 g de galletas de vainilla molidas y 100 g de mantequilla derretida. "
            "Relleno: 400 g de leche condensada, 4 yemas, 120 ml de jugo de limón fresco. "
            "Cobertura: 4 claras y 160 g de azúcar para el merengue."
        ),
        "tiempo": "Preparación 25 min, horneado 15 min a 175 °C, enfriado 2 horas.",
        "tecnica": (
            "Mezclar galleta molida con mantequilla, forrar el molde y hornear 8 min. "
            "Unir leche condensada con jugo de limón y yemas, verter sobre la base y "
            "hornear 10 min más. Cubrir con merengue suizo batido a picos firmes y dorar."
        ),
    },
    "cheesecake de frutos rojos": {
        "categoria": "queso crema, frutas, frutos rojos, tortas, postres frios",
        "ingredientes": (
            "Base: 200 g de galletas dulces y 90 g de mantequilla. "
            "Relleno: 500 g de queso crema, 150 g de azúcar flor, 250 ml de crema para batir, "
            "10 g de gelatina sin sabor hidratada en 50 ml de agua. "
            "Cobertura: 250 g de frutos rojos (frambuesas, arándanos y frutillas) con 80 g de azúcar."
        ),
        "tiempo": "Preparación 30 min, refrigeración 4 horas.",
        "tecnica": (
            "Compactar las galletas con mantequilla en la base del molde. Batir queso crema "
            "con azúcar flor, incorporar la gelatina disuelta tibia y luego la crema semibatida "
            "con movimientos envolventes. Refrigerar 4 horas y cubrir con compota fría de frutos rojos."
        ),
    },
    "tiramisu": {
        "categoria": "cafe, queso mascarpone, postres frios, sin horno, italiano",
        "ingredientes": (
            "400 g de queso mascarpone, 4 huevos, 100 g de azúcar, 250 ml de café espresso frío, "
            "200 g de galletas champañeras (savoiardi), 30 g de cacao amargo en polvo."
        ),
        "tiempo": "Preparación 25 min, refrigeración 6 horas.",
        "tecnica": (
            "Batir yemas con azúcar a baño maría suave hasta blanquear e integrar el mascarpone. "
            "Montar las claras a nieve e incorporar de forma envolvente. Humedecer brevemente las "
            "champañeras en café, alternar capas de galleta y crema, refrigerar y espolvorear cacao."
        ),
    },
    "alfajores de maicena": {
        "categoria": "masas dulces, manjar, dulce de leche, galletas, horno",
        "ingredientes": (
            "200 g de maicena (fécula de maíz), 100 g de harina, 150 g de mantequilla a temperatura ambiente, "
            "100 g de azúcar flor, 3 yemas, 1 cucharadita de polvo de hornear, ralladura de 1 limón, "
            "300 g de manjar (dulce de leche) y 50 g de coco rallado."
        ),
        "tiempo": "Preparación 25 min, horneado 10 min a 170 °C.",
        "tecnica": (
            "Batir mantequilla con azúcar flor, agregar las yemas de a una y la ralladura. "
            "Incorporar maicena, harina y polvo de hornear tamizados hasta formar una masa suave sin amasar. "
            "Estirar, cortar discos, hornear 10 min sin que doren, enfriar, rellenar con manjar y rodar los bordes por coco."
        ),
    },
    "merengue suizo": {
        "categoria": "decoracion, coberturas, claras, tortas, tecnicas",
        "ingredientes": (
            "150 g de claras de huevo (aprox. 4 claras), 300 g de azúcar blanca, "
            "1 cucharadita de jugo de limón o esencia de vainilla."
        ),
        "tiempo": "Preparación 10 min a baño maría + 10 min de batido.",
        "tecnica": (
            "Llevar las claras y el azúcar a baño maría suave revolviendo constantemente "
            "hasta que los cristales de azúcar se disuelvan por completo (60 °C). Retirar del calor "
            "y batir a velocidad alta hasta que el bol se enfríe y se formen picos firmes y brillantes."
        ),
    },
}

# Catálogo verificado de Banquetería Salada y Barra de Bebidas para Eventos
BANQUETERIA_EVENTOS: dict[str, dict[str, object]] = {
    "coctel finger food": {
        "tipo": "alimentos",
        "categoria": "coctel, salado, bocados, entradas, recepcion",
        "descripcion": (
            "6 bocados por persona: 2 tapaditos de ave pimentón en pan brioche (60 g), "
            "2 brochetas caprese con mozzarella di bufala y albahaca (50 g), "
            "1 mini quiche lorraine (45 g) y 1 empanadita de queso mantecoso (45 g)."
        ),
        "precio_persona_clp": 14500,
    },
    "cena formal lomo y risotto": {
        "tipo": "alimentos",
        "categoria": "cena, plato de fondo, carne, formal, matrimonio, gala",
        "descripcion": (
            "Entrada: Carpaccio de salmón ahumado con alcaparras (110 g). "
            "Fondo: Medallón de lomo vetado al merlot (220 g) con risotto cremoso de champiñones silvestres (180 g)."
        ),
        "precio_persona_clp": 26000,
    },
    "menu vegetariano y vegano": {
        "tipo": "alimentos",
        "categoria": "vegetariano, vegano, saludable, sin carne, cena, comida",
        "descripcion": (
            "Entrada: Crema tibia de zapallo butternut asado con jengibre (200 ml). "
            "Fondo: Lasagna artesanal de berenjenas grilladas, tofu ahumado, tomate orgánico y pesto de albahaca (320 g)."
        ),
        "precio_persona_clp": 22000,
    },
    "tabla de quesos y charcuteria": {
        "tipo": "alimentos",
        "categoria": "tablas, picoteo, quesos, coctel, salado",
        "descripcion": (
            "Selección por persona: 50 g de quesos maduros (brie, manchego, gruyère), "
            "40 g de jamón serrano y frutos secos, uvas, aceitunas rellenas y tostadas de masa madre."
        ),
        "precio_persona_clp": 12000,
    },
    "barra de mocktails sin alcohol": {
        "tipo": "bebidas",
        "categoria": "bebidas, sin alcohol, jugos, mocktails, limonada, refrescos",
        "descripcion": (
            "3 bebidas por persona (250 ml c/u): Limonada menta-jengibre recién exprimida, "
            "Mojito virgen de frutos rojos con hierbabuena y Jugo natural de maracuyá/mango."
        ),
        "precio_persona_clp": 6500,
    },
    "coctel de bienvenida clasico": {
        "tipo": "bebidas",
        "categoria": "bebidas, con alcohol, cocteleria, pisco sour, espumante, aperol, brindis",
        "descripcion": (
            "2 copas de recepción por persona (150 ml c/u): Pisco Sour artesanal o Aperol Spritz, "
            "más 1 copa de Espumante Brut frío (150 ml) para el brindis oficial."
        ),
        "precio_persona_clp": 8500,
    },
    "maridaje de vinos reserva y bebidas": {
        "tipo": "bebidas",
        "categoria": "bebidas, vinos, cena, tinto, blanco, aguas",
        "descripcion": (
            "Incluye 2 copas de vino Reserva por persona (Cabernet Sauvignon o Sauvignon Blanc, 150 ml c/u) "
            "y agua mineral con/sin gas ilimitada durante la cena."
        ),
        "precio_persona_clp": 11000,
    },
}


def _formatear_receta(nombre: str, receta: dict[str, str]) -> str:
    return (
        f"Postre: {nombre}\n"
        f"Ingredientes: {receta['ingredientes']}\n"
        f"Tiempo: {receta['tiempo']}\n"
        f"Técnica: {receta['tecnica']}"
    )


def _buscar_recetas_coincidentes(consulta: str) -> list[tuple[str, dict[str, str]]]:
    """Busca recetas por nombre exacto, parcial, categoría o ingrediente."""
    clave = (consulta or "").strip().lower()
    for prefijo in (
        "receta de ",
        "receta para ",
        "una receta de ",
        "dame una receta de ",
        "dame la receta de ",
        "quiero hacer ",
        "como hacer ",
        "cómo hacer ",
        "postre de ",
        "algo con ",
        "algo ",
    ):
        if clave.startswith(prefijo):
            clave = clave[len(prefijo):].strip()

    if not clave or clave in (
        "dulce",
        "receta dulce",
        "postre",
        "postres",
        "catalogo",
        "catálogo",
        "todas",
        "recomendacion",
        "recomendación",
        "cualquiera",
    ):
        destacadas = ["torta de chocolate", "brownie", "pie de limon", "cheesecake de frutos rojos"]
        return [(n, RECETAS[n]) for n in destacadas if n in RECETAS]

    if clave in RECETAS:
        return [(clave, RECETAS[clave])]

    por_nombre: list[tuple[str, dict[str, str]]] = []
    for nombre, datos in RECETAS.items():
        if clave in nombre or nombre in clave:
            por_nombre.append((nombre, datos))
    if por_nombre:
        return por_nombre

    palabras = [
        p for p in clave.split()
        if len(p) > 2 and p not in ("con", "sin", "para", "una", "del", "las", "los", "que", "dulce", "dulces", "receta", "recetas", "postre", "postres")
    ]
    coincidencias: list[tuple[str, dict[str, str]]] = []
    for nombre, datos in RECETAS.items():
        texto_busqueda = f"{nombre} {datos.get('categoria', '')} {datos['ingredientes']}".lower()
        if any(p in texto_busqueda for p in palabras):
            coincidencias.append((nombre, datos))

    return coincidencias


@tool
def catalogo_postres(nombre_postre: str) -> str:
    """Busca y entrega recetas dulces, ingredientes, tiempos y técnicas de pastelería.

    nombre_postre puede ser el nombre específico de un postre (ej. "brownie",
    "torta de chocolate", "pie de limon", "tiramisu"), un ingrediente o tipo
    (ej. "chocolate", "frutas", "sin horno", "galletas") o una solicitud general
    (ej. "receta dulce", "catalogo").
    """
    coincidencias = _buscar_recetas_coincidentes(nombre_postre)
    if not coincidencias:
        disponibles = ", ".join(RECETAS.keys())
        return (
            f"No tengo una receta específica para '{nombre_postre}' en mi catálogo local de postres. "
            f"Las recetas dulces que tengo disponibles son: {disponibles}."
        )

    if len(coincidencias) == 1:
        nombre, receta = coincidencias[0]
        return _formatear_receta(nombre, receta)

    bloques = [_formatear_receta(n, r) for n, r in coincidencias[:2]]
    todos_nombres = ", ".join(n for n, _ in coincidencias)
    catalogo_completo = ", ".join(RECETAS.keys())
    return (
        f"Opciones encontradas en el catálogo ({todos_nombres}):\n\n"
        + "\n\n---\n\n".join(bloques)
        + f"\n\n(Catálogo completo disponible: {catalogo_completo})"
    )


SUSTITUTOS: dict[str, str] = {
    "mantequilla": "margarina vegetal, aceite de coco (misma cantidad) o puré de manzana (en bizcochos húmedos).",
    "huevo": "1 cucharada de linaza molida + 3 cucharadas de agua (por cada huevo), o 60 g de puré de plátano.",
    "leche": "leche vegetal (almendra, soja, coco o avena) en la misma proporción (1:1).",
    "azúcar": "azúcar de coco, alulosa, eritritol o miel (si usas miel, reduce un 20% el líquido de la receta).",
    "harina": "harina de avena, harina integral o premezcla sin gluten (1:1 con 1/2 cdta de goma xantana).",
    "chocolate": "cacao amargo en polvo + mantequilla derretida (3 cucharadas de cacao + 1 de mantequilla por cada 30 g).",
    "crema de leche": "crema de coco refrigerada por 12 horas y batida.",
    "queso crema": "yogur griego natural escurrido o ricotta procesada hasta quedar lisa.",
    "maicena": "fécula de papa o almidón de mandioca en la misma cantidad (1:1).",
    "limón": "jugo de naranja, maracuyá o lima en la misma proporción.",
}


@tool
def sustituto_ingrediente(ingrediente: str) -> str:
    """Sugiere sustitutos comunes para un ingrediente de pastelería y banquetería (alergias, veganos, sin gluten).

    ingrediente es el nombre del ingrediente (por ejemplo "mantequilla",
    "huevo", "azúcar", "harina", "queso crema", "leche"). Devuelve una sugerencia de sustituto.
    """
    clave = (ingrediente or "").strip().lower()
    for nombre, sugerencia in SUSTITUTOS.items():
        if clave in nombre or nombre in clave:
            return f"Sustituto para {nombre}: {sugerencia}"
    disponibles = ", ".join(SUSTITUTOS.keys())
    return (
        f"No tengo un sustituto directo registrado para '{ingrediente}'. "
        f"Puedo darte sustitutos para: {disponibles}."
    )


@tool
def escalar_receta(nombre_postre: str, porciones: int) -> str:
    """Escala los ingredientes de un postre del catálogo a la cantidad de porciones o invitados indicada.

    nombre_postre es el nombre del postre y porciones la cantidad deseada.
    Asume que la receta base es para 8 porciones y devuelve el factor a aplicar.
    """
    coincidencias = _buscar_recetas_coincidentes(nombre_postre)
    if not coincidencias:
        disponibles = ", ".join(RECETAS.keys())
        return (
            f"No tengo receta para '{nombre_postre}' en mi catálogo. "
            f"Recetas disponibles para escalar: {disponibles}."
        )
    if porciones <= 0:
        return "La cantidad de porciones debe ser mayor que cero."

    clave, receta = coincidencias[0]
    factor = porciones / 8
    return (
        f"Postre: {clave}\n"
        f"Porciones deseadas: {porciones} (receta base 8 porciones, factor {factor:.2f})\n"
        f"Ingredientes base: {receta['ingredientes']}\n"
        f"Multiplica cada cantidad por {factor:.2f} para obtener las porciones deseadas.\n"
        f"Tiempo: {receta['tiempo']}\n"
        f"Técnica: {receta['tecnica']}"
    )


@tool
def catalogo_banqueteria_y_bebidas(consulta: str, invitados: int = 0) -> str:
    """Consulta el catálogo de alimentos salados (cóctel, cenas, vegetariano) y bebidas (mocktails, vinos, barra) para eventos.

    consulta: tipo de menú o bebida solicitada (ej. 'coctel', 'cena', 'vegetariano', 'bebidas', 'sin alcohol', 'vinos', 'todo').
    invitados: cantidad opcional de personas/invitados para calcular el costo total de banquetería.
    """
    clave = (consulta or "").strip().lower()
    seleccionados: list[tuple[str, dict[str, object]]] = []

    for nombre, datos in BANQUETERIA_EVENTOS.items():
        texto_item = f"{nombre} {datos['tipo']} {datos['categoria']} {datos['descripcion']}".lower()
        if not clave or clave in ("todo", "todos", "catalogo", "catálogo", "menu", "menú", "banqueteria", "banquetería"):
            seleccionados.append((nombre, datos))
        elif clave in texto_item or any(p in texto_item for p in clave.split() if len(p) > 2):
            seleccionados.append((nombre, datos))

    if not seleccionados:
        seleccionados = list(BANQUETERIA_EVENTOS.items())

    lineas: list[str] = []
    for nombre, datos in seleccionados:
        precio = int(datos["precio_persona_clp"])
        linea = (
            f"• {nombre.upper()} ({datos['tipo']})\n"
            f"  Detalle y gramaje: {datos['descripcion']}\n"
            f"  Valor unitario: ${precio:,} CLP por persona".replace(",", ".")
        )
        if invitados and invitados > 0:
            subtotal = precio * invitados
            linea += f" | Subtotal para {invitados} invitados: ${subtotal:,} CLP".replace(",", ".")
        lineas.append(linea)

    return "Catálogo de Banquetería y Bebidas para Eventos:\n\n" + "\n\n".join(lineas)


@tool
async def buscar_banqueteria_internet_mcp(consulta: str, categoria: str = "alimentos") -> str:
    """Consulta mediante protocolo MCP las 3 APIs gratuitas de internet de banquetería y bebidas (con respaldo local si fallan).

    consulta: plato, ingrediente o bebida a buscar (ej. 'salmon', 'pasta', 'mojito', 'chocolate', 'simular_fallo').
    categoria: 'alimentos', 'bebidas' o 'postres'.
    """
    resultado = await consultar_banqueteria_mcp(consulta=consulta, categoria=categoria)
    return str(resultado["respuesta"])
