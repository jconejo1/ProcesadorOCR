# =========================================================
# word_export_service.py
# Servicio de exportación a Word con postproceso avanzado
# =========================================================

import os
import re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from app.core.logger import obtener_logger
from app.utils.word_utils import aplicar_idioma_espanol
from app.services.word_postprocess_service import postprocesar_word_con_esteroides


logger = obtener_logger(__name__)

LINEAS_EN_BLANCO_ENTRE_PARRAFOS = 2
FUENTE_BASE = "Times New Roman"
TAMANO_BASE = 12


# =========================================================
# Normalización interna para Word
# =========================================================
def _normalizar_texto_para_word(texto):
    if texto is None:
        return ""

    texto = str(texto).replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"[ \t]*\n[ \t]*", "\n", texto)
    texto = re.sub(r"\n{4,}", "\n\n\n", texto)
    return texto.strip()



def _dividir_parrafos_logicos(texto):
    """
    Divide el texto por bloques de párrafo reales.
    """
    texto = _normalizar_texto_para_word(texto)

    if not texto:
        return []

    partes = re.split(r"\n{2,}", texto)
    return [p.strip() for p in partes if p.strip()]


# =========================================================
# Formato python-docx inicial
# =========================================================
def _aplicar_formato_run(run, negrita=False):
    run.font.name = FUENTE_BASE
    run.font.size = Pt(TAMANO_BASE)
    run.bold = negrita
    aplicar_idioma_espanol(run)



def _aplicar_formato_parrafo(parrafo):
    parrafo.alignment = WD_ALIGN_PARAGRAPH.LEFT
    parrafo.paragraph_format.space_before = Pt(0)
    parrafo.paragraph_format.space_after = Pt(0)
    parrafo.paragraph_format.line_spacing = 1

    for run in parrafo.runs:
        _aplicar_formato_run(run)



def _configurar_documento_base(doc):
    """
    Ajustes base antes del postproceso con Word.
    """
    try:
        section = doc.sections[0]
        section.orientation = WD_ORIENT.PORTRAIT
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)
    except Exception:
        pass

    try:
        style = doc.styles["Normal"]
        style.font.name = FUENTE_BASE
        style.font.size = Pt(TAMANO_BASE)
    except Exception:
        pass



def _configurar_tabla(tabla):
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = True

    try:
        tabla.style = "Table Grid"
    except Exception:
        pass

    for fila in tabla.rows:
        for celda in fila.cells:
            celda.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP



def _escribir_texto_simple(celda, texto, negrita=False):
    celda.text = ""
    p = celda.paragraphs[0]
    _aplicar_formato_parrafo(p)
    run = p.add_run(texto or "")
    _aplicar_formato_run(run, negrita=negrita)


# =========================================================
# Escritura de párrafos reales en celdas
# =========================================================
def _agregar_parrafo(celda, texto):
    p = celda.add_paragraph()
    _aplicar_formato_parrafo(p)
    run = p.add_run(texto)
    _aplicar_formato_run(run)
    return p



def _agregar_lineas_en_blanco(celda, cantidad=LINEAS_EN_BLANCO_ENTRE_PARRAFOS):
    for _ in range(cantidad):
        p = celda.add_paragraph("")
        _aplicar_formato_parrafo(p)



def _celda_esta_vacia(celda):
    return (
        len(celda.paragraphs) == 1
        and not celda.paragraphs[0].text.strip()
    )



def _escribir_primer_parrafo_en_celda_vacia(celda, texto):
    p = celda.paragraphs[0]
    p.text = ""
    _aplicar_formato_parrafo(p)
    run = p.add_run(texto)
    _aplicar_formato_run(run)
    return p



def escribir_texto_en_celda(celda, texto):
    """
    Escribe texto en una celda respetando párrafos reales.
    """
    parrafos = _dividir_parrafos_logicos(texto)

    if not parrafos:
        return

    celda_vacia = _celda_esta_vacia(celda)

    for indice, parrafo_texto in enumerate(parrafos):
        if indice > 0:
            _agregar_lineas_en_blanco(celda)

        if indice == 0 and celda_vacia:
            _escribir_primer_parrafo_en_celda_vacia(celda, parrafo_texto)
        else:
            _agregar_parrafo(celda, parrafo_texto)


# =========================================================
# Postproceso
# =========================================================
def _guardar_y_postprocesar(doc, salida):
    doc.save(salida)

    resultado = postprocesar_word_con_esteroides(salida)
    if resultado.aplicado:
        logger.info(resultado.mensaje)
    else:
        logger.warning(
            "Word generado sin postproceso COM avanzado. Motivo: %s", resultado.mensaje
        )

    return salida


# =========================================================
# Exportaciones
# =========================================================
def exportar_evangelios_a_word(sesion, carpeta):
    """
    Exporta una ProcessingSession de evangelios a Word.
    El documento queda preparado para revisión humana en Español (Costa Rica).
    """
    doc = Document()
    _configurar_documento_base(doc)

    tabla = doc.add_table(rows=1, cols=3)
    _configurar_tabla(tabla)

    _escribir_texto_simple(tabla.rows[0].cells[0], "Fecha", negrita=True)
    _escribir_texto_simple(tabla.rows[0].cells[1], "Evangelio", negrita=True)
    _escribir_texto_simple(tabla.rows[0].cells[2], "Texto", negrita=True)

    fecha_ant = None
    fila = None

    for resultado in sesion.resultados:
        enc = resultado.encabezado or ""
        cuerpo = resultado.texto or ""
        fecha = resultado.fecha or ""

        if fecha != fecha_ant:
            fila = tabla.add_row().cells
            _escribir_texto_simple(fila[0], fecha)
            _escribir_texto_simple(fila[1], enc)
            fecha_ant = fecha
        else:
            # Misma fecha en varias imágenes: se conserva una sola fila.
            if enc and not fila[1].text.strip():
                _escribir_texto_simple(fila[1], enc)

            if fila[2].text.strip():
                _agregar_lineas_en_blanco(fila[2])

        escribir_texto_en_celda(fila[2], cuerpo)

    salida = os.path.join(carpeta, "evangelios.docx")
    return _guardar_y_postprocesar(doc, salida)



def exportar_otros_a_word(sesion, carpeta):
    """
    Exporta una ProcessingSession general a Word.
    El documento queda preparado para revisión humana en Español (Costa Rica).
    """
    salida = os.path.join(carpeta, "otros.docx")
    doc = Document()
    _configurar_documento_base(doc)

    for resultado in sesion.resultados:
        heading = doc.add_heading(resultado.archivo, level=2)
        for run in heading.runs:
            _aplicar_formato_run(run, negrita=True)

        if resultado.correcto:
            for indice, parrafo in enumerate(_dividir_parrafos_logicos(resultado.texto)):
                if indice > 0:
                    for _ in range(LINEAS_EN_BLANCO_ENTRE_PARRAFOS):
                        p_blanco = doc.add_paragraph("")
                        _aplicar_formato_parrafo(p_blanco)

                p = doc.add_paragraph()
                _aplicar_formato_parrafo(p)
                run = p.add_run(parrafo)
                _aplicar_formato_run(run)
        else:
            p = doc.add_paragraph()
            _aplicar_formato_parrafo(p)
            run = p.add_run(f"[Error procesando imagen: {resultado.archivo}]")
            _aplicar_formato_run(run)

        doc.add_paragraph("")

    return _guardar_y_postprocesar(doc, salida)
