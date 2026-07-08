# =========================================================
# ocr_result.py
# Modelo de datos del resultado de OCR
# =========================================================

from dataclasses import dataclass, field
from typing import List


@dataclass
class OCRResult:
    """
    Representa toda la información generada durante el
    procesamiento de una imagen.
    """

    # Información del archivo
    archivo: str = ""
    ruta: str = ""

    # Información obtenida del OCR
    texto_original: str = ""
    texto: str = ""

    # Información específica del evangelio
    encabezado: str = ""
    fecha: str = ""

    # Información del procesamiento
    tiempo_ocr: float = 0.0

    # Mensajes y errores
    advertencias: List[str] = field(default_factory=list)
    errores: List[str] = field(default_factory=list)

    @property
    def correcto(self):
        return len(self.errores) == 0