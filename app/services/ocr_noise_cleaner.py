# =========================================================
# ocr_noise_cleaner.py
# Limpieza de caracteres basura generados por OCR
# =========================================================

import re


class OCRNoiseCleaner:
    """
    Elimina basura OCR aislada sin corregir palabras.
    No corrige ortografía.
    No reconstruye párrafos.
    """

    def limpiar(self, texto):
        if not texto:
            return ""

        texto = self._normalizar_espacios(texto)
        texto = self._limpiar_ruido_entre_oraciones(texto)
        texto = self._limpiar_ruido_antes_de_inicio_parrafo(texto)
        texto = self._limpiar_ruido_final(texto)

        return texto.strip()

    def _normalizar_espacios(self, texto):
        texto = texto.replace("\r\n", "\n").replace("\r", "\n")
        texto = re.sub(r"[ \t]+", " ", texto)
        return texto.strip()

    def _limpiar_ruido_entre_oraciones(self, texto):
        """
        Elimina ruido aislado después de cierre de oración o comillas.
        Ejemplos:
        ». o Él      -> ». Él
        ». OS Ella   -> ». Ella
        ». ( Ella    -> ». Ella
        ». a Él      -> ». Él
        """
        reglas = [
            (r"([.»])\s+o\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
            (r"([.»])\s+OS\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
            (r"([.»])\s+\(\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
            (r"([.»])\s+a\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
            (r"([.»])\s+e\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
            (r"([.»])\s+“\s+([A-ZÁÉÍÓÚÑ¿¡])", r"\1 \2"),
        ]

        for patron, reemplazo in reglas:
            texto = re.sub(patron, reemplazo, texto)

        return texto

    def _limpiar_ruido_antes_de_inicio_parrafo(self, texto):
        """
        Elimina caracteres basura pegados antes de inicios conocidos.
        Ejemplos:
        o ¿Habéis entendido -> ¿Habéis entendido
        a Él les dijo        -> Él les dijo
        """
        inicios = [
            "En aquel tiempo",
            "El primer día",
            "Echó a correr",
            "Estaba María",
            "Mientras lloraba",
            "Ellos le preguntan",
            "Ella les contesta",
            "Dicho esto",
            "Jesús le dice",
            "Ella se vuelve",
            "María la Magdalena",
            "Uno se lo avisó",
            "Pero él contestó",
            "Él contestó",
            "Él les contestó",
            "Y, extendiendo",
            "Él que haga",
            "Esto significa",
            "Lo sembrado",
            "Los otros diez",
            "Contestaron",
            "Él les dijo",
            "Igual que",
            "El reino de los cielos",
            "Lo mismo sucederá",
            "Ellos le responden",
            "Cuando juzguen",
            "Los hombres de Nínive",
            "Pero Jesús replicó",
            "Jesús replicó",
            "Él les preguntó",
            "Ella contestó",
            "Y llamándolos",
            "¿Habéis entendido"
        ]

        for inicio in inicios:
            texto = re.sub(
                rf"\b[oae]\s+({re.escape(inicio)})",
                r"\1",
                texto,
                flags=re.IGNORECASE
            )

            texto = re.sub(
                rf"\bOS\s+({re.escape(inicio)})",
                r"\1",
                texto
            )

            texto = re.sub(
                rf"\(\s+({re.escape(inicio)})",
                r"\1",
                texto
            )

        return texto

    def _limpiar_ruido_final(self, texto):
        """
        Elimina basura OCR al final del texto.
        """
        texto = re.sub(r"\s+E\s+O,?\s*$", "", texto)
        texto = re.sub(r"\s+o\s*$", "", texto)
        texto = re.sub(r"\s+OS\s*$", "", texto)
        return texto.strip()


def limpiar_ruido_ocr(texto):
    cleaner = OCRNoiseCleaner()
    return cleaner.limpiar(texto)