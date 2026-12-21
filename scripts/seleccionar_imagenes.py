"""Copia a datos_seleccionados/ solo las imágenes que usa la colección heridas.

Lee clinica.heridas.json, busca cada imagen en la carpeta datos/ (los
datasets completos, que no se suben a GitHub) y la copia conservando la
estructura de carpetas. Se detiene si falta alguna imagen o hay nombres
repetidos.
"""

import json
import shutil
from pathlib import Path

# Rutas del proyecto
raiz = Path(__file__).resolve().parent.parent
archivo_json = raiz / "clinica.heridas.json"
carpeta_datos = raiz / "datos"
carpeta_destino = raiz / "datos_seleccionados"

# Leer la colección de heridas
with archivo_json.open(encoding="utf-8") as f:
    heridas = json.load(f)

# Obtener los nombres de las imágenes utilizadas
nombres = {herida["imagen"]["archivo"]["nombre"] for herida in heridas}

print(f"Imágenes necesarias: {len(nombres)}")

# Localizar las imágenes originales
encontradas = {}

for archivo in carpeta_datos.rglob("*"):
    if archivo.is_file() and archivo.name in nombres:
        encontradas.setdefault(archivo.name, []).append(archivo)

# Comprobar imágenes ausentes o duplicadas
faltantes = nombres - encontradas.keys()
duplicadas = {nombre for nombre, rutas in encontradas.items() if len(rutas) > 1}

if faltantes or duplicadas:
    print("Imágenes no encontradas:", sorted(faltantes))
    print("Nombres duplicados:", sorted(duplicadas))
    raise SystemExit("Revisar antes de continuar.")

# Copiar conservando la estructura de carpetas
for nombre, rutas in encontradas.items():
    origen = rutas[0]
    destino = carpeta_destino / origen.relative_to(carpeta_datos)

    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origen, destino)

print(f"Imágenes copiadas: {len(encontradas)}")
print(f"Carpeta de destino: {carpeta_destino}")
