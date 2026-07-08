# =========================================================
# texto.py
# =========================================================

import re

DICCIONARIO_OCR = {
    r"\bEvangello\b": "Evangelio",
    r"\bEvangeho\b": "Evangelio",
    r"\bsegun\b": "según",
    r"\bJesds\b": "Jesús",
    r"\bJesiis\b": "Jesús",
    r"\bSefior\b": "Señor",
}

def corregir_ocr(texto):
    for p, r in DICCIONARIO_OCR.items():
        texto = re.sub(p, r, texto, flags=re.IGNORECASE)
    return texto

def normalizar_parrafos(texto):
    texto = texto.replace("\r", "")
    texto = re.sub(r"(?<!\.)\n(?!\n)", " ", texto)
    texto = re.sub(r"\.\s*\n+", ".\n\n", texto)
    return texto.strip()