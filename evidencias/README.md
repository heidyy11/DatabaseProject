# Evidencias de ejecución

Las fechas de los archivos corresponden a las ejecuciones que acreditan, no a la reorganización del repositorio del 2026-12-04. No son resultados simulados.

## Resultados de las ocho consultas

Las fichas están en [CONSULTAS_SQL](../documentacion/CONSULTAS_SQL.md). Los resultados iniciales locales y parámetros se conservan en [consultas/](consultas/). La reejecución remota de fase 07 se entrega aquí:

| Consulta | CSV | Registro JSON |
| --- | --- | --- |
| SQL-01 | [CSV](fase_07/SQL-01.csv) | [JSON](fase_07/SQL-01.json) |
| SQL-02 | [CSV](fase_07/SQL-02.csv) | [JSON](fase_07/SQL-02.json) |
| SQL-03 | [CSV](fase_07/SQL-03.csv) | [JSON](fase_07/SQL-03.json) |
| SQL-04 | [CSV](fase_07/SQL-04.csv) | [JSON](fase_07/SQL-04.json) |
| SQL-05 | [CSV](fase_07/SQL-05.csv) | [JSON](fase_07/SQL-05.json) |
| SQL-06 | [CSV](fase_07/SQL-06.csv) | [JSON](fase_07/SQL-06.json) |
| SQL-07 | [CSV](fase_07/SQL-07.csv) | [JSON](fase_07/SQL-07.json) |
| SQL-08 | [CSV](fase_07/SQL-08.csv) | [JSON](fase_07/SQL-08.json) |

## Mapa y aplicación

- [Mapa completo en Geometry Viewer](fase_06/01_geometry_viewer_reproduccion.jpg): ejecución local de PostgreSQL/PostGIS, no captura de la consola Neon.
- [Colección cartográfica en pgAdmin](cartografia/02_mapa_coleccion_pgadmin.jpg).
- [Formulario local](fase_05/02_formulario.jpg) y [validación de entradas](fase_05/03_validacion.jpg).
- [Listado de la web publicada](fase_06/05_listado_publicado.jpg).
- [Búsqueda pública durante el ensayo](fase_06/04_busqueda_publicada.jpg): registro temporal posteriormente retirado; no se anuncia como alta actual.

## Pruebas, nube y límites

- [45 pruebas de PostgreSQL](fase_03/PRUEBAS_POSTGRESQL.json), [102 de consultas](consultas/PRUEBAS_FASE_04.json) y [55 de aplicación](fase_05/PRUEBAS_APLICACION.json).
- [Reproducción independiente de la entrega](fase_07/REPRODUCCION_ZIP.json): extracción probada en otra carpeta/base/entorno virtual del mismo equipo, con 202 casos y tres comprobaciones HTTP. La referencia al ZIP identifica el artefacto usado en esa ejecución histórica.
- [Comprobación de servicios y consultas remotas](fase_07/SERVICIOS_Y_CONSULTAS.json).
- [Persistencia y funcionamiento públicos](fase_06/PRUEBAS_PUBLICACION.json).

Las nuevas capturas gráficas de las consolas Neon y Render siguen pendientes. Los registros SQL/API existentes no se presentan como pantallazos de esas consolas. [Qué capturar](../documentacion/CAPTURAS_PENDIENTES.md). El mapa web no forma parte de lo implementado; la visualización entregada es PostGIS/Geometry Viewer.
