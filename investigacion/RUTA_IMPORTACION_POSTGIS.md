# Ruta de obtención, tratamiento e importación a PostGIS

Fecha: 2026-11-29. Requisitos adicionales del usuario: U-23 a U-28. **Este documento define la ruta; no acredita una base restaurada ni una visualización ejecutada en pgAdmin.** No contiene los scripts de implementación, que corresponden a fase 03.

## 1. Qué se descarga realmente

Para visualizar objetos con atributos necesitamos **datos vectoriales**: coordenadas de polígonos/puntos más sus columnas. Una captura, un mapa impreso PDF o una imagen de WMS no proporciona por sí sola tablas de lotes y construcciones con geometrías utilizables como entidades. Mapas Bogotá es un visor; las fuentes subyacentes proporcionan capas, servicios y archivos.

Se verificaron estas opciones oficiales:

| Opción | Qué entrega | Uso para nuestro proyecto | Prueba realizada |
| --- | --- | --- | --- |
| REST de UAECD, salida GeoJSON | Entidades con atributos y coordenadas, filtrables por código | **Ruta preferida** para el sector y sus capas; pequeña y reproducible | Polígono del sector, nueve manzanas y muestras de lote/construcción descargadas |
| WFS | Servicio de entidades vectoriales y atributos | Alternativa si falla REST o se usa QGIS | GetCapabilities de manzana responde; extracción de entidades por WFS todavía no probada |
| GPKG | Archivo GeoPackage con capas y, según producto, tablas | Alternativa de revisión/importación con QGIS/GDAL | Formatos, URL y tamaños publicados identificados; archivo de toda la ciudad no descargado |
| SHP ZIP | Conjunto de archivos, normalmente `.shp`, `.shx`, `.dbf`, `.prj`, entre otros | Alternativa, conservando CRS/codificación y posibles nombres truncados | Recurso catalogado; no descargado |
| GDB ZIP | Geodatabase de archivos | Posible con lector compatible; no es respaldo PostgreSQL | Recurso catalogado; no descargado |
| `.backup` PostgreSQL, anunciado PSQL | Respaldo CUSTOM con tablas, geometrías, secuencias e índices | Alternativa directa de restauración a una base de origen separada | Firma e índice reales leídos desde cabecera parcial |
| WMS / mapa PDF / teselas | Representación visual de un mapa | Contexto de fondo o documentación; no sustituye geometrías de entidades | WMS de manzana responde a GetCapabilities; no se descargó imagen |

Catálogo exacto y enlaces de archivos: [CATALOGO_RECURSOS.json](CATALOGO_RECURSOS.json). Fichas y condiciones: [FICHA_DATOS.md](FICHA_DATOS.md).

## 2. Ruta preferida: extracción acotada del sector

Flujo previsto: **servicio oficial → archivos vectoriales originales y manifiesto → revisión de atributos/CRS → importación a PostGIS → modelo académico y capas de referencia → Geometry Viewer**.

### Obtención y filtro

1. Reconsultar los metadatos publicados y fijar fecha/versión de trabajo. Las respuestas vivas de distintas capas no constituyen una transacción temporal única.
2. Obtener el sector con código `008103` y conservar su polígono completo. El nombre parcial «Merced» no sirve como filtro final.
3. Recuperar manzanas por `SECCODIGO='008103'`.
4. Recuperar lotes usando su columna `MANZCODIGO` y el conjunto de manzanas; la prueba por prefijo se justificó con la composición del código, pero el enlace por columnas es preferible para la carga final.
5. Recuperar construcciones por `LOTECODIGO` perteneciente a esos lotes. Conservar `OBJECTID` de la instantánea además del código de construcción repetible; no deduplicar por código sin analizar granularidad.
6. Pedir explícitamente geometría, atributos permitidos y salida 4326 para esta ruta. Los registros investigados no incluyen propietarios ni identificadores personales.
7. Antes de considerar completa una capa, comparar número descargado con `returnCountOnly` y revisar `exceededTransferLimit`. El servicio anuncia un máximo de 2.000 filas por respuesta; si se supera, paginar con orden estable o recuperar por lotes de IDs. Las muestras de tres geometrías tienen transferencia excedida deliberadamente: nunca usarlas como conjunto completo.
8. Guardar respuestas originales, consultas, hora, conteos y SHA-256. Comprobar HTTP y errores lógicos JSON; se observó que un servicio inexistente puede devolver HTTP 200 con `error.code=404`.

La investigación ya probó que este camino entrega geometrías reales. Fase 03 realizará y congelará la extracción definitiva, no reutilizará muestras parciales como carga suficiente.

### Importación y tratamiento

