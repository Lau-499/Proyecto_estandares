"""Versión alternativa de main.py usada para la consulta 3.

Ejecuta una consulta de MongoDB (archivo con "coleccion" y "pipeline"),
convierte el resultado a XML con dicttoxml y aplica una plantilla XSLT.

Uso:
    python scripts/generar_html_consulta.py --uri URI --db clinica \
        --consulta T2/consultas/consulta3.txt \
        --xslt T2/plantillas/consulta3.xslt --salida T2/resultados/consulta3.html
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from bson import json_util
from dicttoxml import dicttoxml
from lxml import etree
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def cargar_consulta(ruta_consulta: Path) -> Dict[str, Any]:
    """Lee y valida la especificación de la consulta desde un archivo TXT/JSON."""
    if not ruta_consulta.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo de consulta: {ruta_consulta}"
        )

    contenido = ruta_consulta.read_text(encoding="utf-8")
    try:
        consulta = json.loads(contenido)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"El archivo de consulta no contiene un JSON válido: {exc}"
        ) from exc

    if "coleccion" not in consulta or "pipeline" not in consulta:
        raise ValueError(
            "La consulta debe incluir las claves 'coleccion' y 'pipeline'."
        )

    return consulta


def ejecutar_consulta(
    uri: str,
    nombre_bd: str,
    nombre_coleccion: str,
    pipeline: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Conecta con MongoDB, ejecuta la agregación y normaliza los tipos BSON a JSON."""
    cliente = None
    try:
        cliente = MongoClient(uri, serverSelectionTimeoutMS=5000)
        # Fuerza comprobación de conexión
        cliente.admin.command("ping")

        bd = cliente[nombre_bd]
        coleccion = bd[nombre_coleccion]
        resultados = list(coleccion.aggregate(pipeline))

        # Serializa con json_util y deserializa para convertir ObjectId/fechas a strings limpios
        return json.loads(json_util.dumps(resultados))
    except PyMongoError as exc:
        raise RuntimeError(f"Error al consultar MongoDB: {exc}") from exc
    finally:
        if cliente is not None:
            cliente.close()


def json_a_xml(
    datos: List[Dict[str, Any]], nodo_raiz: str = "resultados"
) -> etree._Element:
    """Convierte una lista de documentos JSON en un árbol XML válido para lxml."""
    xml_bytes = dicttoxml(
        datos,
        custom_root=nodo_raiz,
        item_func=lambda _: "documento",
        attr_type=False,
    )
    return etree.fromstring(xml_bytes)


def aplicar_xslt(xml_root: etree._Element, ruta_xslt: Path) -> bytes:
    """Aplica la hoja de estilos XSLT al XML y devuelve el HTML resultante en bytes."""
    if not ruta_xslt.is_file():
        raise FileNotFoundError(f"No se encontró la plantilla XSLT: {ruta_xslt}")

    try:
        xslt_doc = etree.parse(str(ruta_xslt))
        transformacion = etree.XSLT(xslt_doc)
        html_doc = transformacion(xml_root)
        return etree.tostring(
            html_doc, pretty_print=True, encoding="utf-8", method="html"
        )
    except (etree.XMLSyntaxError, etree.XSLTParseError, etree.XSLTApplyError) as exc:
        raise RuntimeError(f"Error al procesar la plantilla XSLT: {exc}") from exc


def parsear_argumentos() -> argparse.Namespace:
    """Define los argumentos de línea de comandos con argparse."""
    parser = argparse.ArgumentParser(
        description="Ejecuta una consulta MongoDB desde TXT, la convierte a XML y aplica XSLT a HTML."
    )
    parser.add_argument(
        "--uri",
        required=True,
        help="URI de conexión a MongoDB (ej. mongodb://localhost:27017)",
    )
    parser.add_argument("--db", required=True, help="Nombre de la base de datos")
    parser.add_argument(
        "--consulta",
        required=True,
        type=Path,
        help="Ruta al archivo TXT con la consulta",
    )
    parser.add_argument(
        "--xslt", required=True, type=Path, help="Ruta a la plantilla XSLT"
    )
    parser.add_argument(
        "--salida",
        default=Path("resultado.html"),
        type=Path,
        help="Ruta del archivo HTML de salida (por defecto: resultado.html)",
    )
    return parser.parse_args()


def main() -> None:
    args = parsear_argumentos()
    try:
        spec = cargar_consulta(args.consulta)
        datos = ejecutar_consulta(
            uri=args.uri,
            nombre_bd=args.db,
            nombre_coleccion=spec["coleccion"],
            pipeline=spec["pipeline"],
        )
        xml_root = json_a_xml(datos)
        html_bytes = aplicar_xslt(xml_root, args.xslt)

        args.salida.write_bytes(html_bytes)
        print(f"Proceso completado. Se obtuvieron {len(datos)} registros.")
        print(f"HTML generado en: {args.salida}")
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
