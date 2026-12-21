"""Genera el array `cultivos` de cada herida, enlazado a la colección microorganismos.

Criterio: se toma un cultivo en la primera valoración con signos de infección
(y uno de control si siguen presentes en una valoración posterior). Además se
cultivan algunas heridas sin signos clínicos (resultado negativo o colonización).
Cada aislamiento guarda el ObjectId del microorganismo y, cuando el antibiograma
muestra resistencia, la proteína de resistencia (UniProt) que la explica.
"""

import random
import sys
from datetime import timedelta

from bson import ObjectId, json_util
from bson.json_util import JSONMode, JSONOptions

random.seed(2026)
HER, MIC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
her = json_util.loads(open(HER, encoding="utf-8").read())
mic = {m["codigo"]: m for m in json_util.loads(open(MIC, encoding="utf-8").read())}


def oid():
    return ObjectId("".join(random.choice("0123456789abcdef") for _ in range(24)))


# Antibiograma por microorganismo: (antibiótico, interpretación, uniprot de la proteína que explica la R)
PANEL = {
    "M001": [
        ("Cloxacilina", "S", None),
        ("Gentamicina", "S", None),
        ("Kanamicina", "R", "P05057"),
        ("Quinupristina-dalfopristina", "I", "P17978"),
        ("Vancomicina", "S", None),
        ("Linezolid", "S", None),
    ],
    "M002": [
        ("Piperacilina-tazobactam", "S", None),
        ("Ceftazidima", "R", "P37321"),
        ("Carbenicilina", "R", "P14489"),
        ("Meropenem", "S", None),
        ("Ciprofloxacino", "S", None),
        ("Amikacina", "S", None),
    ],
    "M003": [
        ("Amoxicilina-clavulánico", "S", None),
        ("Ciprofloxacino", "R", "P0AES4"),
        ("Estreptomicina", "R", "P0A7S3"),
        ("Cefotaxima", "S", None),
        ("Gentamicina", "S", None),
        ("Cotrimoxazol", "S", None),
    ],
    "M004": [
        ("Ampicilina", "S", None),
        ("Gentamicina (alta carga)", "R", "P0A0C2"),
        ("Bacitracina", "R", "Q5WNW9"),
        ("Vancomicina", "S", None),
        ("Linezolid", "S", None),
    ],
    "M005": [
        ("Ampicilina", "R", "P0AD64"),
        ("Cefotaxima", "R", "Q09HD0"),
        ("Ertapenem", "R", "Q09HD0"),
        ("Meropenem", "I", "Q09HD0"),
        ("Amikacina", "S", None),
        ("Colistina", "S", None),
    ],
    "M006": [
        ("Ampicilina", "S", None),
        ("Carbenicilina", "R", "P30897"),
        ("Cloranfenicol", "R", "P07641"),
        ("Cefotaxima", "S", None),
        ("Ciprofloxacino", "S", None),
    ],
    "M007": [
        ("Penicilina", "S", None),
        ("Bacitracina", "R", "P67392"),
        ("Clindamicina", "S", None),
        ("Eritromicina", "S", None),
    ],
    "M008": [
        ("Ampicilina-sulbactam", "R", "Q9L4P2"),
        ("Imipenem", "R", "Q9L4P2"),
        ("Meropenem", "R", "Q9L4P2"),
        ("Azitromicina", "R", "A5Y459"),
        ("Colistina", "S", None),
        ("Tigeciclina", "S", None),
    ],
    "M009": [
        ("Cefoxitina", "R", "P05364"),
        ("Imipenem", "R", "P52663"),
        ("Gentamicina", "R", "P0A256"),
        ("Cefepima", "S", None),
        ("Ciprofloxacino", "S", None),
    ],
    "M010": [
        ("Eritromicina", "R", "P06572"),
        ("Clindamicina", "R", "P06572"),
        ("Vancomicina", "S", None),
        ("Linezolid", "S", None),
        ("Cotrimoxazol", "S", None),
    ],
    "M011": [
        ("Fluconazol", "R", "Q5ABU7"),
        ("Voriconazol", "I", "Q5ANA3"),
        ("Equinocandina (caspofungina)", "S", None),
        ("Anfotericina B", "S", None),
    ],
    "M012": [
        ("Amoxicilina-clavulánico", "R", "P25910"),
        ("Meropenem", "R", "P25910"),
        ("Tetraciclina", "R", "Q08425"),
        ("Metronidazol", "S", None),
    ],
}
CMI_S, CMI_R = [0.25, 0.5, 1, 2], [16, 32, 64, ">64"]

