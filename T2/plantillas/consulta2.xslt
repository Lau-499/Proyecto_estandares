<?xml version="1.0" encoding="UTF-8"?>

<!--
    Consulta 2: bacterias resistentes a carbapenémicos en heridas.
    Entrada: XML con la estructura resultados/documento (un documento por aislamiento resistente).
    Salida: informe HTML con un resumen, la tabla de resistencias por microorganismo,
    los mecanismos de resistencia (proteínas de UniProt) y el detalle de cada aislamiento.
-->
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <xsl:output method="html" encoding="UTF-8" indent="yes"/>

    <!-- Formato de números en español (1.000.000) -->
    <xsl:decimal-format name="es" decimal-separator="," grouping-separator="."/>

    <!-- Claves para agrupar (método de Muench) -->

    <!-- Heridas distintas -->
    <xsl:key name="heridas" match="documento" use="herida_id"/>

    <!-- Pacientes distintos -->
    <xsl:key name="pacientes" match="documento" use="paciente/_id"/>

    <!-- Especies distintas -->
    <xsl:key name="especies" match="documento" use="microorganismo/_id"/>

    <!-- Pares microorganismo + carbapenémico -->
    <xsl:key name="micro-antibiotico"
        match="resistencias_carbapenem/item"
        use="concat(ancestor::documento/microorganismo/_id, '|', antibiotico)"/>

    <!-- Proteínas de resistencia distintas -->
    <xsl:key name="proteinas"
        match="microorganismo/proteinas/item"
        use="uniprot_id"/>

    <xsl:template match="/">

        <!-- Indicadores del resumen -->
        <xsl:variable name="aislamientos"
            select="count(resultados/documento)"/>

        <xsl:variable name="heridas"
            select="count(resultados/documento[
                generate-id() = generate-id(key('heridas', herida_id)[1])
            ])"/>

        <xsl:variable name="pacientes"
            select="count(resultados/documento[
                generate-id() = generate-id(key('pacientes', paciente/_id)[1])
            ])"/>

        <xsl:variable name="especies"
            select="count(resultados/documento[
                generate-id() = generate-id(key('especies', microorganismo/_id)[1])
            ])"/>

        <html lang="es">
            <head>
                <meta charset="UTF-8"/>
                <title>Consulta 2 - Resistencia a carbapenémicos</title>
                <style>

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
                    font-size: 20px;
                    margin: 0 0 8px;
                }

                p {
                    margin: 8px 0;
                }

                strong {
                    color: #15344d;
                }

                /* Indicadores */

                .indicadores {
                    display: flex;
                    flex-wrap: wrap;
                    gap: 16px;
                }

                .indicador {
                    flex: 1;
                    min-width: 180px;
                    background-color: white;
                    border: 1px solid #dce5ec;
                    border-radius: 12px;
                    padding: 20px 24px;
                }

                .indicador .valor {
                    font-size: 36px;
                    font-weight: 700;
                    color: #087e89;
                    margin: 0;
                }

                .indicador .etiqueta {
                    font-size: 14px;
                    margin: 0;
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
                }

                td {
                    padding: 12px 14px;
                    border-bottom: 1px solid #dce5ec;
                    vertical-align: top;
                }

                tbody tr:nth-child(even) {
                    background-color: #f4f8fa;
                }

                tbody tr:hover {
                    background-color: #e4f2f3;
                }

                tfoot th {
                    background-color: #087e89;
                }

                /* Etiqueta de resistencia (texto + color) */

                .resistente {
                    display: inline-block;
                    background-color: #fbe3e1;
                    color: #8f2a20;
                    border: 1px solid #e9b4ae;
                    border-radius: 6px;
                    padding: 1px 8px;
                    margin: 2px 4px 2px 0;
                    font-size: 13px;
                    white-space: nowrap;
                }

                /* Fichas de mecanismos */

                .mecanismos {
                    display: grid;
                    grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
                    gap: 20px;
                }

                .mecanismo {
                    background-color: white;
                    border: 1px solid #dce5ec;
                    border-top: 5px solid #15939c;
                    border-radius: 12px;
                    padding: 24px;
                    box-shadow: 0 3px 12px rgba(21, 52, 77, 0.06);
                }

                .mecanismo .gen {
                    font-family: Consolas, "Courier New", monospace;
                    background-color: #e3eef5;
                    border-radius: 4px;
                    padding: 1px 6px;
                }

                .mecanismo ul {
                    margin: 6px 0 0;
                    padding-left: 20px;
                    font-size: 14px;
                }

                .funcion {
                    font-size: 14px;
                    font-style: italic;
                    color: #3e5568;
                }

                .aviso {
                    background-color: #e3eef5;
                    color: #315a76;
                    border-left: 4px solid #15939c;
                    border-radius: 4px;
                    padding: 12px;
                    font-size: 13px;
                    margin-top: 32px;
                }

                a {
                    color: #087e89;
                    text-decoration: none;
                    font-weight: 500;
                }

                a:hover {
                    text-decoration: underline;
                }

                @media (max-width: 768px) {
                    body {
                        padding: 14px;
                    }

                    h1 {
                        font-size: 23px;
                        padding: 20px;
                    }

                    .mecanismos {
                        grid-template-columns: 1fr;
                    }

                    table {
                        font-size: 12px;
                    }

                    th, td {
                        padding: 8px;
                    }
                }

                </style>
            </head>

            <body>

                <h1>Bacterias resistentes a carbapenémicos en heridas</h1>

                <p>
                    Aislamientos de los cultivos de heridas que son resistentes (R) a
                    imipenem, meropenem o ertapenem, junto con el paciente, la herida
                    y la proteína de UniProt responsable de la resistencia.
                </p>

                <!-- Resumen -->
                <h2>Resumen de resultados</h2>

                <div class="indicadores">
                    <div class="indicador">
                        <p class="valor"><xsl:value-of select="$aislamientos"/></p>
                        <p class="etiqueta">Aislamientos resistentes</p>
                    </div>
                    <div class="indicador">
                        <p class="valor"><xsl:value-of select="$heridas"/></p>
                        <p class="etiqueta">Heridas afectadas</p>
                    </div>
                    <div class="indicador">
                        <p class="valor"><xsl:value-of select="$pacientes"/></p>
                        <p class="etiqueta">Pacientes distintos</p>
                    </div>
                    <div class="indicador">
                        <p class="valor"><xsl:value-of select="$especies"/></p>
                        <p class="etiqueta">Especies resistentes</p>
                    </div>
                </div>

                <!-- Tabla: resistencias por microorganismo y carbapenémico -->
                <h2>Resistencias por microorganismo y carbapenémico</h2>

                <table>
                    <thead>
                        <tr>
                            <th>Microorganismo</th>
                            <th>Familia</th>
                            <th>Gram</th>
                            <th>Carbapenémico</th>
                            <th>Aislamientos resistentes</th>
                            <th>Mecanismo (UniProt)</th>
                        </tr>
                    </thead>

                    <tbody>
                        <!-- Un representante de cada par microorganismo + antibiótico -->
                        <xsl:for-each select="resultados/documento/resistencias_carbapenem/item[
                            generate-id() = generate-id(key('micro-antibiotico',
                                concat(ancestor::documento/microorganismo/_id, '|', antibiotico))[1])
                        ]">

                            <xsl:sort
                                select="count(key('micro-antibiotico',
                                    concat(ancestor::documento/microorganismo/_id, '|', antibiotico)))"
                                data-type="number"
                                order="descending"/>

                            <xsl:variable name="micro"
                                select="ancestor::documento/microorganismo"/>

                            <tr>
                                <td>
                                    <i><xsl:value-of select="$micro/nombre_cientifico"/></i>
                                </td>
                                <td>
                                    <xsl:value-of select="$micro/taxonomia/linaje/familia"/>
                                </td>
                                <td>
                                    <xsl:call-template name="gram">
                                        <xsl:with-param name="micro" select="$micro"/>
                                    </xsl:call-template>
                                </td>
                                <td>
                                    <xsl:value-of select="antibiotico"/>
                                </td>
                                <td>
                                    <xsl:value-of select="count(key('micro-antibiotico',
                                        concat($micro/_id, '|', antibiotico)))"/>
                                </td>
                                <td>
                                    <xsl:choose>
                                        <xsl:when test="mecanismo/uniprot_id">
                                            <a href="https://www.uniprot.org/uniprotkb/{mecanismo/uniprot_id}"
                                                target="_blank"
                                                rel="noopener noreferrer">
                                                <xsl:value-of select="mecanismo/gen"/>
                                                <xsl:text> (</xsl:text>
                                                <xsl:value-of select="mecanismo/uniprot_id"/>
                                                <xsl:text>)</xsl:text>
                                            </a>
                                        </xsl:when>
                                        <xsl:otherwise>No descrito</xsl:otherwise>
                                    </xsl:choose>
                                </td>
                            </tr>
                        </xsl:for-each>
                    </tbody>

                    <tfoot>
                        <tr>
                            <th colspan="4">Total de resistencias registradas</th>
                            <th colspan="2">
                                <xsl:value-of select="count(resultados/documento/resistencias_carbapenem/item)"/>
                            </th>
                        </tr>
                    </tfoot>
                </table>

                <!-- Fichas de las proteínas responsables -->
                <h2>Mecanismos de resistencia según UniProt</h2>

                <p>
                    Proteínas reales de UniProtKB/Swiss-Prot que explican la resistencia
                    observada en el antibiograma.
                </p>

                <div class="mecanismos">
                    <xsl:for-each select="resultados/documento/microorganismo/proteinas/item[
                        generate-id() = generate-id(key('proteinas', uniprot_id)[1])
                    ]">
                        <xsl:sort select="ancestor::microorganismo/nombre_cientifico"/>

                        <article class="mecanismo">
                            <h3>
                                <span class="gen"><xsl:value-of select="gen"/></span>
                                <xsl:text> · </xsl:text>
                                <xsl:value-of select="nombre"/>
                            </h3>

                            <p>
                                <strong>Microorganismo: </strong>
                                <i><xsl:value-of select="ancestor::microorganismo/nombre_cientifico"/></i>
                            </p>

                            <p>
                                <strong>UniProt: </strong>
                                <a href="{url}" target="_blank" rel="noopener noreferrer">
                                    <xsl:value-of select="uniprot_id"/>
                                </a>
                            </p>

                            <p>
                                <strong>Localización: </strong>
                                <xsl:choose>
                                    <xsl:when test="localizacion/item">
                                        <xsl:for-each select="localizacion/item">
                                            <xsl:value-of select="."/>
                                            <xsl:if test="position() != last()">, </xsl:if>
                                        </xsl:for-each>
                                    </xsl:when>
                                    <xsl:otherwise>No disponible</xsl:otherwise>
                                </xsl:choose>
                            </p>

                            <p class="funcion">
                                <xsl:value-of select="funcion"/>
                            </p>

                            <p><strong>Términos GO:</strong></p>
                            <ul>
                                <xsl:for-each select="go/item">
                                    <li>
                                        <a href="https://amigo.geneontology.org/amigo/term/{go_id}"
                                            target="_blank"
                                            rel="noopener noreferrer">
                                            <xsl:value-of select="go_id"/>
                                        </a>
                                        <xsl:text> · </xsl:text>
                                        <xsl:value-of select="termino"/>
                                        <xsl:text> (</xsl:text>
                                        <xsl:value-of select="aspecto"/>
                                        <xsl:text>)</xsl:text>
                                    </li>
                                </xsl:for-each>
                            </ul>
                        </article>
                    </xsl:for-each>
                </div>

                <!-- Detalle de cada aislamiento -->
                <h2>Detalle de los aislamientos resistentes</h2>

                <table>
                    <thead>
                        <tr>
                            <th>Paciente</th>
                            <th>Herida</th>
                            <th>Zona</th>
                            <th>Fecha del cultivo</th>
                            <th>Microorganismo</th>
                            <th>UFC/g</th>
                            <th>Resistencia (CMI)</th>
                        </tr>
                    </thead>

                    <tbody>
                        <xsl:apply-templates select="resultados/documento"/>
                    </tbody>
                </table>

                <p class="aviso">
                    Pacientes, heridas y cultivos son datos clínicos simulados con fines
                    académicos. La taxonomía (NCBI Taxonomy) y las proteínas (UniProtKB/Swiss-Prot)
                    son datos reales. Interpretación del antibiograma según la norma indicada
                    en cada cultivo.
                </p>

            </body>
        </html>

    </xsl:template>

    <!-- Fila de la tabla de detalle: un aislamiento resistente -->
    <xsl:template match="documento">
        <tr>
            <td>
                <xsl:value-of select="paciente/nombre"/>
                <xsl:text> </xsl:text>
                <xsl:value-of select="paciente/apellidos"/>
            </td>
            <td>
                <xsl:value-of select="clasificacion/tipo"/>
            </td>
            <td>
                <xsl:value-of select="localizacion/region_anatomica/zona"/>
            </td>
            <td>
                <xsl:call-template name="formatear-fecha">
                    <xsl:with-param name="fecha" select="cultivo/fecha_toma"/>
                </xsl:call-template>
            </td>
            <td>
                <i><xsl:value-of select="aislamiento/nombre_cientifico"/></i>
            </td>
            <td>
                <xsl:value-of select="format-number(aislamiento/recuento/valor_ufc_g, '#.##0', 'es')"/>
            </td>
            <td>
                <xsl:for-each select="resistencias_carbapenem/item">
                    <span class="resistente">
                        <xsl:value-of select="antibiotico"/>
                        <xsl:text>: R · </xsl:text>
                        <xsl:value-of select="cmi_mg_l"/>
                        <xsl:text> mg/L</xsl:text>
                    </span>
                </xsl:for-each>
            </td>
        </tr>
    </xsl:template>

    <!-- Gram (los hongos no se clasifican por Gram) -->
    <xsl:template name="gram">
        <xsl:param name="micro"/>
        <xsl:choose>
            <xsl:when test="normalize-space($micro/caracteristicas/gram) != ''">
                <xsl:value-of select="$micro/caracteristicas/gram"/>
            </xsl:when>
            <xsl:otherwise>No aplica</xsl:otherwise>
        </xsl:choose>
    </xsl:template>

    <!-- Fecha ISO (AAAA-MM-DD...) a DD/MM/AAAA -->
    <xsl:template name="formatear-fecha">
        <xsl:param name="fecha"/>
        <xsl:choose>
            <xsl:when test="string-length($fecha) &gt;= 10">
                <xsl:value-of select="substring($fecha, 9, 2)"/>
                <xsl:text>/</xsl:text>
                <xsl:value-of select="substring($fecha, 6, 2)"/>
                <xsl:text>/</xsl:text>
                <xsl:value-of select="substring($fecha, 1, 4)"/>
            </xsl:when>
            <xsl:otherwise>No disponible</xsl:otherwise>
        </xsl:choose>
    </xsl:template>

</xsl:stylesheet>
