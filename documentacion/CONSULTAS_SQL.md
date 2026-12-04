# Ocho consultas SQL: fichas técnicas y resultados

Fase 04, 2026-12-01. Material técnico de trabajo y futuro anexo; no es el informe académico principal de máximo cinco páginas.

Las ocho consultas se ejecutaron realmente en PostgreSQL sobre la muestra académica de quince predios, ocho construcciones y quince avalúos sintéticos 2026. Sector operativo 008103 LA MERCED, Santa Fe. Las nueve manzanas son contexto oficial; sus conteos de predios se refieren solo a la muestra, no a un inventario real de inmuebles.

**Estado:** diseñadas, implementadas, ejecutadas y validadas en este conjunto. Aplicación e integración quedan para 05/06. No se capturó una ejecución de estas ocho consultas en la GUI de pgAdmin; se ejecutaron sus textos SQL originales y sus variantes parametrizadas en el servidor real mediante psycopg, comprobando igualdad de resultados.

**Reproducción:** [guía de consultas](../consultas/README.md). Fuente única de SQL: archivos `consultas/01` a `08`; esta documentación se regenera leyéndolos, junto con catálogo y evidencia. No editar los bloques SQL duplicados aquí: actualizar el archivo canónico, ejecutar, probar y regenerar.

**Parámetros:** para pgAdmin, editar solo los valores de la CTE `parametros` y ejecutar el archivo completo. Para Python, el ejecutor sustituye solo ese bloque por placeholders tipados y transmite valores por separado, sin interpolarlos en el SQL. Las validaciones de dominio se aplican en el ejecutor; la edición manual debe respetar los dominios indicados. Una vigencia NULL o un rango invertido no es un caso de negocio válido, aunque SQL manual pueda devolver ausencia de filas.

Los promedios se redondean a dos decimales al presentar, después de agregar. JSON conserva decimales como texto exacto; CSV usa `\N` para NULL. NULL representa ausencia; no convertirlo en cero para presentar un avalúo. Los códigos de fuente remiten a `predial.fuente_informacion` y al manifiesto de muestra.

## Entorno y evidencia

Ejecución: `2026-12-01T13:08:26.540694+00:00` (UTC). Transacción `REPEATABLE READ READ ONLY`; sin modificaciones de filas o esquema. Base/usuario: `la_merced` / `merced_admin`. PostgreSQL 18.7 y PostGIS 3.7.0; versiones completas, hash SQL, datos de origen y archivos exportados en [MANIFIESTO](../evidencias/consultas/MANIFIESTO.json).

[Pruebas reales](../evidencias/consultas/PRUEBAS_FASE_04.json): **102 aprobadas, 0 fallidas**. Otra vigencia, cobertura parcial, nuevo predio sin hijos y construcción adicional se probaron en transacciones revertidas. La muestra final permanece intacta; las secuencias pueden consumir valores en pruebas. Las salidas de esos escenarios en el registro son evidencia de ensayos, no nuevos datos persistentes.

| Consulta | Archivo canónico | Filas del ejemplo |
| --- | --- | ---: |
| SQL-01 | [01_predios_barrio.sql](../consultas/01_predios_barrio.sql) | 15 |
| SQL-02 | [02_buscar_predio.sql](../consultas/02_buscar_predio.sql) | 1 |
| SQL-03 | [03_contar_predios_manzana.sql](../consultas/03_contar_predios_manzana.sql) | 9 |
| SQL-04 | [04_construcciones_filtradas.sql](../consultas/04_construcciones_filtradas.sql) | 8 |
| SQL-05 | [05_areas_predios.sql](../consultas/05_areas_predios.sql) | 1 |
| SQL-06 | [06_avaluos_vigencia.sql](../consultas/06_avaluos_vigencia.sql) | 15 |
| SQL-07 | [07_avaluos_manzana.sql](../consultas/07_avaluos_manzana.sql) | 9 |
| SQL-08 | [08_manzanas_umbral.sql](../consultas/08_manzanas_umbral.sql) | 3 |

## SQL-01 — Predios del barrio y sus direcciones

**Objetivo:** Listar los predios académicos pertenecientes al sector elegido, con dirección, manzana, área y procedencia.

**Origen:** PDF oficial, página 2, sección 4, fila 1. **Requisitos:** SQL-01, P-22, P-23, U-11, D-10.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código de seis dígitos del barrio/sector. |

### SQL ejecutable

[Archivo original](../consultas/01_predios_barrio.sql); SHA-256 `15a087e3b16b829472e11863adb6679d5ccd29665ab88e23df1edb16563e3114`.

