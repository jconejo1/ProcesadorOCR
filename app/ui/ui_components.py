# =========================================================
# ui_components.py
# =========================================================

from tkinter import Toplevel, Label, ttk
from PIL import Image, ImageTk, ImageSequence
from app.core.config import recurso

class VentanaProcesando:
    def __init__(self, root, total):
        self.top = Toplevel(root)
        self.top.title("Procesando")
        self.top.geometry("420x320")

        self.activa = True
        self.after_id = None

        Label(self.top, text="Procesando imágenes…").pack(pady=10)

        gif = Image.open(recurso("procesando.gif"))
        self.frames = [ImageTk.PhotoImage(f.copy()) for f in ImageSequence.Iterator(gif)]

        self.lbl = Label(self.top)
        self.lbl.pack()

        self.i = 0
        self.animar()

        self.pb = ttk.Progressbar(self.top, length=360, maximum=total)
        self.pb.pack(pady=10)

        self.info = Label(self.top, text="")
        self.info.pack()

    def animar(self):
        if not self.activa:
            return

        try:
            if self.top.winfo_exists() and self.lbl.winfo_exists():
                self.lbl.config(image=self.frames[self.i])
                self.i = (self.i + 1) % len(self.frames)
                self.after_id = self.top.after(100, self.animar)
        except Exception:
            return

    def avanzar(self, txt):
        try:
            if self.top.winfo_exists():
                self.pb["value"] += 1
                self.info.config(text=txt)
                self.top.update_idletasks()
        except Exception:
            pass

    def cerrar(self):
        self.activa = False

        try:
            if self.after_id:
                self.top.after_cancel(self.after_id)
        except Exception:
            pass

        try:
            if self.top.winfo_exists():
                self.top.destroy()
        except Exception:
            pass