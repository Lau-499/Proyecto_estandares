<?xml version="1.0" encoding="UTF-8"?>

<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <xsl:output method="html" encoding="UTF-8" indent="yes"/>

    <!-- Agrupación de pacientes por identificador -->
    <xsl:key name="pacientes"
        match="documento/paciente/item"
        use="_id"/>

    <!-- Agrupación de aislamientos por microorganismo -->
    <xsl:key name="especies"
        match="aislamientos/item"
        use="microorganismo_id"/>

    <xsl:template match="/">

        <!-- Variables para los indicadores -->
        <xsl:variable name="heridas"
            select="count(resultados/documento)"/>

        <xsl:variable name="pacientes"
            select="count(resultados/documento/paciente/item[
                generate-id() =
                generate-id(key('pacientes', _id)[1])
            ])"/>

        <xsl:variable name="cultivos"
            select="count(resultados/documento/cultivos/item[
                resultado='Positivo'
            ])"/>

        <xsl:variable name="aislamientos"
            select="count(resultados/documento/cultivos/item/aislamientos/item)"/>

        <xsl:variable name="especies"
            select="count(//aislamientos/item[
                generate-id() =
                generate-id(key('especies', microorganismo_id)[1])
            ])"/>

        <html lang="es">
            <style>

            /* Configuración general */

            * {
                box-sizing: border-box;
            }

            body {
                font-family: "Segoe UI", Arial, sans-serif;
                background-color: #f0f5f9;
                color: #263b4d;
                margin: 0 auto;
                padding: 32px;
                max-width: 1400px;
                line-height: 1.6;
            }

            /* Encabezados */

            h1 {
                background-color: #15344d;
                color: white;
                padding: 32px;
                border-radius: 12px;
                font-size: 30px;
                line-height: 1.3;
                margin-top: 0;
            }

            h2 {
                color: #15344d;
                font-size: 24px;
                border-left: 5px solid #15939c;
                padding-left: 14px;
                margin-top: 40px;
                margin-bottom: 20px;
            }

            h3 {
                color: #15344d;
                font-size: 22px;
                border-bottom: 2px solid #15939c;
                padding-bottom: 12px;
                margin-top: 0;
            }

            h4 {
                color: #087e89;
                font-size: 18px;
                margin-top: 26px;
                margin-bottom: 12px;
            }

            h5 {
                color: #15344d;
                font-size: 16px;
                margin-top: 0;
            }

            p {
                margin: 8px 0;
            }

            strong {
                color: #15344d;
            }

            /* Tablas */

            table {
                width: 100%;
                border-collapse: collapse;
                background-color: white;
                border: 1px solid #dce5ec;
                margin: 20px 0;
                font-size: 14px;
            }

            th {
                background-color: #15344d;
                color: white;
                padding: 14px;
                text-align: left;
                border: none;
            }

            td {
                padding: 12px 14px;
                border: none;
                border-bottom: 1px solid #dce5ec;
            }

            tbody tr:nth-child(even) {
                background-color: #f4f8fa;
            }

            tbody tr:hover {
                background-color: #e4f2f3;
            }

            tfoot th {
                background-color: #087e89;
                color: white;
            }

            /* Fichas clínicas */

            .ficha-clinica {
                background-color: white;
                border: 1px solid #dce5ec;
                border-radius: 12px;
                padding: 28px;
                margin-bottom: 30px;
                box-shadow: 0 3px 12px rgba(21, 52, 77, 0.06);
                overflow-wrap: anywhere;
            }

            .cultivo {
                background-color: #f4f8fa;
                border: 1px solid #dce5ec;
                border-radius: 8px;
                padding: 20px;
                margin-top: 16px;
                overflow-x: auto;
            }

            /* Fotografías y procedencia */

            .fotografia-herida {
                display: flex;
                align-items: flex-start;
                flex-wrap: wrap;
                gap: 24px;
                background-color: #f4f8fa;
                padding: 20px;
                border-radius: 10px;
                margin: 16px 0;
            }

            .fotografia-herida img {
                width: 250px;
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                border: 1px solid #dce5ec;
            }

            .fotografia-herida figcaption {
                flex: 1;
                min-width: 220px;
                font-size: 14px;
            }

            .aviso-simulacion {
                background-color: #e3eef5;
                color: #315a76;
                border-left: 4px solid #15939c;
                border-radius: 4px;
                padding: 12px;
                font-size: 13px;
            }

            /* Enlaces */

            a {
                color: #087e89;
                text-decoration: none;
                font-weight: 500;
            }

            a:hover {
                text-decoration: underline;
            }

            hr {
                display: none;
            }

            /* Adaptación a pantallas pequeñas */

            @media (max-width: 768px) {

                body {
                    padding: 14px;
                }

                h1 {
                    font-size: 23px;
                    padding: 20px;
                }

                .ficha-clinica {
                    padding: 16px;
                }

                .fotografia-herida {
                    flex-direction: column;
                }

                table {
                    font-size: 12px;
                }

                th, td {
                    padding: 8px;
                }

            }

        </style>
            <head>
                <meta charset="UTF-8"/>
                <title>Consulta 1 - Pie diabético</title>
            </head>

            <body>

                <h1>Úlceras de pie diabético con signos de infección y cultivo positivo</h1>

                <p>Proyecto de integración de datos clínicos.</p>

                <p>Datos clínicos simulados con fines académicos.</p>

                <h2>Resumen de resultados</h2>

                <p>
                    Heridas encontradas:
                    <xsl:value-of select="$heridas"/>
                </p>

                <p>
                    Pacientes distintos:
                    <xsl:value-of select="$pacientes"/>
                </p>

                <p>
                    Cultivos positivos:
                    <xsl:value-of select="$cultivos"/>
                </p>

                <p>
                    Aislamientos microbiológicos:
                    <xsl:value-of select="$aislamientos"/>
                </p>

                <p>
                    Especies diferentes:
                    <xsl:value-of select="$especies"/>
                </p>

                <p>
                    Media de aislamientos por herida:
                    <xsl:choose>
                        <xsl:when test="$heridas > 0">
                            <xsl:value-of select="format-number(
                                $aislamientos div $heridas, '0.0'
                            )"/>
                        </xsl:when>
                        <xsl:otherwise>
                            No disponible
                        </xsl:otherwise>
                    </xsl:choose>
                </p>
                <!-- Distribución de microorganismos -->
                <h2>Distribución de microorganismos aislados</h2>

                <table border="1">
                    <thead>
                        <tr>
                            <th>Microorganismo</th>
                            <th>Número de aislamientos</th>
                            <th>Porcentaje</th>
                        </tr>
                    </thead>

                    <tbody>

                        <!-- Seleccionar un representante de cada especie -->
                        <xsl:for-each select="//aislamientos/item[
                            generate-id() =
                            generate-id(key('especies', microorganismo_id)[1])
                        ]">

                            <!-- Ordenar por frecuencia descendente -->
                            <xsl:sort
                                select="count(key('especies', microorganismo_id))"
                                data-type="number"
                                order="descending"/>

                            <!-- Orden alfabético en caso de empate -->
                            <xsl:sort
                                select="nombre_cientifico"
                                order="ascending"/>

                            <!-- Número de aislamientos de la especie -->
                            <xsl:variable name="frecuencia"
                                select="count(key('especies', microorganismo_id))"/>

                            <tr>
                                <td>
                                    <i>
                                        <xsl:value-of select="nombre_cientifico"/>
                                    </i>
                                </td>

                                <td>
                                    <xsl:value-of select="$frecuencia"/>
                                </td>

                                <td>
                                    <xsl:value-of select="format-number(
                                        $frecuencia div $aislamientos * 100,
                                        '0.0'
                                    )"/>
                                    <xsl:text>%</xsl:text>
                                </td>
                            </tr>

                        </xsl:for-each>

                    </tbody>

                    <tfoot>
                        <tr>
                            <th>Total</th>
                            <th>
                                <xsl:value-of select="$aislamientos"/>
                            </th>
                            <th>
                                <xsl:choose>
                                    <xsl:when test="$aislamientos > 0">100%</xsl:when>
                                    <xsl:otherwise>No disponible</xsl:otherwise>
                                </xsl:choose>
                            </th>
                        </tr>
                    </tfoot>

                </table>
                <!-- Fichas clínicas individuales -->
                <h2>Fichas clínicas individuales</h2>

                <xsl:apply-templates select="resultados/documento">
                    <xsl:sort select="paciente/item/apellidos"/>
                    <xsl:sort select="paciente/item/nombre"/>
                </xsl:apply-templates>
            </body>
        </html>

    </xsl:template>