```sql
-- SQL-01. Predios académicos del barrio y sus direcciones.
-- Editar únicamente los valores de la CTE parametros para uso manual en pgAdmin.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, b.nombre AS barrio, m.codigo_manzana,
       p.predio_id, p.codigo_predio, p.direccion, p.area_terreno_m2,
       f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.fuente_informacion f ON f.fuente_id = p.fuente_id
ORDER BY m.codigo_manzana, p.codigo_predio;
```

### Funcionamiento y aceptación

JOIN recorre barrio → manzana → predio; cada predio tiene una sola manzana y fuente. La ordenación por manzana y código es estable. No intervienen lotes, huellas ni construcciones que multipliquen filas.

**Criterio:** Quince predios distintos y direcciones iguales a la muestra; sector inexistente devuelve cero filas.

### Resultado real del ejemplo

**15 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-01.json) · [CSV completo](../evidencias/consultas/SQL-01.csv).

| codigo_sector | barrio | codigo_manzana | predio_id | codigo_predio | direccion | area_terreno_m2 | codigo_fuente | naturaleza |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 008103 | LA MERCED | 008103001 | 1 | ACAD-P-0001 | DIRECCIÓN ACADÉMICA M001-P01 (FICTICIA) | 301.79 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103001 | 2 | ACAD-P-0002 | DIRECCIÓN ACADÉMICA M001-P02 (FICTICIA) | 322.17 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103001 | 3 | ACAD-P-0003 | DIRECCIÓN ACADÉMICA M001-P03 (FICTICIA) | 280.57 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103001 | 4 | ACAD-P-0004 | DIRECCIÓN ACADÉMICA M001-P04 (FICTICIA) | 278.75 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103001 | 5 | ACAD-P-0005 | DIRECCIÓN ACADÉMICA M001-P05 (FICTICIA) | 239.19 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 6 | ACAD-P-0006 | DIRECCIÓN ACADÉMICA M002-P01 (FICTICIA) | 237.92 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 7 | ACAD-P-0007 | DIRECCIÓN ACADÉMICA M002-P02 (FICTICIA) | 257.54 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 8 | ACAD-P-0008 | DIRECCIÓN ACADÉMICA M002-P03 (FICTICIA) | 278.21 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 9 | ACAD-P-0009 | DIRECCIÓN ACADÉMICA M002-P04 (FICTICIA) | 295.52 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 10 | ACAD-P-0010 | DIRECCIÓN ACADÉMICA M002-P05 (FICTICIA) | 283.89 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 11 | ACAD-P-0011 | DIRECCIÓN ACADÉMICA M003-P01 (FICTICIA) | 289.94 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 12 | ACAD-P-0012 | DIRECCIÓN ACADÉMICA M003-P02 (FICTICIA) | 239.96 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 13 | ACAD-P-0013 | DIRECCIÓN ACADÉMICA M003-P03 (FICTICIA) | 171.31 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 14 | ACAD-P-0014 | DIRECCIÓN ACADÉMICA M003-P04 (FICTICIA) | 159.20 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 15 | ACAD-P-0015 | DIRECCIÓN ACADÉMICA M003-P05 (FICTICIA) | 150.32 | ACAD_GENERADOR_V1_8103 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-01-LITERAL-PARAMETROS`, `SQL-01-MUESTRA-COMPLETA`, `SQL-01-ORDEN-Y-UNICIDAD`, `SQL-01-SECTOR-SIN-DATOS`.

## SQL-02 — Búsqueda por código o dirección

**Objetivo:** Buscar un código exacto o un fragmento literal de dirección dentro del barrio.

**Origen:** PDF oficial, página 2, sección 4, fila 2. **Requisitos:** SQL-02, P-22, P-23, U-11, D-06.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `criterio` | `codigo` | codigo o direccion, criterios excluyentes. |
| `termino` | `ACAD-P-0001` | Texto requerido, de 1 a 180 caracteres tras quitar espacios exteriores. |

### SQL ejecutable

[Archivo original](../consultas/02_buscar_predio.sql); SHA-256 `dda498db42e7513a61a228391ddfa5c47da4b854c57f7bdbcc023beeb63582cc`.

```sql
-- SQL-02. Código exacto canónico o fragmento literal de dirección.
-- criterio: 'codigo' o 'direccion'. Porcentaje y subrayado se buscan literalmente.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           'codigo'::text AS criterio,
           'ACAD-P-0001'::text AS termino
    -- PARAMETROS_FIN
)
SELECT p.predio_id, p.codigo_predio, p.direccion, p.area_terreno_m2,
       m.codigo_manzana, b.codigo_sector, b.nombre AS barrio,
       f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.fuente_informacion f ON f.fuente_id = p.fuente_id
