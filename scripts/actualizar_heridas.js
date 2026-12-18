// ======================================================
// PROYECTO: Seguimiento clínico de heridas
// ASIGNATURA: Estándares de Datos Abiertos e Integración
//             de Datos
// BASE DE DATOS: clinica
// COLECCIÓN: heridas
// ======================================================
// INSTRUCCIONES DE EJECUCIÓN: En la terminal powershell, después de instalar mongosh
// ejecutar "mongosh "URI_DE_CONEXION" --file scripts/actualizar_heridas.js"

// 0. SELECCIÓN DE LA BASE DE DATOS

// use clinica

db = db.getSiblingDB("clinica");

// ======================================================
// 1. CODIFICACIÓN SNOMED CT DE PIE DIABÉTICO
// ======================================================

// Actualización de 35 heridas asociadas a pacientes
// diabéticos adultos.
// La clasificación corresponde a un escenario simulado.

db.heridas.updateMany(
  {
    "clasificacion.escenario_simulado": "Pie diabético"
  },
  {
    $set: {
      "clasificacion.coding": {
        system: "http://snomed.info/sct",
        code: "371087003",
        display: "Diabetic foot ulcer"
      },
      "clasificacion.tipo": "Úlcera de pie diabético",
      "clasificacion.etiologia": "Diabética",
      "clasificacion.origen_codificacion":
        "Escenario clínico simulado",
      "clasificacion.diagnostico_confirmado": false
    }
  }
)

// Resultado obtenido:
// matchedCount: 35
// modifiedCount: 35


// ======================================================
// 2. CLASIFICACIÓN VISUAL DE UNA HERIDA QUIRÚRGICA
// ======================================================

// Identificación orientativa mediante IA de una imagen
// con suturas visibles del dataset de Mendeley.
// No constituye un diagnóstico clínico confirmado.

db.heridas.updateOne(
  {
    "imagen.archivo.nombre": "wound_main-2073.jpg"
  },
  {
    $set: {
      "clasificacion.tipo": "Herida quirúrgica",
      "clasificacion.etiologia": "Quirúrgica",
      "clasificacion.escenario_simulado":
        "Herida quirúrgica",
      "clasificacion.coding": {
        system: "http://snomed.info/sct",
        code: "112633009",
        display: "Surgical wound"
      },
      "clasificacion.origen_codificacion":
        "Clasificación visual orientativa mediante IA",
      "clasificacion.diagnostico_confirmado": false,
      "clasificacion.anotacion_visual": {
        metodo: "Inspección visual mediante IA",
        observaciones: "Lesión lineal con suturas visibles",
        confianza: "Media",
        validacion_clinica: false
      }
    }
  }
)

// Resultado esperado en la primera ejecución:
// matchedCount: 1
// modifiedCount: 1


// ======================================================
// 3. INCORPORACIÓN MASIVA DE ANOTACIONES VISUALES
// ======================================================

// Anotación de 10 fotografías adicionales mediante IA.
// Se registran características visibles e hipótesis,
// sin modificar la etiología ni establecer diagnósticos
// clínicos confirmados.

var anotaciones = [
  [
    "1518",
    "Lesión con posible necrosis",
    "Área extensa de tejido negro",
    "Media"
  ],
  [
    "1484",
    "Posible lesión isquémica",
    "Área oscura localizada en un dedo",
    "Baja"
  ],
  [
    "1905",
    "Posible úlcera neuropática",
    "Lesión plantar rodeada de callosidad",
    "Media"
  ],
  [
    "2319",
    "Posible úlcera venosa",
    "Lesión extensa y rojiza en la pierna",
    "Baja"
  ],
  [
    "1321",
    "Posible úlcera venosa",
    "Lesión irregular con alteraciones cutáneas circundantes",
    "Baja"
  ],
  [
    "1981",
    "Posible herida traumática",
    "Lesión superficial de disposición lineal",
    "Baja"
  ],
  [
    "2604",
    "Erosión cutánea",
    "Pérdida superficial de piel",
    "Media"
  ],
  [
    "1755",
    "Lesión con posible escara",
    "Lesión redondeada con centro oscuro",
    "Media"
  ],
  [
    "2183",
    "Lesión ulcerada",
    "Lesión redondeada con pérdida de tejido",
    "Media"
  ],
  [
    "1784",
    "Lesión abierta redondeada",
    "Área abierta con tejido rojizo",
    "Media"
  ]
];

db.heridas.bulkWrite(
  anotaciones.map(a => ({
    updateOne: {
      filter: {
        "imagen.archivo.nombre":
          "wound_main-" + a[0] + ".jpg"
      },
      update: {
        $set: {
          "clasificacion.anotacion_visual": {
            metodo: "Inspección visual mediante IA",
            hipotesis: a[1],
            observaciones: a[2],
            confianza: a[3],
            validacion_clinica: false
          },
          "clasificacion.diagnostico_confirmado": false
        }
      }
    }
  }))
)

// Resultado esperado en la primera ejecución:
// matchedCount: 10
// modifiedCount: 10


// ======================================================
// 4. CODIFICACIÓN GENERAL SNOMED CT
// ======================================================

// Incorporación de un concepto general de herida a los
// 214 documentos restantes, cuya etiología es desconocida.
// Se conservan las anotaciones visuales anteriores.

db.heridas.updateMany(
  {
    "clasificacion.tipo": "Herida de extremidad inferior",
    "clasificacion.coding.code": null
  },
  {
    $set: {
      "clasificacion.coding": {
        system: "http://snomed.info/sct",
        code: "416462003",
        display: "Wound"
      },
      "clasificacion.origen_codificacion":
        "Codificación general basada en el dataset",
      "clasificacion.diagnostico_confirmado": false
    }
  }
)

// Resultado esperado en la primera ejecución:
// matchedCount: 214
// modifiedCount: 214


// ======================================================
// FIN DE LAS CONSULTAS DE ACTUALIZACIÓN
// ======================================================

// Distribución final:
// - 214 heridas de extremidad inferior.
// - 35 úlceras de pie diabético simuladas.
// - 1 posible herida quirúrgica.
// - 250 documentos con codificación SNOMED CT.
// - 11 documentos con anotaciones visuales mediante IA.
//
// Las operaciones no modifican los identificadores,
// las asociaciones con pacientes ni las fotografías.
//
// Las asociaciones paciente-herida son simuladas.
// Las anotaciones visuales no están validadas clínicamente.
// Los códigos deben contrastarse con la edición oficial
// de SNOMED CT utilizada en el proyecto.