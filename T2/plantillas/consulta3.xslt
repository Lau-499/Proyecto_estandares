<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" encoding="UTF-8" indent="yes"/>

  <xsl:template match="/resultados">
    <html lang="es">
      <head>
        <meta charset="UTF-8"/>
        <title>Heridas con anotación visual (IA)</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 24px; background: #f7f9fc; color: #222; }
          h1 { color: #1b3a57; }
          table { width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
          th, td { border: 1px solid #d9e2ec; padding: 10px 12px; text-align: left; vertical-align: top; }
          th { background: #1b3a57; color: #fff; }
          tr:nth-child(even) { background: #f0f4f8; }
          .tag { display: inline-block; padding: 2px 8px; border-radius: 12px; background: #e3effb; font-size: 12px; }
        </style>
      </head>
      <body>
        <h1>Heridas con anotación visual generada por IA</h1>
        <p>Total de registros: <xsl:value-of select="count(documento)"/></p>
        <table>
          <thead>
            <tr>
              <th>ID Herida</th>
              <th>ID Paciente</th>
              <th>Tipo / Zona</th>
              <th>SNOMED CT</th>
              <th>Hipótesis visual (IA)</th>
              <th>Imagen / Dataset</th>
            </tr>
          </thead>
          <tbody>
            <xsl:for-each select="documento">
              <tr>
                <td><xsl:value-of select="_id"/></td>
                <td><xsl:value-of select="paciente_id"/></td>
                <td>
                  <strong><xsl:value-of select="tipo"/></strong><br/>
                  <xsl:value-of select="zona"/>
                </td>
                <td>
                  <span class="tag"><xsl:value-of select="snomed/code"/></span><br/>
                  <xsl:value-of select="snomed/display"/>
                </td>
                <td>
                  <xsl:value-of select="anotacion_visual/hipotesis"/>
                  <br/>
                  <small>Confianza: <xsl:value-of select="anotacion_visual/confianza"/></small>
                </td>
                <td>
                  <xsl:value-of select="imagen_archivo"/><br/>
                  <small><xsl:value-of select="dataset"/> (<xsl:value-of select="licencia"/>)</small>
                </td>
              </tr>
            </xsl:for-each>
          </tbody>
        </table>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>