WHERE NULLIF(btrim(q.termino), '') IS NOT NULL
  AND ((q.criterio = 'codigo' AND p.codigo_predio = upper(btrim(q.termino)))
    OR (q.criterio = 'direccion'
        AND strpos(lower(p.direccion), lower(btrim(q.termino))) > 0))
ORDER BY m.codigo_manzana, p.codigo_predio;
```

### Funcionamiento y aceptación

Código: igualdad con upper(btrim(termino)). Dirección: strpos(lower(direccion), lower(btrim(termino))) > 0. La subcadena es literal: %, _ y barra inversa no son comodines. Se conservan las tildes; no se promete búsqueda sin acentos. El ejecutor transmite valores separados del SQL.

**Criterio:** Código canónico/minúsculas y dirección con varias coincidencias correctos; ausencia y cadenas con comillas no amplían resultados; caracteres especiales son literales.

### Resultado real del ejemplo

**1 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-02.json) · [CSV completo](../evidencias/consultas/SQL-02.csv).

| predio_id | codigo_predio | direccion | area_terreno_m2 | codigo_manzana | codigo_sector | barrio | codigo_fuente | naturaleza |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ACAD-P-0001 | DIRECCIÓN ACADÉMICA M001-P01 (FICTICIA) | 301.79 | 008103001 | 008103 | LA MERCED | ACAD_GENERADOR_V1_8103 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-02-LITERAL-PARAMETROS`, `SQL-02-CODIGO`, `SQL-02-CODIGO-CANONICO`, `SQL-02-DIRECCION-MULTIPLE`, `SQL-02-DIRECCION-MAYUSCULAS-TILDES`, `SQL-02-SIN-COINCIDENCIA`, `SQL-02-COMILLAS-CODIGO`, `SQL-02-COMILLAS-DIRECCION`, `SQL-02-PORCENTAJE-LITERAL`, `SQL-02-SUBRAYADO-LITERAL`, `SQL-02-AMBITO`.

## SQL-03 — Cantidad de predios por manzana

**Objetivo:** Contar predios académicos en cada manzana del sector, incluidas las que no tienen muestra.

**Origen:** PDF oficial, página 2, sección 4, fila 3. **Requisitos:** SQL-03, P-22, P-23, U-11, U-27, D-05.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |

### SQL ejecutable

[Archivo original](../consultas/03_contar_predios_manzana.sql); SHA-256 `2b3671ac5e7187239affe2f8d09cb3ba601f9d38cf829b5ea56bc0bc4860ca85`.

```sql
-- SQL-03. Incluye manzanas con cero predios académicos.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, b.nombre AS barrio, m.codigo_manzana,
       COUNT(p.predio_id) AS cantidad_predios,
       'SINTETICA'::text AS naturaleza_predios
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY b.codigo_sector, b.nombre, m.manzana_id, m.codigo_manzana
ORDER BY m.codigo_manzana;
```

### Funcionamiento y aceptación

LEFT JOIN conserva las nueve manzanas. COUNT(p.predio_id) ignora la fila sin correspondencia; COUNT(*) daría incorrectamente uno en manzanas vacías. GROUP BY define el grano de manzana.

**Criterio:** Nueve filas: tres conteos de cinco y seis de cero; suma de conteos igual a quince.

### Resultado real del ejemplo

**9 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-03.json) · [CSV completo](../evidencias/consultas/SQL-03.csv).

