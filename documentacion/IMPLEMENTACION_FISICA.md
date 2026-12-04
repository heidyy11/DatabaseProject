# Implementación física y aceptación de datos

2026-12-01. Diseño aprobado de fase 02 materializado sin cambiar entidades, atributos ni relaciones. Fuente estructural: [modelo_datos.json](modelo_datos.json); conserva diez tablas, 56 columnas, quince FKs y veinte claves candidatas (diez PK y diez UNIQUE).

## Esquema y reglas

[01_esquema.sql](../base_datos/ddl/01_esquema.sql) habilita PostGIS y crea `predial`/`cartografia`, tipos, identidades, PK/UK/FK, NOT NULL y CHECK. Los dominios impiden cadenas vacías/sin normalizar, códigos mal formados, áreas/importes no positivos o no finitos y años fuera de 1900–9999. Geometrías `geometry(MultiPolygon,4326)` 2D, no vacías y válidas. Las FKs usan `RESTRICT`: no se borran ni cambian claves de padres referenciados en cascada.

[02_integridad.sql](../base_datos/ddl/02_integridad.sql) contiene cuatro funciones y veinte disparadores: siete guardias de naturaleza de fuente, una de fuente inmutable, tres de pertenencia por prefijos y nueve de claves estables. Las reglas que consultan otra tabla se implementan mediante disparadores/FK, no CHECK con subconsultas. Una fuente se conserva inmutable desde su creación; una corrección/versionado requiere una nueva fila documentada. La FK protege su existencia y la inmutabilidad evita que una actualización concurrente convierta una fuente oficial en sintética o viceversa.

Hay **37 índices**: veinte asociados a PK/UK, trece B-tree para FKs sin prefijo ya cubierto y cuatro GiST para las geometrías. Se evita duplicar índices de claves que ya cubren una FK. GiST prepara acceso espacial al ámbito sin añadir tecnologías. No se afirma que estos volúmenes pequeños requieran optimizaciones avanzadas.

[03_vistas_cartograficas.sql](../base_datos/ddl/03_vistas_cartograficas.sql) crea dos vistas de lectura: objetos con geometría e identificador inequívoco, y conteos por grano. No almacena agregados monetarios ni sustituye las ocho consultas de fase 04.

## Extracción y correspondencia de campos

Se extrajo nuevamente el ámbito completo el **2026-12-01**, captura **2b778c23ac1a**, desde servicios REST UAECD. Los filtros, URLs exactas, consulta UTC, licencia declarada, fechas de datos/metadatos, respuestas originales y SHA-256 están en [MANIFIESTO oficial](../datos/oficiales/MANIFIESTO.json). Las capas declararon fecha de datos 2026-10-25; no se confunde con fecha de descarga. Conteos antes/después y OBJECTID únicos comprobaron completitud de la extracción, aunque el servicio remoto no ofrece una transacción común entre capas.

| Origen REST | Destino | Regla aplicada |
| --- | --- | --- |
| Sector: SCACODIGO / SCANOMBRE | predial.barrio | Una fila 008103 LA MERCED |
| Manzana: MANCODIGO / SECCODIGO | predial.manzana | FK a sector y prefijo de seis dígitos |
| Lote: LOTCODIGO / MANZCODIGO | cartografia.lote | FK a manzana y prefijo de nueve dígitos |
| Construcción: CONCODIGO / LOTECODIGO | cartografia.construccion_cartografica | Un grupo por código; comprobar código→un solo lote |
| Cada fila de construcción: OBJECTID / CONCODIGO / CONNPISOS / CONALTURA | cartografia.huella_construccion | Conservar cada fila por fuente/OBJECTID y enlace al grupo |
| geometry Polygon/MultiPolygon | geom de barrio/manzana/lote/huella | Salida REST 4326 comprobada; ST_GeomFromGeoJSON + ST_Multi, sin mover vértices |

No se restauró el respaldo de terceros ni se reinterpretó su SRID. No se necesitó QGIS. Los atributos de pisos/altura de origen se preservaron, incluidos negativos/cero permitidos por el diseño; no se certifican como altura útil ni se usan para calcular áreas o avalúos.