Dos mecanismos compatibles, por escoger según el entorno en fase 03:

- **GDAL/ogr2ogr con controlador PostgreSQL:** importa GeoJSON/GPKG a columnas PostGIS y permite conservar parámetros de carga en un procedimiento reproducible. Documentación oficial: [driver PostgreSQL/PostGIS](https://gdal.org/en/stable/drivers/vector/pg.html). No se ha comprobado todavía disponibilidad local de GDAL con libpq.
- **QGIS y DB Manager:** abrir archivos/capas, revisar atributos y CRS; filtrar o seleccionar; exportar el subconjunto conservando datos; conectarse a la base PostgreSQL/PostGIS y usar la importación de capa. [Documentación oficial DB Manager](https://docs.qgis.org/3.44/en/docs/user_manual/plugins/core_plugins/plugins_db_manager.html). No se ha operado ni instalado QGIS en esta sesión.

No se necesita volver a dibujar el barrio ni georreferenciar manualmente una imagen cuando la fuente ya entrega polígonos vectoriales. QGIS es **auxiliar posible**, no dependencia obligatoria nueva: una extracción REST y un importador compatible permiten completar el flujo sin utilizarlo.

En el diseño de 02 se distinguirán datos de referencia importados y tablas académicas normalizadas. Se recomienda una zona/esquema de origen para conservar trazabilidad y otra organización para la solución académica, sin decidir aún nombres físicos. Una importación automática no demuestra 3FN ni sustituye el diccionario y las claves diseñadas.

## 3. Alternativa comprobada: respaldo PostgreSQL oficial

[Descargar recurso `.backup` 2026](https://datosabiertos.bogota.gov.co/dataset/e4f2dba4-d0a1-4ddc-a47b-a1adc6ef8b48/resource/451fa399-0c2c-4f60-8f2c-90ad1ac2f9e4/download/bd_uaecd_2026.backup).

El catálogo declara **868.922.794 bytes**, unos 869 MB decimales. No es un archivo ya reducido a La Merced. Se solicitaron únicamente 262.144 bytes iniciales y el servidor respetó Range con HTTP 206. La cabecera identifica formato CUSTOM y firma PGDMP. El índice se pudo leer con `pg_restore --list` sin conexión a PostgreSQL: 181 entradas, base de origen 15.7 y pg_dump 16.3.

La lectura offline de las definiciones de origen mostró estas tablas y campos relevantes:

| Respaldo | REST equivalente | Observación |
| --- | --- | --- |
| `scat.scacodigo` | `SCACODIGO` | Sector; respaldo añade datos de localidad |
| `manz` | Capa manzana | Verificar nombres exactos antes de mapear |
| `lote.lotcodmzn` | `MANZCODIGO` | Alias de relación distintos según formato |
| `cons.concodlote` | `LOTECODIGO` | Código de construcción no se presume único en datos |
| `pdom` | Placa domiciliaria | Direcciones de referencia |
| `predio` | Sin equivalente individual verificado en las capas REST revisadas | Tabla alfanumérica con CHIP, dirección y áreas; filas no inspeccionadas |
| `avcat*`, `vint*`, `valref` | Indicadores económicos agregados | No son avalúos individuales de cada predio |

La ruta futura sería: descargar respaldo íntegro, comprobar archivo y compatibilidad, inspeccionar índice/dependencias, preparar **base separada de origen**, habilitar extensiones necesarias compatibles, restaurar con la opción adecuada de pgAdmin/pg_restore y extraer La Merced hacia el proyecto. Configurar roles/propiedad y revisar `adminpack`/`postgis` sin restaurar indiscriminadamente componentes no necesarios. No usar opciones de limpieza sobre una base existente con datos ajenos.

[Restore Dialog de pgAdmin](https://www.pgadmin.org/docs/pgadmin4/9.19/restore_dialog.html) usa pg_restore para archivos compatibles; no se debe pegar el contenido binario en Query Tool ni tratarlo como un `.sql` de texto. [pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html) permite listar/seleccionar objetos, pero seleccionar tablas no filtra sus filas por barrio: puede requerirse restauración previa y extracción posterior. Es una razón adicional para preferir REST en la cartografía de este proyecto.

**Limitación detectada:** el catálogo anuncia referencia «EPSG 102771», mientras el respaldo declara `geometry(MultiPolygon,102233)`. La definición real del SRID debe comprobarse en `spatial_ref_sys` y en la documentación del formato antes de reproyectar. No se ha leído aquí su contenido de datos ni validado una restauración. La ruta REST evita depender de esa discrepancia al solicitar y comprobar salida 4326, pero no elimina la obligación de validar CRS al importar.

La cabecera parcial (`backup_cabecera_parcial.bin`, conservada únicamente en el espacio de investigación del autor) es solo evidencia de inspección y **no se debe restaurar**. [Índice](evidencias/backup_indice.txt) y [definiciones de origen](evidencias/backup_definiciones_origen.txt) son documentación leída del archivo; no son el esquema académico implementado.

## 4. Qué necesita Geometry Viewer

PostgreSQL almacena los datos, PostGIS aporta tipos y funciones espaciales y pgAdmin administra/consulta la base y muestra las geometrías. El visor no transforma automáticamente una tabla de texto o una imagen en un mapa catastral.

Según [View/Edit Data de pgAdmin 9.19](https://www.pgadmin.org/docs/pgadmin4/9.19/editgrid.html), el visor admite geometrías 2D/3DM EWKB, incluidos polígonos y multipolígonos. La consulta debe devolver una **columna geométrica** reconocible; también podrá devolver código, nombre, tipo de objeto y otros atributos. Los objetos pueden inspeccionarse en el mapa.

Para el proyecto se planifican vistas/consultas cartográficas con sector, manzanas, lotes y construcciones. Podrán mostrarse por capa y, si conviene, mediante un resultado combinado con geometrías y columnas compatibles. No se exige construir un visor web para satisfacer este nuevo requisito. Los conteos de manzanas, lotes y registros de construcción se obtendrán por consultas y se documentará su cobertura; Geometry Viewer no calcula por sí solo el censo de barrio ni distingue edificios de huellas.

Para tener fondo OpenStreetMap, la documentación indica SRID 4326; geometrías en otros SRID pueden verse sin ese fondo. No mezclar SRID en la misma columna/resultados. El acceso a teselas requiere red; que falle el fondo no convierte geometrías válidas en ausentes. Se debe comprobar el comportamiento en la versión instalada, todavía pendiente. Los límites documentados del visor son 100.000 geometrías y 20 MB; se usarán subconjuntos adecuados y se verificará el tamaño real.

El requisito obligatorio añadido se aceptará en 03/06 con evidencia real: PostGIS operativo, geometrías importadas, vista en pgAdmin centrada en el sector, identificación de objetos y conteos conciliados con la extracción. Una imagen generada fuera de pgAdmin no sustituirá esa evidencia.

## 5. Coordenadas, área y observaciones de la captura

La captura proporcionada muestra Geometry Viewer y expresiones sobre `SHAPE_Area`, pisos y altura. Se conserva como [referencia del usuario](evidencias/referencia_usuario_pgadmin.png). No demuestra que nuestra base ya exista ni que esas expresiones sean correctas para nuestras fuentes.

- **CRS:** conservar CRS conocido del origen. Para cambiar coordenadas se utiliza una transformación real; `ST_SetSRID` etiqueta el sistema, no reproyecta. Véase [ST_Transform](https://postgis.net/docs/ST_Transform.html).
- **Área:** `ST_Area` sobre geometría usa unidades del CRS; con longitud/latitud no entrega m² directamente. Para m² se evaluará un CRS proyectado pertinente o el cálculo geodésico sobre geography compatible. Véase [ST_Area](https://postgis.net/docs/ST_Area.html).
- **No adoptar multiplicadores fijos:** multiplicar `SHAPE_Area` por una constante, como aparece en la captura, no acredita una conversión correcta de grados cuadrados a m².
- **Semántica:** huella de un polígono, área construida registrada y estimación huella×pisos son magnitudes distintas. La estimación no se publicará como área oficial.
- **Calidad:** alturas negativas y pisos cero se registran como incidencias; no se fuerzan a valores físicos inventados. El visor 2D no requiere construir modelos volumétricos ni reproducir consultas de clase que no forman parte de las ocho obligatorias.

## 6. Trabajo posterior y pruebas de aceptación

**Fase 02:** definir lote/predio/construcción y su correspondencia; claves internas y de fuente; geometría, CRS, procedencia y separación de muestras; coherencia con 3FN. **Fase 03:** implementar PostGIS, obtener la extracción final, importar, validar geometrías/SRID/referencias y demostrar Geometry Viewer. **Fase 04:** ocho consultas originales más consultas cartográficas mínimas de comprobación, sin sustituir ninguna. **Fase 06:** verificar reproducción del mapa y sus conteos en el entorno de demostración. **Fase 07:** incluir instrucciones, atribución y capturas reales de la solución.

El esquema no se crea en fase 01. No se descargó toda Bogotá, no se restauró un respaldo, no se calcularon áreas oficiales ni se ejecutó Geometry Viewer. Queda una ruta sustentada y dos alternativas, con impedimentos concretos documentados.
