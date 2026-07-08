# =========================================================
# ocr_structure_service.py
# Interpretación estructural temprana del texto OCR
# =========================================================

import re


# Caracteres que Tesseract suele producir al leer bordes de columnas,
# separadores verticales o marcas visuales como si fueran texto.
_MARCADORES_VERTICAL_COLUMNAS = r"[|│¦┃︱Iil1!/]+"
_MARCADORES_VERTICAL_COLUMNAS_CON_ESPACIOS = r"(?:[|│¦┃︱Iil1!/]\s*){1,8}"
_MARCADORES_CONFUSOS_SOLOS = {"o", "O", "0"}

# No se usa una lista de frases ni patrones propios de evangelios.
# Esta etapa solo interpreta marcas estructurales genéricas del OCR.


def _normalizar_saltos_linea(texto):
    if texto is None:
        return ""
    return str(texto).replace("\r\n", "\n").replace("\r", "\n")


def _normalizar_espacios(texto):
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"[ \t]*\n[ \t]*", "\n", texto)
    return texto


def _es_linea_marcador(linea):
    limpia = linea.strip()

    if not limpia:
        return False

    compacta = re.sub(r"\s+", "", limpia)

    if re.fullmatch(_MARCADORES_VERTICAL_COLUMNAS, compacta):
        return True

    if compacta in _MARCADORES_CONFUSOS_SOLOS:
        return True

    return False


def _convertir_marcadores_en_misma_linea(texto):
    """
    Convierte marcas estructurales en medio de una línea a saltos de párrafo.

    Ejemplos OCR:
        tierra. | | Los hombres...
        puesto». | | ( e Dicho esto...
        Salomón». o Palabra del Señor.

    Regla:
    - Debe existir puntuación fuerte antes del marcador.
    - El marcador debe estar aislado por espacios.
    - El texto posterior debe iniciar con algún carácter visible.
    """
    puntuacion = r"([.!?;:»)”\"'])"

    texto = re.sub(
        rf"{puntuacion}\s+{_MARCADORES_VERTICAL_COLUMNAS_CON_ESPACIOS}\s+(?=\S)",
        r"\1\n\n",
        texto,
    )

    texto = re.sub(
        rf"{puntuacion}\s+[oO0]\s+(?=\S)",
        r"\1\n\n",
        texto,
    )

    return texto


def _convertir_marcadores_en_lineas_aisladas(texto):
    """
    Elimina líneas compuestas solo por marcadores y las convierte en una
    separación de párrafo, sin depender de frases específicas.
    """
    salida = []

    for linea in texto.split("\n"):
        if _es_linea_marcador(linea):
            if salida and salida[-1].strip():
                salida.append("")
            continue

        salida.append(linea)

    return "\n".join(salida)


def _limpiar_marcadores_residuales_al_final_de_linea(texto):
    """
    Si queda una marca al final de línea, se elimina. Si antes hay puntuación,
    se deja separación de párrafo.
    """
    lineas = []

    for linea in texto.split("\n"):
        original = linea.rstrip()

        nueva = re.sub(
            rf"([.!?;:»)”\"'])\s+{_MARCADORES_VERTICAL_COLUMNAS_CON_ESPACIOS}$",
            r"\1\n",
            original,
        )

        nueva = re.sub(
            rf"([.!?;:»)”\"'])\s+[oO0]$",
            r"\1\n",
            nueva,
        )

        lineas.append(nueva)

    return "\n".join(lineas)


def _normalizar_exceso_saltos(texto):
    texto = re.sub(r"\n{4,}", "\n\n\n", texto)
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"\n[ \t]+", "\n", texto)
    return texto.strip("\n")


def interpretar_estructura_ocr(texto):
    """
    Interpreta señales estructurales detectadas por el OCR y las convierte
    en saltos de párrafo antes de aplicar correcciones generales.

    Diseñada para múltiples tipos de documentos:
    - no usa frases religiosas;
    - no usa fechas;
    - no depende de paragraph_patterns.json;
    - solo actúa sobre marcas OCR estructurales claras.
    """
    texto = _normalizar_saltos_linea(texto)

    if not texto.strip():
        return texto

    texto = _normalizar_espacios(texto)
    texto = _convertir_marcadores_en_misma_linea(texto)
    texto = _limpiar_marcadores_residuales_al_final_de_linea(texto)
    texto = _convertir_marcadores_en_lineas_aisladas(texto)
    texto = _normalizar_exceso_saltos(texto)

    return texto
