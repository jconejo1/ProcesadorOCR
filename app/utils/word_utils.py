# =========================================================
# word_utils.py
# Utilidades OpenXML para documentos Word
# =========================================================

from docx.oxml import OxmlElement
from docx.oxml.ns import qn


IDIOMA_REVISION_WORD = "es-CR"



def aplicar_idioma_espanol(run, idioma=IDIOMA_REVISION_WORD):
    """
    Marca un run de python-docx con idioma de revisión.

    Esto actúa a nivel OpenXML y funciona incluso sin Microsoft Word instalado.
    Luego, si está disponible Word + pywin32, el postproceso COM refuerza el
    idioma en todo el documento.
    """
    rPr = run._r.get_or_add_rPr()

    # Evitar duplicar nodos w:lang si la función se llama varias veces.
    for nodo in rPr.findall(qn("w:lang")):
        rPr.remove(nodo)

    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), idioma)
    lang.set(qn("w:eastAsia"), idioma)
    lang.set(qn("w:bidi"), idioma)
    rPr.append(lang)


# =======================eof===============================
