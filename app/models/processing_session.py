# =========================================================
# processing_session.py
# Modelo de sesión de procesamiento
# =========================================================

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from app.models.ocr_result import OCRResult


@dataclass
class ProcessingSession:
    id: str = field(default_factory=lambda: str(uuid4()))
    nombre: str = ""
    carpeta: str = ""
    tipo_exportacion: str = ""

    fecha_inicio: datetime = field(default_factory=datetime.now)
    fecha_fin: Optional[datetime] = None

    resultados: List[OCRResult] = field(default_factory=list)
    errores: List[str] = field(default_factory=list)

    def agregar_resultado(self, resultado: OCRResult):
        self.resultados.append(resultado)

    def agregar_error(self, error: str):
        self.errores.append(error)

    def finalizar(self):
        self.fecha_fin = datetime.now()

    @property
    def total_resultados(self):
        return len(self.resultados)

    @property
    def total_errores(self):
        return len(self.errores) + sum(len(r.errores) for r in self.resultados)

    @property
    def correcta(self):
        return self.total_errores == 0