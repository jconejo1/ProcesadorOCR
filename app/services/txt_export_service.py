# =========================================================
# txt_export_service.py
# Servicio de exportación a TXT
# =========================================================

import os


def exportar_resultados_a_txt(sesion, carpeta):
    """
    Exporta una ProcessingSession a un archivo TXT.
    """
    salida = os.path.join(carpeta, "resultado_ocr.txt")

    with open(salida, "w", encoding="utf-8") as f:
        for resultado in sesion.resultados:
            f.write("=====================================\n")
            f.write(f"Archivo: {resultado.archivo}\n")
            f.write("=====================================\n")
            f.write(resultado.texto + "\n\n")

    return salida