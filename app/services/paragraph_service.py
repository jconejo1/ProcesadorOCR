# =========================================================
# paragraph_service.py
# Reconstrucción configurable de párrafos
# =========================================================

import json
import os
import re

from app.core.config import recurso


class ParagraphRebuilder:
    def __init__(self, rules_file=None):
        self.rules_file = rules_file or recurso("paragraph_patterns.json")
        self.patterns = self._cargar_patrones()

    def reconstruir(self, texto, perfil="evangelios"):
        if not texto:
            return ""

        patrones = self.patterns.get(perfil, [])

        texto = self._normalizar_texto_base(texto)

        if not patrones:
            return texto.strip()

        posiciones = self._buscar_posiciones_patrones(texto, patrones)
        texto = self._insertar_saltos_en_posiciones(texto, posiciones)
        texto = self._limpiar_saltos(texto)

        return texto.strip()

    def _cargar_patrones(self):
        if not os.path.exists(self.rules_file):
            return {}

        with open(self.rules_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _normalizar_texto_base(self, texto):
        """
        Normaliza espacios sin destruir completamente la estructura.
        """
        texto = texto.replace("\r\n", "\n").replace("\r", "\n")
        texto = re.sub(r"[ \t]+", " ", texto)

        lineas = [
            linea.strip()
            for linea in texto.splitlines()
            if linea.strip()
        ]

        texto = " ".join(lineas)

        texto = re.sub(r"\s+", " ", texto)

        return texto.strip()

    def _buscar_posiciones_patrones(self, texto, patrones):
        """
        Busca todas las posiciones donde debe iniciar un nuevo párrafo.
        """
        posiciones = set()

        for patron in patrones:
            patron_regex = re.escape(patron)

            for match in re.finditer(patron_regex, texto, flags=re.IGNORECASE):
                inicio = match.start()

                if inicio == 0:
                    continue

                if self._ya_tiene_salto_antes(texto, inicio):
                    continue

                if self._esta_dentro_de_palabra(texto, inicio):
                    continue

                posiciones.add(inicio)

        return sorted(posiciones)

    def _ya_tiene_salto_antes(self, texto, posicion):
        """
        Verifica si antes de la posición ya existe un salto de párrafo.
        """
        previo = texto[max(0, posicion - 3):posicion]
        return "\n" in previo

    def _esta_dentro_de_palabra(self, texto, posicion):
        """
        Evita cortar dentro de una palabra.
        """
        if posicion == 0:
            return False

        anterior = texto[posicion - 1]

        return anterior.isalpha()

    def _insertar_saltos_en_posiciones(self, texto, posiciones):
        """
        Inserta saltos desde el final hacia el inicio para no alterar índices.
        Deja dos líneas en blanco entre párrafos.
        """
        for posicion in reversed(posiciones):
            texto = texto[:posicion].rstrip() + "\n\n\n" + texto[posicion:].lstrip()

        return texto

    def _limpiar_saltos(self, texto):
        texto = re.sub(r"\n{4,}", "\n\n\n", texto)
        texto = re.sub(r"[ \t]+\n", "\n", texto)
        texto = re.sub(r"\n[ \t]+", "\n", texto)
        return texto.strip()


def reconstruir_parrafos_evangelio(texto):
    rebuilder = ParagraphRebuilder()
    return rebuilder.reconstruir(texto, perfil="evangelios")