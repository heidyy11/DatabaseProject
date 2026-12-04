# Diccionario de datos

Diccionario originado en fase 02, 2026-11-29, consolidado el 2026-12-02. Fuente estructural: [modelo_datos.json](modelo_datos.json). Contrasta diez tablas y 56 columnas implementadas en fase 03 y validadas en local y Neon.

PK: primaria; UK: alternativa única; FK: foránea. UK* participa en una clave compuesta, no es único aisladamente. Todos los componentes PK/UK son NOT NULL. La justificación de reglas está en [REGLAS_NEGOCIO.md](REGLAS_NEGOCIO.md) y de normalización en [NORMALIZACION.md](NORMALIZACION.md).

Los tipos corresponden al esquema PostgreSQL/PostGIS implementado en fase 03. Identidades positivas, texto normalizado sin vacíos, números finitos y referencias RESTRICT son reglas de diseño. Las comprobaciones entre tablas se implementaron según el catálogo de reglas; no se atribuyen a CHECK de fila.

## predial.fuente_informacion

Recurso/versionado de origen o procedimiento sintético reproducible. Una nueva captura o cambio de método crea otra fuente; no se reescribe la procedencia usada.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `fuente_id` | `bigint` | No | PK | Identificador interno de la fuente/captura. | Identidad positiva |
| `codigo` | `varchar(60)` | No | UK | Identificador interno único y estable de la fuente/captura. | Texto no vacío, canónico en mayúsculas |
| `nombre` | `varchar(180)` | No | - | Nombre descriptivo del recurso o generador. | Texto no vacío |
| `entidad_responsable` | `varchar(180)` | No | - | Institución productora o responsable académico del generador. | Texto no vacío; nunca nombres de propietarios |
| `url` | `text` | Sí | - | URL pública del recurso cuando existe; puede faltar en generador local. | HTTP/HTTPS si no nula; obligatoria para naturaleza OFICIAL |
| `fecha_consulta` | `date` | No | - | Fecha local documentada de consulta o preparación de la fuente. | Fecha conocida; no se usa como vigencia económica |
| `fecha_datos` | `date` | Sí | - | Fecha del dato declarada por el productor, si puede establecerse. | NULL cuando no está informada; no inventar |
| `version_datos` | `varchar(100)` | No | - | Versión, fecha de captura o versión del procedimiento que fija la procedencia. | Texto no vacío |
| `naturaleza` | `varchar(9)` | No | - | Clasificación del origen; se consulta por FK y no se copia en cada registro. | OFICIAL o SINTETICA |
| `licencia_codigo` | `varchar(40)` | No | - | Código del aviso de uso publicado o estado PENDIENTE para discrepancia. | Texto no vacío; no suponer licencia por dominio web |
| `condiciones_uso` | `text` | No | - | Aviso específico, atribución, limitaciones y discrepancias del recurso. | Texto documental no vacío; sin inferir apoyo del productor |
| `metodo_obtencion` | `text` | No | - | Filtro/transformación y referencia al manifiesto, o método/semilla/versionado del generador. | Texto no vacío; suficiente para reproducibilidad con archivos asociados |

Claves candidatas: (fuente_id); (codigo).


## predial.barrio

Unidad territorial operativa del proyecto, identificada por sector catastral; geometría oficial de contexto.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `barrio_id` | `bigint` | No | PK | Identificador interno del barrio operativo. | Identidad positiva |
| `codigo_sector` | `varchar(6)` | No | UK | SCACODIGO de la fuente; conserva ceros iniciales. | Exactamente seis dígitos; 008103 para esta entrega |
| `nombre` | `varchar(100)` | No | - | Nombre del sector/barrio según fuente. | Texto no vacío; no único por sí solo |
| `geom` | `geometry(MultiPolygon,4326)` | No | - | Polígono o multipolígono oficial convertido sin alterar el ámbito. | 2D, SRID 4326, no vacío, válido |
| `fuente_id` | `bigint` | No | FK | Fuente/versionado de la geometría y atributos de este registro. | FK a fuente de naturaleza OFICIAL |

Claves candidatas: (barrio_id); (codigo_sector).

- REL-09: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## predial.manzana

