# =========================================================
# ocr_pipeline.py
# Pipeline central de procesamiento OCR
# =========================================================

from app.models import ProcessingSession
from app.services.ocr_service import procesar_imagen_ocr_resultado
from app.services.evangelio_service import completar_resultado_evangelio
from app.services.file_service import obtener_imagenes_validas, ruta_archivo


class OCRPipeline:
    """
    Orquesta el flujo completo de procesamiento OCR.
    """

    def crear_sesion(self, carpeta="", tipo_exportacion="", nombre=""):
        return ProcessingSession(
            nombre=nombre,
            carpeta=carpeta,
            tipo_exportacion=tipo_exportacion
        )

    def procesar_imagen(self, ruta_imagen):
        resultado = procesar_imagen_ocr_resultado(ruta_imagen)
        return resultado

    def procesar_evangelio(self, ruta_imagen):
        resultado = procesar_imagen_ocr_resultado(ruta_imagen)
        resultado = completar_resultado_evangelio(resultado)
        return resultado

    def procesar_evangelio_en_sesion(self, sesion, ruta_imagen):
        resultado = self.procesar_evangelio(ruta_imagen)
        sesion.agregar_resultado(resultado)
        return resultado

    def procesar_carpeta_evangelios(
        self,
        carpeta,
        tipo_exportacion="WORD_EVANGELIOS",
        nombre="OCR a Evangelios",
        on_imagen_procesada=None
    ):
        """
        Procesa todas las imágenes válidas de una carpeta como evangelios
        y devuelve una ProcessingSession finalizada.
        """
        sesion = self.crear_sesion(
            carpeta=carpeta,
            tipo_exportacion=tipo_exportacion,
            nombre=nombre
        )

        try:
            imgs = obtener_imagenes_validas(carpeta)

            for img in imgs:
                ruta = ruta_archivo(carpeta, img)
                resultado = self.procesar_evangelio_en_sesion(sesion, ruta)

                if on_imagen_procesada:
                    on_imagen_procesada(resultado)

        except Exception as e:
            sesion.agregar_error(str(e))

        finally:
            sesion.finalizar()

        return sesion
    
    def procesar_carpeta_ocr(
        self,
        carpeta,
        tipo_exportacion="WORD_OTROS",
        nombre="OCR General",
        on_imagen_procesada=None
    ):
        """
        Procesa todas las imágenes válidas de una carpeta con OCR general
        y devuelve una ProcessingSession finalizada.
        """
        sesion = self.crear_sesion(
            carpeta=carpeta,
            tipo_exportacion=tipo_exportacion,
            nombre=nombre
        )

        try:
            imgs = obtener_imagenes_validas(carpeta)

            for img in imgs:
                ruta = ruta_archivo(carpeta, img)
                resultado = self.procesar_imagen(ruta)
                sesion.agregar_resultado(resultado)

                if on_imagen_procesada:
                    on_imagen_procesada(resultado)

        except Exception as e:
            sesion.agregar_error(str(e))

        finally:
            sesion.finalizar()

        return sesion