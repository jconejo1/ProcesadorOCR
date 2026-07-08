# =========================================================
# ocr_engine.py
# =========================================================

import cv2
import pytesseract
from app.core.config import IDIOMA

def limpiar_imagen_para_ocr(ruta):
    img = cv2.imread(ruta)
    img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)

    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        15,
        10
    )

    thresh = cv2.copyMakeBorder(thresh, 10, 10, 10, 10,
                                cv2.BORDER_CONSTANT, value=255)

    return thresh

def ejecutar_ocr(ruta):
    img = limpiar_imagen_para_ocr(ruta)
    config = "--oem 3 --psm 6"

    return pytesseract.image_to_string(
        img,
        lang=IDIOMA,
        config=config
    )