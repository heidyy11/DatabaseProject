# Consultas SQL obligatorias — fase 04

2026-12-01. Ocho consultas implementadas y ejecutadas en PostgreSQL; [fichas con objetivo, parámetros, explicación, SQL, resultados y validación](../documentacion/CONSULTAS_SQL.md). **Predios/construcciones/avalúos son sintéticos académicos**, con contexto de manzana oficial. No confundirlos con lotes/huellas cartográficas.

| ID | Archivo | Ejemplo y resultado real |
| --- | --- | --- |
| SQL-01 | [01_predios_barrio.sql](01_predios_barrio.sql) | 008103: 15 predios con direcciones |
| SQL-02 | [02_buscar_predio.sql](02_buscar_predio.sql) | Código ACAD-P-0001: 1 predio |
| SQL-03 | [03_contar_predios_manzana.sql](03_contar_predios_manzana.sql) | 9 manzanas: 5/5/5/0/0/0/0/0/0 |
| SQL-04 | [04_construcciones_filtradas.sql](04_construcciones_filtradas.sql) | Filtros NULL: 8 construcciones |
| SQL-05 | [05_areas_predios.sql](05_areas_predios.sql) | 15 predios: 3786,28 m²; promedio 252,42 m² |
| SQL-06 | [06_avaluos_vigencia.sql](06_avaluos_vigencia.sql) | Año 2026: 15 predios con valor y fuente |
| SQL-07 | [07_avaluos_manzana.sql](07_avaluos_manzana.sql) | 9 manzanas; cobertura y agregados 2026 |
| SQL-08 | [08_manzanas_umbral.sql](08_manzanas_umbral.sql) | Más de 4 predios: 3 manzanas |

## Ejecutar en pgAdmin

1. Conectar a `la_merced`, host 127.0.0.1, puerto 55433, usuario `merced_admin`; ver [guía de conexión](../documentacion/EJECUCION_BASE_DATOS.md).
2. Clic derecho en la base → **Query Tool**, abrir uno de los ocho archivos SQL mediante el botón de carpeta. Ejecutar el archivo completo con F5 y revisar **Data Output**. Estas consultas entregan tablas, no requieren Geometry Viewer.
3. Para cambiar filtros, editar solo los valores de la CTE `parametros`, manteniendo nombres y tipos. Por ejemplo, en SQL-02 cambiar `'codigo'` por `'direccion'` y `'ACAD-P-0001'` por `'m001'`: devuelve cinco filas. En SQL-08 sustituir `4::integer` por `5::integer`: devuelve cero filas.
4. En SQL-04, `NULL` desactiva cada filtro. Los límites de área son inclusivos; poner `100::numeric` y `350::numeric` devuelve cuatro construcciones. Obtener `predio_id` de SQL-01/02 y `uso_id` de SQL-04 sin filtros: no asumir que las secuencias son consecutivas.
5. SQL-06/07 requieren una vigencia válida; 2026 es el ejemplo explícito. En SQL-06, 2025 devuelve quince filas sin avalúo. Un valor NULL significa ausencia, no un avalúo cero.

La edición manual de SQL supone parámetros válidos. La validación programática de rango, tipo y obligatoriedad corresponde al ejecutor descrito abajo. La aplicación aún no existe; su validación de formularios se implementará en 05.

## Ejecutar y exportar con Python

Usar el entorno Python ya preparado con [requirements de base](../base_datos/requirements.txt) y `.env.local`. Los comandos siguientes se ejecutaron realmente desde `C:\dev\proyecto_barrio_db`:

```powershell
python consultas\ejecutar.py
python pruebas\validar_fase_04.py
```

El primer comando ejecuta los ocho ejemplos en una transacción **REPEATABLE READ READ ONLY** y exporta JSON/CSV/manifiesto a `evidencias/consultas/`. Además, ejecuta los archivos SQL sin adaptación y comprueba igualdad con su versión de parámetros ligados. Repetirlo regenera las evidencias con otra fecha; no cambia datos. Para conservar la evidencia inicial, usar `--salida tmp/resultados_nuevos`.

Las variantes requieren un archivo JSON y un destino explícito para proteger los resultados canónicos:

```powershell
python consultas\ejecutar.py --consulta SQL-02 --parametros-archivo consultas\parametros\buscar_direccion.json --salida tmp\resultado_direccion
python consultas\ejecutar.py --consulta SQL-04 --parametros-archivo consultas\parametros\construcciones_area.json --salida tmp\resultado_areas
python consultas\ejecutar.py --consulta SQL-06 --parametros-archivo consultas\parametros\avaluos_2025.json --salida tmp\resultado_2025
python consultas\ejecutar.py --consulta SQL-08 --parametros-archivo consultas\parametros\umbral_cinco.json --salida tmp\resultado_umbral
```

Se ejecutaron esos cuatro perfiles conservando sus salidas en [variantes](../evidencias/consultas/variantes/). `catalogo.json` define parámetros y ejemplos; un JSON de cambios solo necesita incluir los valores que sustituye. La vigencia por defecto es explícitamente 2026, pero NULL/no entero/fuera de 1900–9999 se rechaza. Umbral entero ≥0; identidades positivas; áreas finitas ≥0 dentro de NUMERIC(12,2), mínimo ≤ máximo. En JSON se recomienda escribir áreas decimales como texto, por ejemplo `"100.00"`; también se leen números JSON decimales de forma exacta. Se rechazan parámetros desconocidos, criterio inválido y término vacío.

`ejecutar.py` reutiliza las uniones/filtros/agregaciones del mismo `.sql`. Solo reemplaza el bloque marcado `PARAMETROS_INICIO/FIN` por una SELECT de placeholders `%(nombre)s::tipo`. No concatena valores del usuario ni nombres de tablas proporcionados por él. La semántica de búsqueda literal con `strpos` evita que porcentaje/subrayado funcionen como comodines. No se elimina la diferencia entre texto con y sin tildes.

## Interpretar evidencia y repetir pruebas

Los ocho archivos JSON contienen parámetros, columnas, filas completas, fecha y hash SQL; los CSV usan UTF-8 con BOM, coma como separador y `\N` para NULL. Los decimales JSON son texto para conservar precisión. Al abrir CSV en una hoja de cálculo, importar códigos como texto para conservar ceros iniciales; el registro JSON es la referencia tipada por columnas/valor original.

El [manifiesto](../evidencias/consultas/MANIFIESTO.json) registra entorno y huellas de contenido/esquema. Las [102 pruebas](../evidencias/consultas/PRUEBAS_FASE_04.json) concilian áreas y dinero con cálculos Decimal independientes sobre la muestra; prueban filtros, umbral estricto, ausencias y periodos. Cuatro escenarios temporales se revierten por savepoint. Las secuencias pueden consumir números sin dejar filas nuevas. No ejecutar el verificador histórico 03 para el estado 04, pues aquel comprobaba que la carpeta `consultas/` aún no existía.

Para regenerar las fichas después de actualizar SQL, resultados y pruebas:

```powershell
python gestion\fase_04\generar_documentacion.py
python gestion\fase_04\verificar_cierre.py
```

El esquema y la carga aprobados se conservaron. Fase 05 (aplicación) y publicación siguen sujetas a sus autorizaciones.
