# Atribución y condiciones de los datos distribuidos

Responsable de la cartografía original: **Unidad Administrativa Especial de Catastro Distrital (UAECD), Bogotá D. C.** Difusión: Catastro Bogotá, IDECA y Datos Abiertos Bogotá. No se declara respaldo institucional a este proyecto académico.

Recursos de origen:

- Sector catastral: https://datosabiertos.bogota.gov.co/dataset/sector-catastral
- Manzana: https://datosabiertos.bogota.gov.co/dataset/manzana y https://ideca.gov.co/mapas/mapas-tematicos/manzana
- Lote: https://datosabiertos.bogota.gov.co/dataset/lote
- Construcción: https://datosabiertos.bogota.gov.co/dataset/construccion

Procedencia concreta, fechas, URLs REST, filtros y hashes: `datos/oficiales/MANIFIESTO.json`; respuestas y metadatos originales en `datos/oficiales/respuestas/`. Captura conservada el 2026-12-01, identificador 2b778c23ac1a. Consultas iniciales 2026-11-29. Las fechas de datos declaradas por el productor se conservan separadas de esas fechas de consulta.

Tratamiento: selección del sector 008103 LA MERCED, consulta y salida GeoJSON en SRID 4326, selección de atributos no personales, clasificación por códigos e importación a PostgreSQL/PostGIS. Se conservan las geometrías y diferencias de borde documentadas. La carga SQL también contiene estos datos y está comprendida en este aviso.

Sector, lote y construcción: catálogo consultado indica [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). Conservar atribución, licencia y cambios.

**Manzana:** el catálogo indica CC BY 4.0 y la ficha IDECA CC BY-SA 4.0. Se mantienen ambos avisos y su discrepancia. Las contribuciones cartográficas derivadas de manzana incluidas en este paquete se comparten bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es), conservando atribución y condiciones del material de origen, como decisión operativa conservadora de DEC-069. No se atribuye una aclaración oficial inexistente. Véase `documentacion/CONDICIONES_CARTOGRAFIA_PUBLICACION.md`.

La muestra `datos/muestra/` es sintética, semilla 8103, versión 1.0. Códigos, direcciones, áreas individuales y avalúos no corresponden a inmuebles reales ni estiman valores oficiales. No se atribuye a UAECD la autoría de la muestra. Las licencias de la cartografía no se extienden automáticamente al código independiente del proyecto. La selección académica de fase 07 se incorpora al repositorio por decisión del usuario del 2026-12-04, con estos avisos y las condiciones cartográficas conservadas.
