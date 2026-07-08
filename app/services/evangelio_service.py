# =========================================================
# evangelio_service.py
# Servicio para procesamiento específico de evangelios
# =========================================================

from app.ocr.parser import extraer_encabezado, cortar_final, fecha_desde_archivo
from app.ocr.header_parser import HeaderParser
from app.services.paragraph_service import reconstruir_parrafos_evangelio
from app.services.ocr_noise_cleaner import limpiar_ruido_ocr
from app.services.ocr_rule_engine import corregir_texto_ocr
from app.services.ocr_service import registrar_texto_ocr


def _limpiar_cuerpo_evangelio(cuerpo):
    """
    Aplica la cadena de limpieza específica para el cuerpo del evangelio.

    Orden:
    1. Corta textos finales como 'Palabra del Señor'.
    2. Elimina ruido OCR aislado.
    3. Aplica reglas de corrección OCR.
    4. Reconstruye párrafos.
    """
    cuerpo = cortar_final(cuerpo)
    cuerpo = limpiar_ruido_ocr(cuerpo)
    cuerpo = corregir_texto_ocr(cuerpo)
    cuerpo = reconstruir_parrafos_evangelio(cuerpo)

    return cuerpo


def procesar_texto_evangelio(texto):
    """
    Compatibilidad: recibe texto y devuelve encabezado, cuerpo.
    Usa Parser V2 y, si falla, usa parser clásico.

    Esta función no recibe ruta ni nombre de archivo, por eso no registra
    trazabilidad detallada por archivo. La trazabilidad completa se hace en
    completar_resultado_evangelio(resultado).
    """
    parser = HeaderParser()
    resultado = parser.parse(texto)

    if resultado.encabezado:
        cuerpo = _limpiar_cuerpo_evangelio(resultado.texto_restante)
        return resultado.encabezado, cuerpo

    encabezado, cuerpo = extraer_encabezado(texto)
    cuerpo = _limpiar_cuerpo_evangelio(cuerpo)

    return encabezado, cuerpo


def obtener_fecha_evangelio(nombre_archivo):
    return fecha_desde_archivo(nombre_archivo)


def _registrar_etapa_evangelio(etapa, resultado, texto):
    """
    Registra una etapa específica del procesamiento de evangelios.
    Usa el mismo log de auditoría del OCR para que la comparación quede unificada.
    """
    registrar_texto_ocr(
        etapa=etapa,
        archivo=resultado.archivo,
        ruta=resultado.ruta,
        texto=texto
    )


def completar_resultado_evangelio(resultado):
    """
    Completa OCRResult usando Parser V2.
    Si Parser V2 falla, usa el parser clásico.

    Registra también el texto antes y después de las transformaciones
    específicas de evangelio, para poder comparar contra el OCR puro.
    """
    try:
        _registrar_etapa_evangelio(
            etapa="06_ENTRADA_A_PROCESAMIENTO_EVANGELIO",
            resultado=resultado,
            texto=resultado.texto
        )

        parser = HeaderParser()
        header = parser.parse(resultado.texto)

        if header.encabezado:
            _registrar_etapa_evangelio(
                etapa="07_CUERPO_DETECTADO_POR_HEADER_PARSER_ANTES_DE_LIMPIEZA",
                resultado=resultado,
                texto=header.texto_restante
            )

            resultado.encabezado = header.encabezado
            resultado.texto = _limpiar_cuerpo_evangelio(header.texto_restante)
            resultado.fecha = fecha_desde_archivo(resultado.archivo)

            _registrar_etapa_evangelio(
                etapa="08_TEXTO_FINAL_EVANGELIO_HEADER_PARSER",
                resultado=resultado,
                texto=(
                    f"FECHA: {resultado.fecha}\n"
                    f"ENCABEZADO: {resultado.encabezado}\n\n"
                    f"{resultado.texto}"
                )
            )
            return resultado

        encabezado, cuerpo = extraer_encabezado(resultado.texto)

        _registrar_etapa_evangelio(
            etapa="07_CUERPO_DETECTADO_POR_PARSER_CLASICO_ANTES_DE_LIMPIEZA",
            resultado=resultado,
            texto=cuerpo
        )

        resultado.encabezado = encabezado
        resultado.texto = _limpiar_cuerpo_evangelio(cuerpo)
        resultado.fecha = fecha_desde_archivo(resultado.archivo)

        _registrar_etapa_evangelio(
            etapa="08_TEXTO_FINAL_EVANGELIO_PARSER_CLASICO",
            resultado=resultado,
            texto=(
                f"FECHA: {resultado.fecha}\n"
                f"ENCABEZADO: {resultado.encabezado}\n\n"
                f"{resultado.texto}"
            )
        )

        if not encabezado:
            resultado.advertencias.append(
                "No se pudo detectar encabezado del evangelio"
            )

    except Exception as e:
        resultado.errores.append(str(e))

    return resultado
