# =========================================================
# ocr_quality_service.py
# Motor de calidad y limpieza OCR
# =========================================================

import json
import os
import re

from app.core.config import recurso


class OCRQualityService:
    def __init__(self, rules_file=None):
        self.rules_file = rules_file or recurso("ocr_rules.json")
        self.rules = self._cargar_reglas()

    def aplicar(self, texto):
        if not texto:
            return texto

        texto = self._aplicar_reemplazos(texto)
        texto = self._corregir_numeros_en_palabras(texto)

        return texto

    def _cargar_reglas(self):
        if not os.path.exists(self.rules_file):
            return {
                "replace": [],
                "character_confusions": []
            }

        with open(self.rules_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _aplicar_reemplazos(self, texto):
        for regla in self.rules.get("replace", []):
            if not regla.get("enabled", True):
                continue

            buscar = regla.get("find", "")
            reemplazar = regla.get("replace", "")

            if buscar:
                texto = texto.replace(buscar, reemplazar)

        return texto

    def _corregir_numeros_en_palabras(self, texto):
        reglas = [
            r for r in self.rules.get("character_confusions", [])
            if r.get("enabled", True)
            and r.get("scope") == "inside_word"
        ]

        if not reglas:
            return texto

        def corregir_palabra(match):
            palabra = match.group(0)

            # No tocar palabras que parecen citas o números reales
            if re.search(r"\d+,\s*\d+", palabra):
                return palabra

            nueva = palabra

            for regla in reglas:
                nueva = nueva.replace(
                    regla.get("find", ""),
                    regla.get("replace", "")
                )

            return nueva

        # Solo palabras que mezclan letras y números.
        patron = r"\b(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]*\d)(?=\w*[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])[\wÁÉÍÓÚÜÑáéíóúüñ]+\b"

        return re.sub(patron, corregir_palabra, texto)