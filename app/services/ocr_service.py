# =========================================================
# ocr_service.py
# Servicio centralizado de OCR
# =========================================================

import os
import time
from datetime import datetime

from app.core.logger import obtener_logger, obtener_logger_texto_ocr
from app.services.ocr_quality_service import OCRQualityService
from app.models import OCRResult
from app.ocr.ocr_engine import ejecutar_ocr
from app.utils.texto import corregir_ocr, normalizar_parrafos
from app.ocr.revisor_filologico import revisar_texto_filologico
from app.services.ocr_structure_service import interpretar_estructura_ocr


logger = obtener_logger(__name__)
logger_texto_ocr = obtener_logger_texto_ocr()


def _normalizar_para_log(texto):
    """
    Prepara el texto para el log sin alterar el texto real del procesamiento.
    Mantiene saltos de línea y evita errores si el OCR devuelve None.
    """
    if texto is None:
        return ""

    return str(texto).replace("\r\n", "\n").replace("\r", "\n")


def _texto_con_lineas_numeradas(texto):
    """
    Devuelve el texto con numeración de líneas para facilitar la comparación
    contra la imagen escaneada.
    """
    texto = _normalizar_para_log(texto)
    lineas = texto.split("\n")

    if not lineas:
        return "0001 | "

    return "\n".join(
        f"{indice:04d} | {linea}"
        for indice, linea in enumerate(lineas, start=1)
    )


def registrar_texto_ocr(etapa, archivo, ruta, texto):
    """
    Registra en logs/ocr_text_trace.log el texto de una etapa del proceso.

    Este log es deliberadamente detallado para estudiar diferencias entre:
    - OCR puro
    - correcciones generales
    - procesamiento específico posterior

    Sirve para múltiples archivos porque cada bloque incluye archivo, ruta y etapa.
    """
    texto = _normalizar_para_log(texto)

    logger_texto_ocr.info(
        "\n"
        "============================================================\n"
        f"ETAPA: {etapa}\n"
        f"FECHA: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"ARCHIVO: {archivo}\n"
        f"RUTA: {ruta}\n"
        f"CARACTERES: {len(texto)}\n"
        f"LINEAS: {len(texto.splitlines())}\n"
        "---------------- TEXTO CON LINEAS NUMERADAS ----------------\n"
        f"{_texto_con_lineas_numeradas(texto)}\n"
        "---------------- TEXTO PURO DEL BLOQUE ----------------------\n"
        f"{texto}\n"
        "============================================================"
    )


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
    Además deja trazabilidad del texto OCR en logs/ocr_text_trace.log.
    """
    inicio = time.time()
    archivo = os.path.basename(ruta_imagen)

    resultado = OCRResult(
        archivo=archivo,
        ruta=ruta_imagen
    )

    try:
        texto_original = ejecutar_ocr(ruta_imagen)
        registrar_texto_ocr(
            etapa="01_OCR_PURO_TESSERACT",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_original
        )

        texto_estructurado = interpretar_estructura_ocr(texto_original)
        registrar_texto_ocr(
            etapa="02_ESTRUCTURA_OCR_SALTOS_PARRAFO",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_estructurado
        )

        texto_corregido = corregir_ocr(texto_estructurado)
        registrar_texto_ocr(
            etapa="03_CORRECCION_OCR_GENERAL",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_corregido
        )

        texto_normalizado = normalizar_parrafos(texto_corregido)
        registrar_texto_ocr(
            etapa="04_NORMALIZACION_PARRAFOS_GENERAL",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_normalizado
        )

        texto_revisado = revisar_texto_filologico(texto_normalizado)
        registrar_texto_ocr(
            etapa="05_REVISION_FILOLOGICA_GENERAL",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_revisado
        )

        quality = OCRQualityService()
        texto_final = quality.aplicar(texto_revisado)
        registrar_texto_ocr(
            etapa="06_TEXTO_TRANSFORMADO_GENERAL_FINAL",
            archivo=archivo,
            ruta=ruta_imagen,
            texto=texto_final
        )

        resultado.texto_original = texto_original
        resultado.texto = texto_final
        resultado.tiempo_ocr = time.time() - inicio

    except Exception as e:
        mensaje = f"Error procesando OCR de {archivo}: {e}"
        logger.exception(mensaje)
        resultado.errores.append(str(e))
        resultado.tiempo_ocr = time.time() - inicio

    return resultado
