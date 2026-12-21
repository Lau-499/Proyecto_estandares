"""Ejecuta una consulta de MongoDB y genera sus resultados en XML y HTML.

Flujo: consulta (.txt) -> MongoDB (aggregate) -> XML -> XSLT -> HTML.

El archivo de consulta es un JSON con la colección y el pipeline:

    {"collection": "heridas", "pipeline": [ ... ]}

(también se acepta la clave "coleccion", que usa la consulta 3).

Ejemplo de uso, desde la carpeta T2:

    python main.py -c consultas/consulta1.txt -x plantillas/consulta1.xslt

La URI de MongoDB se toma de la variable de entorno MONGO_URI (o de -u).
"""

import argparse
import json
import os
from pathlib import Path

from conversion_xml import ErrorConversion, json_a_xml
from pymongo import MongoClient


def parsear_argumentos() -> argparse.Namespace:
    """Define y parsea los argumentos recibidos por línea de comandos."""
    parser = argparse.ArgumentParser(
        description=(
            "Ejecuta una consulta de agregación de MongoDB desde un archivo .txt "
            "y transforma los resultados a XML/HTML."
        )
    )
    parser.add_argument(
        "-c",
        "--consulta",
        required=True,
        help="Ruta al archivo .txt con la consulta (JSON con 'collection' y 'pipeline').",
    )
    parser.add_argument(
        "-u",
        "--uri",
        default=os.getenv("MONGO_URI", "mongodb://localhost:27017/"),
        help=(
            "URI de conexión a MongoDB. Por defecto usa la variable de entorno "
            "MONGO_URI o localhost:27017."
        ),
    )
    parser.add_argument(
        "-d",
        "--db",
        default="clinica",
        help="Nombre de la base de datos en MongoDB (por defecto: 'clinica').",
    )
    parser.add_argument(
        "-x",
        "--xslt",
        default=None,
        help="Ruta opcional a la plantilla .xslt para transformar el XML a HTML.",
    )
    parser.add_argument(
        "-o",
        "--salida",
        default="resultados",
        help="Carpeta donde guardar los archivos generados (por defecto: 'resultados').",
    )
    return parser.parse_args()


def cargar_consulta(ruta_consulta: str) -> tuple[str, list[dict]]:
    """Lee el archivo .txt de consulta y devuelve la colección y el pipeline."""
    ruta = Path(ruta_consulta)
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de consulta: {ruta}")

    with ruta.open("r", encoding="utf-8") as archivo:
        datos_consulta = json.load(archivo)

    # La consulta 3 usa "coleccion" en lugar de "collection".
    coleccion = datos_consulta.get("collection") or datos_consulta.get("coleccion")
    pipeline = datos_consulta.get("pipeline")

    if not coleccion or not isinstance(pipeline, list):
        raise ValueError(
            "El archivo de consulta debe contener las claves 'collection' "
            "(o 'coleccion') (str) "
            "y 'pipeline' (list)."
        )

    return coleccion, pipeline


def ejecutar_consulta(
    uri: str, nombre_bd: str, nombre_coleccion: str, pipeline: list[dict]
) -> list[dict]:
    """Conecta a MongoDB, ejecuta el pipeline de agregación y devuelve los resultados."""
    client = MongoClient(uri)
    try:
        db = client[nombre_bd]
        coleccion = db[nombre_coleccion]
        resultados = list(coleccion.aggregate(pipeline))
        return resultados
    finally:
        client.close()


def main() -> None:
    """Punto de entrada principal del script."""
    args = parsear_argumentos()

    # 1. Leer la consulta desde el archivo .txt
    nombre_coleccion, pipeline = cargar_consulta(args.consulta)
    print(f"Consulta cargada: colección '{nombre_coleccion}' ({len(pipeline)} etapas).")

    # 2. Conectar a MongoDB y ejecutar el pipeline
    resultados = ejecutar_consulta(args.uri, args.db, nombre_coleccion, pipeline)
    print(f"Consulta ejecutada correctamente: {len(resultados)} documentos obtenidos.")

    # 3. Asegurar que existe la carpeta de salida y definir la ruta del XML
    carpeta_salida = Path(args.salida)
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    nombre_base = Path(args.consulta).stem
    ruta_xml = carpeta_salida / f"{nombre_base}.xml"

    # 4. Convertir los resultados de MongoDB a XML
    try:
        json_a_xml(resultados, str(ruta_xml))
        print(f"XML generado correctamente en: {ruta_xml}")
    except ErrorConversion as e:
        print(f"[ERROR] Fallo en la conversión a XML: {e}")
        return

    # 5: Convertir ahora a HTML si se proporcionó una plantilla XSLT
    if args.xslt:
        from lxml import etree

        ruta_html = carpeta_salida / f"{nombre_base}.html"
        xml_doc = etree.parse(str(ruta_xml))
        xslt_doc = etree.parse(args.xslt)
        transformacion = etree.XSLT(xslt_doc)
        html_resultado = transformacion(xml_doc)
        html_resultado.write(
            str(ruta_html), pretty_print=True, encoding="utf-8", method="html"
        )
        print(f"HTML generado correctamente en: {ruta_html}")


if __name__ == "__main__":
    main()
