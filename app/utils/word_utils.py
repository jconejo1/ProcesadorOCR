# =========================================================
# word_utils.py
# =========================================================

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def aplicar_idioma_espanol(run):
    rPr = run._r.get_or_add_rPr()
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "es-ES")
    rPr.append(lang)

# =======================eof===============================