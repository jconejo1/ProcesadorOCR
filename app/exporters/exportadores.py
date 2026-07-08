# =========================================================
# exportadores.py
# Coordinadores de exportación
# =========================================================

from tkinter import messagebox

from app.core.logger import obtener_logger
from app.pipeline import OCRPipeline

from app.services.file_service import obtener_imagenes_validas
from app.services.word_export_service import exportar_evangelios_a_word, exportar_otros_a_word
from app.services.csv_export_service import exportar_evangelios_a_csv
from app.services.txt_export_service import exportar_resultados_a_txt

from app.ui.ui_components import VentanaProcesando


logger = obtener_logger(__name__)


def _validar_imagenes(carpeta):
    imgs = obtener_imagenes_validas(carpeta)

    if not imgs:
        messagebox.showerror("Error", "No hay imágenes")
        return None

    return imgs


# =========================================================
# OCR → WORD Evangelios
# =========================================================
def ocr_a_word_Evangelios(root, carpeta):
    imgs = _validar_imagenes(carpeta)
    if imgs is None:
        return

    v = VentanaProcesando(root, len(imgs))
    pipeline = OCRPipeline()

    sesion = pipeline.procesar_carpeta_evangelios(
        carpeta=carpeta,
        tipo_exportacion="WORD_EVANGELIOS",
        nombre="OCR a Word Evangelios",
        on_imagen_procesada=lambda resultado: v.avanzar(resultado.archivo)
    )

    logger.info(
        f"Sesión finalizada: {sesion.id} | "
        f"Resultados: {sesion.total_resultados} | "
        f"Errores: {sesion.total_errores} | "
        f"Correcta: {sesion.correcta}"
    )

    salida = exportar_evangelios_a_word(sesion, carpeta)

    v.cerrar()
    messagebox.showinfo("OK", f"Word generado:\n{salida}")


# =========================================================
# OCR → CSV
# =========================================================
def ocr_a_csv(root, carpeta):
    imgs = _validar_imagenes(carpeta)
    if imgs is None:
        return

    v = VentanaProcesando(root, len(imgs))
    pipeline = OCRPipeline()

    sesion = pipeline.procesar_carpeta_evangelios(
        carpeta=carpeta,
        tipo_exportacion="CSV_EVANGELIOS",
        nombre="OCR a CSV Evangelios",
        on_imagen_procesada=lambda resultado: v.avanzar(resultado.archivo)
    )

    salida = exportar_evangelios_a_csv(sesion, carpeta)

    v.cerrar()
    messagebox.showinfo("OK", f"CSV generado:\n{salida}")


# =========================================================
# OCR → TXT
# =========================================================
def ocr_a_txt(root, carpeta):
    imgs = _validar_imagenes(carpeta)
    if imgs is None:
        return

    v = VentanaProcesando(root, len(imgs))
    pipeline = OCRPipeline()

    sesion = pipeline.procesar_carpeta_ocr(
        carpeta=carpeta,
        tipo_exportacion="TXT_OCR",
        nombre="OCR a TXT",
        on_imagen_procesada=lambda resultado: v.avanzar(resultado.archivo)
    )

    salida = exportar_resultados_a_txt(sesion, carpeta)

    v.cerrar()
    messagebox.showinfo("OK", f"TXT generado:\n{salida}")


# =========================================================
# OCR → WORD Otros
# =========================================================
def ocr_a_word_otros(root, carpeta):
    imgs = _validar_imagenes(carpeta)
    if imgs is None:
        return

    v = VentanaProcesando(root, len(imgs))
    pipeline = OCRPipeline()

    sesion = pipeline.procesar_carpeta_ocr(
        carpeta=carpeta,
        tipo_exportacion="WORD_OTROS",
        nombre="OCR a Word Otros",
        on_imagen_procesada=lambda resultado: v.avanzar(resultado.archivo)
    )

    salida = exportar_otros_a_word(sesion, carpeta)

    v.cerrar()
    messagebox.showinfo("OK", f"Word otros generado:\n{salida}")