# Estrategia de datos reales, sintéticos y cartografía

Fase 01, 2026-11-29. Se apoya en la [ficha de fuentes](FICHA_DATOS.md), [delimitación](DELIMITACION_LA_MERCED.md) y [ruta de importación](RUTA_IMPORTACION_POSTGIS.md). Es una decisión de estrategia para diseñar en fase 02, no una muestra ya generada ni un modelo aprobado.

## Disponibilidad confirmada y límites

Se dispone de geometrías y atributos oficiales abiertos de sector, manzana, lote y construcción. La investigación verificó una extracción acotada del sector `008103` y conteos de 9 manzanas, 125 lotes y 516 registros geométricos de construcción. La tabla `predio` del respaldo abierto fue identificada e inspeccionada estructuralmente, pero no se leyeron sus registros ni se restauró la ciudad.

No se encontró un campo de avalúo individual en esa definición de `predio`. Las tablas `avcat*` y `vint*` están documentadas como agregados por manzana, no como avalúos individuales. Esta conclusión se limita a las fuentes revisadas: **no afirma que no exista en ninguna parte un dato individual público o autorizado**. No se accederá a la base con reserva ni se recopilarán propietarios.

El [catálogo oficial](https://ideca.gov.co/sites/default/files/CO_UAECD_BASE_CATASTRAL.pdf), páginas físicas 9-17, distingue esas magnitudes. Un dato de vigencia 2026 en el nombre del archivo tampoco acredita que cada atributo sea un avalúo individual vigente.

## Estrategia adoptada para preparar el diseño

Se recomienda combinar **cartografía oficial de referencia** con una **muestra académica independiente** para los predios y avalúos cuando no se disponga de valores individuales utilizables. Esto permite cumplir el nuevo requisito cartográfico y el taller sin asociar valores inventados con predios reales.

| Componente previsto | Naturaleza | Uso y separación |
| --- | --- | --- |
| Barrio/sector La Merced y sus manzanas de referencia | Real oficial | Contexto territorial; conservar código, fuente, versión y geometría |
| Lotes y huellas de construcción de referencia | Real oficial | Mapa en pgAdmin; códigos reales sin avalúos sintéticos asociados |
| Predios de muestra para registro y consultas económicas | Sintético académico si persiste falta de avalúos individuales | Identificadores y direcciones claramente ficticios; sin CHIP real ni copia de identidad/dirección de inmueble real |
| Construcciones de la muestra académica | Sintético académico, enlazadas a predios académicos | Mínimo ocho registros; si se añaden geometrías, deben identificarse como sintéticas y no usurpar códigos ni huellas oficiales |
| Avalúos de la muestra académica | Sintético académico | Valor, vigencia común y fuente de generación propia; nunca atribuirlos a UAECD como valores oficiales |
| Medianas por manzana / valores de referencia | Agregado oficial | No necesarios para el mínimo; no cargarlos salvo justificación posterior, y siempre en estructura distinta |
| Conteos, áreas calculadas o envolventes | Derivado | Registrar método/unidad y no presentarlos como certificación catastral |

El diseño decidirá la separación concreta mediante entidades, atributos de procedencia y/o esquemas. No se duplicarán innecesariamente las manzanas reales: su relación con registros académicos puede ser territorial, sin convertir los predios académicos en inmuebles reales. Para una geometría sintética futura no se copiará un lote oficial y se le asignará avalúo inventado. Si no hace falta representar predios académicos como polígonos, se pueden conservar como datos no espaciales dentro de la manzana y visualizar por separado la cartografía oficial exigida.

La presencia de una tabla real de predios se documenta; su incorporación será una decisión explícita del diseño con atributos permitidos y trazabilidad. No se importarán datos individuales que no aporten al alcance. Si más adelante se obtiene avalúo individual realmente utilizable, se podrá revisar esta estrategia mediante un cambio documentado, manteniendo separación de fuentes y periodos.

## Cobertura de trabajo propuesta

- Mantener el **sector completo y sus nueve manzanas** como referencia del mapa; esto permite explicar el barrio sin afirmar que tres manzanas son su totalidad.
- Extraer de manera acotada los lotes y huellas pertenecientes al sector para el mapa, con sus conteos y versión. Si por rendimiento se muestra un subconjunto, indicarlo expresamente y no llamarlo cobertura completa.
- Para el mínimo académico, distribuir al menos **quince predios de muestra entre tres manzanas**, con al menos **ocho construcciones** y avalúos trazables de una vigencia común. No se impone un mínimo oficial adicional de dos años.
- Los resultados económicos usarán la población académica; los conteos cartográficos oficiales y los académicos no se sumarán ni se presentarán como la misma población.

## Generación futura reproducible, sin ejecutar en 01

En fase 03 se conservarán semilla o procedimiento determinista, reglas de distribución, identificadores académicos inequívocos, unidades, vigencia, rangos justificados como supuestos y fuente de generación propia. Las direcciones no serán direcciones oficiales atribuidas a predios ficticios. Los valores se elegirán para probar búsquedas y agregaciones, no para estimar precios reales de La Merced.

Se incluirán registros suficientes para probar filtros por uso/área y condiciones de HAVING. Los casos de error se reservarán para pruebas de restricciones y no quedarán como datos inválidos persistentes de la muestra. Esta fase **no genera ningún dato sintético ni fija valores monetarios de predios**.

## Reglas de transformación y calidad

1. Conservar originales y manifiesto; trabajar sobre copia de extracción.
2. Registrar versión y fecha por capa, no presumir sincronía entre respaldo anual y servicio actualizado.
3. Preservar ceros iniciales de códigos; usar campos de relación comprobados y mapear diferencias de nombres entre REST/respaldo.
4. Revisar geometrías vacías, inválidas, repetidas y multipartes al importar. No borrarlas o repararlas sin registrar método e impacto.
5. `CONCODIGO` repetido requiere una identidad propia de registro de fuente y análisis de granularidad; no deduplicar 516 registros a 123 sin entender la causa.
6. No usar alturas negativas, pisos cero o columnas de área sin unidad como valores válidos por defecto.
7. Para área geográfica en m², aplicar método compatible con el CRS. Diferenciar área calculada de área catastral registrada.
8. Verificar cobertura final frente al servicio y no usar una respuesta con transferencia excedida como carga completa.

## Condiciones de uso y alternativas

Los catálogos revisados publican CC BY 4.0. Para manzana existe discrepancia con la página IDECA, que anuncia CC BY-SA 4.0. Se registran ambos avisos y se prepara atribución y compatibilidad de términos de los derivados cartográficos; antes de redistribuirlos se deberá resolver o mantener una ruta compatible con las condiciones publicadas. Esto no justifica atribuir al dato un permiso distinto ni obliga automáticamente a licenciar el código propio como la cartografía.

Si REST no está disponible al ejecutar 03, usar GPKG/QGIS/GDAL o evaluar el `.backup` completo de la base sin reserva, conservando versión y comprobando SRID. Si no es viable el acceso a una capa, registrar el impedimento; no sustituir silenciosamente el nuevo mapa obligatorio por una captura estática o cartografía sintética presentada como oficial.

## Resultado de fase 01

Existe una estrategia viable para el diseño: cartografía oficial descargable de forma acotada y muestra académica independiente donde haga falta. El modelo, sus cardinalidades y la generación se realizarán en sus fases. La visualización real en pgAdmin y la carga en PostgreSQL continúan pendientes de fase 03; no se declara validado ese requisito por haber investigado el flujo.
