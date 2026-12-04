# Modelo relacional

Modelo originado en fase 02, 2026-11-29, implementado en fase 03 y consolidado el 2026-12-02. Fuente estructural: [modelo_datos.json](modelo_datos.json).

## Organización y alcance

Dos esquemas lógicos dentro de una única base PostgreSQL: `predial` contiene la solución académica, fuentes y contexto compartido; `cartografia` contiene referencias oficiales de lotes/códigos/huellas. No son bases separadas ni microservicios. Los nombres siguientes coinciden con el SQL de creación implementado en fase 03.

El modelo tiene diez relaciones, conserva las seis tablas mínimas del profesor y añade lote, uso, agrupación cartográfica y huella por justificación del dominio/3FN. Los predios académicos no apuntan a lotes reales. No se guardan indicadores económicos agregados en esta versión.

## predial.fuente_informacion

`predial.fuente_informacion(fuente_id, codigo, nombre, entidad_responsable, url, fecha_consulta, fecha_datos, version_datos, naturaleza, licencia_codigo, condiciones_uso, metodo_obtencion)`

Recurso/versionado de origen o procedimiento sintético reproducible. Una nueva captura o cambio de método crea otra fuente; no se reescribe la procedencia usada.

- PK: fuente_id.
- UNIQUE y clave candidata alternativa: (codigo).

## predial.barrio

`predial.barrio(barrio_id, codigo_sector, nombre, geom, fuente_id)`

Unidad territorial operativa del proyecto, identificada por sector catastral; geometría oficial de contexto.

- PK: barrio_id.
- UNIQUE y clave candidata alternativa: (codigo_sector).
- FK REL-09: (fuente_id) → predial.fuente_informacion(fuente_id).

## predial.manzana

`predial.manzana(manzana_id, barrio_id, codigo_manzana, geom, fuente_id)`

Manzana oficial dentro del barrio; compartida como contexto territorial por cartografía y predios académicos.

- PK: manzana_id.
- UNIQUE y clave candidata alternativa: (codigo_manzana).
- FK REL-01: (barrio_id) → predial.barrio(barrio_id).
- FK REL-10: (fuente_id) → predial.fuente_informacion(fuente_id).

## cartografia.lote

`cartografia.lote(lote_id, manzana_id, codigo_lote, geom, fuente_id)`

Lote oficial de referencia cartográfica. No equivale a un predio académico ni recibe avalúos sintéticos.

- PK: lote_id.
- UNIQUE y clave candidata alternativa: (codigo_lote).
- FK REL-02: (manzana_id) → predial.manzana(manzana_id).
- FK REL-11: (fuente_id) → predial.fuente_informacion(fuente_id).

## cartografia.construccion_cartografica

`cartografia.construccion_cartografica(codigo_construccion_origen, lote_id)`

Agrupación por código de construcción de la fuente y su lote. El nombre no certifica un edificio físico único. Se obtiene de huellas de la instantánea seleccionada.

- PK: codigo_construccion_origen.
- FK REL-03: (lote_id) → cartografia.lote(lote_id).

## cartografia.huella_construccion

`cartografia.huella_construccion(huella_id, codigo_construccion_origen, fuente_id, objectid_origen, pisos_origen, altura_origen, geom)`

Una fila geométrica del servicio de construcción, sin fusionar filas por código. Procedencia inequívoca por fuente y OBJECTID.

- PK: huella_id.
- UNIQUE y clave candidata alternativa: (fuente_id, objectid_origen).
- FK REL-04: (codigo_construccion_origen) → cartografia.construccion_cartografica(codigo_construccion_origen).
- FK REL-12: (fuente_id) → predial.fuente_informacion(fuente_id).

## predial.uso

`predial.uso(uso_id, codigo, nombre)`

Catálogo controlado por el proyecto para la muestra académica; no se presenta como código oficial de uso catastral.

- PK: uso_id.
- UNIQUE y clave candidata alternativa: (codigo).
- UNIQUE y clave candidata alternativa: (nombre).

## predial.predio

`predial.predio(predio_id, codigo_predio, direccion, manzana_id, area_terreno_m2, fuente_id)`

Predio sintético de muestra dentro de una manzana real de contexto; no identifica un inmueble real ni enlaza a lote oficial.

- PK: predio_id.
- UNIQUE y clave candidata alternativa: (codigo_predio).
- FK REL-05: (manzana_id) → predial.manzana(manzana_id).
- FK REL-13: (fuente_id) → predial.fuente_informacion(fuente_id).

## predial.construccion

`predial.construccion(construccion_id, codigo_construccion, predio_id, uso_id, area_construida_m2, fuente_id)`

Construcción sintética ligada a un solo predio académico para cumplir el taller. No se confunde con huella oficial.

- PK: construccion_id.
- UNIQUE y clave candidata alternativa: (codigo_construccion).
- FK REL-06: (predio_id) → predial.predio(predio_id).
- FK REL-08: (uso_id) → predial.uso(uso_id).
- FK REL-14: (fuente_id) → predial.fuente_informacion(fuente_id).

## predial.avaluo_predial

`predial.avaluo_predial(avaluo_id, predio_id, vigencia, valor_cop, fuente_id)`