| codigo_sector | barrio | codigo_manzana | cantidad_predios | naturaleza_predios |
| --- | --- | --- | --- | --- |
| 008103 | LA MERCED | 008103001 | 5 | SINTETICA |
| 008103 | LA MERCED | 008103002 | 5 | SINTETICA |
| 008103 | LA MERCED | 008103003 | 5 | SINTETICA |
| 008103 | LA MERCED | 008103004 | 0 | SINTETICA |
| 008103 | LA MERCED | 008103005 | 0 | SINTETICA |
| 008103 | LA MERCED | 008103006 | 0 | SINTETICA |
| 008103 | LA MERCED | 008103007 | 0 | SINTETICA |
| 008103 | LA MERCED | 008103008 | 0 | SINTETICA |
| 008103 | LA MERCED | 008103009 | 0 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-03-LITERAL-PARAMETROS`, `SQL-03-CONTEOS-Y-CEROS`, `SQL-03-CONCILIACION`.

## SQL-04 — Construcciones por predio, uso o área

**Objetivo:** Listar construcciones académicas usando filtros independientes o combinados.

**Origen:** PDF oficial, página 2, sección 4, fila 4. **Requisitos:** SQL-04, P-22, P-23, U-11, D-05.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `predio_id` | `NULL` | Identidad interna positiva; NULL desactiva el filtro. Consultar SQL-01/02 para conocerla. |
| `uso_id` | `NULL` | Identidad de uso positiva; NULL desactiva. SQL-04 sin filtros muestra los IDs vigentes. |
| `area_min_m2` | `NULL` | Límite inferior inclusivo en m²; finito y no negativo; NULL desactiva. |
| `area_max_m2` | `NULL` | Límite superior inclusivo en m²; finito y no negativo; mínimo ≤ máximo; NULL desactiva. |

### SQL ejecutable

[Archivo original](../consultas/04_construcciones_filtradas.sql); SHA-256 `f8a9264712dd1284042234d1ef3ed444c75e5649df92845640bf0bd71f99704f`.

```sql
-- SQL-04. Filtros opcionales combinados con AND; límites de área inclusivos, m².
-- NULL desactiva el filtro. predio_id/uso_id son identidades de la base actual.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           NULL::bigint AS predio_id,
           NULL::smallint AS uso_id,
           NULL::numeric AS area_min_m2,
           NULL::numeric AS area_max_m2
    -- PARAMETROS_FIN
)
SELECT c.construccion_id, c.codigo_construccion,
       p.predio_id, p.codigo_predio, p.direccion, m.codigo_manzana,
       u.uso_id, u.codigo AS codigo_uso, u.nombre AS uso,
       c.area_construida_m2, f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.construccion c ON c.predio_id = p.predio_id
JOIN predial.uso u ON u.uso_id = c.uso_id
JOIN predial.fuente_informacion f ON f.fuente_id = c.fuente_id
WHERE (q.predio_id IS NULL OR c.predio_id = q.predio_id)
  AND (q.uso_id IS NULL OR c.uso_id = q.uso_id)
  AND (q.area_min_m2 IS NULL OR c.area_construida_m2 >= q.area_min_m2)
  AND (q.area_max_m2 IS NULL OR c.area_construida_m2 <= q.area_max_m2)
ORDER BY p.codigo_predio, c.codigo_construccion;
```

### Funcionamiento y aceptación

Cada filtro usa parametro IS NULL OR comparación. Los filtros activos se combinan con AND. Las uniones son de construcción académica hacia sus padres, sin vincular huellas oficiales. El rango es cerrado y se mide sobre área construida, no área de terreno.

**Criterio:** Ocho filas sin filtros; predio/uso/límites individualmente, rango cerrado, combinación y ausencia contrastados con la muestra.

### Resultado real del ejemplo

**8 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-04.json) · [CSV completo](../evidencias/consultas/SQL-04.csv).

| construccion_id | codigo_construccion | predio_id | codigo_predio | direccion | codigo_manzana | uso_id | codigo_uso | uso | area_construida_m2 | codigo_fuente | naturaleza |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ACAD-C-0001 | 1 | ACAD-P-0001 | DIRECCIÓN ACADÉMICA M001-P01 (FICTICIA) | 008103001 | 1 | RESIDENCIAL | Residencial | 407.71 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 2 | ACAD-C-0002 | 1 | ACAD-P-0001 | DIRECCIÓN ACADÉMICA M001-P01 (FICTICIA) | 008103001 | 2 | COMERCIAL | Comercial | 83.58 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 3 | ACAD-C-0003 | 2 | ACAD-P-0002 | DIRECCIÓN ACADÉMICA M001-P02 (FICTICIA) | 008103001 | 3 | INSTITUCIONAL | Institucional | 342.70 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 4 | ACAD-C-0004 | 6 | ACAD-P-0006 | DIRECCIÓN ACADÉMICA M002-P01 (FICTICIA) | 008103002 | 4 | MIXTO | Mixto | 275.96 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 5 | ACAD-C-0005 | 7 | ACAD-P-0007 | DIRECCIÓN ACADÉMICA M002-P02 (FICTICIA) | 008103002 | 1 | RESIDENCIAL | Residencial | 415.59 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 6 | ACAD-C-0006 | 11 | ACAD-P-0011 | DIRECCIÓN ACADÉMICA M003-P01 (FICTICIA) | 008103003 | 2 | COMERCIAL | Comercial | 300.72 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 7 | ACAD-C-0007 | 12 | ACAD-P-0012 | DIRECCIÓN ACADÉMICA M003-P02 (FICTICIA) | 008103003 | 3 | INSTITUCIONAL | Institucional | 353.07 | ACAD_GENERADOR_V1_8103 | SINTETICA |
| 8 | ACAD-C-0008 | 15 | ACAD-P-0015 | DIRECCIÓN ACADÉMICA M003-P05 (FICTICIA) | 008103003 | 4 | MIXTO | Mixto | 141.69 | ACAD_GENERADOR_V1_8103 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-04-LITERAL-PARAMETROS`, `SQL-04-MUESTRA-COMPLETA`, `SQL-04-PREDIO`, `SQL-04-USO`, `SQL-04-AREA-MIN-INCLUSIVA`, `SQL-04-AREA-MAX-INCLUSIVA`, `SQL-04-AREA-IGUAL`, `SQL-04-RANGO`, `SQL-04-COMBINADOS-AND`, `SQL-04-COMBINACION-SIN-COINCIDENCIA`, `SQL-04-PREDIO-INEXISTENTE`, `TEMP-CONSTRUCCION-04-NUEVA-FILA`.

