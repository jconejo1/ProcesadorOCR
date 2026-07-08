# =========================================================
# application.py
# Clase principal de la aplicación ProcesadorOCR
# =========================================================

from tkinter import Tk, Button, filedialog
import threading

from app.core.logger import obtener_logger

from app.exporters.exportadores import (
    ocr_a_word_Evangelios,
    ocr_a_csv,
    ocr_a_txt,
    ocr_a_word_otros
)

from app.exporters.word_to_jsx import word_a_jsx


class ProcesadorOCRApp:
    def __init__(self):
        self.logger = obtener_logger(__name__)
        self.root = Tk()
        self.root.title("EvangeliosOCR")
        self.root.geometry("440x400")

    def run(self):
        self.logger.info("Iniciando interfaz principal")
        self.crear_botones()
        self.root.mainloop()

    def crear_botones(self):
        Button(
            self.root,
            text="📷 OCR imágenes → Word Evangelios",
            width=38,
            command=self.ejecutar_en_hilo(
                lambda: self.ejecutar_con_carpeta(ocr_a_word_Evangelios)
            )
        ).pack(pady=8)

        # Button(
        #     self.root,
        #     text="📊 OCR imágenes → CSV",
        #     width=38,
        #     command=self.ejecutar_en_hilo(
        #         lambda: self.ejecutar_con_carpeta(ocr_a_csv)
        #     )
        # ).pack(pady=8)

        # Button(
        #     self.root,
        #     text="📝 OCR imágenes → TXT",
        #     width=38,
        #     command=self.ejecutar_en_hilo(
        #         lambda: self.ejecutar_con_carpeta(ocr_a_txt)
        #     )
        # ).pack(pady=8)

        Button(
            self.root,
            text="📷 OCR imágenes → Word Otros",
            width=38,
            command=self.ejecutar_en_hilo(
                lambda: self.ejecutar_con_carpeta(ocr_a_word_otros)
            )
        ).pack(pady=8)

        Button(
            self.root,
            text="🧩 Word → JSX",
            width=38,
            command=self.ejecutar_en_hilo(
                lambda: word_a_jsx(self.root)
            )
        ).pack(pady=8)

    def ejecutar_en_hilo(self, funcion):
        def wrapper():
            threading.Thread(target=funcion, daemon=True).start()

        return wrapper

    def ejecutar_con_carpeta(self, funcion):
        carpeta = filedialog.askdirectory()

        if not carpeta:
            self.logger.info("Selección de carpeta cancelada por el usuario")
            return

        funcion(self.root, carpeta)