# Epidemiología orientativa por tipo de herida (pesos)
EPI = {
    "Úlcera de pie diabético": {
        "M001": 30,
        "M002": 15,
        "M004": 12,
        "M006": 10,
        "M012": 10,
        "M005": 8,
        "M003": 8,
        "M007": 4,
        "M011": 3,
    },
    "Herida de extremidad inferior": {
        "M001": 28,
        "M002": 18,
        "M010": 10,
        "M003": 10,
        "M009": 8,
        "M008": 6,
        "M005": 6,
        "M007": 6,
        "M004": 5,
        "M006": 3,
        "M011": 3,
    },
    "Herida quirúrgica": {"M001": 50, "M010": 50},
}
LAB = {
    "centro": "Hospital Regional Universitario de Málaga",
    "servicio": "Microbiología",
    "metodo_identificacion": "MALDI-TOF MS",
}


def elegir(tipo, n):
    pesos = EPI.get(tipo, EPI["Herida de extremidad inferior"])
    cods = list(pesos)
    out = []
    while len(out) < n:
        c = random.choices(cods, [pesos[k] for k in cods])[0]
        if c not in out:
            out.append(c)
    return out


def aislamiento(cod, principal):
    m = mic[cod]
    abg = []
    for ab, interp, uni in PANEL[cod]:
        # algo de variabilidad entre cepas: a veces una R "adquirida" no está presente
        if interp == "R" and random.random() < 0.25:
            interp, uni = "S", None
        e = {
            "antibiotico": ab,
            "cmi_mg_l": random.choice(
                CMI_R if interp == "R" else CMI_S if interp == "S" else [4, 8]
            ),
            "interpretacion": interp,
        }
        if uni:
            p = next(p for p in m["proteinas"] if p["uniprot_id"] == uni)
            e["mecanismo"] = {
                "uniprot_id": uni,
                "gen": p["gen"],
                "proteina": p["nombre"],
            }
        abg.append(e)
    return {
        "microorganismo_id": m["_id"],
        "codigo": cod,
        "nombre_cientifico": m["nombre_cientifico"],
        "recuento": {
            "valor_ufc_g": (
                random.choice([1e4, 1e5, 1e6])
                if principal
                else random.choice([1e3, 1e4])
            ),
            "significativo": principal,
        },
        "antibiograma": {"norma": "EUCAST 2026", "resultados": abg},
    }


def cultivo(h, val, tipo_muestra, control=False, colonizado=False):
    f = val["fecha"]
    c = {
        "_id": oid(),
        "valoracion_id": val["_id"],
        "fecha_toma": f,
        "fecha_resultado": f + timedelta(days=random.choice([2, 3, 4])),
        "motivo": (
            "Control tras tratamiento"
            if control
            else (
                "Signos clínicos de infección"
                if not colonizado
                else "Herida tórpida sin signos clínicos"
            )
        ),
        "muestra": {
            "tipo": tipo_muestra,
            "tecnica": (
                "Levine (1 cm², 5 s de presión)"
                if tipo_muestra == "Frotis"
                else "Biopsia tisular con punch de 4 mm"
            ),
            "zona": h["localizacion"]["region_anatomica"]["zona"],
        },
        "laboratorio": LAB,
    }
    if colonizado:
        if random.random() < 0.5:
            c.update(resultado="Negativo", aislamientos=[])
        else:
            cod = elegir(h["clasificacion"]["tipo"], 1)[0]
            c.update(resultado="Colonización", aislamientos=[aislamiento(cod, False)])
        return c
    n = random.choices([1, 2, 3], [55, 35, 10])[0]
    cods = elegir(h["clasificacion"]["tipo"], n)
    c["resultado"] = "Positivo"
    c["aislamientos"] = [aislamiento(cod, i == 0) for i, cod in enumerate(cods)]
    return c


for h in her:
    h["cultivos"] = []
    vals = sorted(h["valoraciones"], key=lambda v: v["numero"])
    inf = [v for v in vals if v.get("signos_infeccion", {}).get("presentes")]
    deep = h["clasificacion"]["tipo"] == "Úlcera de pie diabético"
    if inf:
        h["cultivos"].append(
            cultivo(
                h, inf[0], "Biopsia" if deep and random.random() < 0.5 else "Frotis"
            )
        )
        later = [v for v in inf[1:] if (v["fecha"] - inf[0]["fecha"]).days >= 7]
        if later:
            h["cultivos"].append(cultivo(h, later[0], "Frotis", control=True))
    elif len(vals) >= 4 and random.random() < 0.2:
        h["cultivos"].append(cultivo(h, vals[2], "Frotis", colonizado=True))

# garantizar que los 12 microorganismos aparecen al menos una vez
usados = {a["codigo"] for h in her for c in h["cultivos"] for a in c["aislamientos"]}
pos = [
    c
    for h in her
    for c in h["cultivos"]
    if c["resultado"] == "Positivo" and len(c["aislamientos"]) < 3
]
for cod in sorted(set(mic) - usados):
    c = random.choice(pos)
    c["aislamientos"].append(aislamiento(cod, False))

open(OUT, "w", encoding="utf-8").write(
    json_util.dumps(
        her,
        indent=2,
        ensure_ascii=False,
        json_options=JSONOptions(json_mode=JSONMode.RELAXED),
    )
)