Manzana oficial dentro del barrio; compartida como contexto territorial por cartografía y predios académicos.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `manzana_id` | `bigint` | No | PK | Identificador interno de la manzana. | Identidad positiva |
| `barrio_id` | `bigint` | No | FK | Barrio/sector al que pertenece. | FK obligatoria; no duplicar nombre del barrio |
| `codigo_manzana` | `varchar(9)` | No | UK | MANCODIGO de nueve caracteres. | Nueve dígitos y correspondencia con el sector relacionado |
| `geom` | `geometry(MultiPolygon,4326)` | No | - | Geometría oficial de la manzana. | 2D, SRID 4326, no vacía, válida |
| `fuente_id` | `bigint` | No | FK | Fuente/versionado de la manzana. | FK a fuente OFICIAL |

Claves candidatas: (manzana_id); (codigo_manzana).

- REL-01: (barrio_id) → predial.barrio(barrio_id); cada hija tiene exactamente un padre.
- REL-10: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## cartografia.lote

Lote oficial de referencia cartográfica. No equivale a un predio académico ni recibe avalúos sintéticos.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `lote_id` | `bigint` | No | PK | Identificador interno del lote oficial. | Identidad positiva |
| `manzana_id` | `bigint` | No | FK | Manzana a la que remite MANZCODIGO. | FK obligatoria; validar código de origen |
| `codigo_lote` | `varchar(12)` | No | UK | LOTCODIGO oficial. | Doce dígitos; conserva ceros y corresponde a su manzana |
| `geom` | `geometry(MultiPolygon,4326)` | No | - | Geometría oficial del lote. | 2D, SRID 4326, no vacía, válida |
| `fuente_id` | `bigint` | No | FK | Fuente/versionado del lote. | FK a fuente OFICIAL |

Claves candidatas: (lote_id); (codigo_lote).

- REL-02: (manzana_id) → predial.manzana(manzana_id); cada hija tiene exactamente un padre.
- REL-11: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## cartografia.construccion_cartografica

Agrupación por código de construcción de la fuente y su lote. El nombre no certifica un edificio físico único. Se obtiene de huellas de la instantánea seleccionada.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `codigo_construccion_origen` | `varchar(25)` | No | PK | Código CONCODIGO compartido por una o más huellas de origen. | Veinticinco dígitos; clave del grupo, no de cada geometría |
| `lote_id` | `bigint` | No | FK | Único lote que corresponde al código de construcción en el ámbito seleccionado. | FK obligatoria; si un código remite a varios lotes, detener carga y revisar regla |

Claves candidatas: (codigo_construccion_origen).

- REL-03: (lote_id) → cartografia.lote(lote_id); cada hija tiene exactamente un padre.

## cartografia.huella_construccion

Una fila geométrica del servicio de construcción, sin fusionar filas por código. Procedencia inequívoca por fuente y OBJECTID.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `huella_id` | `bigint` | No | PK | Identificador interno de la fila geométrica. | Identidad positiva |
| `codigo_construccion_origen` | `varchar(25)` | No | FK | Grupo de código oficial al que corresponde la huella. | FK obligatoria a construccion_cartografica |
| `fuente_id` | `bigint` | No | FK, UK* | Captura del servicio que aporta la fila. | FK a fuente OFICIAL |
| `objectid_origen` | `bigint` | No | UK* | OBJECTID de esa captura; no identidad universal entre versiones. | Entero positivo; único junto con fuente_id |
| `pisos_origen` | `smallint` | Sí | - | Valor reportado por la fuente; se preserva sin inferir significado físico de valores especiales. | Entero original o NULL; cero/negativos no se convierten en área válida |
| `altura_origen` | `double precision` | Sí | - | Valor de altura reportado; unidad y valores especiales no resueltos. | Valor finito o NULL; conservar negativos como dato de origen, no como altura física válida |
| `geom` | `geometry(MultiPolygon,4326)` | No | - | Polígono/multipolígono de esta fila de origen. | 2D, SRID 4326, no vacío, válido |

Claves candidatas: (huella_id); (fuente_id, objectid_origen).

- REL-04: (codigo_construccion_origen) → cartografia.construccion_cartografica(codigo_construccion_origen); cada hija tiene exactamente un padre.
- REL-12: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## predial.uso

Catálogo controlado por el proyecto para la muestra académica; no se presenta como código oficial de uso catastral.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `uso_id` | `smallint` | No | PK | Identificador del uso académico. | Identidad positiva |
| `codigo` | `varchar(30)` | No | UK | Código interno canónico del uso. | Mayúsculas, letras y guion bajo; texto no vacío |
| `nombre` | `varchar(80)` | No | UK | Nombre legible del uso para formularios y filtros. | Texto no vacío, único en el catálogo; no duplicado en construcción |

Claves candidatas: (uso_id); (codigo); (nombre).


