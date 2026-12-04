# Reglas del diseño y plan de integridad

Fase 02, 2026-11-29. Refinan RD-01 a RD-18 de investigación. Las reglas siguientes son **diseñadas**; no están implementadas ni probadas en PostgreSQL. Modelo estructural: [modelo_datos.json](modelo_datos.json).

## Catálogo de reglas

| ID | Regla acordada para esta versión | Mecanismo previsto / fase de comprobación |
| --- | --- | --- |
| RN-01 | Un barrio operativo: sector 008103, Santa Fe, Bogotá; nueve manzanas de referencia como objetivo cartográfico, al menos tres para muestra | Carga acotada y validación de cobertura en 03; no CHECK global de filas |
| RN-02 | Códigos de sector/manzana/lote/construcción de origen son texto de 6/9/12/25 dígitos | NOT NULL, longitud/patrón y unicidad solo donde corresponde |
| RN-03 | Toda manzana tiene un barrio; todo lote una manzana; todo código de construcción cartográfica un lote; toda huella un código | FK obligatoria; claves inmutables y RESTRICT |
| RN-04 | Una fila geométrica se identifica por huella_id y alternativamente por (fuente_id,objectid_origen) | PK y UNIQUE compuesto; no UNIQUE sobre CONCODIGO en huella |
| RN-05 | Un código cartográfico determina un lote; puede agrupar varias huellas | PK del grupo y FK huella→grupo; verificar dependencia al importar |
| RN-06 | No se atribuye un avalúo sintético a un inmueble real | Tablas académicas sin FK a lote/huella oficial; códigos académicos, fuente sintética y rotulado en aplicación |
| RN-07 | Fuente OFICIAL para barrio/manzana/lote/huella; SINTETICA para predio/construcción/avalúo | FK más disparador compartido al insertar/cambiar fuente; protección ante cambio de naturaleza referenciada |
| RN-08 | Cada captura/fuente es estable desde su inserción; una nueva versión o corrección crea otra fuente | Naturaleza, clave y metadatos inmutables, con permisos y guardia de actualización en 03; una corrección requiere sustitución documentada de las referencias afectadas, no reescritura silenciosa. Evita que un cambio concurrente de naturaleza invalide vínculos ya comprobados |
| RN-09 | Fuente oficial incluye URL pública y condiciones de uso; fecha de datos puede ser desconocida | CHECK de fila para URL/naturaleza, NOT NULL de metadatos; revisión de uso y manifiesto |
| RN-10 | Código académico de predio empieza ACAD-P- y el de construcción ACAD-C-, seguido de al menos cuatro dígitos | CHECK/patrón y UNIQUE; sin fabricar CHIP oficial |
| RN-11 | Dirección del predio es ficticia y lleva prefijo DIRECCIÓN ACADÉMICA; no es única | Validación de servidor y dominio de texto; sin UNIQUE(direccion); no copiar direcciones de inmuebles reales |
| RN-12 | Cada predio tiene una manzana y fuente sintética; puede carecer de construcciones/avalúos | FKs obligatorias; cardinalidad padre 0..N; prueba de registro sin hijos en 05/06 |
| RN-13 | Cada construcción académica pertenece a un solo predio y un uso | FK obligatoria; no unirla automáticamente con código de construcción oficial |
| RN-14 | Uso es catálogo académico, con código y nombre únicos | PK/UK y texto limpio; no duplicar nombre de uso en construcción ni atribuir clasificación oficial |
| RN-15 | Área de terreno y área construida académicas son finitas y >0 en m² | NUMERIC(12,2), NOT NULL y dominio explícito que rechace NaN/no finitos, no solo comparación >0 |
| RN-16 | No se impone área construida ≤ área de terreno | Son magnitudes distintas; varios pisos pueden producir mayor área construida |
| RN-17 | Avalúo es valor total finito y >0 en COP, para año entre 1900 y 9999 | NUMERIC(16,2), SMALLINT, NOT NULL, CHECK; sin monedas mezcladas ni vigencias de fecha de consulta |
| RN-18 | Máximo un avalúo seleccionado por predio y vigencia, con una fuente | UNIQUE(predio_id,vigencia), fuente no forma parte de esa clave; cambio de fuente del año requiere sustitución explícita, sin doble fila |
| RN-19 | Muestra inicial: quince predios distribuidos en al menos tres manzanas, ocho construcciones y un avalúo 2026 por cada predio de muestra | Verificación del lote de carga en 03; no obliga a que nuevos registros web nazcan con avalúo |
| RN-20 | Ausencia de avalúo no significa cero; agregados usan una sola vigencia e informan cobertura | Diseño SQL-06/07; consultas desde predio con correspondencia opcional por año; no unir construcciones para sumar valores |
| RN-21 | Geometrías oficiales son MultiPolygon 2D, SRID 4326, válidas y no vacías | Typmod PostGIS más restricciones locales; controlar transformación y promoción de Polygon en carga |
| RN-22 | No sustituir SRID por etiqueta ni convertir grados² con una constante | Ruta REST solicita salida 4326; transformación real si otro origen; área geodésica documentada, no área oficial del predio |
| RN-23 | Pisos/altura de origen son atributos de fila, no medidas físicas académicas | Se preservan originales finitos/NULL; negativos/cero se muestran como dato de origen pendiente de interpretación; no originan cálculos académicos |
| RN-24 | Predio→manzana→barrio y código→padre deben ser coherentes | FK, comparación de prefijos y guardia de vínculo padre/código; no duplicar código de padre para resolverlo con redundancia |
| RN-25 | Conteos oficiales y académicos se informan por separado | Vista cartográfica y consultas académicas distintas; no presentar 516 huellas ni 123 grupos como edificios certificados |
| RN-26 | Geometrías/códigos deben conservar población de descarga, sin deduplicación silenciosa | Comparar conteo del servicio, filas, OBJECTID, grupos y manifestación de transferencia; lote completo en 03 |
| RN-27 | No propietarios ni identificadores personales en el esquema ni la muestra | Campos permitidos por diseño; revisión de originales y paquete, sin importar tabla de propietarios |
| RN-28 | No se introducen medianas/indicadores agregados en avalúo_predial | No se cargan tablas de indicadores en esta versión; futura incorporación requeriría estructura distinta y cambio documentado |
| RN-29 | Datos sintéticos y fuentes quedan identificados en resultados, formulario e informe | Unión con fuente + códigos/rotulado académico; no duplicar naturaleza en cada fila para mostrarla |
| RN-30 | La entrega usa una instantánea cartográfica, no un histórico catastral multitemporal | Carga reconoce edición y rechaza mezclar otra silenciosamente; manifiestos y originales preservados fuera del modelo operativo |

