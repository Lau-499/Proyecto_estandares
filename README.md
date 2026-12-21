# Seguimiento clínico de heridas – Integración de datos en MongoDB

Proyecto de la asignatura **Estándares de Datos Abiertos e Integración de Datos**
(Universidad de Málaga, curso 2026/2027).

Base de datos en MongoDB para el seguimiento de heridas crónicas: pacientes, la
evolución de sus heridas y los microorganismos aislados en los cultivos.

## Colecciones

La base de datos se llama `clinica` y tiene tres colecciones relacionadas por `_id`:

| Colección | Documentos | Contenido |
|---|---:|---|
| `pacientes` | 300 | Datos personales, contacto e historial clínico (generados con IA) |
| `heridas` | 250 | Imagen real de la herida, clasificación SNOMED CT y, anidados, sus valoraciones, curas y cultivos |
| `microorganismos` | 12 | Taxonomía (NCBI) y proteínas de resistencia y virulencia (UniProt) |

Relaciones:

```
pacientes._id  1 ──── N  heridas.paciente_id
heridas.valoraciones[]._id  ←  heridas.curas[].valoracion_id
heridas.valoraciones[]._id  ←  heridas.cultivos[].valoracion_id
heridas.cultivos[].aislamientos[].microorganismo_id  ──→  microorganismos._id
```

Las imágenes proceden de dos datasets abiertos (CC BY 4.0): *BG-SegNet Wound Data*
(Zenodo, DOI 10.5281/zenodo.18774944) y *Lower Limb and Feet Wound Image Dataset*
(Mendeley Data, DOI 10.17632/hsj38fwnvr.2). La asociación entre imágenes y pacientes
es simulada. Más detalles en `Metadatos_imagenes.txt` y `Limitaciones.txt`.

## Estructura del repositorio

```
├── clinica.pacientes.json         # Colecciones exportadas de MongoDB (Extended JSON)
├── clinica.heridas.json
├── clinica.microorganismos.json
├── datos_seleccionados/           # Imágenes de las heridas usadas en la base de datos
├── scripts/                       # T1: generación, carga y validación de los datos
│   ├── generar_heridas_integradas.py   # Crea las heridas a partir de las imágenes
│   ├── generar_cultivos.py             # Añade los cultivos enlazados a microorganismos
│   ├── actualizar_heridas.js           # Códigos SNOMED CT (se ejecuta con mongosh)
│   ├── seleccionar_imagenes.py         # Copia solo las imágenes usadas
│   ├── cargar_mongo.py                 # Carga los JSON en MongoDB
│   ├── validar_entrega.py              # Comprueba anidamiento y referencias
│   └── generar_html_consulta.py        # Versión alternativa de main.py (consulta 3)
├── T2/                            # T2: consultas, XML y XSLT
│   ├── main.py                    # Programa principal: consulta → XML → HTML
│   ├── conversion_xml.py          # Conversión de los resultados a XML
│   ├── consultas/                 # consultaN.txt: colección + pipeline de agregación
│   ├── plantillas/                # consultaN.xslt: transformación XML → HTML
│   ├── resultados/                # JSON, XML y HTML generados
│   ├── prueba_json_xml.py         # Scripts provisionales de prueba
│   ├── prueba_xslt.py
│   ├── memoria_consultas.md       # Explicación del desarrollo de las consultas
│   └── requirements.txt
└── pyproject.toml                 # Configuración de Black e isort
```

## Instalación

Se necesita Python 3.10 o superior.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (en Linux/macOS: source .venv/bin/activate)
pip install -r T2/requirements.txt
```

La conexión a MongoDB se configura con la variable de entorno `MONGO_URI`, para no
escribir la contraseña en el código:

```powershell
$env:MONGO_URI = "mongodb+srv://USUARIO:CONTRASEÑA@cluster0.zitz3sb.mongodb.net/"
```

Si no se define, se usa `mongodb://localhost:27017/`.

## T1 – Cargar y validar la base de datos

```bash
python scripts/cargar_mongo.py       # inserta los tres clinica.*.json en la BD "clinica"
python scripts/validar_entrega.py    # comprueba documentos, anidamiento y referencias
```

`cargar_mongo.py` inserta documentos: si la colección ya existe con los mismos `_id`,
hay que vaciarla antes (`db.<coleccion>.deleteMany({})` en mongosh).

## T2 – Consultas a XML y HTML

`main.py` lee una consulta, la ejecuta en MongoDB, guarda el resultado en XML y,
si se le pasa una plantilla XSLT, lo transforma a HTML:

```
consulta .txt ──→ MongoDB (aggregate) ──→ XML ──→ XSLT ──→ HTML
```

Desde la carpeta `T2`:

```bash
python main.py -c consultas/consulta1.txt -x plantillas/consulta1.xslt
python main.py -c consultas/consulta2.txt -x plantillas/consulta2.xslt
python main.py -c consultas/consulta3.txt -x plantillas/consulta3.xslt
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `-c`, `--consulta` | Archivo `.txt` con la consulta (obligatorio) | – |
| `-x`, `--xslt` | Plantilla `.xslt` para generar el HTML | sin HTML |
| `-u`, `--uri` | URI de MongoDB | `MONGO_URI` o localhost |
| `-d`, `--db` | Base de datos | `clinica` |
| `-o`, `--salida` | Carpeta de salida | `resultados` |

Formato de un archivo de consulta (JSON):

```json
{
  "collection": "heridas",
  "pipeline": [ { "$match": { "...": "..." } } ]
}
```

También se acepta la clave `"coleccion"` en lugar de `"collection"`.

`conversion_xml.py` también se puede usar por separado para convertir un JSON
exportado desde Compass:

```bash
python conversion_xml.py resultados/consulta1.json resultados/consulta1.xml
```

### Consultas

| Consulta | Pregunta |
|---|---|
| 1 | Úlceras de pie diabético con signos de infección y cultivo positivo, en pacientes diabéticos, con los microorganismos aislados |
| 2 | Aislamientos resistentes a carbapenémicos (imipenem, meropenem, ertapenem) y la proteína de UniProt responsable |
| 3 | Heridas con anotación visual generada por IA, con su paciente, código SNOMED CT e imagen |

## Estilo del código

El código Python se formatea con [Black](https://black.readthedocs.io/) y los imports
se ordenan con [isort](https://pycqa.github.io/isort/) (configuración en `pyproject.toml`).
Antes de subir cambios:

```bash
pip install black isort
isort .
black .
```

## Equipo

Lydia Alba Rojano, Sabrina El Hasnaoui Kharroubi, Johana Elena Sánchez,
Rubén Mora González, Salma Ouariachi Assarikhi y Laura Sánchez Fernández.

## Uso de IA generativa

Siguiendo las indicaciones de la asignatura, se incluye la conversación mantenida
con ChatGPT durante el desarrollo del proyecto:

- [Conversación con ChatGPT](https://chatgpt.com/share/6b203569-0bec-83ed-9562-e58e45bc6d02)