## SQL-05 — Área total y promedio de predios

**Objetivo:** Calcular área de terreno total y promedio para el barrio o una manzana, en m².

**Origen:** PDF oficial, página 2, sección 4, fila 5. **Requisitos:** SQL-05, P-22, P-23, U-11, D-08.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `codigo_manzana` | `NULL` | Código de nueve dígitos; NULL toma todo el barrio. |

### SQL ejecutable

[Archivo original](../consultas/05_areas_predios.sql); SHA-256 `8e9290c4d61bd3244883a194987a050a93219b6edd5f679feda9ef4eab4db380`.

```sql
-- SQL-05. Área de terreno de predios académicos, sin unir construcciones.
-- Promedio presentado con dos decimales. Sin predios: cantidad 0 y áreas NULL.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           NULL::text AS codigo_manzana
    -- PARAMETROS_FIN
)
SELECT q.codigo_sector, q.codigo_manzana AS filtro_manzana,
       COUNT(p.predio_id) AS cantidad_predios,
       SUM(p.area_terreno_m2) AS area_total_m2,
       ROUND(AVG(p.area_terreno_m2), 2) AS area_promedio_m2,
       'SINTETICA'::text AS naturaleza_areas
FROM parametros q
LEFT JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
LEFT JOIN predial.manzana m ON m.barrio_id = b.barrio_id
    AND (q.codigo_manzana IS NULL OR m.codigo_manzana = q.codigo_manzana)
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY q.codigo_sector, q.codigo_manzana;
```

### Funcionamiento y aceptación

SUM y AVG agregan una sola vez cada predio. Se elige la alternativa predios permitida por el taller; no son áreas geométricas oficiales de lotes. La CTE es el punto de partida y el agregado siempre devuelve una fila: con ámbito vacío, cantidad cero y total/promedio NULL. Promedio redondeado a dos decimales solo en la presentación final.

**Criterio:** Total/promedio conciliados con Decimal sobre la muestra, por barrio/manzana; predio con dos construcciones contado una sola vez; ámbito vacío conserva NULL.

### Resultado real del ejemplo

**1 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-05.json) · [CSV completo](../evidencias/consultas/SQL-05.csv).

| codigo_sector | filtro_manzana | cantidad_predios | area_total_m2 | area_promedio_m2 | naturaleza_areas |
| --- | --- | --- | --- | --- | --- |
| 008103 | NULL | 15 | 3786.28 | 252.42 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-05-LITERAL-PARAMETROS`, `SQL-05-TOTAL-PROMEDIO`, `SQL-05-MANZANA-008103001`, `SQL-05-MANZANA-008103002`, `SQL-05-MANZANA-008103003`, `SQL-05-MANZANA-VACIA`, `SQL-05-MANZANA-INEXISTENTE`, `SQL-05-SECTOR-INEXISTENTE`, `TEMP-CONSTRUCCION-05-SIN-MULTIPLICAR`.

## SQL-06 — Avalúo de cada predio por vigencia

**Objetivo:** Consultar el valor sintético total COP y su fuente para un año, conservando predios sin avalúo.

**Origen:** PDF oficial, página 2, sección 4, fila 6. **Requisitos:** SQL-06, P-10, P-22, P-23, U-11, U-12, D-01.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `vigencia` | `2026` | Año obligatorio, entero 1900–9999; ejemplo explícito 2026, NULL rechazado por el ejecutor. |
| `predio_id` | `NULL` | Predio interno opcional; NULL incluye todos los predios del ámbito. |

### SQL ejecutable

[Archivo original](../consultas/06_avaluos_vigencia.sql); SHA-256 `27c7085383c5874b20bc57c6fe9fd6e5f7e5bec6ef4b918a5e8d1cb2cc700660`.

```sql
-- SQL-06. Cada predio y su avalúo del año elegido, con fuente y cobertura.
-- El año se filtra en ON para conservar predios sin avalúo. Valor ausente = NULL.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           2026::integer AS vigencia,
           NULL::bigint AS predio_id
    -- PARAMETROS_FIN
)
SELECT p.predio_id, p.codigo_predio, p.direccion, m.codigo_manzana,
       q.vigencia AS vigencia_consultada, a.valor_cop,
       'COP'::text AS moneda, f.codigo AS codigo_fuente,
       f.nombre AS fuente, f.naturaleza,
       CASE WHEN a.avaluo_id IS NULL THEN 'SIN_AVALUO'
            ELSE 'CON_AVALUO' END AS estado_avaluo
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
LEFT JOIN predial.avaluo_predial a ON a.predio_id = p.predio_id
    AND a.vigencia = q.vigencia
