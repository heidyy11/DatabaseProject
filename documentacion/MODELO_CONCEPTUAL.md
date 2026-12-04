# Modelo conceptual y justificación del alcance

Modelo originado en fase 02, 2026-11-29, consolidado el 2026-12-02. Entradas: PDF oficial e [investigación aprobada](../investigacion/FICHA_DATOS.md). Implementado en fase 03 y validado en fases 06/07; la fuente estructural de diseño conserva su versión histórica.

## Objetivo y frontera del sistema

Representar La Merced, sus manzanas, predios académicos, construcciones y avalúos, junto con las fuentes, y conservar cartografía oficial suficiente para visualizar el ámbito en PostGIS/pgAdmin. La unidad operativa es el sector 008103 de Santa Fe. La pertenencia de un predio académico a una manzana es contexto territorial; no atribuye el predio a una dirección, lote o inmueble oficial.

La cartografía oficial tiene estructura sector → manzana → lote → código de construcción → huella. La muestra académica sigue barrio → manzana → predio → construcción/avalúo. Comparten manzanas y procedencia documentada; no existe vínculo entre predios ficticios y lotes reales. El mapa muestra geometrías reales del ámbito, mientras las consultas económicas describen la muestra académica rotulada.

La entidad barrio representa el **sector catastral elegido como barrio operativo**, no toda delimitación histórica/urbanística posible. Localidad 03 Santa Fe, Bogotá/Colombia y moneda COP son contexto fijo de esta entrega; no se copian en cada predio ni se crean catálogos administrativos que no aportan a las consultas.

## Entidades y atributos significativos

| Entidad | Qué representa | Atributos significativos | Justificación |
| --- | --- | --- | --- |
| Fuente de información | Recurso y captura/versionado, o generador académico | Código, nombre, responsable, URL, fechas, versión, naturaleza, licencia y método | Exigida por profesor; trazabilidad sin repetir metadatos en todos los registros |
| Barrio | Sector/barrio operativo | Código de sector, nombre, geometría, fuente | Exigido por profesor; delimita el ámbito |
| Manzana | Manzana oficial dentro del barrio | Código, barrio, geometría, fuente | Exigida por profesor; agrupa contexto de predios y lotes |
| Predio | Registro académico sintético | Código académico, dirección ficticia rotulada, manzana, área de terreno y fuente | Exigido por profesor; formulario/búsqueda y población económica |
| Construcción | Construcción académica de un predio | Código académico, predio, uso, área construida y fuente | Exigida por profesor; mínimo ocho registros y SQL-04 |
| Avalúo predial | Valor total académico por predio y año | Predio, vigencia, valor COP y fuente | Exigido por profesor; separación temporal de SQL-06/07 |
| Lote | Unidad geográfica oficial de referencia | Código, manzana, geometría y fuente | Añadida con justificación: un lote puede contener múltiples predios y el usuario exige su representación |
| Uso | Categoría académica controlada | Código y nombre | Añadida para filtros y evitar repetir la dependencia código de uso → nombre en construcción; no se atribuye a la clasificación oficial |
| Construcción cartográfica | Agrupación de filas de origen por código y lote | Código de origen y lote | Añadida por normalización: 516 filas observadas tienen 123 códigos; código determina lote, pero no una sola geometría |
| Huella de construcción | Una fila geométrica oficial, no un edificio certificado | Fuente, OBJECTID, código de grupo, geometría, pisos/altura de origen | Añadida para conservar las 516 filas sin imponer unicidad errónea a CONCODIGO |

Son diez entidades justificadas; no se añaden propietarios, autenticación, indicadores económicos de manzana ni un motor de versiones históricas. No se incorpora una entidad por cada nombre de campo disponible en el catálogo de origen.

## Relaciones, cardinalidades y opcionalidad

El diagrama y el modelo relacional enumeran **quince relaciones**. Cada hija tiene exactamente un padre: las FKs del diseño son obligatorias. Cada padre admite cero o muchas hijas; los mínimos de entrega se verifican sobre la carga completa.

