# Ficha de datos y fuentes de investigación

Consulta: **2026-11-29**, America/Bogota. Responsabilidad: fase 01. Las fuentes se consultaron mediante páginas oficiales, API CKAN y servicios REST de lectura; no se iniciaron sesiones institucionales ni se solicitaron accesos reservados. Cada petición descargada tiene URL, estado HTTP, hora, tamaño y SHA-256 en [REGISTRO_CONSULTAS.json](evidencias/REGISTRO_CONSULTAS.json).

## F-01. Sector Catastral

- **Nombre / entidad:** Sector Catastral. Bogotá D. C.; Unidad Administrativa Especial de Catastro Distrital (UAECD), publicado en Datos Abiertos Bogotá/IDECA.
- **URL de ficha:** [dataset](https://datosabiertos.bogota.gov.co/dataset/sector-catastral); [API de metadatos](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=sector-catastral); [servicio REST](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/sectorcatastral/MapServer/0).
- **Consulta:** 2026-11-29. La fecha del dato y la de modificación del catálogo se mantienen separadas en `CATALOGO_RECURSOS.json`; los servicios vivos no garantizan una instantánea histórica congelada.
- **Disponible:** código de seis caracteres, nombre, tipo y polígono. Se obtuvo `008103`, LA MERCED.
- **Formatos:** REST JSON/GeoJSON/PBF; catálogo ofrece WMS, WFS, GPKG, GeoJSON, SHP y DXF. Descargas de archivos concretos en `CATALOGO_RECURSOS.json`.
- **Referencia espacial observada:** servicio 4326; extracción de evidencia con salida 4326. La ficha de archivos puede declarar otro CRS; verificar por recurso.
- **Uso:** ficha CKAN e IDECA publican CC BY 4.0; conservar atribución, enlace y cambios.
- **Limitaciones:** unidad catastral, no equivalencia universal con barrio histórico/urbanístico; `OBJECTID` no es código persistente entre versiones; máximo 2.000 objetos por respuesta.
- **Aplicabilidad:** límite y referencia del único barrio del proyecto; fuente real, no sintética.
- **Evidencias:** `ckan_sector.json`, `sector_metadata.json`, `sector_merced_exacto.geojson`.

## F-02. Manzana

- **Nombre / entidad:** Manzana. Bogotá D. C.; UAECD.
- **URL:** [dataset](https://datosabiertos.bogota.gov.co/dataset/manzana), [API](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=manzana), [REST](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/manzana/MapServer/0).
- **Consulta / fechas:** 2026-11-29; CKAN indica fecha del dato 2026-10-25 y modificación de metadatos 2026-11-05. IDECA conserva en su página temática 2025-11-30; no tomar fecha de página como fecha idéntica de todos los recursos.
- **Disponible:** `MANCODIGO` de nueve caracteres, `SECCODIGO` de seis, polígonos. La Merced: nueve objetos.
- **Formatos:** REST, WMS, WFS, GPKG/GeoJSON/SHP/DXF comprimidos, con versiones históricas. GPKG actual catalogado: 35.774.821 bytes, ciudad completa. Se verificaron GetCapabilities de WMS y WFS; para datos se comprobó REST GeoJSON.
- **Referencia espacial:** CKAN declara 4686 para el conjunto, servicio observado 4326, salida de investigación solicitada 4326. No relabelar uno como otro.
- **Uso:** discrepancia publicada: CKAN señala CC BY 4.0; [página temática IDECA](https://ideca.gov.co/mapas/mapas-tematicos/manzana) señala CC BY-SA 4.0. Conservar ambos avisos y atribución; documentar la procedencia concreta. Provisionalmente preparar la redistribución cartográfica adaptada con condiciones compatibles con CompartirIgual, sin extender automáticamente esa licencia al código propio. Resolver la discrepancia antes de publicar el derivado final.
- **Limitaciones:** puede cambiar con la versión; no son manzanas de estratificación ni conteo de predios. Los valores `SHAPE.AREA` del servicio no se asumen m².
- **Aplicabilidad:** mínimo de tres manzanas y mapa del sector completo; dato real de referencia.
- **Evidencias:** `ckan_manzana.json`, `manzana_metadata.json`, `manzana_merced_lista.json`, `manzana_merced_geojson.geojson`, `licencia_manzana_html.html` y capacidades WMS/WFS.

## F-03. Lote

- **Nombre / entidad:** Lote. Bogotá D. C.; UAECD.
- **URL:** [dataset](https://datosabiertos.bogota.gov.co/dataset/lote), [API](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=lote), [REST](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/lote/MapServer/0).
- **Consulta:** 2026-11-29. Fechas/versiones por recurso en `CATALOGO_RECURSOS.json`; no convertir la fecha de consulta en vigencia del objeto.
- **Disponible:** `LOTCODIGO` de doce caracteres, `MANZCODIGO`, número de unidades prediales y polígonos. Se contaron 125 códigos de lote distintos en el sector.
- **Formatos:** REST JSON/GeoJSON/PBF; catálogo WMS/WFS/GPKG/GeoJSON/SHP/DXF. Servicio observado 4326; solicitar salida y comprobar CRS del archivo elegido.
- **Uso:** CC BY 4.0 en catálogo; atribuir UAECD y documentar filtro/transformación.
- **Limitaciones:** un lote puede contener varios predios; el conteo de lotes no acredita el mínimo de quince predios. Los campos de número de unidades no sustituyen registros individuales. Lotes dispersos y posibles relaciones especiales requieren revisión en 02.
- **Aplicabilidad:** cartografía de referencia obligatoria añadida por usuario; justifica evaluar la entidad lote en el modelo, sin decidir todavía su estructura.
- **Evidencias:** metadatos, conteo, proyección de atributos y muestra de tres polígonos `lote_merced_muestra.geojson`; muestra incompleta por diseño.

## F-04. Construcción

- **Nombre / entidad:** Construcción. Bogotá D. C.; UAECD.
- **URL:** [dataset](https://datosabiertos.bogota.gov.co/dataset/construccion), [API](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=construccion), [REST](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/construccion/MapServer/0).
- **Consulta:** 2026-11-29. Fechas/versiones de catálogo en `CATALOGO_RECURSOS.json`.
- **Disponible:** código, lote relacionado, número de pisos, altura y otras características, más geometría poligonal. No se encontró campo de uso en esta capa REST; no inventarlo.
- **Formatos / CRS:** formatos publicados equivalentes a F-03; servicio observado 4326, con salidas GeoJSON verificadas.
- **Uso:** CC BY 4.0, según catálogo e IDECA.
- **Diagnóstico real:** 516 registros con 516 `OBJECTID` distintos y 123 `CONCODIGO` distintos. 77 filas tienen altura negativa y 14 tienen pisos igual a cero. Son hallazgos de calidad, no valores que deban corregirse con supuestos. Las 516 filas referencian códigos incluidos en los 125 lotes recuperados.
- **Limitaciones:** no imponer `UNIQUE(CONCODIGO)` a la copia de origen; no llamar edificios únicos a todas las filas; no tratar altura negativa como altura física válida. La causa de los valores requiere revisión de dominio. Geometrías completas y relaciones con predios no validadas en esta fase.
- **Aplicabilidad:** mapa de huellas oficiales y análisis de correspondencia; la muestra académica de ocho construcciones se definirá separadamente según estrategia.
- **Evidencias:** `construccion_metadata.json`, `construccion_merced_atributos.json`, conteo y muestra GeoJSON limitada.

## F-05. Placa Domiciliaria

- **Nombre / entidad:** Placa Domiciliaria. Bogotá D. C.; UAECD.
- **URL:** [dataset](https://datosabiertos.bogota.gov.co/dataset/placa-domiciliaria), [API](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=placa-domiciliaria), [REST](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/placadomiciliaria/MapServer/0).
- **Consulta:** 2026-11-29; fecha del conjunto y recursos en catálogo local.
- **Disponible:** punto de placa, texto, nomenclatura vial y código de lote; datos de referencia espacial, no ficha de propietario.
- **Formatos / uso:** REST y formatos del catálogo; servicio observado 4326; licencia CC BY 4.0 según CKAN.
- **Limitaciones:** placa no equivale necesariamente a dirección principal de un predio individual; una dirección puede tener varias unidades. No se descargaron registros individuales de placas del barrio.
- **Aplicabilidad:** posible referencia cartográfica o contraste de direcciones reales; no se asignarán estas direcciones a predios sintéticos de forma engañosa.
- **Evidencias:** `ckan_placa.json`, `placa_metadata.json`.

## F-06. Base de Datos Catastral sin reserva, versión 2026

- **Nombre / entidad:** Base de Datos Catastral para Bogotá D. C.; UAECD/IDECA.
- **URL:** [ficha IDECA](https://ideca.gov.co/base-de-datos-catastral-con-reserva), [dataset](https://datosabiertos.bogota.gov.co/dataset/base-de-datos-catastral-para-bogota-d-c), [API](https://datosabiertos.bogota.gov.co/api/3/action/package_show?id=base-de-datos-catastral-para-bogota-d-c).
- **Consulta / fechas:** 2026-11-29; fecha del dato publicada 2026-02-17; modificación CKAN 2026-02-27; cabecera de archivo indica creación de respaldo 2026-02-19. Son fechas diferentes, no equivalen a vigencia de cada atributo económico.
- **Formatos y tamaños del catálogo:** GPKG 858.304.512 bytes; GDB ZIP 891.410.776 bytes; PostgreSQL `.backup` 868.922.794 bytes. Enlaces exactos en catálogo local y ruta de importación.
- **Prueba de acceso:** el `.backup` devolvió HTTP 206 al solicitar sus primeros 262.144 bytes; firma `PGDMP`, formato CUSTOM. Con `pg_restore --list`, sin conexión a un servidor, se leyó índice de 181 entradas, origen PostgreSQL 15.7 y herramienta pg_dump 16.3. La descarga completa y restauración **no se realizaron**.
- **Estructura observada:** `scat`, `manz`, `lote`, `cons`, `pdom`; tablas `predio`, `caratula`, `calificacion`, `direccionessecundarias`; tablas `avcat*`, `vint*` y `valref`. Se inspeccionaron definiciones de origen desde el archivo, sin ejecutarlas. La tabla `predio` contiene dirección, CHIP, áreas y códigos; no tiene columna de avalúo individual en la definición observada. No se leyeron sus filas.
- **Referencia espacial:** ficha declara «EPSG 102771»; las definiciones del respaldo usan `geometry(MultiPolygon,102233)`. Se debe comprobar la definición efectiva del SRID y sus unidades antes de utilizar esa ruta. No se equiparan automáticamente identificadores ESRI/EPSG ni se corrige con un simple cambio de etiqueta.
- **Uso:** base **sin reserva**, publicada CC BY 4.0. No acceder a la base con reserva; son productos con condiciones diferentes. Utilizar solo campos pertinentes y excluir propietarios e identificadores personales. Un identificador del inmueble no es por sí solo un permiso para publicar toda información relacionada.
- **Limitaciones:** archivo de toda la ciudad, más pesado que una extracción del barrio; dependencias `postgis` y `adminpack` en el índice; diferencias de versión, roles y CRS por revisar; restauración de origen no demuestra modelo académico normalizado.
- **Aplicabilidad:** alternativa directa a PostgreSQL/PostGIS; también fuente potencial de atributos reales no personales de predio. No resuelve automáticamente los avalúos individuales.
- **Evidencias:** `ckan_base.json`, `ideca_base_html.html`, `backup_cabecera_parcial.bin`, `backup_indice.txt`, `backup_definiciones_origen.txt`. La cabecera parcial **no es un respaldo completo ni restaurable**.

## F-07. Catálogo de objetos de la base catastral

- **Nombre / entidad:** Catálogo de la Base de datos catastral para Bogotá D. C.; UAECD. [PDF oficial](https://ideca.gov.co/sites/default/files/CO_UAECD_BASE_CATASTRAL.pdf).
- **Consulta / versión:** 2026-11-29; portada/control: versión 2.0, actualización 2025-04-14; archivo de 75 páginas. Extracción textual completa; revisión de las secciones pertinentes y visual de páginas PDF 9, 13, 22 y 44. Se citan páginas físicas del PDF, pues el pie reutiliza numeración de hojas.
- **Disponible:** definiciones, atributos, dominios y relaciones del producto. Páginas 9-13 describen `AvCat*` como medianas por manzana; 14-17 describen valores integrales por m² agregados. Página 27 define lote como unidad capaz de contener varios predios; página 44 define áreas de terreno y construida en m².
- **Formato / uso:** documentación PDF oficial enlazada por el dataset abierto; conservar referencia, no presentar el catálogo como un conjunto de registros individuales. La revisión no implica licencia independiente para redistribuir íntegramente todo documento institucional.
- **Limitaciones:** documentación 2025 y respaldo 2026 pueden diferir; contrastar con estructura real. No utilizar una mediana como valor por inmueble, ni el valor comercial de referencia como avalúo individual.
- **Aplicabilidad:** semántica de datos, reglas y prevención de interpretaciones incorrectas.
- **Evidencias:** `catalogo_base_pdf.pdf`, `catalogo_base_extraido.txt`; catálogo de manzana adicional `catalogo_manzana_pdf.pdf`, descargado como referencia, no utilizado para afirmar reglas no revisadas.

## F-08. Localidad y pertenencia documental

- **Entidad:** Secretaría Distrital de Planeación (capa Localidad), servicio publicado en infraestructura UAECD; Alcaldía Local de Santa Fe (página de barrios).
- **URLs:** [dataset Localidad](https://datosabiertos.bogota.gov.co/dataset/localidad-bogota-d-c), [servicio](https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/ordenamientoterritorial/localidad/MapServer/0), [Alcaldía Local](https://santafe.gobiernobogota.gov.co/content/upz-barrios-y-veredas).
- **Consulta / fechas:** 2026-11-29. Catálogo Localidad indica 2022-08-05; página de Alcaldía sin fecha de vigencia verificable en el contenido consultado. No presentar sus cifras poblacionales como estadísticas actuales.
- **Disponible / formato:** códigos/nombres y polígonos de localidad mediante REST y archivos de catálogo; página HTML con listado de barrios por UPZ.
- **Uso:** capa Localidad CC BY 4.0 según catálogo; página institucional usada como referencia textual con cita, sin presumir licencia abierta para todos sus medios.
- **Limitaciones:** las UPZ de la página son referencia documental, no acreditación de la división de planeamiento vigente. El primer endpoint candidato `gestionpublica/localidad` devolvió error lógico 404 aunque el HTTP era 200; se descartó y se usó el publicado por CKAN.
- **Aplicabilidad / evidencia:** confirma Santa Fe junto con la intersección espacial; `ckan_localidad_oficial.json`, `localidad_capa_metadata.json`, `localidad_merced_interseccion.json`, `alcaldia_barrios_html.html`.

## F-09. Fuentes técnicas de importación y visualización

Consulta de todas: 2026-11-29. Son documentación técnica, no datos catastrales ni pruebas de la instalación local.

| Responsable / documento | URL | Versión/formato y aplicación | Condiciones y limitaciones |
| --- | --- | --- | --- |
| pgAdmin Development Team, View/Edit Data | [Geometry Viewer](https://www.pgadmin.org/docs/pgadmin4/9.19/editgrid.html) | Documentación 9.19, HTML; geometrías y visualización | Citar documentación; no se copian imágenes. Versión local pendiente de verificar; 100.000 geometrías/20 MB como límites documentados, no objetivo del proyecto |
| pgAdmin Development Team, Restore Dialog | [Restore](https://www.pgadmin.org/docs/pgadmin4/9.19/restore_dialog.html) | 9.19, HTML; restauración de archivo CUSTOM | Ruta documentada; no se ejecutó restauración |
| PostgreSQL Global Development Group, pg_restore | [pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html) | Referencia actual HTML; índice, selección y restauración | Se ejecutó solo lectura offline de índice/esquema; nunca se abrió conexión a PostgreSQL |
| QGIS Project, DB Manager | [Importar capas](https://docs.qgis.org/3.44/en/docs/user_manual/plugins/core_plugins/plugins_db_manager.html) | 3.44, HTML; importar GPKG/SHP a PostGIS | Leído mediante herramienta web; descarga local devolvió 403. No se instaló ni operó QGIS |
| OSGeo/GDAL, PostgreSQL driver | [Controlador](https://gdal.org/en/stable/drivers/vector/pg.html) | Documentación estable HTML; importación reproducible a PostGIS | Leído mediante herramienta web; descarga local 403. Disponibilidad de GDAL con libpq por verificar |
| PostGIS Project, ST_Area | [Área](https://postgis.net/docs/ST_Area.html) | Referencia HTML; distinguir unidades planas de m² geodésicos | Documentación técnica; cálculos de área no ejecutados en PostGIS |
| PostGIS Project, ST_Transform | [Transformación](https://postgis.net/docs/ST_Transform.html) | Referencia HTML; transformación real de coordenadas | No equivale a ST_SetSRID; pipeline y versión local se validarán en 03 |
| Creative Commons | [CC BY](https://creativecommons.org/licenses/by/4.0/deed.es), [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/deed.es) | Resúmenes oficiales HTML para revisar avisos publicados | Conservar atribución/enlaces/cambios y términos aplicables; las licencias no eliminan restricciones de privacidad |

## Clasificación y decisión de uso

**Reales:** sector, manzanas, lotes y huellas de construcción de servicios oficiales; atributos individuales del respaldo solo identificados estructuralmente, no importados. **Agregados:** medianas `avcat*`/`vint*`/`valref`, que no serán fuente del avalúo individual. **Derivados:** conteos, envolvente y diagnóstico calculados en esta investigación. **Sintéticos:** ninguno generado; procedimiento académico previsto en la estrategia.

Se dispone de una ruta oficial vectorial acotada y una alternativa de respaldo PostgreSQL. La implementación deberá preservar procedencia, versión, licencia, campos de enlace y distinción entre capas reales de referencia y registros académicos sintéticos. Véanse [estrategia](ESTRATEGIA_DATOS.md) y [ruta de importación](RUTA_IMPORTACION_POSTGIS.md).
