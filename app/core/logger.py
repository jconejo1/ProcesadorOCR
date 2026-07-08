# =========================================================
# logger.py
# Sistema centralizado de logging
# =========================================================

import logging
import os
from logging.handlers import RotatingFileHandler

from app.core.config import LOG_DIR, APP_NAME


def obtener_logger(nombre=APP_NAME):
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(nombre)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    log_file = os.path.join(LOG_DIR, "procesadorocr.log")

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    manejador_archivo = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )

    manejador_archivo.setFormatter(formato)
    logger.addHandler(manejador_archivo)

    return logger