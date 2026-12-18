# T2. Diseño y desarrollo de la consulta 1

La primera consulta se diseñó con el objetivo de identificar úlceras de pie diabético con signos clínicos de infección y cultivo microbiológico positivo, integrando información de las tres colecciones de MongoDB: `pacientes`, `heridas` y `microorganismos`.

En primer lugar, se desarrolló y validó progresivamente una consulta de agregación mediante MongoDB Compass. Se seleccionaron las heridas clasificadas mediante el código SNOMED CT 371087003, asociadas a pacientes con diagnósticos de diabetes registrados mediante CIE-10 y que presentaban cultivos positivos realizados por signos clínicos de infección. Mediante operaciones como `$match`, `$lookup`, `$filter`, `$project` y `$sort`, se filtraron, relacionaron y organizaron los datos de las tres colecciones.

La consulta obtuvo 17 heridas correspondientes a 15 pacientes distintos, con 17 cultivos positivos y 34 aislamientos microbiológicos pertenecientes a 8 especies diferentes. Se comprobó la integridad de las referencias entre las colecciones y se excluyó una herida cuyo cultivo había resultado negativo. La consulta definitiva se almacenó en el archivo `consulta1.txt`, separando su definición del código Python.

Posteriormente, se exportaron los resultados en formato JSON y se desarrolló un script provisional en Python para transformarlos recursivamente en XML. Durante este proceso se trataron los tipos especiales de MongoDB, como los identificadores ObjectId y las fechas, conservando la estructura jerárquica de los documentos y sus arrays.

Para la presentación de los resultados se desarrolló una plantilla XSLT 1.0 (`consulta1.xslt`), utilizando la biblioteca `lxml` de Python para realizar la transformación a HTML. Se emplearon expresiones XPath, plantillas reutilizables, variables, estructuras condicionales, ordenaciones y agrupaciones mediante `xsl:key` y el método de Muench. Estas técnicas permitieron calcular dinámicamente los indicadores estadísticos, evitar duplicidades y generar una tabla de distribución de microorganismos ordenada por frecuencia relativa de aislamiento.

Asimismo, se generaron fichas clínicas individuales para cada herida, incorporando los datos del paciente, los diagnósticos CIE-10, la clasificación SNOMED CT, los cultivos, los recuentos microbiológicos y las características taxonómicas de los microorganismos, incluyendo enlaces a NCBI Taxonomy.

Se incorporaron también las fotografías reales procedentes del dataset BG-SegNet Wound Data, junto con sus metadatos de procedencia, DOI, licencia declarada y resolución. Para facilitar la portabilidad del proyecto, se utilizaron rutas relativas hacia el directorio de imágenes seleccionadas. Se distinguió expresamente entre las fotografías reales y las asociaciones clínicas simuladas.

Durante el desarrollo se utilizó un entorno virtual de Python y se registró la dependencia `lxml` en el archivo `requirements.txt`. Las distintas etapas se validaron progresivamente mediante scripts provisionales, comprobando la correspondencia entre los resultados de MongoDB y los mostrados en el navegador.

Como fase final, se planteó la incorporación de estilos CSS para mejorar la legibilidad y presentación del informe mediante una estética de aplicación clínica.

El desarrollo se realizó con asistencia de inteligencia artificial, principalmente para la elaboración y explicación del código, la resolución de problemas técnicos y el diseño de la transformación XSLT, verificando los resultados mediante su ejecución en el entorno local.

Los scripts provisionales permitieron desarrollar y validar la consulta de forma independiente, quedando pendiente su integración con el programa genérico desarrollado por otros integrantes del grupo.