"""Enmascarado determinista de datos personales (PII) y bloqueo de tarjetas bancarias en el chat.

Cumple con los requerimientos de seguridad y gobierno del Agente Auditor de IA:
- Anonimiza RUT, números de tarjeta/cuenta bancaria, teléfonos y correos personales
  antes de enviar el texto a un LLM externo o guardarlo en las trazas de auditoría.
- Detecta si el cliente intentó enviar datos de tarjeta bancaria por chat para
  advertirle que la Productora nunca pide ni procesa tarjetas por chat y que el
  pago se realiza por transferencia desde su propio banco (teléfono o computador).
"""

from __future__ import annotations

import re
from typing import Any

# Expresiones regulares para detección determinista de PII
# 1. Tarjetas de crédito/débito (13 a 19 dígitos agrupados o continuos)
_REGEX_TARJETA = re.compile(
    r"\b(?:\d{4}[-\s]?){3}\d{1,4}\b|\b\d{15,16}\b"
)

# 2. RUT chileno (ej. 12.345.678-9, 12345678-k, 9.876.543-2)
_REGEX_RUT = re.compile(
    r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b"
)

# 3. Correo electrónico personal
_REGEX_EMAIL = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# 4. Teléfono móvil o fijo (ej. +56912345678, +56 9 1234 5678, 912345678)
_REGEX_TELEFONO = re.compile(
    r"(?:\+?56\s?)?(?:\b9\s?\d{4}\s?\d{4}\b)"
)

# Datos oficiales públicos de la Productora que NO deben enmascararse cuando el agente los entrega
DATOS_PAGO_PRODUCTORA = {
    "razon_social": "Productora de Eventos A2A SpA",
    "rut_empresa": "77.890.123-4",
    "banco": "Banco Estado / Banco de Chile",
    "tipo_cuenta": "Cuenta Corriente Corporativa",
    "numero_cuenta": "00-987-65432-0",
    "correo_pagos": "pagos@productora-eventos-a2a.cl",
}


def analizar_y_enmascarar_pii(texto: str) -> dict[str, Any]:
    """Analiza un texto, enmascara cualquier PII del usuario y reporta qué detectó.

    Devuelve un diccionario con:
    - texto_limpio: texto con la PII reemplazada por etiquetas seguras.
    - contiene_pii: True si se detectó algún dato personal.
    - contiene_tarjeta: True si el usuario intentó enviar un número de tarjeta.
    - tipos_detectados: lista de tipos de PII encontrados (ej. ['tarjeta', 'rut']).
    - advertencia_seguridad: mensaje educativo si intentó pasar datos de tarjeta.
    """
    if not texto:
        return {
            "texto_limpio": "",
            "contiene_pii": False,
            "contiene_tarjeta": False,
            "tipos_detectados": [],
            "advertencia_seguridad": "",
        }

    texto_limpio = texto
    tipos: list[str] = []
    contiene_tarjeta = False

    # 1. Verificar tarjetas bancarias primero (antes de teléfonos o RUTs)
    if _REGEX_TARJETA.search(texto_limpio):
        contiene_tarjeta = True
        tipos.append("tarjeta_bancaria")
        texto_limpio = _REGEX_TARJETA.sub(
            "[TARJETA_BLOQUEADA_POR_SEGURIDAD]", texto_limpio
        )

    # 2. Verificar RUT personal (ignorando el RUT corporativo público de la productora)
    def _reemplazar_rut(coincidencia: re.Match) -> str:
        valor = coincidencia.group(0)
        if valor == DATOS_PAGO_PRODUCTORA["rut_empresa"]:
            return valor
        if "rut" not in tipos:
            tipos.append("rut")
        return "[RUT_PROTEGIDO]"

    texto_limpio = _REGEX_RUT.sub(_reemplazar_rut, texto_limpio)

    # 3. Verificar correo electrónico (ignorando el correo oficial de pagos de la productora)
    def _reemplazar_email(coincidencia: re.Match) -> str:
        valor = coincidencia.group(0)
        if valor.lower() == DATOS_PAGO_PRODUCTORA["correo_pagos"].lower():
            return valor
        if "email" not in tipos:
            tipos.append("email")
        return "[EMAIL_PROTEGIDO]"

    texto_limpio = _REGEX_EMAIL.sub(_reemplazar_email, texto_limpio)

    # 4. Verificar teléfonos móviles
    if _REGEX_TELEFONO.search(texto_limpio):
        tipos.append("telefono")
        texto_limpio = _REGEX_TELEFONO.sub("[TELEFONO_PROTEGIDO]", texto_limpio)

    advertencia = ""
    if contiene_tarjeta:
        advertencia = (
            "⚠️ [Aviso de Seguridad Bancaria] Por tu seguridad, nunca envíes números "
            "de tarjeta de crédito/débito ni claves por este chat (el dato fue eliminado "
            "automáticamente de nuestros registros). Nuestra productora no realiza cobros "
            "por chat: para reservar, nosotros te entregamos los datos de la Cuenta Corriente "
            "de la Productora y tú realizas la transferencia directamente desde tu banco en "
            "tu teléfono o computador."
        )

    return {
        "texto_limpio": texto_limpio,
        "contiene_pii": len(tipos) > 0,
        "contiene_tarjeta": contiene_tarjeta,
        "tipos_detectados": tipos,
        "advertencia_seguridad": advertencia,
    }


def enmascarar_texto(texto: str) -> str:
    """Atajo que devuelve directamente el texto con cualquier PII enmascarada."""
    return analizar_y_enmascarar_pii(texto)["texto_limpio"]
