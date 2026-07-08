# =========================================================
# parser.py
# =========================================================

import re

def extraer_encabezado(texto):
    patron = (
        r"(Lectura del santo Evangelio según san\s+"
        r"(Mateo|Marcos|Lucas|Juan))\s+"
        r"(Mt|Mc|Lc|Jn)\s*"
        r"(\d+,\s*\d+(?:[-–]\d+)?)"
    )
    m = re.search(patron, texto, re.IGNORECASE)
    if not m:
        return "", texto
    return f"{m.group(1)} ({m.group(4)})", texto[m.end():].strip()

def cortar_final(texto):
    return re.sub(
        r"\bPalabra\s+(de\s+Dios|del\s+Señor)\b.*$",
        "",
        texto,
        flags=re.IGNORECASE | re.DOTALL,
    ).strip()

def fecha_desde_archivo(nombre):
    m = re.search(r"[Ee](\d{4})(\d{2})(\d{2})", nombre)
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else ""