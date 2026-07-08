# =========================================================
# header_parser.py
# Parser V2 para encabezados de evangelios
# Prioridad: detectar encabezados aun con errores OCR
# =========================================================

import re
from dataclasses import dataclass


@dataclass
class HeaderResult:
    encabezado: str = ""
    libro: str = ""
    abreviatura: str = ""
    cita: str = ""
    texto_restante: str = ""
    confianza: float = 0.0


class HeaderParser:
    LIBROS = {
        "mateo": "Mateo",
        "marcos": "Marcos",
        "lucas": "Lucas",
        "juan": "Juan",
    }

    ABREVIATURAS = {
        "mateo": "Mt",
        "marcos": "Mc",
        "lucas": "Lc",
        "juan": "Jn",
    }

    def parse(self, texto):
        texto_normalizado = self._normalizar(texto)

        libro = self._detectar_libro(texto_normalizado)
        abreviatura = self._abreviatura_de_libro(libro)

        texto_normalizado = self._normalizar_referencias_biblicas(
            texto_normalizado
        )

        cita = self._detectar_cita(texto_normalizado)

        if not libro or not cita:
            return HeaderResult(
                encabezado="",
                libro=libro or "",
                abreviatura=abreviatura or "",
                cita=cita or "",
                texto_restante=texto,
                confianza=0.0,
            )

        indice_cita = self._posicion_fin_cita(
            texto_normalizado,
            abreviatura,
            cita
        )

        texto_restante = texto_normalizado[indice_cita:].strip()

        encabezado = (
            f"Lectura del santo Evangelio según san {libro} "
            f"({cita})"
        )

        return HeaderResult(
            encabezado=encabezado,
            libro=libro,
            abreviatura=abreviatura,
            cita=cita,
            texto_restante=texto_restante,
            confianza=0.90,
        )

    def _normalizar(self, texto):
        texto = texto.replace("\n", " ")
        texto = texto.replace("—", " ")
        texto = texto.replace("–", "-")
        texto = re.sub(r"\s+", " ", texto)

        # Elimina basura OCR antes de la palabra Lectura
        texto = re.sub(
            r"^.*?(?=Lectura\s+del\s+santo\s+Evangelio)",
            "",
            texto,
            flags=re.IGNORECASE
        )

        return texto.strip()

    def _normalizar_referencias_biblicas(self, texto):
        """
        Corrige errores OCR frecuentes en referencias bíblicas.

        Ejemplos:
        Mtl2,46-50  -> Mt12,46-50
        Mtl3,10-17  -> Mt13,10-17
        Jn2o,1-2    -> Jn20,1-2
        """
        def corregir(match):
            abrev = match.group(1)
            referencia = match.group(2)

            referencia = referencia.replace("l", "1")
            referencia = referencia.replace("I", "1")
            referencia = referencia.replace("O", "0")
            referencia = referencia.replace("o", "0")

            return f"{abrev}{referencia}"

        patron = r"\b(Mt|Mc|Lc|Jn)\s*([0-9lIoO]+,\s*[0-9lIoO]+(?:\s*[-–]\s*[0-9lIoO]+)?(?:\s*\.\s*[0-9lIoO]+\s*[-–]\s*[0-9lIoO]+)?)"

        return re.sub(patron, corregir, texto, flags=re.IGNORECASE)

    def _detectar_libro(self, texto):
        texto_min = texto.lower()

        for clave, nombre in self.LIBROS.items():
            patron = rf"evangelio\s+seg[uú]n\s+san\s+{clave}"
            if re.search(patron, texto_min, re.IGNORECASE):
                return nombre

        return ""

    def _abreviatura_de_libro(self, libro):
        if not libro:
            return ""

        libro_min = libro.lower()

        for clave, abrev in self.ABREVIATURAS.items():
            if clave == libro_min:
                return abrev

        return ""

    def _detectar_cita(self, texto):
        """
        Devuelve la cita sin abreviatura.

        Ejemplo:
        Mt12,46-50 -> 12, 46-50
        Jn20,1-2. 11-18 -> 20, 1-2. 11-18
        """
        patron = (
            r"\b(Mt|Mc|Lc|Jn)\s*"
            r"(\d+)\s*,\s*"
            r"(\d+)"
            r"(?:\s*[-–]\s*(\d+))?"
            r"(?:\s*\.\s*(\d+)\s*[-–]\s*(\d+))?"
        )

        m = re.search(patron, texto, re.IGNORECASE)

        if not m:
            return ""

        capitulo = m.group(2)
        versiculo_inicio = m.group(3)
        versiculo_fin = m.group(4)
        segundo_inicio = m.group(5)
        segundo_fin = m.group(6)

        cita = f"{capitulo}, {versiculo_inicio}"

        if versiculo_fin:
            cita += f"-{versiculo_fin}"

        if segundo_inicio and segundo_fin:
            cita += f". {segundo_inicio}-{segundo_fin}"

        return cita

    def _posicion_fin_cita(self, texto, abreviatura, cita):
        if not abreviatura or not cita:
            return 0

        patron = re.escape(f"{abreviatura}{cita}")
        patron = patron.replace(r"\,", r"\s*,\s*")
        patron = patron.replace(r"\-", r"\s*[-–]\s*")
        patron = patron.replace(r"\.", r"\s*\.\s*")

        m = re.search(patron, texto, re.IGNORECASE)

        if m:
            return m.end()

        patron = re.escape(f"{abreviatura} {cita}")
        patron = patron.replace(r"\ ", r"\s*")
        patron = patron.replace(r"\,", r"\s*,\s*")
        patron = patron.replace(r"\-", r"\s*[-–]\s*")
        patron = patron.replace(r"\.", r"\s*\.\s*")

        m = re.search(patron, texto, re.IGNORECASE)

        if m:
            return m.end()

        return 0