## Conjunto persistido

| Población | Filas | Naturaleza |
| --- | ---: | --- |
| Barrio/sector | 1 | Oficial |
| Manzanas | 9 | Oficial |
| Lotes | 125 | Oficial |
| Grupos de código de construcción | 123 | Derivación de códigos oficiales; no conteo de edificios físicos |
| Huellas geométricas | 516 | Oficial; no fusionadas |
| Predios | 15 | Sintéticos, cinco en cada una de tres manzanas |
| Construcciones académicas | 8 | Sintéticas, vinculadas a predios académicos |
| Avalúos 2026 | 15 | Sintéticos, COP, uno por predio/año y fuente |
| Usos | 4 | Catálogo académico |
| Fuentes | 6 | Cuatro capturas oficiales y dos procedimientos sintéticos |

Los predios carecen de vínculo a lote/huella real y de geometría ficticiamente oficial. Sus códigos `ACAD-P-*`, construcciones `ACAD-C-*` y direcciones `DIRECCIÓN ACADÉMICA ... (FICTICIA)` son inequívocos. El procedimiento manual futuro tiene fuente distinta del generador de muestra. El [README de datos](../datos/README.md) explica semilla, fórmula arbitraria y límites.

## Transacciones y verificación

El [instalador](../base_datos/instalar.py) aplica todo en una transacción REPEATABLE READ con bloqueo asesor del proyecto. Los SQL también contienen transacciones para ejecución independiente y la carga exige las diez tablas vacías. La reejecución gestionada compara huellas de archivos, contenido, columnas, restricciones, índices, funciones, disparadores y vistas. Cualquier diferencia detiene el proceso sin sobrescribir. La política está pensada para la instalación inicial, no como migrador ni restauración destructiva.

Las [pruebas reales](../pruebas/validar_fase_03.py) produjeron **45 aprobadas, cero fallidas**: estructura/datos, mínimos, fuentes, prefijos, duplicados, RESTRICT, límites/NaN/infinito/NULL, unicidad por vigencia, predio sin hijos, geometrías incorrectas y reejecución. Sus escrituras se revirtieron y las firmas finales coincidieron. Otra conexión recuperó los quince predios. Las secuencias pueden dejar huecos tras pruebas revertidas; no se exige continuidad de identificadores.

Se ejecutó la consulta de 651 filas en pgAdmin y se observó Geometry Viewer con el ámbito completo. [Captura original](../evidencias/cartografia/01_mapa_pgadmin.jpg) y [registro de observación](../evidencias/cartografia/VALIDACION_GEOMETRY_VIEWER.json). El mapa base del visor es contextual; las cuatro capas vectoriales sí provienen de PostgreSQL.

## Diagnóstico de bordes y condiciones abiertas

Las **651 geometrías son válidas**, 2D, no vacías y 4326. La cobertura exacta entre capas es otra propiedad: `ST_CoveredBy` detectó treinta lotes con alguna fracción fuera de su manzana (máximo **0,0007583 m²**, suma **0,0068208 m²**) y cinco huellas fuera de su lote (máximo **12,1503 m²**, suma **40,0303 m²**). El [detalle](../evidencias/fase_03/BORDES_TOPOLOGICOS.json) contiene códigos/identificadores y áreas de diferencia calculadas con geography. Estas cifras son derivadas, no áreas catastrales oficiales ni prueba de su causa. Precisión y configuración de las capas pueden influir; no se certifica que los cinco casos sean voladizos.

Se preservaron los originales sin recortar, reparar o eliminar esas filas. La aceptación exige geometrías válidas y vínculos de código válidos; no se había impuesto cobertura geométrica estricta entre todas las capas. El diagnóstico no contradice las FKs ni se oculta como una reparación exitosa.

Permanece A-14: catálogo de manzana CC BY 4.0 frente a página temática IDECA CC BY-SA 4.0, registrada en 01 y en fuente/manifiesto de 03. Se conserva `licencia_codigo=PENDIENTE` para esa fuente; resolver antes de redistribuir/publicar derivados. No se publicaron datos, aplicación ni servicios.
