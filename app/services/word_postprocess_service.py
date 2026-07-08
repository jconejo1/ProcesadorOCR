# =========================================================
# word_postprocess_service.py
# Postproceso avanzado de documentos Word generados por OCR
# =========================================================

import os

from app.core.logger import obtener_logger

logger = obtener_logger(__name__)


# LCID de Microsoft Office para Español (Costa Rica)
# Equivalente a es-CR / Spanish Costa Rica.
WORD_LANGUAGE_SPANISH_COSTA_RICA = 5130


# Constantes numéricas de Word para evitar depender de win32com.client.constants
WD_AUTOFIT_WINDOW = 2
WD_PREFERRED_WIDTH_PERCENT = 2
WD_ALIGN_PARAGRAPH_LEFT = 0
WD_CELL_ALIGN_VERTICAL_TOP = 0
WD_LINE_SPACE_SINGLE = 0
WD_COLOR_AUTOMATIC = -16777216


class WordPostprocessResult:
    def __init__(self, aplicado=False, mensaje=""):
        self.aplicado = aplicado
        self.mensaje = mensaje

    def __bool__(self):
        return bool(self.aplicado)



def _ruta_absoluta(ruta_docx):
    return os.path.abspath(os.path.normpath(ruta_docx))



def _intentar_importar_win32():
    try:
        import win32com.client  # type: ignore
        return win32com.client
    except Exception as exc:
        logger.warning(
            "No se pudo importar win32com.client. "
            "El DOCX se generó correctamente, pero no se aplicó postproceso COM. "
            "Instale pywin32 con: pip install pywin32. Detalle: %s",
            exc,
        )
        return None



def _configurar_aplicacion_word(word):
    """
    Configuración segura de la instancia de Word.
    No cambia el documento; solo evita ventanas y alertas durante el proceso.
    """
    try:
        word.Visible = False
    except Exception:
        pass

    try:
        word.DisplayAlerts = 0
    except Exception:
        pass

    # Evita que Word intente corregir o abrir cuadros molestos durante el proceso.
    try:
        word.Options.CheckSpellingAsYouType = True
        word.Options.CheckGrammarAsYouType = True
    except Exception:
        pass



def _aplicar_idioma_documento(doc, language_id=WORD_LANGUAGE_SPANISH_COSTA_RICA):
    """
    Marca TODO el contenido como Español (Costa Rica).
    También reactiva la revisión ortográfica/gramatical.
    """
    try:
        doc.Content.LanguageID = language_id
    except Exception as exc:
        logger.warning("No se pudo aplicar LanguageID al contenido completo: %s", exc)

    try:
        doc.Content.NoProofing = False
    except Exception:
        pass

    try:
        doc.SpellingChecked = False
        doc.GrammarChecked = False
    except Exception:
        pass

    # Refuerzo por párrafos. En algunos documentos con tablas, Content no siempre
    # deja consistente el idioma en todos los ranges internos.
    try:
        for paragraph in doc.Paragraphs:
            paragraph.Range.LanguageID = language_id
            paragraph.Range.NoProofing = False
    except Exception as exc:
        logger.warning("No se pudo reforzar idioma por párrafos: %s", exc)

    # Refuerzo por celdas de tablas.
    try:
        for table in doc.Tables:
            for row in table.Rows:
                for cell in row.Cells:
                    cell.Range.LanguageID = language_id
                    cell.Range.NoProofing = False
    except Exception as exc:
        logger.warning("No se pudo reforzar idioma en tablas: %s", exc)



def _aplicar_formato_base(doc):
    """
    Formato limpio para revisión humana.
    No corrige contenido ni cambia palabras.
    """
    try:
        normal_style = doc.Styles("Normal")
        normal_style.Font.Name = "Times New Roman"
        normal_style.Font.Size = 12
    except Exception:
        pass

    try:
        for paragraph in doc.Paragraphs:
            paragraph.Alignment = WD_ALIGN_PARAGRAPH_LEFT
            paragraph.Format.SpaceBefore = 0
            paragraph.Format.SpaceAfter = 0
            paragraph.Format.LineSpacingRule = WD_LINE_SPACE_SINGLE
    except Exception as exc:
        logger.warning("No se pudo aplicar formato base a párrafos: %s", exc)



def _aplicar_formato_tablas(doc):
    """
    Ajusta tablas para que el documento sea cómodo de revisar.
    """
    try:
        for table in doc.Tables:
            try:
                table.AutoFitBehavior(WD_AUTOFIT_WINDOW)
            except Exception:
                pass

            try:
                table.PreferredWidthType = WD_PREFERRED_WIDTH_PERCENT
                table.PreferredWidth = 100
            except Exception:
                pass

            # Encabezado de tabla.
            try:
                header_row = table.Rows(1)
                header_row.Range.Bold = True
                header_row.HeadingFormat = True
            except Exception:
                pass

            # Alineación vertical superior en todas las celdas.
            try:
                for row in table.Rows:
                    for cell in row.Cells:
                        cell.VerticalAlignment = WD_CELL_ALIGN_VERTICAL_TOP
                        for paragraph in cell.Range.Paragraphs:
                            paragraph.Format.SpaceBefore = 0
                            paragraph.Format.SpaceAfter = 0
                            paragraph.Format.LineSpacingRule = WD_LINE_SPACE_SINGLE
            except Exception:
                pass
    except Exception as exc:
        logger.warning("No se pudo aplicar formato a tablas: %s", exc)



def _actualizar_campos(doc):
    """
    Actualiza campos si existieran. Es seguro aunque el documento no tenga campos.
    """
    try:
        doc.Fields.Update()
    except Exception:
        pass

    try:
        for section in doc.Sections:
            for header in section.Headers:
                header.Range.Fields.Update()
            for footer in section.Footers:
                footer.Range.Fields.Update()
    except Exception:
        pass



def postprocesar_word_con_esteroides(ruta_docx, language_id=WORD_LANGUAGE_SPANISH_COSTA_RICA):
    """
    Abre el DOCX con Microsoft Word y aplica mejoras finales:
    - idioma de revisión Español (Costa Rica)
    - revisión ortográfica/gramatical activa
    - no marcar como 'No revisar ortografía ni gramática'
    - formato limpio de párrafos y tablas
    - actualización de campos

    Si pywin32 o Microsoft Word no están disponibles, no rompe el proceso:
    deja el DOCX generado por python-docx y registra la advertencia en log.
    """
    ruta = _ruta_absoluta(ruta_docx)

    if not os.path.exists(ruta):
        mensaje = f"No existe el archivo Word para postprocesar: {ruta}"
        logger.warning(mensaje)
        return WordPostprocessResult(False, mensaje)

    win32com = _intentar_importar_win32()
    if win32com is None:
        return WordPostprocessResult(False, "pywin32 no está disponible")

    word = None
    doc = None

    try:
        word = win32com.DispatchEx("Word.Application")
        _configurar_aplicacion_word(word)

        doc = word.Documents.Open(ruta)

        _aplicar_idioma_documento(doc, language_id=language_id)
        _aplicar_formato_base(doc)
        _aplicar_formato_tablas(doc)
        _actualizar_campos(doc)

        doc.Save()
        mensaje = f"Postproceso Word aplicado correctamente: {ruta}"
        logger.info(mensaje)
        return WordPostprocessResult(True, mensaje)

    except Exception as exc:
        mensaje = f"No se pudo aplicar postproceso Word COM: {exc}"
        logger.warning(mensaje)
        return WordPostprocessResult(False, mensaje)

    finally:
        if doc is not None:
            try:
                doc.Close(SaveChanges=True)
            except Exception:
                pass

        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass
