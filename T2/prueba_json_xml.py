"""Script provisional: convierte resultados/consulta1.json a XML.

Se usó para probar la conversión antes de tener el programa completo.
La versión definitiva está en conversion_xml.py (la usa main.py).
"""

import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path


def convertir_xml(padre, datos):
    """Convierte recursivamente datos JSON en elementos XML."""

    if isinstance(datos, dict):
        if "$oid" in datos:
            padre.text = datos["$oid"]

        elif "$date" in datos:
            fecha = datos["$date"]

            if isinstance(fecha, dict):
                milisegundos = int(fecha["$numberLong"])
                fecha = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(
                    milliseconds=milisegundos
                )

                padre.text = fecha.isoformat()
            else:
                padre.text = fecha

        elif "$numberLong" in datos:
            padre.text = datos["$numberLong"]

        else:
            for clave, valor in datos.items():
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", clave):
                    elemento = ET.SubElement(padre, clave)
                else:
                    elemento = ET.SubElement(padre, "campo", {"nombre": clave})

                convertir_xml(elemento, valor)

    elif isinstance(datos, list):
        for valor in datos:
            elemento = ET.SubElement(padre, "item")
            convertir_xml(elemento, valor)

    elif isinstance(datos, bool):
        padre.text = str(datos).lower()

    elif datos is not None:
        padre.text = str(datos)


directorio = Path(__file__).resolve().parent

entrada = directorio / "resultados" / "consulta1.json"
salida = directorio / "resultados" / "consulta1.xml"

with entrada.open("r", encoding="utf-8") as archivo:
    resultados = json.load(archivo)

raiz = ET.Element("resultados")

for resultado in resultados:
    documento = ET.SubElement(raiz, "documento")
    convertir_xml(documento, resultado)

arbol = ET.ElementTree(raiz)
ET.indent(arbol, space="    ")
arbol.write(salida, encoding="utf-8", xml_declaration=True)

print(f"XML generado correctamente: {salida}")
print(f"Documentos convertidos: {len(resultados)}")
