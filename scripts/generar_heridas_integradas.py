"""Genera la colección heridas a partir de imágenes reales (T1).

Asigna a pacientes adultos imágenes de dos datasets abiertos:
- BG-SegNet Wound Data (Zenodo): úlceras de pie diabético, para pacientes
  con diabetes (CIE-10 E11.9).
- Lower Limb and Feet Wound Image Dataset (Mendeley Data): heridas de
  extremidad inferior, para el resto.

Necesita los zips de los datasets (no se suben a GitHub). La semilla es fija,
así que siempre genera las mismas heridas. Los arrays valoraciones, curas y
cultivos se rellenan después con otros scripts.
"""

import hashlib
import io
import json
import random
import zipfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
rng = random.Random(42)
pacientes = json.loads(
    (ROOT / "clinica.pacientes(1).json").read_text(encoding="utf-8-sig")
)
fecha = date(2026, 12, 11)


def edad(p):
    v = p["fecha_nacimiento"]["$date"]
    b = (
        datetime.fromtimestamp(int(v["$numberLong"]) / 1000, timezone.utc).date()
        if isinstance(v, dict)
        else date.fromisoformat(v[:10])
    )
    return fecha.year - b.year - ((fecha.month, fecha.day) < (b.month, b.day))


def diabetes(p):
    return any(
        d["codigo_cie10"] == "E11.9" for d in p["historial_clinico"]["diagnosticos"]
    )


adultos = [p for p in pacientes if edad(p) >= 18]
diab = [p for p in adultos if diabetes(p)]
no_diab = [p for p in adultos if not diabetes(p)]
# 31 diabéticos y 169 no diabéticos: 200 pacientes distintos.
a = rng.sample(diab, 31)
b = rng.sample(no_diab, 169)
# 4 diabéticos con dos heridas; 26 no diabéticos con dos y 10 con tres.
pa = a + a[:4]
pb = b + b[:26] + b[26:36] * 2
fuentes = [
    (
        "images.zip",
        pa,
        "BG-SegNet Wound Data",
        "10.5281/zenodo.18774944",
        "Zenodo",
        "https://zenodo.org/records/18774944",
        "datos/yolo_seg/test/images",
        "test",
    ),
    (
        "wound_main.zip",
        pb,
        "Lower Limb and Feet Wound Image Dataset for Medical Analysis",
        "10.17632/hsj38fwnvr.2",
        "Mendeley Data",
        "https://data.mendeley.com/datasets/hsj38fwnvr/2",
        "datos/wound_main",
        None,
    ),
]
heridas = []
hashes = set()
for archivo, grupo, nombre, doi, repo, url, ruta, subset in fuentes:
    with zipfile.ZipFile(ROOT / archivo) as z:
        candidatos = sorted(
            n
            for n in z.namelist()
            if n.lower().endswith((".jpg", ".jpeg", ".png"))
            and not n.startswith("__MACOSX/")
        )
        rng.shuffle(candidatos)
        for p in grupo:
            while candidatos:
                n = candidatos.pop()
                raw = z.read(n)
                sha = hashlib.sha256(raw).hexdigest()
                if sha not in hashes:
                    break
            else:
                raise ValueError("Imágenes insuficientes")
            hashes.add(sha)
            with Image.open(io.BytesIO(raw)) as im:
                w, h = im.size
                fmt = Image.MIME[im.format]
                im.verify()
            f = Path(n).name
            oid = hashlib.sha256((doi + ":" + f).encode()).hexdigest()[:24]
            yolo = subset == "test"
            heridas.append(
                {
                    "_id": {"$oid": oid},
                    "paciente_id": p["_id"],
                    "clasificacion": {
                        "tipo": "Herida de extremidad inferior",
                        "etiologia": None,
                        "coding": None,
                        "escenario_simulado": (
                            "Pie diabético"
                            if yolo
                            else "Herida de etiología indeterminada"
                        ),
                        "diagnostico_confirmado": False,
                    },
                    "localizacion": {
                        "region_anatomica": {
                            "zona": "Pie" if yolo else "Extremidad inferior",
                            "subregion": None,
                            "lateralidad": None,
                            "origen": (
                                "escenario_simulado" if yolo else "ambito_del_dataset"
                            ),
                        }
                    },
                    "imagen": {
                        "archivo": {
                            "nombre": f,
                            "ruta": ruta + "/" + f,
                            "formato": fmt,
                            "sha256": sha,
                        },
                        "dimensiones": {"ancho_px": w, "alto_px": h},
                        "procedencia": {
                            "dataset": {
                                "nombre": nombre,
                                "doi": doi,
                                "repositorio": repo,
                                "url": url,
                                "licencia_declarada": "CC-BY-4.0",
                                "subconjunto": subset,
                            }
                        },
                        "segmentacion": {"disponible_en_entrega": False},
                    },
                    "simulacion": {
                        "imagen_real": True,
                        "asociacion_paciente_simulada": True,
                        "escenario_clinico_simulado": True,
                        "criterio_asignacion": (
                            "Adulto con E11.9"
                            if yolo
                            else "Adulto sin E11.9 registrado"
                        ),
                    },
                    "valoraciones": [],
                    "curas": [],
                    "cultivos": [],
                }
            )
ids = {p["_id"]["$oid"] for p in pacientes}
counts = Counter(h["paciente_id"]["$oid"] for h in heridas)
assert (
    len(heridas) == 250
    and len(counts) == 200
    and set(counts) <= ids
    and len(hashes) == 250
)
assert len({h["_id"]["$oid"] for h in heridas}) == 250
assert all(
    h["paciente_id"]["$oid"] in {p["_id"]["$oid"] for p in diab}
    for h in heridas
    if h["imagen"]["procedencia"]["dataset"]["subconjunto"] == "test"
)
(ROOT / "clinica.heridas.json").write_text(
    json.dumps(heridas, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(
    "Heridas:",
    len(heridas),
    "Pacientes:",
    len(counts),
    "Distribución:",
    dict(Counter(counts.values())),
)
