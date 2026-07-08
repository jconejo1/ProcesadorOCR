# =========================================================
# paragraph_service.py
# Reconstrucción genérica de párrafos
# =========================================================

import re


class ParagraphRebuilder:
    """
    Reconstruye párrafos de forma genérica, sin depender de patrones
    específicos de evangelios ni de un archivo paragraph_patterns.json.

    Principios:
    - Conserva los saltos de párrafo que ya llegaron desde OCRStructureService.
    - Une líneas internas de un mismo párrafo, porque el OCR suele cortar
      visualmente cada línea de la imagen.
    - No inserta párrafos por palabras religiosas, nombres propios ni frases
      de un documento particular.
    - El separador lógico entre párrafos será siempre \n\n\n:
      párrafo + dos líneas en blanco + párrafo.
    """

    def reconstruir(self, texto, perfil=None):
        if not texto:
            return ""

        texto = self._normalizar_saltos_y_espacios(texto)
        texto = self._eliminar_lineas_basura_estructural(texto)
        bloques = self._separar_bloques_logicos(texto)
        bloques = [self._unir_lineas_de_bloque(b) for b in bloques]
        bloques = [b.strip() for b in bloques if b and b.strip()]

        return "\n\n\n".join(bloques).strip()

    def _normalizar_saltos_y_espacios(self, texto):
        texto = str(texto).replace("\r\n", "\n").replace("\r", "\n")
        texto = re.sub(r"[ \t]+", " ", texto)
        texto = re.sub(r"[ \t]*\n[ \t]*", "\n", texto)
        texto = re.sub(r"\n{4,}", "\n\n\n", texto)
        return texto.strip()

    def _eliminar_lineas_basura_estructural(self, texto):
        """
        Elimina líneas que solo contienen marcas OCR de columnas/separadores.
        No elimina caracteres dentro de líneas con texto real; eso lo debe
        resolver ocr_structure_service.py antes de esta etapa.
        """
        lineas_limpias = []

        for linea in texto.split("\n"):
            limpia = linea.strip()
            compacta = re.sub(r"\s+", "", limpia)

            if compacta and re.fullmatch(r"[|│¦┃︱Iil1!/]+", compacta):
                continue

            if compacta in {"o", "O", "0"}:
                continue

            lineas_limpias.append(linea)

        return "\n".join(lineas_limpias).strip()

    def _separar_bloques_logicos(self, texto):
        """
        Divide solo donde hay uno o más renglones en blanco.
        Esto permite conservar los saltos creados por la etapa estructural.
        """
        return re.split(r"\n{2,}", texto)

    def _unir_lineas_de_bloque(self, bloque):
        """
        Une líneas internas de un mismo bloque.

        Ejemplo OCR:
            En aquel tiempo, algunos escribas
            y fariseos dijeron...

        Resultado:
            En aquel tiempo, algunos escribas y fariseos dijeron...
        """
        lineas = [l.strip() for l in bloque.split("\n") if l.strip()]
        texto = " ".join(lineas)
        texto = re.sub(r"\s+", " ", texto)
        return texto.strip()


def reconstruir_parrafos_evangelio(texto):
    """
    Nombre conservado por compatibilidad con evangelio_service.py.
    La reconstrucción ya no es específica de evangelios.
    """
    rebuilder = ParagraphRebuilder()
    return rebuilder.reconstruir(texto)