## Integridad declarativa y reglas entre tablas

PK/UK/FK/NOT NULL resuelven identidad, referencias y nulabilidad. CHECK resuelve dominios propios de una fila: texto, importes, años y geometría de esa fila. La clasificación de una fuente, el prefijo del código del padre y la protección de una fuente referenciada requieren consultar otras tablas: no se expresarán mediante subconsultas en CHECK. La [documentación de restricciones de PostgreSQL 18](https://www.postgresql.org/docs/18/ddl-constraints.html) explica el alcance de CHECK y recomienda mecanismos adecuados para integridad entre filas/tablas.

Se diseñan dos validaciones compartidas para fase 03: naturaleza de fuente y pertenencia por códigos, más guardia para naturaleza/procedencia ya usadas. No se escribe ahora PL/pgSQL. El mecanismo físico se implementará y probará junto con PK/FK; la aplicación también validará para informar errores, sin sustituir las restricciones de la base.

Las comprobaciones de cobertura mínima, ausencia de grupos sin huella al finalizar el lote y concordancia espacial son controles de aceptación de carga. No es necesario crear un disparador global que impida temporalmente tener cero registros durante instalación. Las diferencias topológicas de borde se investigan y documentan; no se reparan silenciosamente para forzar contención exacta.

## Correspondencia de campos de origen

| Concepto de diseño | REST usado como ruta preferida | Respaldo alternativo / cautela |
| --- | --- | --- |
| Barrio.codigo_sector | SCACODIGO | scat.scacodigo |
| Manzana.codigo_manzana / barrio | MANCODIGO / SECCODIGO | manz; verificar columna exacta antes de importar |
| Lote.codigo_lote / manzana | LOTCODIGO / MANZCODIGO | lote.lotcodigo / lotcodmzn |
| Grupo de construcción / lote | CONCODIGO / LOTECODIGO | cons.concodigo / concodlote |
| Identidad de huella | fuente de captura + OBJECTID | gid de copia no se presume equivalente a OBJECTID REST |
| Pisos/altura de origen | CONNPISOS / CONALTURA | Atributos conservados sin inferir unidades no confirmadas |
| Geometría | SHAPE, solicitada como GeoJSON 4326 | geom con SRID 102233 observado; discrepancia con ficha 102771 pendiente si se usa alternativa |

Las tablas académicas no se rellenan con direcciones/CHIP de `predio` del respaldo. La fuente sintética documentará su procedimiento y semilla en 03; no se crea todavía una muestra. Las fechas de consulta no se transforman en vigencias de avalúo.
