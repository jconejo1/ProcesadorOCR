# =========================================================
# ocr_rule_engine.py
# Motor de reglas para corrección de texto OCR
# =========================================================

import json
import os
import re

from app.core.config import recurso


class OCRRuleEngine:
    def __init__(self, rules_file=None):
        self.rules_file = rules_file or recurso("ocr_text_rules.json")
        self.rules = self._cargar_reglas()

    def aplicar(self, texto):
        if not texto:
            return ""

        for regla in self.rules:
            if not regla.get("enabled", True):
                continue

            patron = regla.get("pattern", "")
            reemplazo = regla.get("replace", "")

            if not patron:
                continue

            texto = re.sub(
                patron,
                reemplazo,
                texto,
                flags=re.IGNORECASE
            )

        return texto.strip()

    def _cargar_reglas(self):
        if not os.path.exists(self.rules_file):
            return []

        with open(self.rules_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data.get("rules", [])


def corregir_texto_ocr(texto):
    engine = OCRRuleEngine()
    return engine.aplicar(texto)