Valor sintético total en COP de un predio académico para una vigencia anual; un valor seleccionado por predio/año, con fuente propia.

- PK: avaluo_id.
- UNIQUE y clave candidata alternativa: (predio_id, vigencia).
- FK REL-07: (predio_id) → predial.predio(predio_id).
- FK REL-15: (fuente_id) → predial.fuente_informacion(fuente_id).

## Cardinalidades y opcionalidad

En cada fila siguiente un padre admite **0..N hijas** y cada hija exige **exactamente 1 padre**. No hay FK nullable. La ausencia de hijas es válida durante registro/carga; los mínimos y cobertura de entrega se verifican sobre la muestra completa, no con CHECK global de conteos.

| ID | Padre | Hija | Rol | Procedencia exigida |
| --- | --- | --- | --- | --- |
| REL-01 | `predial.barrio` | `predial.manzana` | contiene | No aplica clasificación de fuente en esta FK |
| REL-02 | `predial.manzana` | `cartografia.lote` | agrupa_lotes | No aplica clasificación de fuente en esta FK |
| REL-03 | `cartografia.lote` | `cartografia.construccion_cartografica` | referencia_codigos | No aplica clasificación de fuente en esta FK |
| REL-04 | `cartografia.construccion_cartografica` | `cartografia.huella_construccion` | agrupa_huellas | No aplica clasificación de fuente en esta FK |
| REL-05 | `predial.manzana` | `predial.predio` | contexto_territorial | No aplica clasificación de fuente en esta FK |
| REL-06 | `predial.predio` | `predial.construccion` | tiene_construcciones | No aplica clasificación de fuente en esta FK |
| REL-07 | `predial.predio` | `predial.avaluo_predial` | tiene_avaluos_anuales | No aplica clasificación de fuente en esta FK |
| REL-08 | `predial.uso` | `predial.construccion` | clasifica | No aplica clasificación de fuente en esta FK |
| REL-09 | `predial.fuente_informacion` | `predial.barrio` | documenta_barrio | OFICIAL |
| REL-10 | `predial.fuente_informacion` | `predial.manzana` | documenta_manzana | OFICIAL |
| REL-11 | `predial.fuente_informacion` | `cartografia.lote` | documenta_lote | OFICIAL |
| REL-12 | `predial.fuente_informacion` | `cartografia.huella_construccion` | documenta_huella | OFICIAL |
| REL-13 | `predial.fuente_informacion` | `predial.predio` | genera_predio_academico | SINTETICA |
| REL-14 | `predial.fuente_informacion` | `predial.construccion` | genera_construccion_academica | SINTETICA |
| REL-15 | `predial.fuente_informacion` | `predial.avaluo_predial` | genera_avaluo_academico | SINTETICA |

## Restricciones implementadas

- PK/UK/NOT NULL, FK y dominios de fila definidos en el diccionario; FK con borrado y actualización de clave RESTRICT. No hay eliminación en cascada de datos académicos por borrar contexto.
- Fuente OFICIAL para barrio/manzana/lote/huella; SINTETICA para predio/construcción/avalúo. Se implementó validación compartida en disparadores para estos vínculos y protección de naturaleza de fuente referenciada; una FK simple no comprueba esa clasificación.
- Correspondencia de prefijos de códigos con el padre: validación entre tablas en carga y disparador compartido para evitar referencias a padres de otro ámbito. No se guarda código del padre duplicado en la hija cuando ya hay FK interna.
- Las geometrías requieren tipo/SRID, dimensión 2, validez y no vaciedad. Contención/solapes entre capas se revisaron como calidad de carga: no se rechaza automáticamente una fuente por diferencias de borde sin investigar tolerancia.
- Una sola valoración seleccionada por (predio_id, vigencia); fuentes alternativas del mismo año no se acumulan. Para esta versión no se modela multifuente histórica de avalúo individual ni revisiones oficiales.
- Fuente/captura documenta transformación y manifiesto. El modelo no implementa archivo multitemporal de versiones catastrales; se mantiene una instantánea de referencia por entrega, con los originales conservados fuera de las tablas operativas.

## Criterios de índices aplicados en fase 03

PK y UK ya justifican índices de identidad/búsqueda exacta; no duplicarlos. Evaluar B-tree para FKs hijas no cubiertas por índices existentes; el UNIQUE (predio_id,vigencia) cubre su primer componente. Evaluar GiST en las cuatro geometrías para consultas/revisión cartográfica. Búsqueda parcial por dirección con ILIKE sobre quince registros no justifica instalar pg_trgm por defecto. No crear índices sobre cada columna sin necesidad.

## Magnitudes y rutas de consulta

SQL-05 usa área de terreno del predio académico; las áreas geodésicas de lotes oficiales son una magnitud separada y derivada. SQL-06/07 filtran una vigencia explícita y no unen huellas. Predios nuevos pueden no tener construcciones ni avalúo; no se inventa cero para el faltante. Cobertura de avalúos se informa junto a suma/promedio. Véase [COBERTURA_CONSULTAS_FORMULARIOS.md](COBERTURA_CONSULTAS_FORMULARIOS.md).