LEFT JOIN predial.fuente_informacion f ON f.fuente_id = a.fuente_id
WHERE q.predio_id IS NULL OR p.predio_id = q.predio_id
ORDER BY m.codigo_manzana, p.codigo_predio;
```

### Funcionamiento y aceptación

Predio es la población base. El filtro a.vigencia=q.vigencia está en ON del LEFT JOIN, no en WHERE. Fuente y valor son NULL si no existe avalúo de ese año; estado_avaluo indica SIN_AVALUO. UNIQUE(predio_id,vigencia) evita multiplicaciones. Fecha de consulta de la fuente no sustituye la vigencia económica.

**Criterio:** Quince valores 2026 y fuentes sintéticas correctos; en año sin datos siguen quince predios con NULL; otra vigencia no altera el año elegido.

### Resultado real del ejemplo

**15 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-06.json) · [CSV completo](../evidencias/consultas/SQL-06.csv).

| predio_id | codigo_predio | direccion | codigo_manzana | vigencia_consultada | valor_cop | moneda | codigo_fuente | fuente | naturaleza | estado_avaluo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ACAD-P-0001 | DIRECCIÓN ACADÉMICA M001-P01 (FICTICIA) | 008103001 | 2026 | 993104000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 2 | ACAD-P-0002 | DIRECCIÓN ACADÉMICA M001-P02 (FICTICIA) | 008103001 | 2026 | 860225000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 3 | ACAD-P-0003 | DIRECCIÓN ACADÉMICA M001-P03 (FICTICIA) | 008103001 | 2026 | 420855000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 4 | ACAD-P-0004 | DIRECCIÓN ACADÉMICA M001-P04 (FICTICIA) | 008103001 | 2026 | 418125000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 5 | ACAD-P-0005 | DIRECCIÓN ACADÉMICA M001-P05 (FICTICIA) | 008103001 | 2026 | 358785000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 6 | ACAD-P-0006 | DIRECCIÓN ACADÉMICA M002-P01 (FICTICIA) | 008103002 | 2026 | 660436000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 7 | ACAD-P-0007 | DIRECCIÓN ACADÉMICA M002-P02 (FICTICIA) | 008103002 | 2026 | 843459000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 8 | ACAD-P-0008 | DIRECCIÓN ACADÉMICA M002-P03 (FICTICIA) | 008103002 | 2026 | 417315000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 9 | ACAD-P-0009 | DIRECCIÓN ACADÉMICA M002-P04 (FICTICIA) | 008103002 | 2026 | 443280000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 10 | ACAD-P-0010 | DIRECCIÓN ACADÉMICA M002-P05 (FICTICIA) | 008103002 | 2026 | 425835000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 11 | ACAD-P-0011 | DIRECCIÓN ACADÉMICA M003-P01 (FICTICIA) | 008103003 | 2026 | 765702000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 12 | ACAD-P-0012 | DIRECCIÓN ACADÉMICA M003-P02 (FICTICIA) | 008103003 | 2026 | 748317000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 13 | ACAD-P-0013 | DIRECCIÓN ACADÉMICA M003-P03 (FICTICIA) | 008103003 | 2026 | 256965000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 14 | ACAD-P-0014 | DIRECCIÓN ACADÉMICA M003-P04 (FICTICIA) | 008103003 | 2026 | 238800000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |
| 15 | ACAD-P-0015 | DIRECCIÓN ACADÉMICA M003-P05 (FICTICIA) | 008103003 | 2026 | 381339000.00 | COP | ACAD_GENERADOR_V1_8103 | Generador académico de predios/construcciones/avalúos | SINTETICA | CON_AVALUO |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-06-LITERAL-PARAMETROS`, `SQL-06-VALORES-Y-FUENTES`, `SQL-06-ANO-SIN-DATOS-CONSERVA-PADRES`, `SQL-06-AUSENCIA-NO-ES-CERO`, `SQL-06-FILTRO-PREDIO`, `SQL-06-SECTOR-SIN-DATOS`, `TEMP-ANO-06-2026-AISLADO`, `TEMP-ANO-06-VALORES-Y-AUSENCIAS`, `TEMP-PARCIAL-06-CONSERVA-PREDIO`.

