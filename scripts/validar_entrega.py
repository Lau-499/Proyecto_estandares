"""Comprueba los requisitos de la entrega T1 sobre los JSON exportados.

- Nº de documentos de cada colección.
- Profundidad máxima de anidamiento (se exigen al menos 3 niveles).
- Integridad de las referencias entre colecciones:
    heridas.paciente_id                       -> pacientes._id
    heridas.curas[].valoracion_id             -> heridas.valoraciones[]._id
    heridas.cultivos[].valoracion_id          -> heridas.valoraciones[]._id
    heridas.cultivos[].aislamientos[].microorganismo_id -> microorganismos._id

Uso: python scripts/validar_entrega.py [carpeta]   (por defecto, la carpeta principal del proyecto)
"""

import os
import sys

from bson import json_util

# Por defecto, la carpeta principal del proyecto (una por encima de scripts/).
CARPETA = (
    sys.argv[1]
    if len(sys.argv) > 1
    else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)


def cargar(nombre):
    with open(os.path.join(CARPETA, f"clinica.{nombre}.json"), encoding="utf-8") as f:
        return json_util.loads(f.read())


def profundidad(x):
    # Cuenta niveles de objetos (subdocumentos); los arrays no suman nivel.
    if isinstance(x, dict):
        return 1 + max((profundidad(v) for v in x.values()), default=0)
    if isinstance(x, list):
        return max((profundidad(v) for v in x), default=0)
    return 0


def main():
    pac, her, mic = cargar("pacientes"), cargar("heridas"), cargar("microorganismos")
    ok = True
    for nombre, docs in [
        ("pacientes", pac),
        ("heridas", her),
        ("microorganismos", mic),
    ]:
        prof = max(profundidad(d) for d in docs)
        estado = "OK" if prof >= 3 else "FALLO"
        ok &= prof >= 3
        print(
            f"[{estado}] {nombre}: {len(docs)} documentos, anidamiento máximo {prof} niveles"
        )

    ids_pac = {p["_id"] for p in pac}
    ids_mic = {m["_id"] for m in mic}

    def informe(texto, buenos, total):
        nonlocal ok
        ok &= buenos == total and total > 0
        print(
            f"[{'OK' if buenos == total and total > 0 else 'FALLO'}] {texto}: {buenos}/{total}"
        )

    informe(
        "heridas.paciente_id -> pacientes",
        sum(h["paciente_id"] in ids_pac for h in her),
        len(her),
    )
    cur = [(c, {v["_id"] for v in h["valoraciones"]}) for h in her for c in h["curas"]]
    informe(
        "curas.valoracion_id -> valoraciones",
        sum(c["valoracion_id"] in v for c, v in cur),
        len(cur),
    )
    cul = [
        (c, {v["_id"] for v in h["valoraciones"]}) for h in her for c in h["cultivos"]
    ]
    informe(
        "cultivos.valoracion_id -> valoraciones",
        sum(c["valoracion_id"] in v for c, v in cul),
        len(cul),
    )
    ais = [a for h in her for c in h["cultivos"] for a in c["aislamientos"]]
    informe(
        "aislamientos.microorganismo_id -> microorganismos",
        sum(a["microorganismo_id"] in ids_mic for a in ais),
        len(ais),
    )
    usados = {a["microorganismo_id"] for a in ais}
    print(
        f"[INFO] microorganismos referenciados desde algún cultivo: {len(usados)}/{len(mic)}"
    )
    print("\nRESULTADO:", "todo correcto" if ok else "hay fallos")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