## predial.predio

Predio sintético de muestra dentro de una manzana real de contexto; no identifica un inmueble real ni enlaza a lote oficial.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `predio_id` | `bigint` | No | PK | Identificador interno del predio académico. | Identidad positiva |
| `codigo_predio` | `varchar(32)` | No | UK | Código académico explícito para registro y búsqueda. | Patrón ACAD-P- seguido de al menos cuatro dígitos; no CHIP/código oficial |
| `direccion` | `varchar(160)` | No | - | Dirección ficticia rotulada para uso académico. | Texto no vacío con prefijo DIRECCIÓN ACADÉMICA; no único ni copiado de inmueble real |
| `manzana_id` | `bigint` | No | FK | Contexto territorial del predio académico. | FK obligatoria; no implica ubicación predial oficial ni lote real |
| `area_terreno_m2` | `numeric(12,2)` | No | - | Área de terreno académica en metros cuadrados. | Valor finito y estrictamente positivo |
| `fuente_id` | `bigint` | No | FK | Procedimiento sintético que produjo el registro. | FK a fuente SINTETICA |

Claves candidatas: (predio_id); (codigo_predio).

- REL-05: (manzana_id) → predial.manzana(manzana_id); cada hija tiene exactamente un padre.
- REL-13: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## predial.construccion

Construcción sintética ligada a un solo predio académico para cumplir el taller. No se confunde con huella oficial.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `construccion_id` | `bigint` | No | PK | Identificador interno de construcción académica. | Identidad positiva |
| `codigo_construccion` | `varchar(32)` | No | UK | Código académico único de construcción. | Patrón ACAD-C- seguido de al menos cuatro dígitos |
| `predio_id` | `bigint` | No | FK | Predio académico al que pertenece. | FK obligatoria |
| `uso_id` | `smallint` | No | FK | Uso de catálogo académico. | FK obligatoria |
| `area_construida_m2` | `numeric(12,2)` | No | - | Área construida académica del registro, no huella oficial por pisos. | Valor finito y estrictamente positivo; puede exceder área de terreno por varios pisos |
| `fuente_id` | `bigint` | No | FK | Procedimiento que generó la construcción. | FK a fuente SINTETICA |

Claves candidatas: (construccion_id); (codigo_construccion).

- REL-06: (predio_id) → predial.predio(predio_id); cada hija tiene exactamente un padre.
- REL-08: (uso_id) → predial.uso(uso_id); cada hija tiene exactamente un padre.
- REL-14: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## predial.avaluo_predial

Valor sintético total en COP de un predio académico para una vigencia anual; un valor seleccionado por predio/año, con fuente propia.

| Atributo | Tipo implementado | Nulo | Claves | Definición | Dominio/regla |
| --- | --- | --- | --- | --- | --- |
| `avaluo_id` | `bigint` | No | PK | Identificador interno del avalúo académico. | Identidad positiva |
| `predio_id` | `bigint` | No | FK, UK* | Predio académico valorado. | FK obligatoria; nunca lote o predio real de referencia |
| `vigencia` | `smallint` | No | UK* | Año al que corresponde el valor, no fecha de consulta. | Entero de 1900 a 9999; una vigencia común 2026 para muestra inicial |
| `valor_cop` | `numeric(16,2)` | No | - | Valor total académico en pesos colombianos, no mediana ni valor por m². | Valor finito y estrictamente positivo |
| `fuente_id` | `bigint` | No | FK | Fuente SINTETICA que documenta método del valor. | FK obligatoria; no atribuir el valor a fuente OFICIAL |

Claves candidatas: (avaluo_id); (predio_id, vigencia).

- REL-07: (predio_id) → predial.predio(predio_id); cada hija tiene exactamente un padre.
- REL-15: (fuente_id) → predial.fuente_informacion(fuente_id); cada hija tiene exactamente un padre.

## Magnitudes y límites

Las áreas académicas usan m² y los avalúos COP; vigencia es año. Las geometrías son MultiPolygon 2D/SRID 4326. `altura_origen` conserva el valor informado sin asumir metros; `pisos_origen` no produce por sí solo área construida. Ningún área oficial se almacena multiplicando grados cuadrados por una constante. Los valores sintéticos se distinguen por tabla, códigos y fuente SINTETICA; no se repite una etiqueta derivable en cada fila.

El contexto Santa Fe/Bogotá/Colombia está documentado a nivel del proyecto; no se duplica en cada fila ni se introduce una jerarquía administrativa adicional que el alcance no requiere.