## SQL-07 — Suma y avalúo promedio por manzana

**Objetivo:** Agregar avalúos del mismo año por manzana e informar cobertura y ausencias.

**Origen:** PDF oficial, página 2, sección 4, fila 7. **Requisitos:** SQL-07, P-22, P-23, U-11, U-12, D-08.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `vigencia` | `2026` | Año obligatorio, entero 1900–9999; NULL rechazado por el ejecutor. |

### SQL ejecutable

[Archivo original](../consultas/07_avaluos_manzana.sql); SHA-256 `965e75db59a3cb7cc81a9e5a59be0e80255b300fa56aaeea9229542face9945d`.

```sql
-- SQL-07. Suma/promedio por manzana de UNA vigencia; cobertura explícita.
-- COUNT sobre identidades; NULL económico se conserva. No unir construcciones.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           2026::integer AS vigencia
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, m.codigo_manzana, q.vigencia AS vigencia_consultada,
       COUNT(p.predio_id) AS predios_totales,
       COUNT(a.avaluo_id) AS predios_con_avaluo,
       COUNT(p.predio_id) - COUNT(a.avaluo_id) AS predios_sin_avaluo,
       ROUND(100.0 * COUNT(a.avaluo_id) / NULLIF(COUNT(p.predio_id), 0), 2)
           AS cobertura_porcentaje,
       SUM(a.valor_cop) AS suma_avaluos_cop,
       ROUND(AVG(a.valor_cop), 2) AS avaluo_promedio_cop,
       'SINTETICA'::text AS naturaleza_avaluos
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
LEFT JOIN predial.avaluo_predial a ON a.predio_id = p.predio_id
    AND a.vigencia = q.vigencia
GROUP BY b.codigo_sector, m.manzana_id, m.codigo_manzana, q.vigencia
ORDER BY m.codigo_manzana;
```

### Funcionamiento y aceptación

LEFT JOIN conserva manzanas y predios sin valor. COUNT sobre identidades da totales/con valor/sin valor; cobertura divide por NULLIF(total,0). SUM y AVG usan únicamente valores no nulos del año solicitado; no se une construcción. Sin valores, suma/promedio son NULL. Sin predios, cobertura también es NULL; con predios pero sin avalúos es 0 %. El promedio de una manzana se calcula sobre predios con valor, no sobre todos sus predios ni sobre promedios de otras manzanas.

**Criterio:** Nueve manzanas, sumas/promedios por vigencia conciliados; seis manzanas sin predios mantienen NULL económico; cobertura parcial y otro año comprobados con transacciones revertidas.

### Resultado real del ejemplo

**9 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-07.json) · [CSV completo](../evidencias/consultas/SQL-07.csv).

