# =========================================================
# logger.py
# Sistema centralizado de logging
# =========================================================

import logging
import os
from logging.handlers import RotatingFileHandler

from app.core.config import LOG_DIR, APP_NAME


def _crear_manejador_archivo(nombre_archivo, max_bytes, backup_count):
    os.makedirs(LOG_DIR, exist_ok=True)

    log_file = os.path.join(LOG_DIR, nombre_archivo)

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    manejador_archivo = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8"
    )

    manejador_archivo.setFormatter(formato)
    return manejador_archivo


def obtener_logger(nombre=APP_NAME):
    """
    Logger general de la aplicación.
    Archivo: logs/procesadorocr.log
    """
    logger = logging.getLogger(nombre)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.addHandler(
        _crear_manejador_archivo(
            nombre_archivo="procesadorocr.log",
            max_bytes=5 * 1024 * 1024,
            backup_count=5
        )
    )

    return logger


def obtener_logger_texto_ocr():
    """
    Logger especializado para auditoría del texto OCR.

    Se guarda separado del log general para poder estudiar con calma:
    - texto puro reconocido por Tesseract
    - texto después de transformaciones generales
    - texto final después del procesamiento específico

    Archivo: logs/ocr_text_trace.log
    """
    logger = logging.getLogger(f"{APP_NAME}.OCR_TEXT_TRACE")

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.addHandler(
        _crear_manejador_archivo(
            nombre_archivo="ocr_text_trace.log",
            max_bytes=20 * 1024 * 1024,
            backup_count=10
        )
    )

    return logger
