# ==========================================================
# revisor_filologico.py
# Versión : 1.1
# Función : Reconstrucción básica de párrafos OCR
# ==========================================================

import re


# Dos líneas en blanco entre párrafos:
# Texto
#
#
# Texto siguiente
SEPARADOR_PARRAFO = "\n\n\n"


RESIDUOS_OCR = [
    "0%",
    "ES ",
    "OS ",
    " o o",
    "o e o",
    "o E o o o",
    "i i",
    "¦",
    "¬",
    "~",
]


INICIOS_PARRAFO = [
    "El",
    "Él",
    "Jesús",
    "Luego",
    "Entonces",
    "Contestó",
    "Respondió",
    "Pedro",
    "Tomás",
    "Por segunda vez",
    "Por tercera vez",
    "A los ocho días",
    "Todo me ha sido",
    "Nadie echa",
    "Tampoco se echa",
    "Venid a mí",
]


def limpiar_residuos(texto):
    for item in RESIDUOS_OCR:
        texto = texto.replace(item, "")
    return texto


def reemplazos(texto):
    texto = re.sub(r"\bEl\b", "Él", texto)
    texto = re.sub(r"\bS1\b", "Si", texto)
    texto = re.sub(r"\bs1\b", "si", texto)
    return texto


def reconstruir_por_separador(texto):
    """
    Convierte el carácter OCR | en cambio de párrafo
    dejando dos líneas en blanco.
    """
    texto = re.sub(r"\s*\|\s*", SEPARADOR_PARRAFO, texto)
    return texto


def insertar_parrafos_por_patrones(texto):
    """
    Inserta cambio de párrafo cuando después de cierre de frase
    aparece un inicio típico de nuevo párrafo.
    """
    for patron in INICIOS_PARRAFO:
        texto = re.sub(
            r"([.!?»])\s+" + re.escape(patron) + r"\b",
            r"\1" + SEPARADOR_PARRAFO + patron,
            texto,
        )
    return texto


def normalizar_espacios(texto):
    texto = texto.replace("\r\n", "\n")
    texto = texto.replace("\r", "\n")

    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r" +\n", "\n", texto)
    texto = re.sub(r"\n +", "\n", texto)

    return texto


def normalizar_saltos(texto):
    """
    Mantiene como máximo dos líneas en blanco entre párrafos.
    """
    texto = re.sub(r"\n{4,}", SEPARADOR_PARRAFO, texto)
    return texto.strip()


def revisar_texto_filologico(texto):
    if not texto:
        return ""

    texto = limpiar_residuos(texto)
    texto = reemplazos(texto)
    texto = reconstruir_por_separador(texto)
    texto = insertar_parrafos_por_patrones(texto)
    texto = normalizar_espacios(texto)
    texto = normalizar_saltos(texto)

    return texto