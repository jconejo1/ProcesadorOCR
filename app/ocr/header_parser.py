# =========================================================
# header_parser.py
# Parser V2 para encabezados de evangelios
# Prioridad: detectar encabezados aun con errores OCR
# IMPORTANTE: conserva saltos de párrafo del cuerpo.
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
        """
        Detecta el encabezado del evangelio y devuelve el cuerpo restante.

        Corrección importante:
        - La versión anterior hacía texto.replace("\n", " ") en _normalizar().
        - Eso servía para detectar el encabezado, pero destruía los saltos de
          párrafo que ya venían bien desde la etapa OCR estructural.
        - Esta versión usa una copia compactada solo para detectar libro/cita,
          pero extrae el cuerpo desde una copia que conserva los saltos \n.
        """
        texto_original = texto or ""

        texto_preservado = self._preparar_texto_preservando_saltos(
            texto_original
        )

        texto_busqueda = self._compactar_para_busqueda(texto_preservado)

        libro = self._detectar_libro(texto_busqueda)
        abreviatura = self._abreviatura_de_libro(libro)
        cita = self._detectar_cita(texto_busqueda)

        if not libro or not cita:
            return HeaderResult(
                encabezado="",
                libro=libro or "",
                abreviatura=abreviatura or "",
                cita=cita or "",
                texto_restante=texto_original,
                confianza=0.0,
            )

        indice_cita = self._posicion_fin_cita_en_texto_preservado(
            texto_preservado,
            abreviatura
        )

        if indice_cita <= 0:
            return HeaderResult(
                encabezado="",
                libro=libro or "",
                abreviatura=abreviatura or "",
                cita=cita or "",
                texto_restante=texto_original,
                confianza=0.0,
            )

        texto_restante = texto_preservado[indice_cita:].strip()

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

    def _preparar_texto_preservando_saltos(self, texto):
        """
        Normaliza lo necesario para detectar encabezado/cita, pero conserva
        saltos de línea y saltos de párrafo.
        """
        texto = str(texto or "")
        texto = texto.replace("\r\n", "\n").replace("\r", "\n")
        texto = texto.replace("—", " ")
        texto = texto.replace("–", "-")

        # Limpia espacios horizontales, sin tocar los \n.
        texto = re.sub(r"[ \t]+", " ", texto)
        texto = re.sub(r"[ \t]*\n[ \t]*", "\n", texto)

        # Elimina basura OCR antes de la palabra Lectura, sin destruir saltos.
        texto = re.sub(
            r"^.*?(?=Lectura\s+del\s+santo\s+Evangelio)",
            "",
            texto,
            flags=re.IGNORECASE | re.DOTALL
        )

        texto = self._normalizar_referencias_biblicas(texto)
        return texto.strip()

    def _compactar_para_busqueda(self, texto):
        """
        Crea una copia de una sola línea solo para búsqueda/detección.
        Nunca debe usarse para devolver el cuerpo al Word.
        """
        texto = str(texto or "")
        texto = re.sub(r"\s+", " ", texto)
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

        patron = (
            r"\b(Mt|Mc|Lc|Jn)\s*"
            r"([0-9lIoO]+\s*,\s*"
            r"[0-9lIoO]+"
            r"(?:\s*[-–]\s*[0-9lIoO]+)?"
            r"(?:\s*\.\s*[0-9lIoO]+\s*[-–]\s*[0-9lIoO]+)?)"
        )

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
        patron = self._patron_cita()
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

    def _patron_cita(self):
        return (
            r"\b(Mt|Mc|Lc|Jn)\s*"
            r"(\d+)\s*,\s*"
            r"(\d+)"
            r"(?:\s*[-–]\s*(\d+))?"
            r"(?:\s*\.\s*(\d+)\s*[-–]\s*(\d+))?"
        )

    def _posicion_fin_cita_en_texto_preservado(self, texto, abreviatura):
        """
        Busca la cita dentro del texto que conserva saltos de línea y devuelve
        la posición real de fin para cortar el cuerpo sin compactarlo.
        """
        if not abreviatura:
            return 0

        patron = self._patron_cita()

        for m in re.finditer(patron, texto, re.IGNORECASE):
            if m.group(1).lower() == abreviatura.lower():
                return m.end()

        return 0
