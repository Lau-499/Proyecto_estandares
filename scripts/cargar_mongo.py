"""Carga en MongoDB los JSON de las colecciones (T1).

Busca los archivos clinica.<coleccion>.json de la carpeta principal del
proyecto e inserta cada uno en su colección de la base de datos "clinica".

Uso (PowerShell):
    $env:MONGO_URI = "mongodb+srv://USUARIO:CONTRASEÑA@cluster0.zitz3sb.mongodb.net/"
    python scripts/cargar_mongo.py

Atención: inserta los documentos; si la colección ya los tiene, MongoDB dará
error de _id duplicado. Vaciar antes la colección para recargarla.
"""

import glob
import os

from bson import json_util
from pymongo import MongoClient

# --- CONFIGURACIÓN ---
# La URI se lee de la variable de entorno MONGO_URI para no publicar credenciales.
# Ejemplo (PowerShell): $env:MONGO_URI = "mongodb+srv://USUARIO:CONTRASEÑA@cluster0.zitz3sb.mongodb.net/"
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
NOMBRE_BD = "clinica"  # Nombre de la base de datos
# Los JSON están en la carpeta principal del proyecto (una por encima de scripts/).
CARPETA_JSON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cargar_archivos_json():
    # 1. Conectar a MongoDB
    client = MongoClient(MONGO_URI)
    db = client[NOMBRE_BD]
    print(f"Conectado a la base de datos: '{NOMBRE_BD}'")

    # 2. Buscar todos los archivos .json en la carpeta indicada
    archivos_json = glob.glob(os.path.join(CARPETA_JSON, "*.json"))

    if not archivos_json:
        print("No se encontraron archivos .json en la ruta especificada.")
        return

    for ruta_archivo in archivos_json:
        nombre_archivo = os.path.basename(ruta_archivo)

        # Determinar el nombre de la colección a partir del nombre del archivo
        # Ej: "clinica.heridas_3.json" -> colección "heridas"
        sin_extension = os.path.splitext(nombre_archivo)[0]
        if "." in sin_extension:
            parte_coleccion = sin_extension.split(".")[1]
        else:
            parte_coleccion = sin_extension

        # Quitar sufijos numéricos como "_3" si existen (ej: heridas_3 -> heridas)
        nombre_coleccion = parte_coleccion.split("_")[0]

        print(f"\nProcesando '{nombre_archivo}' -> Colección '{nombre_coleccion}'...")

        try:
            with open(ruta_archivo, "r", encoding="utf-8") as f:
                contenido = f.read()

            # json_util.loads transforma automáticamente $oid, $date, $numberInt, etc.
            datos = json_util.loads(contenido)

            coleccion = db[nombre_coleccion]

            if isinstance(datos, list):
                if len(datos) > 0:
                    resultado = coleccion.insert_many(datos)
                    print(
                        f"  [OK] Se insertaron {len(resultado.inserted_ids)} documentos."
                    )
                else:
                    print("  [AVISO] El archivo contiene una lista vacía.")
            elif isinstance(datos, dict):
                resultado = coleccion.insert_one(datos)
                print(f"  [OK] Se insertó 1 documento (ID: {resultado.inserted_id}).")
            else:
                print(
                    "  [ERROR] Formato JSON no reconocido (debe ser un objeto o una lista)."
                )

        except Exception as e:
            print(f"  [ERROR] Fallo al procesar '{nombre_archivo}': {e}")

    client.close()
    print("\nProceso finalizado.")


if __name__ == "__main__":
    cargar_archivos_json()
