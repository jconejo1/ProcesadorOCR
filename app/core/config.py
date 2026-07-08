# =========================================================
# config.py
# Configuración general del proyecto ProcesadorOCR
# =========================================================

import os
import sys
import pytesseract

# =========================================================
# RUTAS BASE
# =========================================================

# E:\desarrollos\python\ProcesadorOCR
ROOT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

APP_DIR = os.path.join(ROOT_DIR, "app")

RESOURCE_DIR = os.path.join(APP_DIR, "resources")

THIRD_PARTY_DIR = os.path.join(ROOT_DIR, "third_party")

DATA_DIR = os.path.join(ROOT_DIR, "data")

TEMP_DIR = os.path.join(DATA_DIR, "temp")

OUTPUT_DIR = os.path.join(DATA_DIR, "output")

LOG_DIR = os.path.join(ROOT_DIR, "logs")


# =========================================================
# FUNCIONES DE RUTAS
# =========================================================

def recurso(relativo):
    """
    Devuelve la ruta de un recurso de la aplicación
    (iconos, GIF, imágenes, etc.)
    """
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relativo)

    return os.path.join(RESOURCE_DIR, relativo)


def tercero(relativo):
    """
    Devuelve la ruta de librerías externas
    (Tesseract, etc.)
    """
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relativo)

    return os.path.join(THIRD_PARTY_DIR, relativo)


# =========================================================
# CONFIGURACIÓN DE TESSERACT
# =========================================================

TESSERACT_EXE = tercero(r"tesseract\tesseract.exe")

TESSDATA_DIR = tercero(r"tesseract\tessdata")

pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE

os.environ["TESSDATA_PREFIX"] = TESSDATA_DIR

os.environ["PATH"] += os.pathsep + os.path.dirname(TESSERACT_EXE)


# =========================================================
# OCR
# =========================================================

IDIOMA = "spa"

EXT_VALIDAS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".tif",
    ".tiff",
    ".bmp",
)


# =========================================================
# INFORMACIÓN DEL PROYECTO
# =========================================================

APP_NAME = "ProcesadorOCR"

VERSION = "1.0.0"