# =========================================================
# ocr_service.py
# Servicio centralizado de OCR
# =========================================================

import os
import time
from app.services.ocr_quality_service import OCRQualityService
from app.models import OCRResult
from app.ocr.ocr_engine import ejecutar_ocr
from app.utils.texto import corregir_ocr, normalizar_parrafos
from app.ocr.revisor_filologico import revisar_texto_filologico


def procesar_imagen_ocr(ruta_imagen):
    """
    Ejecuta OCR sobre una imagen y devuelve el texto corregido,
    normalizado y revisado filológicamente.

    NOTA:
    Por compatibilidad con exportadores.py, esta función sigue
    devolviendo texto.
    """
    resultado = procesar_imagen_ocr_resultado(ruta_imagen)
    return resultado.texto


def procesar_imagen_ocr_resultado(ruta_imagen):
    """
    Ejecuta OCR sobre una imagen y devuelve un OCRResult.
    """
    inicio = time.time()

    resultado = OCRResult(
        archivo=os.path.basename(ruta_imagen),
        ruta=ruta_imagen
    )

    try:
        texto_original = ejecutar_ocr(ruta_imagen)

        texto = corregir_ocr(texto_original)
        texto = normalizar_parrafos(texto)
        texto = revisar_texto_filologico(texto)

        quality = OCRQualityService()
        texto = quality.aplicar(texto)

        resultado.texto_original = texto_original
        resultado.texto = texto
        resultado.tiempo_ocr = time.time() - inicio

    except Exception as e:
        resultado.errores.append(str(e))
        resultado.tiempo_ocr = time.time() - inicio

    return resultado