- Barrio contiene manzanas. Manzana agrupa lotes oficiales y proporciona contexto a predios académicos.
- Lote referencia códigos de construcción cartográfica; cada código corresponde a un lote en la instantánea seleccionada. Cada código puede agrupar varias huellas. Durante carga incremental puede haber grupos aún sin huellas; al aceptar la extracción completa se comprobará que todo grupo proviene de al menos una fila.
- Predio tiene cero o muchas construcciones académicas y cero o muchos avalúos, con máximo uno por año. Un predio recién registrado puede no tener avalúo ni construcción: el formulario no exige cargar hijos para guardar al padre.
- Uso clasifica construcciones; una construcción tiene un solo uso en esta versión. No se modela uso múltiple ni reparto de áreas por uso sin requisito adicional.
- Fuente documenta barrio, manzana, lote y huella como OFICIAL, y predio, construcción académica y avalúo como SINTETICA. Uso es catálogo del proyecto. La agrupación cartográfica obtiene su procedencia por las huellas que la componen y no duplica fuente de una fila geométrica.

La tabla completa REL-01 a REL-15 aparece en [MODELO_RELACIONAL.md](MODELO_RELACIONAL.md). No se confunde opcionalidad de hijos con FK nullable: todo avalúo existente debe identificar su predio y su fuente.

## Decisiones de diseño resueltas

1. **Lote y predio distintos.** El lote cartográfico oficial no se reutiliza como predio ficticio. No se duplica manzana o barrio en predio mediante atributos transitivos.
2. **Dos conceptos de construcción.** `predial.construccion` cumple el dominio académico; las referencias oficiales se descomponen en grupo y huella. No se suman como una misma población.
3. **Granularidad de origen.** La comprobación en las 516 filas investigadas confirma que ningún código de construcción remite a más de un lote. Se toma esa dependencia como regla de la instantánea; cualquier futura violación detendrá la carga para revisar el modelo, sin borrar filas para forzarla.
4. **Vigencia y multifuente.** Año entero; un valor seleccionado por predio/año. La fuente no se añade a la clave para permitir duplicados económicos. No se incorpora historial de revisiones del mismo año.
5. **Procedencia sin atributos duplicados.** Naturaleza, nombre y URL se consultan desde fuente; no se repiten como columnas de cada entidad hija. Los códigos académicos y el rotulado de la interfaz hacen visible la naturaleza sintética.
6. **Geometrías.** Cuatro entidades oficiales usan MultiPolygon 2D, SRID 4326. Polygon se promueve a MultiPolygon sin inventar coordenadas. Predios y construcciones académicas son no espaciales en esta versión: no hace falta inventar sus polígonos para mostrar la cartografía oficial solicitada.
7. **Unidades.** Áreas académicas en m²; avalúo total COP; vigencia anual. Altura de origen conserva su valor sin afirmar metros o sustituir negativos por datos inventados. El área geodésica de un lote es un derivado distinto del área académica de predio.

## Artefactos y lectura del diagrama

- [Diagrama SVG ampliable](../diagramas/modelo_er.svg) y [PNG](../diagramas/modelo_er.png): todas las entidades, atributos, claves y relaciones; flecha hacia la hija, etiqueta 1 → 0..N.
- [Fuente Mermaid](../diagramas/modelo_er.mmd): notación de pata de cuervo `||--o{`; nombres de esquemas representados por prefijo con guion bajo.
- [Modelo estructural JSON](modelo_datos.json): nombres exactos, tipos, nulabilidad, claves y relaciones. Es la entrada única del generador documental, no datos cargados.
- [Diccionario](DICCIONARIO_DATOS.md), [reglas](REGLAS_NEGOCIO.md) y [normalización](NORMALIZACION.md).

Los valores y restricciones se implementaron en PostgreSQL en fase 03 y se revalidaron en fases 06/07. Un diagrama generado y revisado visualmente es evidencia de diseño, no de una base funcionando en pgAdmin.
