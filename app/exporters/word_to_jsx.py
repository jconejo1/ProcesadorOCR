# =========================================================
# word_to_jsx.py
# =========================================================

from docx import Document
import os
from tkinter import filedialog, messagebox

# ==============================
# FUNCIONES
# ==============================
def normalizar_fecha(fecha):
    try:
        dia, mes, anio = fecha.split("/")
        return f"{anio}{mes}{dia}"
    except:
        return "sin_fecha"

def escapar_js(texto):
    texto = texto.replace("\\", "\\\\")
    texto = texto.replace('"', '\\"')

    texto = texto.replace("\r\n", "\n")
    texto = texto.replace("\n\n", "\n")
    texto = texto.replace("\n", "\\r")

    return texto.strip()

def generar_jsx(fecha, titulo, cuerpo):
    return f'''var doc = app.activeDocument;

function reemplazarTexto(buscar, nuevoTexto) {{
    var textos = doc.textFrames;

    for (var i = 0; i < textos.length; i++) {{
        var contenido = textos[i].contents;
        contenido = contenido.replace(/\\r|\\n/g, "").replace(/^\\s+|\\s+$/g, "");

        if (contenido.indexOf(buscar) !== -1) {{
            textos[i].contents = nuevoTexto;
        }}
    }}
}}

reemplazarTexto("{{{{TITULO}}}}", "{titulo}");
reemplazarTexto("{{{{FECHA}}}}", "{fecha}");
reemplazarTexto("{{{{CUERPO}}}}", "{cuerpo}");
'''

# ==============================
# PROCESO PRINCIPAL (INTEGRADO UI)
# ==============================
def word_a_jsx(root):
    archivo = filedialog.askopenfilename(
        title="Seleccionar archivo Word",
        filetypes=[("Archivos Word", "*.docx")]
    )

    if not archivo:
        return

    carpeta_salida = os.path.dirname(archivo)

    try:
        doc = Document(archivo)
        tabla = doc.tables[0]

        for fila in tabla.rows[1:]:
            fecha = fila.cells[0].text.strip()
            titulo = escapar_js(fila.cells[1].text)
            cuerpo = escapar_js(fila.cells[2].text)

            nombre_archivo = normalizar_fecha(fecha) + ".jsx"
            ruta_salida = os.path.join(carpeta_salida, nombre_archivo)

            with open(ruta_salida, "w", encoding="utf-8") as f:
                f.write(generar_jsx(fecha, titulo, cuerpo))

        messagebox.showinfo("OK", f"JSX generados en:\n{carpeta_salida}")

    except Exception as e:
        messagebox.showerror("Error", str(e))