<!-- Plantilla individual de cada herida -->
<xsl:template match="documento">

    <xsl:variable name="herida" select="."/>
    <xsl:variable name="paciente" select="paciente/item[1]"/>

    <article class="ficha-clinica">

        <h3>
            Ficha clínica
            <xsl:value-of select="position()"/>
        </h3>

        <!-- Datos del paciente -->
        <h4>Datos del paciente</h4>

        <p>
            <strong>Paciente: </strong>
            <xsl:value-of select="$paciente/nombre"/>
            <xsl:text> </xsl:text>
            <xsl:value-of select="$paciente/apellidos"/>
        </p>

        <p>
            <strong>Identificador: </strong>
            <xsl:value-of select="$paciente/_id"/>
        </p>

        <p>
            <strong>Sexo: </strong>

            <xsl:choose>
                <xsl:when test="$paciente/sexo='M'">
                    Masculino
                </xsl:when>

                <xsl:when test="$paciente/sexo='F'">
                    Femenino
                </xsl:when>

                <xsl:otherwise>
                    No especificado
                </xsl:otherwise>
            </xsl:choose>
        </p>

        <p>
            <strong>Fecha de nacimiento: </strong>

            <xsl:call-template name="formatear-fecha">
                <xsl:with-param name="fecha"
                    select="$paciente/fecha_nacimiento"/>
            </xsl:call-template>
        </p>

        <!-- Diagnósticos relacionados con diabetes -->
        <p>
            <strong>Diagnósticos de diabetes:</strong>
        </p>

        <ul>
            <xsl:for-each select="$paciente/historial_clinico/diagnosticos/item[
                substring(codigo_cie10,1,3)='E10' or
                substring(codigo_cie10,1,3)='E11' or
                substring(codigo_cie10,1,3)='E12' or
                substring(codigo_cie10,1,3)='E13' or
                substring(codigo_cie10,1,3)='E14'
            ]">

                <!-- Evitar diagnósticos duplicados -->
                <xsl:if test="not(codigo_cie10 =
                    preceding-sibling::item/codigo_cie10)">

                    <li>
                        <xsl:value-of select="nombre"/>
                        <xsl:text> (CIE-10: </xsl:text>
                        <xsl:value-of select="codigo_cie10"/>
                        <xsl:text>)</xsl:text>
                    </li>

                </xsl:if>

            </xsl:for-each>
        </ul>

        <!-- Datos de la herida -->
        <h4>Información de la herida</h4>
        <!-- Fotografía de la herida y procedencia -->
        <xsl:if test="normalize-space(imagen/archivo/nombre)!=''">

            <figure class="fotografia-herida">

                <img
                    src="{concat(
                        '../../datos_seleccionados/yolo_seg/yolo_seg/test/images/',
                        imagen/archivo/nombre
                    )}"
                    alt="Fotografía de la herida: {imagen/archivo/nombre}"
                    width="250"
                    loading="lazy"/>

                <figcaption>

                    <p>
                        <strong>Archivo: </strong>
                        <xsl:value-of select="imagen/archivo/nombre"/>
                    </p>

                    <p>
                        <strong>Dataset: </strong>
                        <xsl:value-of select="imagen/procedencia/dataset/nombre"/>
                    </p>

                    <p>
                        <strong>Repositorio: </strong>
                        <xsl:value-of select="imagen/procedencia/dataset/repositorio"/>
                    </p>

                    <p>
                        <strong>DOI: </strong>

                        <a href="{concat(
                            'https://doi.org/',
                            imagen/procedencia/dataset/doi
                        )}"
                            target="_blank"
                            rel="noopener noreferrer">

                            <xsl:value-of select="imagen/procedencia/dataset/doi"/>

                        </a>
                    </p>

                    <p>
                        <strong>Licencia declarada: </strong>
                        <xsl:value-of select="imagen/procedencia/dataset/licencia_declarada"/>
                    </p>

                    <p>
                        <strong>Resolución: </strong>
                        <xsl:value-of select="imagen/dimensiones/ancho_px"/>
                        <xsl:text> × </xsl:text>
                        <xsl:value-of select="imagen/dimensiones/alto_px"/>
                        <xsl:text> px</xsl:text>
                    </p>

                    <p class="aviso-simulacion">
                        <em>
                            Fotografía real procedente de un dataset abierto.
                            Asociación con el paciente y escenario clínico simulados.
                        </em>
                    </p>

                </figcaption>

            </figure>

        </xsl:if>
        <p>
            <strong>Identificador: </strong>
            <xsl:value-of select="herida_id"/>
        </p>

        <p>
            <strong>Tipo: </strong>
            <xsl:value-of select="clasificacion/tipo"/>
        </p>

        <p>
            <strong>Etiología: </strong>
            <xsl:value-of select="clasificacion/etiologia"/>
        </p>

        <p>
            <strong>Localización: </strong>
            <xsl:value-of select="localizacion/region_anatomica/zona"/>
        </p>

        <p>
            <strong>SNOMED CT: </strong>
            <xsl:value-of select="clasificacion/coding/code"/>
            <xsl:text> - </xsl:text>
            <xsl:value-of select="clasificacion/coding/display"/>
        </p>

        <xsl:if test="clasificacion/diagnostico_confirmado='false'">
            <p>
                <em>Clasificación clínica simulada, no confirmada.</em>
            </p>
        </xsl:if>

        <!-- Cultivos asociados a la herida -->
        <h4>Cultivos microbiológicos</h4>

        <xsl:for-each select="cultivos/item">

            <section class="cultivo">

                <h5>
                    Cultivo
                    <xsl:value-of select="position()"/>
                </h5>

                <p>
                    <strong>Fecha de toma: </strong>

                    <xsl:call-template name="formatear-fecha">
                        <xsl:with-param name="fecha"
                            select="fecha_toma"/>
                    </xsl:call-template>
                </p>

                <p>
                    <strong>Fecha de resultado: </strong>

                    <xsl:call-template name="formatear-fecha">
                        <xsl:with-param name="fecha"
                            select="fecha_resultado"/>
                    </xsl:call-template>
                </p>

                <p>
                    <strong>Motivo: </strong>
                    <xsl:value-of select="motivo"/>
                </p>

                <p>
                    <strong>Muestra: </strong>
                    <xsl:value-of select="muestra/tipo"/>
                </p>

                <p>
                    <strong>Técnica: </strong>
                    <xsl:value-of select="muestra/tecnica"/>
                </p>

                <p>
                    <strong>Método de identificación: </strong>
                    <xsl:value-of select="laboratorio/metodo_identificacion"/>
                </p>

                <p>
                    <strong>Resultado: </strong>
                    <xsl:value-of select="resultado"/>
                </p>

                <!-- Tabla de aislamientos -->
                <table border="1">
                    <thead>
                        <tr>
                            <th>Microorganismo</th>
                            <th>Tipo</th>
                            <th>Gram</th>
                            <th>UFC/g</th>
                            <th>Significativo</th>
                            <th>NCBI Taxonomy</th>
                        </tr>
                    </thead>

                    <tbody>

                        <xsl:for-each select="aislamientos/item">

                            <!-- Relacionar aislamiento con microorganismo -->
                            <xsl:variable name="id_micro"
                                select="microorganismo_id"/>

                            <xsl:variable name="micro"
                                select="$herida/microorganismos/item[
                                    _id=$id_micro
                                ][1]"/>

                            <tr>
                                <td>
                                    <i>
                                        <xsl:value-of select="nombre_cientifico"/>
                                    </i>
                                </td>

                                <td>
                                    <xsl:value-of select="$micro/caracteristicas/tipo"/>
                                </td>

                                <td>
                                    <xsl:choose>
                                        <xsl:when test="$micro/caracteristicas/tipo='hongo'">
                                            No aplica
                                        </xsl:when>

                                        <xsl:when test="normalize-space($micro/caracteristicas/gram)!=''">
                                            <xsl:value-of select="$micro/caracteristicas/gram"/>
                                        </xsl:when>

                                        <xsl:otherwise>
                                            No disponible
                                        </xsl:otherwise>
                                    </xsl:choose>
                                </td>

                                <td>
                                    <xsl:value-of select="recuento/valor_ufc_g"/>
                                </td>

                                <td>
                                    <xsl:choose>
                                        <xsl:when test="recuento/significativo='true'">
                                            Sí
                                        </xsl:when>

                                        <xsl:when test="recuento/significativo='false'">
                                            No
                                        </xsl:when>

                                        <xsl:otherwise>
                                            No disponible
                                        </xsl:otherwise>
                                    </xsl:choose>
                                </td>

                                <td>
                                    <xsl:choose>
                                        <xsl:when test="normalize-space($micro/taxonomia/url)!=''">
                                            <a href="{$micro/taxonomia/url}"
                                                target="_blank"
                                                rel="noopener noreferrer">

                                                <xsl:value-of select="$micro/taxonomia/ncbi_taxid"/>

                                            </a>
                                        </xsl:when>

                                        <xsl:otherwise>
                                            No disponible
                                        </xsl:otherwise>
                                    </xsl:choose>
                                </td>

                            </tr>

                        </xsl:for-each>

                    </tbody>
                </table>

            </section>

        </xsl:for-each>

    </article>

    <hr/>

</xsl:template>


<!-- Plantilla reutilizable para formatear fechas -->
<xsl:template name="formatear-fecha">

    <xsl:param name="fecha"/>

    <xsl:choose>
        <xsl:when test="string-length($fecha) >= 10">

            <xsl:value-of select="substring($fecha,9,2)"/>
            <xsl:text>/</xsl:text>
            <xsl:value-of select="substring($fecha,6,2)"/>
            <xsl:text>/</xsl:text>
            <xsl:value-of select="substring($fecha,1,4)"/>

        </xsl:when>

        <xsl:otherwise>
            No disponible
        </xsl:otherwise>
    </xsl:choose>

</xsl:template>
</xsl:stylesheet>