# =========================================================
# csv_export_service.py
# Servicio de exportación a CSV
# =========================================================

import os
import csv


def exportar_evangelios_a_csv(sesion, carpeta):
    """
    Exporta una ProcessingSession de evangelios a un archivo CSV.
    """
    salida = os.path.join(carpeta, "evangelios.csv")

    with open(salida, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Fecha", "Evangelio", "Texto"])

        for resultado in sesion.resultados:
            writer.writerow([
                resultado.fecha,
                resultado.encabezado,
                resultado.texto
            ])

    return salida