| codigo_sector | codigo_manzana | vigencia_consultada | predios_totales | predios_con_avaluo | predios_sin_avaluo | cobertura_porcentaje | suma_avaluos_cop | avaluo_promedio_cop | naturaleza_avaluos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 008103 | 008103001 | 2026 | 5 | 5 | 0 | 100.00 | 3051094000.00 | 610218800.00 | SINTETICA |
| 008103 | 008103002 | 2026 | 5 | 5 | 0 | 100.00 | 2790325000.00 | 558065000.00 | SINTETICA |
| 008103 | 008103003 | 2026 | 5 | 5 | 0 | 100.00 | 2391123000.00 | 478224600.00 | SINTETICA |
| 008103 | 008103004 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |
| 008103 | 008103005 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |
| 008103 | 008103006 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |
| 008103 | 008103007 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |
| 008103 | 008103008 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |
| 008103 | 008103009 | 2026 | 0 | 0 | 0 | NULL | NULL | NULL | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-07-LITERAL-PARAMETROS`, `SQL-07-NUEVE-MANZANAS`, `SQL-07-CONCILIACION-008103001`, `SQL-07-CONCILIACION-008103002`, `SQL-07-CONCILIACION-008103003`, `SQL-07-CONCILIACION-008103004`, `SQL-07-CONCILIACION-008103005`, `SQL-07-CONCILIACION-008103006`, `SQL-07-CONCILIACION-008103007`, `SQL-07-CONCILIACION-008103008`, `SQL-07-CONCILIACION-008103009`, `SQL-07-SUMA-GLOBAL`, `SQL-07-ANO-SIN-DATOS`, `SQL-07-SECTOR-SIN-DATOS`, `TEMP-ANO-07-2026-AISLADO`, `TEMP-ANO-07-COBERTURA-Y-REDONDEO`, `TEMP-PARCIAL-07-DENOMINADOR-CORRECTO`, `TEMP-CONSTRUCCION-07-SIN-MULTIPLICAR`.

## SQL-08 — Manzanas con más de cierto número de predios

**Objetivo:** Seleccionar manzanas cuya cantidad de predios académicos supera estrictamente el umbral.

**Origen:** PDF oficial, página 2, sección 4, fila 8. **Requisitos:** SQL-08, P-22, P-23, U-11, D-05.

### Parámetros

| Nombre | Ejemplo | Dominio y significado |
| --- | --- | --- |
| `codigo_sector` | `008103` | Código del barrio/sector. |
| `umbral` | `4` | Entero no negativo; la comparación es cantidad > umbral, no ≥. |

### SQL ejecutable

[Archivo original](../consultas/08_manzanas_umbral.sql); SHA-256 `e6a7690ba6e28a4542516a56995b6ca0cca2e16dcebe22512a30a80e95533f2f`.

```sql
-- SQL-08. GROUP BY + HAVING: comparación estricta, cantidad > umbral.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           4::integer AS umbral
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, m.codigo_manzana,
       COUNT(p.predio_id) AS cantidad_predios, q.umbral AS umbral_consultado,
       'SINTETICA'::text AS naturaleza_predios
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY b.codigo_sector, m.manzana_id, m.codigo_manzana, q.umbral
HAVING COUNT(p.predio_id) > q.umbral
ORDER BY m.codigo_manzana;
```

### Funcionamiento y aceptación

GROUP BY forma grupos por manzana y HAVING COUNT(p.predio_id)>q.umbral filtra después del conteo. Se cuentan predios académicos, no lotes/huellas. Umbral 4 incluye las tres manzanas de cinco; umbral 5 las excluye.

**Criterio:** Con umbral 0 y 4, tres filas; con 5 o superior, cero filas en esta muestra; parámetro negativo/no entero rechazado por el ejecutor.

### Resultado real del ejemplo

**3 filas.** Texto literal y ejecución parametrizada equivalentes. [JSON completo](../evidencias/consultas/SQL-08.json) · [CSV completo](../evidencias/consultas/SQL-08.csv).

| codigo_sector | codigo_manzana | cantidad_predios | umbral_consultado | naturaleza_predios |
| --- | --- | --- | --- | --- |
| 008103 | 008103001 | 5 | 4 | SINTETICA |
| 008103 | 008103002 | 5 | 4 | SINTETICA |
| 008103 | 008103003 | 5 | 4 | SINTETICA |

### Validación ejecutada

Casos relacionados en el [registro de pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json): `SQL-08-LITERAL-PARAMETROS`, `SQL-08-UMBRAL-0`, `SQL-08-UMBRAL-4`, `SQL-08-UMBRAL-5`, `SQL-08-UMBRAL-100`, `TEMP-SIN-HIJOS-08-FRONTERA`.

## Variantes ejecutadas sobre los datos persistentes

| Variante | Parámetros relevantes | Resultado observado | Evidencia |
| --- | --- | --- | --- |
| SQL-02 dirección | direccion / m001 | 5 predios | [JSON](../evidencias/consultas/variantes/direccion/SQL-02.json) |
| SQL-04 área | mínimo 100, máximo 350 m² | 4 construcciones | [JSON](../evidencias/consultas/variantes/areas/SQL-04.json) |
| SQL-06 otro año | 2025 | 15 predios, todos SIN_AVALUO y valor NULL | [JSON](../evidencias/consultas/variantes/vigencia_2025/SQL-06.json) |
| SQL-08 frontera | umbral 5 | 0 manzanas; cantidad igual a umbral queda fuera | [JSON](../evidencias/consultas/variantes/umbral_5/SQL-08.json) |

Estas variantes no incluyen los registros temporales de prueba. Los originales de la muestra y las geometrías no se modificaron.

## Fundamento técnico y limitaciones

[Agregados PostgreSQL 18](https://www.postgresql.org/docs/18/functions-aggregate.html): COUNT de columna cuenta valores no nulos; AVG omite nulos y los agregados económicos sin valores conservan NULL. [Funciones de texto](https://www.postgresql.org/docs/18/functions-string.html): normalización de mayúsculas y búsqueda por posición. [Parámetros psycopg](https://www.psycopg.org/psycopg3/docs/basic/params.html): valores separados del texto SQL.

Las áreas y avalúos son académicos, no mediciones catastrales ni precios del mercado. Un cero en conteo significa ausencia de predios de la muestra, no ausencia de inmuebles reales. Se mantiene la discrepancia de licencia de cartografía antes de redistribuirla; estas consultas no publican datos ni crean servicios. Los resultados son una instantánea y deberán regenerarse conscientemente si la base cambia en fases posteriores.
