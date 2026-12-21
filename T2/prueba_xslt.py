"""Script provisional: aplica plantillas/consulta1.xslt a resultados/consulta1.xml.

Se usó para probar la plantilla XSLT de la consulta 1 por separado.
En el programa definitivo este paso lo hace main.py con la opción -x.
"""

from pathlib import Path

from lxml import etree

# Directorio de trabajo
directorio = Path(__file__).resolve().parent

# Rutas de los archivos
ruta_xml = directorio / "resultados" / "consulta1.xml"
ruta_xslt = directorio / "plantillas" / "consulta1.xslt"
ruta_html = directorio / "resultados" / "consulta1.html"

# Cargar el documento XML
xml = etree.parse(str(ruta_xml))

# Cargar la plantilla XSLT
xslt = etree.parse(str(ruta_xslt))

# Crear el transformador
transformador = etree.XSLT(xslt)

# Aplicar la transformación
resultado = transformador(xml)

# Guardar el resultado HTML
resultado.write_output(str(ruta_html))

print(f"HTML generado correctamente: {ruta_html}")
