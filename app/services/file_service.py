# =========================================================
# file_service.py
# Servicios para manejo de archivos
# =========================================================

import os

from app.core.config import EXT_VALIDAS


def obtener_imagenes_validas(carpeta):
    """
    Devuelve una lista ordenada de imágenes válidas dentro de una carpeta.
    """
    return [
        archivo
        for archivo in sorted(os.listdir(carpeta))
        if archivo.lower().endswith(EXT_VALIDAS)
    ]


def ruta_archivo(carpeta, archivo):
    """
    Construye la ruta completa de un archivo dentro de una carpeta.
    """
    return os.path.join(carpeta, archivo)