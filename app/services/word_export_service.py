# =========================================================
# word_export_service.py
# Servicio de exportación a Word
# =========================================================

import os
from docx import Document

from app.utils.word_utils import aplicar_idioma_espanol

def escribir_texto_en_celda(celda, texto):
    """
    Escribe texto en una celda respetando párrafos.
    Si la celda ya tiene texto, agrega al final sin sobrescribir.
    """
    parrafos = [
        p.strip()
        for p in texto.split("\n\n")
        if p.strip()
    ]

    if not parrafos:
        return

    celda_vacia = (
        len(celda.paragraphs) == 1
        and not celda.paragraphs[0].text.strip()
    )

    if celda_vacia:
        p = celda.paragraphs[0]
        p.text = parrafos[0]

        for run in p.runs:
            aplicar_idioma_espanol(run)

        parrafos = parrafos[1:]

    for parrafo in parrafos:
        p = celda.add_paragraph(parrafo)
        for run in p.runs:
            aplicar_idioma_espanol(run)

def exportar_evangelios_a_word(sesion, carpeta):
    """
    Exporta una ProcessingSession de evangelios a un documento Word.
    """
    doc = Document()
    tabla = doc.add_table(rows=1, cols=3)

    tabla.rows[0].cells[0].text = "Fecha"
    tabla.rows[0].cells[1].text = "Evangelio"
    tabla.rows[0].cells[2].text = "Texto"

    fecha_ant = None
    fila = None

    for resultado in sesion.resultados:
        enc = resultado.encabezado
        cuerpo = resultado.texto
        fecha = resultado.fecha

        if fecha != fecha_ant:
            fila = tabla.add_row().cells
            fila[0].text = fecha
            fila[1].text = enc
            fecha_ant = fecha

        escribir_texto_en_celda(fila[2], cuerpo)

    salida = os.path.join(carpeta, "evangelios.docx")
    doc.save(salida)

    return salida

def exportar_otros_a_word(sesion, carpeta):
    """
    Exporta una ProcessingSession general a un documento Word.
    """
    salida = os.path.join(carpeta, "otros.docx")
    doc = Document()

    for resultado in sesion.resultados:
        doc.add_heading(resultado.archivo, level=2)

        if resultado.correcto:
            p = doc.add_paragraph(resultado.texto)
            for run in p.runs:
                aplicar_idioma_espanol(run)
        else:
            doc.add_paragraph(f"[Error procesando imagen: {resultado.archivo}]")

        doc.add_paragraph("")

    doc.save(salida)
    return salida