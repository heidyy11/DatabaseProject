# Cobertura del diseño: consultas, formulario y mapa

Fase 02, 2026-11-29. Se revisan necesidades y rutas de relaciones; **no se desarrollan ni ejecutan aquí los ocho scripts SQL**. El código y los resultados corresponden a fase 04, y la aplicación a fase 05.

## Ocho consultas del profesor

| ID | Ruta/atributos disponibles | Parámetros y semántica fijada | Criterio de comprobación posterior |
| --- | --- | --- | --- |
| SQL-01 | predio → manzana → barrio; codigo_predio, direccion | Barrio por identidad; ámbito de esta entrega 008103 | Lista de predios académicos y direcciones rotuladas, sin sumar lotes oficiales |
| SQL-02 | predio.codigo_predio o predio.direccion | Un término y criterio explícito: código exacto canónico o fragmento de dirección sin distinguir mayúsculas. No se exige tolerancia a tildes ni geocodificación. Tratar caracteres de búsqueda según semántica documentada y siempre parametrizar | Ambos criterios y ausencia de coincidencias; dirección no es clave, puede devolver varias filas |
| SQL-03 | manzana con correspondencia opcional a predio | Barrio | Incluir manzanas con cero predios académicos; contar identidad de predio, no una fila vacía de LEFT JOIN |
| SQL-04 | construccion → predio, uso; area_construida_m2 | predio_id opcional, uso_id opcional, área mínima/máxima opcionales inclusivas. Cada criterio funciona solo; si se combinan, AND; mínimo ≤ máximo | Sin mezclar huellas oficiales; filtros por cada criterio y borde de área; indicar m² |
| SQL-05 | predio.area_terreno_m2; contexto por manzana/barrio | Barrio o manzana según filtro documentado | Total/promedio sobre cada predio una vez; no unir construcciones para agregar; magnitud académica en m² |
| SQL-06 | predio con avalúo del año y fuente opcionales | vigencia anual obligatoria, predio/barrio según caso | Mostrar cada predio del ámbito; si falta avalúo, indicar ausencia, sin convertirlo a cero. El filtro del año se aplica a la correspondencia de avalúo para no eliminar al predio sin valor |
| SQL-07 | manzana → predio → avalúo del año | vigencia obligatoria, barrio | Suma/promedio y cobertura de valores por manzana; no unir construcciones ni mezclar periodos. Distinguir predios totales de predios con valor; si todos faltan, suma/promedio ausentes, no valor económico cero |
| SQL-08 | manzana con conteo de predios académicos | Umbral entero no negativo, comparación estricta mayor que | GROUP BY y HAVING; caso igual al umbral no se incluye. No contar lotes/huellas como predios |

La unicidad (predio_id,vigencia) impide doble valor anual del mismo predio. La naturaleza de fuente permite rotular todos los resultados de la muestra como académicos. No se implementa filtro por fuente para ocultar duplicados; la integridad se resuelve en el modelo.

## Formulario mínimo de registro de predio

Campos de entrada: código académico, dirección ficticia rotulada, manzana seleccionada y área de terreno en m². `predio_id` se genera en la base. `fuente_id` lo determina el servidor mediante una fuente SINTETICA que documente registro académico manual; no se permite al usuario escoger una fuente oficial para validar un valor inventado.

Validaciones: requeridos, longitudes/patrones de código/dirección, área finita positiva dentro de NUMERIC(12,2), manzana existente dentro del ámbito, unicidad de código y ausencia de texto vacío. La búsqueda y el registro no requieren crear avalúos, construcciones o geometría del predio. No hay campos de propietario/identificación personal ni FK a lote real.

Presentación de resultados: código, dirección, área con unidad, manzana, barrio y aviso de muestra académica, obtenidos por unión con las tablas relacionadas. No almacenar nombre de manzana/barrio o naturaleza junto al predio para facilitar la interfaz. Fase 05 traducirá errores de validación, unicidad, referencia y conexión a mensajes comprensibles sin credenciales; fase 06 verificará persistencia desde otra conexión.

## Mapa en pgAdmin

| ID de diseño | Resultado previsto | Relación con modelo |
| --- | --- | --- |
| VIS-01 | Sector/barrio y sus manzanas | barrio.geom y manzana.geom con código/fuente y filtro de ámbito |
| VIS-02 | Lotes y huellas oficiales | lote.geom; huella_construccion.geom → código de grupo → lote → manzana |
| VIS-03 | Conjunto cartográfico consultable por tipo | Proyección de columnas compatibles: tipo_objeto, identificador interno en texto, código de origen, atributos útiles, fuente y geometría 4326; combinación que preserve filas, sin eliminar huellas coincidentes por accidente |
| VIS-04 | Conteos y cobertura | Número de barrios, manzanas, lotes, huellas y grupos de código por instantánea; reportar separado de predios/construcciones académicas |

Las vistas o consultas de visualización serán proyecciones, no nuevas tablas de hechos ni copias del modelo. La agrupación cartográfica no tiene geom propio: se ven sus huellas sin unirlas o sumarlas como un edificio único. El identificador de una huella incluye su identidad de fila además del código repetido.

La documentación de [Geometry Viewer](https://www.pgadmin.org/docs/pgadmin4/9.19/editgrid.html) respalda el visor de geometrías. Mostrar predios académicos sin geometría sobre lotes reales podría insinuar identidad inexistente; esta versión muestra la cartografía oficial y las tablas académicas de forma explícita. El mapa web no se añade por esta decisión.

## Resultado de revisión

Todos los atributos y caminos necesarios están presentes; ningún requisito requiere una dirección única, un propietario o una geometría inventada. Las ocho consultas conservan su objetivo oficial. Las pruebas de ejecución y capturas reales siguen pendientes: este documento es evidencia de cobertura del diseño.
