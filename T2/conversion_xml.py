"""Conversión de resultados de consultas MongoDB a XML.

Este módulo transforma la lista de documentos que devuelve una consulta de
MongoDB en un documento XML con esta estructura genérica:

    <resultados>
        <documento> ... campos del documento ... </documento>
        ...
    </resultados>

Reglas de conversión:
    - Cada clave de un objeto se convierte en un elemento con su nombre.
      Si el nombre no es válido en XML (p. ej. empieza por número o tiene
      espacios), se usa <campo nombre="clave original">.
    - Cada elemento de un array se convierte en un elemento <item>.
    - Los booleanos se escriben como "true" / "false" y los nulos como
      elementos vacíos.
    - Las fechas se escriben en ISO 8601 UTC: 2026-10-17T14:15:00.000Z

Acepta los datos en las dos formas en que pueden llegar:
    - Directamente desde pymongo (ObjectId, datetime, Decimal128...).
    - Exportados como Extended JSON desde Compass ({"$oid": ...},
      {"$date": ...}, {"$numberLong": ...}...).

Uso como módulo (desde main.py):
    from conversion_xml import ErrorConversion, json_a_xml
    json_a_xml(resultados, "resultados/consulta1.xml")

Uso independiente (para probar con un JSON exportado):
    python conversion_xml.py resultados/consulta1.json resultados/consulta1.xml
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

# Las clases de BSON solo existen si pymongo está instalado. Si no lo está,
# el módulo sigue funcionando con JSON exportado desde Compass.
try:
    from bson import Decimal128, ObjectId
except ImportError:  # pragma: no cover
    ObjectId = Decimal128 = None

# Nombre de elemento XML válido (versión simplificada de la norma XML 1.0).
PATRON_NOMBRE_XML = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*")

# Caracteres de control que XML 1.0 no admite en el texto.
PATRON_CARACTERES_INVALIDOS = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")

# Fecha de referencia para las fechas expresadas en milisegundos.
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class ErrorConversion(Exception):
    """Error controlado durante la carga del JSON o la conversión a XML."""


# ---------------------------------------------------------------------------
# Normalización de valores
# ---------------------------------------------------------------------------


def formatear_fecha(fecha):
    """Devuelve una fecha en formato ISO 8601 UTC con milisegundos."""
    if fecha.tzinfo is None:
        # pymongo devuelve las fechas sin zona horaria, pero están en UTC.
        fecha = fecha.replace(tzinfo=timezone.utc)
    fecha = fecha.astimezone(timezone.utc)
    return fecha.strftime("%Y-%m-%dT%H:%M:%S.") + f"{fecha.microsecond // 1000:03d}Z"


def fecha_extended_json(valor):
    """Convierte el contenido de un {"$date": ...} en texto ISO 8601.

    Compass exporta las fechas de tres formas:
        "2026-10-17T14:15:00.000Z"        (texto)
        {"$numberLong": "-602315690201"}  (milisegundos, fechas antes de 1970)
        1797265494688                     (milisegundos como número)
    """
    if isinstance(valor, dict) and "$numberLong" in valor:
        valor = int(valor["$numberLong"])
    if isinstance(valor, (int, float)):
        return formatear_fecha(EPOCH + timedelta(milliseconds=valor))
    if isinstance(valor, str):
        # Se normaliza al mismo formato que el resto de fechas
        # (algunas exportaciones omiten los milisegundos).
        try:
            return formatear_fecha(datetime.fromisoformat(valor.replace("Z", "+00:00")))
        except ValueError:
            return valor
    raise ErrorConversion(f"Formato de fecha no reconocido: {valor!r}")


def valor_especial(datos):
    """Si `datos` es un tipo especial de MongoDB, devuelve su texto; si no, None.

    Reconoce tanto los objetos de pymongo como sus equivalentes en
    Extended JSON (los diccionarios con una única clave que empieza por "$").
    """
    # Tipos de pymongo / Python
    if ObjectId is not None and isinstance(datos, ObjectId):
        return str(datos)
    if Decimal128 is not None and isinstance(datos, Decimal128):
        return str(datos.to_decimal())
    if isinstance(datos, datetime):
        return formatear_fecha(datos)
    if isinstance(datos, date):
        return datos.isoformat()
    if isinstance(datos, Decimal):
        return str(datos)

    # Extended JSON exportado desde Compass
    if isinstance(datos, dict) and len(datos) == 1:
        clave, valor = next(iter(datos.items()))
        if clave == "$oid":
            return str(valor)
        if clave == "$date":
            return fecha_extended_json(valor)
        if clave in ("$numberLong", "$numberInt", "$numberDouble", "$numberDecimal"):
            return str(valor)
    return None


def limpiar_texto(texto):
    """Elimina los caracteres que harían que el XML no fuera válido."""
    return PATRON_CARACTERES_INVALIDOS.sub("", texto)


# ---------------------------------------------------------------------------
# Conversión recursiva
# ---------------------------------------------------------------------------


def crear_elemento(padre, clave):
    """Crea un subelemento con el nombre de la clave, si es válido en XML."""
    clave = str(clave)
    if PATRON_NOMBRE_XML.fullmatch(clave) and not clave.lower().startswith("xml"):
        return ET.SubElement(padre, clave)
    # Nombres no válidos ("$campo", "2 dosis", "xmlns"...) se conservan como atributo.
    return ET.SubElement(padre, "campo", {"nombre": clave})


def convertir_xml(padre, datos, ruta="documento"):
    """Añade recursivamente el contenido de `datos` dentro del elemento `padre`.

    `ruta` indica dónde estamos (p. ej. documento/cultivos/item) y solo se usa
    para dar mensajes de error claros.
    """
    especial = valor_especial(datos)
    if especial is not None:
        padre.text = limpiar_texto(especial)

    elif isinstance(datos, dict):
        for clave, valor in datos.items():
            elemento = crear_elemento(padre, clave)
            convertir_xml(elemento, valor, f"{ruta}/{clave}")

    elif isinstance(datos, (list, tuple)):
        for valor in datos:
            elemento = ET.SubElement(padre, "item")
            convertir_xml(elemento, valor, f"{ruta}/item")

    elif isinstance(datos, bool):
        # Se comprueba antes que los números porque en Python bool es un int.
        padre.text = "true" if datos else "false"

    elif isinstance(datos, (str, int, float)):
        padre.text = limpiar_texto(str(datos))

    elif datos is None:
        pass  # Los nulos quedan como elemento vacío: <campo />

    else:
        raise ErrorConversion(
            f"Tipo de dato no soportado en '{ruta}': {type(datos).__name__}"
        )


def json_a_xml(resultados, ruta_salida=None, raiz="resultados", elemento="documento"):
    """Convierte el resultado de una consulta en un árbol XML.

    Args:
        resultados: lista de documentos (o un único documento) de la consulta.
        ruta_salida: si se indica, el XML se guarda en ese archivo.
        raiz: nombre del elemento raíz del XML.
        elemento: nombre del elemento que envuelve cada documento.

    Returns:
        El árbol XML (xml.etree.ElementTree.ElementTree).

    Raises:
        ErrorConversion: si los datos no se pueden convertir o guardar.
    """
    # Una consulta find_one o un único documento se trata como lista de uno.
    if isinstance(resultados, dict):
        resultados = [resultados]
    elif isinstance(resultados, (str, bytes)):
        raise ErrorConversion(
            "El resultado de la consulta debe ser una lista de documentos, no un texto."
        )
    elif not isinstance(resultados, (list, tuple)):
        try:
            resultados = list(resultados)  # Cursores de pymongo
        except TypeError:
            raise ErrorConversion(
                "El resultado de la consulta debe ser una lista de documentos, "
                f"no {type(resultados).__name__}."
            ) from None

    if not resultados:
        print(
            "Aviso: la consulta no ha devuelto resultados; se genera un XML vacío.",
            file=sys.stderr,
        )

    nodo_raiz = ET.Element(raiz)
    for posicion, documento in enumerate(resultados, start=1):
        nodo = ET.SubElement(nodo_raiz, elemento)
        convertir_xml(nodo, documento, f"{elemento}[{posicion}]")

    arbol = ET.ElementTree(nodo_raiz)
    ET.indent(arbol, space="    ")

    if ruta_salida is not None:
        guardar_xml(arbol, ruta_salida)
    return arbol


# ---------------------------------------------------------------------------
# Lectura y escritura de archivos
# ---------------------------------------------------------------------------


def cargar_json(ruta_entrada):
    """Lee un archivo JSON (por ejemplo, exportado desde Compass)."""
    ruta = Path(ruta_entrada)
    if not ruta.is_file():
        raise ErrorConversion(f"No se encuentra el archivo JSON: {ruta}")
    try:
        with ruta.open("r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except json.JSONDecodeError as error:
        raise ErrorConversion(
            f"El archivo {ruta.name} no es un JSON válido "
            f"(línea {error.lineno}, columna {error.colno}): {error.msg}"
        ) from error
    except UnicodeDecodeError as error:
        raise ErrorConversion(
            f"El archivo {ruta.name} no está codificado en UTF-8."
        ) from error


def guardar_xml(arbol, ruta_salida):
    """Guarda el árbol XML en disco, creando la carpeta si no existe."""
    ruta = Path(ruta_salida)
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        arbol.write(ruta, encoding="utf-8", xml_declaration=True)
    except OSError as error:
        raise ErrorConversion(
            f"No se ha podido guardar el XML en {ruta}: {error}"
        ) from error


# ---------------------------------------------------------------------------
# Ejecución independiente
# ---------------------------------------------------------------------------


def main():
    """Convierte un archivo JSON en XML desde la línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Convierte el resultado JSON de una consulta MongoDB a XML."
    )
    parser.add_argument(
        "entrada", help="Archivo JSON con los resultados de la consulta"
    )
    parser.add_argument("salida", help="Archivo XML que se va a generar")
    args = parser.parse_args()

    try:
        resultados = cargar_json(args.entrada)
        json_a_xml(resultados, args.salida)
    except ErrorConversion as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    n = len(resultados) if isinstance(resultados, list) else 1
    print(f"XML generado correctamente: {args.salida} ({n} documentos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
