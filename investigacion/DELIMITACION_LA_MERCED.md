# Delimitación y pertenencia de La Merced

Fecha de consulta: **2026-11-29**, America/Bogota. Fase 01 autorizada por el usuario, incluida la investigación de cartografía para PostGIS/pgAdmin. Alcance: identificación y diagnóstico de fuentes, sin implementar la base.

## Identificación adoptada para el proyecto

| Elemento | Resultado y alcance de la evidencia |
| --- | --- |
| Ciudad / país | Bogotá D. C., Colombia |
| Nombre exacto en Catastro | `LA MERCED` |
| Código del sector catastral | `008103`; conservar como texto para no perder ceros |
| Tipo de sector | `0`, urbano según dominio publicado |
| Localidad | `03`, `SANTA FE` |
| Unidad usada para delimitar | Polígono del sector catastral de UAECD; no sustituye todos los posibles límites históricos o urbanísticos llamados barrio |
| Referencia zonal documental | La Alcaldía Local enumera La Merced en UPZ 91 Sagrado Corazón. Se registra como referencia de esa página, sin afirmar que UPZ sea la división de planeamiento vigente ni asignar una UPL sin verificar |

La [capa oficial Sector Catastral](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/sectorcatastral/MapServer/0) devuelve un único objeto con `SCACODIGO='008103'` y nombre exacto `LA MERCED`. La definición institucional relaciona el sector urbano con barrios, pero nuestra delimitación operativa es el objeto catastral, no un rectángulo dibujado a partir de direcciones. Fuente: [ficha IDECA](https://ideca.gov.co/mapas/mapas-tematicos/sector-catastral).

La consulta espacial que usa ese polígono contra la [capa oficial Localidad](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/ordenamientoterritorial/localidad/MapServer/0) devolvió únicamente Santa Fe. Es evidencia de intersección, no una prueba topológica exhaustiva de cobertura o exactitud del límite. La [Alcaldía Local de Santa Fe](https://santafe.gobiernobogota.gov.co/content/upz-barrios-y-veredas) confirma documentalmente la pertenencia del barrio y lo enumera bajo Sagrado Corazón.

## Homónimos descartados

La búsqueda por `MERCED` encontró siete objetos: Las Mercedes Suba, Las Mercedes, La Merced, Las Mercedes I, Las Mercedes Suba Rural, La Merced Norte y otro sector rural Las Mercedes. Se preserva la respuesta original en [sector_merced_busqueda.json](evidencias/sector_merced_busqueda.json). No se utiliza una búsqueda parcial por nombre para descargar la población definitiva.

En particular, `LA MERCED NORTE` tiene código `007301`; no corresponde al barrio asignado. A partir de la identificación se usa `008103` y las relaciones publicadas, no todos los nombres que contengan «Merced».

## Polígono y coordenadas

Se descargó como evidencia de investigación el [polígono exacto en GeoJSON](evidencias/sector_merced_exacto.geojson), solicitado con `outSR=4326`. La geometría recibida es `Polygon`, con coordenadas longitud/latitud. Su envolvente calculada a partir de los vértices es:

| Extremo | Coordenada aproximada |
| --- | --- |
| Oeste | -74.067745565 |
| Este | -74.063311600 |
| Sur | 4.618734204 |
| Norte | 4.623174824 |

La envolvente es un **dato derivado de localización**, no el límite del barrio ni una medida de área. Para extracción y validación se conserva el polígono completo, no solo su caja envolvente. No se ha validado topología en PostGIS ni realizado trabajo de campo.

## Inventario consultado por código

| Capa oficial | Condición aplicada al servicio | Resultado observado |
| --- | --- | --- |
| Sector | `SCACODIGO='008103'` | 1 sector |
| Manzana | `SECCODIGO='008103'` | 9 manzanas |
| Lote | `MANZCODIGO LIKE '008103%'` | 125 registros, 125 códigos de lote distintos |
| Construcción | `LOTECODIGO LIKE '008103%'` | 516 registros geométricos, 123 códigos de construcción distintos |

Las nueve manzanas identificadas son `008103001` a `008103009`. Su lista sin geometría y su descarga GeoJSON se conservan en [lista](evidencias/manzana_merced_lista.json) y [geometrías](evidencias/manzana_merced_geojson.geojson). La composición de códigos sector/manzana/lote está respaldada por el catálogo, pero la carga futura utilizará preferentemente las columnas explícitas de relación.

Los conteos se obtuvieron mediante consultas reales de lectura al servicio. Se contrastó la lista de manzanas con su conteo; para lote/construcción se consultó también la proyección de atributos necesaria para el diagnóstico. No se superó el límite de transferencia de 2.000 registros en esas respuestas completas. Las muestras geométricas de tres lotes y tres construcciones sí están deliberadamente limitadas y **no representan una descarga completa**.

Estos números describen las capas en la fecha de consulta. **125 lotes no son 125 predios; 516 geometrías no son 516 edificios únicos.** No se contó la tabla de predios individuales del respaldo. No se ha cargado ningún registro en PostgreSQL.

## Decisión y pendientes

Se resuelve A-08 para comenzar el diseño: trabajar con el sector `008103`, localidad Santa Fe. No se requiere extender el proyecto a otros barrios. Se recomienda conservar las nueve manzanas para el contexto cartográfico y seleccionar al menos tres para la muestra académica en fase 03; el mínimo del profesor sigue siendo tres.

Pendientes para 02-03: definir cómo se relacionan los datos académicos con la cartografía de referencia, comprobar integridad y topología de la extracción final, fijar una versión de las fuentes y registrar cualquier discrepancia de pertenencia sin reasignar objetos silenciosamente. Las fuentes no acreditan aquí límites prediales jurídicos ni áreas oficiales calculadas por nosotros.

Evidencia reproducible: [REGISTRO_CONSULTAS.json](evidencias/REGISTRO_CONSULTAS.json), [localidad_merced_interseccion.json](evidencias/localidad_merced_interseccion.json) y [RESUMEN_HALLAZGOS.json](evidencias/RESUMEN_HALLAZGOS.json). Las marcas UTC del registro corresponden al 30 de noviembre; en America/Bogota las consultas se realizaron el 29 de noviembre de 2026.
