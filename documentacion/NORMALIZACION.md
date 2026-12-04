# Demostración de normalización hasta tercera forma normal

Demostración originada en fase 02, 2026-11-29, consolidada el 2026-12-02. El diseño lógico se implementó en fase 03 y se validó en fases 06/07. Nombres y claves finales: [modelo_datos.json](modelo_datos.json), [modelo relacional](MODELO_RELACIONAL.md) y [diccionario](DICCIONARIO_DATOS.md).

## 1. Método y supuestos de dominio

Una dependencia funcional X → Y expresa que dos tuplas que coinciden en X deben coincidir en Y para toda instancia válida del modelo, no solo para los registros actuales. Clave candidata: conjunto mínimo que determina todos los atributos. Superclave: conjunto que los determina, aunque contenga atributos redundantes. Atributo primo: pertenece a alguna clave candidata.

**1FN:** una fila por hecho del grano elegido, atributos de dominio único y sin grupos repetidos de entidades. **2FN:** 1FN y ningún atributo no primo depende de una parte propia de una clave candidata compuesta. **3FN:** para cada DF no trivial X → A, X es superclave o A es primo. No basta añadir un ID para corregir dependencias parciales/transitivas de las claves alternativas.

Supuestos explícitos: código de sector/manzana/lote identifica su entidad en la instantánea operativa; código de construcción cartográfica identifica un grupo y determina un lote, pero no una geometría; (fuente,OBJECTID) identifica una fila geométrica; un predio académico tiene código único y área/dirección propias; un avalúo seleccionado se determina por predio/año, no por un año global ni una fuente sola. Se comprobó en las 516 filas investigadas que cada código de construcción apunta a un único lote; ello respalda la regla adoptada, sin demostrar que sea inmutable para cualquier fuente futura.

No se asumen dependencias dirección → predio, nombre de barrio → código, uso → área, fuente → valor o código de construcción → geometría. No se conservan localidad/ciudad/país como columnas redundantes del barrio en este ámbito fijo. Los cambios de dominio requerirán revisar las DF y la demostración.

## 2. Punto de partida no normalizado y anomalías

Un formulario/hoja única podría contener:

`RegistroPredio(P, dirección, área, datosManzana, datosBarrio, datosFuentePredio, {Construcción(C, uso, nombreUso, áreaConstruida, datosFuenteConstrucción)}, {Avalúo(V, valor, datosFuenteAvalúo)})`.

P, C y V son símbolos de atributos, no registros ni datos sintéticos generados. Las llaves representan grupos repetidos. Este esquema no está en 1FN. Aplanar construcciones y avalúos juntos produciría el producto de dos colecciones independientes: varias construcciones por varias vigencias de un mismo predio, con áreas/valores repetidos.

Anomalías: cambiar URL/nombre de fuente en muchas filas; modificar nombre del barrio en cada predio; no poder registrar un predio sin construir un hijo ficticio; perder datos de uso o fuente al borrar la última construcción que los menciona; sumar el mismo avalúo tantas veces como construcciones tenga el predio. En cartografía, imponer código de construcción como clave perdería huellas; repetir el lote por cada huella crea una DF transitiva innecesaria.

## 3. Transformación a 1FN

Se separan las colecciones de predios, construcciones y avalúos. Cada hecho tiene atributos escalares de su dominio: un código, una dirección descriptiva, un importe, un año. No hay columnas construccion_1/construccion_2 ni lista de vigencias dentro de una celda. Los padres se obtienen del registro de origen, no exclusivamente de un join interno de hijos: así se preserva un predio que aún no tiene construcción o avalúo.

La geometría PostGIS es un **valor tipado del dominio espacial** en el grano de una huella/manzana, con anillos y multipartes internos; no es una lista de entidades independientes ni obliga a modelar un vértice como nueva entidad del proyecto. Los archivos GeoJSON originales se conservan como fuentes, no como una columna JSON que reemplace todas las relaciones operativas. El método documental de una fuente es texto, no una lista relacional de construcciones o avalúos.

## 4. Transformación a 2FN: avalúos por predio y año

Considérese la relación didáctica 1FN:

`R1(P,V,dirección,área,M,B,nombreBarrio,Fp,datosFp,valor,Fv,datosFv)`.

En esta notación `datosFp`/`datosFv` abrevia los atributos escalares de la fuente (nombre, URL, etc.); no propone una celda multivaluada ni una columna JSON.

DF de partida:

- P → dirección, área, M, Fp.
- M → B; B → nombreBarrio.
- Fp → datosFp; Fv → datosFv.
- (P,V) → valor, Fv.

P y V no se derivan de los demás atributos, por lo que toda clave debe contener ambos. Su cierre determina todos los atributos: **(P,V) es clave candidata mínima**. P no determina valor de otro año y V no identifica un predio. Dirección/área/manzana/fuente del predio dependen de P, una parte propia de la clave: R1 viola 2FN.

Descomposición por esa dependencia:

`RP(P,dirección,área,M,B,nombreBarrio,Fp,datosFp)` y `RA(P,V,valor,Fv,datosFv)`.

Intersección = {P}; P determina RP completo, por tanto la descomposición es **sin pérdida** para R1. Se elimina la dependencia parcial; los atributos de RA dependen de la clave completa P,V salvo los metadatos determinados por Fv, que se eliminan en 3FN. Registrar varios años ya no repite dirección/área.

La relación de construcciones se trata por separado, con clave C; no se usa (P,V,C) como clave artificial para mantener el producto de hijos. En las relaciones finales con ID simple y UK compuesto, se revisan también los UK: no se invoca «ID simple» como única justificación de 2FN.

## 5. Transformación a 3FN: eliminar dependencias transitivas

En RP existen P → M → B → nombreBarrio y P → Fp → datosFp. Se separan Manzana(M,B,...), Barrio(B,nombre,...), Fuente(F,metadatos...) y Predio(P,dirección,área,M,Fp). En RA se separa Fuente(Fv,datosFv) y se conserva Avalúo(P,V,valor,Fv).

Cada extracción por X → Y deja una relación con X∪Y y otra que conserva X sin Y. Su intersección X es clave de la relación extraída: condición de descomposición binaria sin pérdida. Las DF de origen se preservan o se recuperan por transitividad: el nombre del barrio se recupera por P→M→B→nombre, y los metadatos de la fuente por su identificador; no se duplican en predio ni avalúo.

Para construcción académica, una relación C→P,U,nombreUso,áreaConstruida,Fc,datosFc tiene transitivas U→nombreUso y Fc→datosFc. Se extraen Uso(U,nombreUso) y Fuente; queda Construcción(C,P,U,áreaConstruida,Fc). La fuente de predio y la de avalúo son roles de la **misma entidad Fuente**, no dos tablas de fuentes duplicadas. En el modelo final se incorporan IDs y códigos alternativos con sus DF explícitas.

## 6. Caso cartográfico: código repetido y múltiples geometrías

Relación inicial de origen:

`H0(F,O,C,L,G,pisos,altura)`, con DF `(F,O) → C,G,pisos,altura` y `C → L`.

F representa fuente/captura, O OBJECTID, C código de construcción, L lote y G geometría. Clave candidata mínima **(F,O)** bajo estas DF; C no la determina porque hay varias filas por código. La DF C→L tiene determinante no superclave y atributo L no primo: **viola 3FN**. Una PK sustituta de huella no elimina esa DF.

Descomposición:

- `ConstrucciónCartográfica(C,L)`: C es clave.
- `H1(F,O,C,G,pisos,altura)`: F,O es clave.

La intersección es C y determina la relación C,L, así que es sin pérdida; se conserva C→L y F,O→C, de las cuales se deriva F,O→L. El modelo agrega huella_id como clave interna de H1 y mantiene UNIQUE(F,O) como clave alternativa. No se copia lote_id a H1 ni fuente_id al grupo C,L, porque la procedencia de cada geometría ya la porta su fila. Los grupos se derivan del conjunto de huellas; 123 grupos no se presentan como 123 edificios certificados.

Esta separación conserva las 516 filas geométricas, conciliadas en la carga de fase 03 y revalidadas en fases 06/07. No se fusionan geometrías.

## 7. DF y claves candidatas del modelo final

Para cada relación se usa una base de DF en que **cada clave candidata listada determina todos sus demás atributos**. La tabla identifica el conjunto de claves y el alcance de las dependencias. Los atributos completos están en el diccionario; la verificación formal calcula cierres y minimalidad para esas DF, independientemente de las instancias de datos.

| Relación | Claves candidatas mínimas | DF y ausencia de transitivas internas |
| --- | --- | --- |
| fuente_informacion | fuente_id; codigo | Cada una determina nombre, responsable, URL, fechas, versión, naturaleza, aviso y método. No se almacena nombre/URL de fuente en hijas; licencia_codigo no determina las condiciones particulares del recurso |
| barrio | barrio_id; codigo_sector | Cada clave determina nombre, geom y fuente_id. Localidad/ciudad/país quedan fuera de la relación operativa para no introducir jerarquía redundante |
| manzana | manzana_id; codigo_manzana | Cada clave determina barrio_id, geom, fuente_id. No almacena nombre/código del barrio además de la FK |
| lote | lote_id; codigo_lote | Cada clave determina manzana_id, geom, fuente_id. No repite barrio_id ni atributos de manzana |
| construccion_cartografica | codigo_construccion_origen | Código→lote_id; no repite por cada huella esa dependencia |
| huella_construccion | huella_id; (fuente_id,objectid_origen) | Cada clave determina código de grupo, pisos_origen, altura_origen y geom. Código no determina esos atributos; lote y metadatos de fuente no se duplican |
| uso | uso_id; codigo; nombre | Cada clave determina las otras dos por unicidad acordada del catálogo; no repite nombre en construcción |
| predio | predio_id; codigo_predio | Cada clave determina dirección, manzana_id, área y fuente_id. Dirección no es clave; no se guardan barrio_id, lote_id real ni nombre de fuente |
| construccion | construccion_id; codigo_construccion | Cada clave determina predio_id, uso_id, área construida y fuente_id. No se almacena manzana ni nombre de uso/fuente |
| avaluo_predial | avaluo_id; (predio_id,vigencia) | Cada clave determina valor_cop y fuente_id. Ni predio ni vigencia ni fuente solos determinan valor; no se duplica área/dirección del predio |

Con esas DF **cada determinante no trivial de la base es una clave**, por lo que todas las relaciones satisfacen 3FN, incluso BCNF respecto de las DF declaradas. Eso no atribuye 3FN automática a cualquier importación futura: una nueva regla de dominio puede añadir DF y obligar a revisar la demostración.

En las dos claves alternativas compuestas, ningún componente propio determina un atributo no primo: en huella una fuente puede tener muchos OBJECTID y un OBJECTID puede repetirse entre capturas; en avalúo un predio tiene varios años y un año varios predios. La guardia de naturaleza de fuente es una restricción entre relaciones, no una DF transitiva almacenada en cada tabla.

## 8. Evidencia de revisión y límite de aceptación

El [verificador de diseño](../gestion/fase_02/verificar_diseno.py) calcula cierres, minimalidad de las claves propuestas, BCNF de la base declarada y condiciones sin pérdida de los ejemplos; comprueba también atributos/FKs/tipos y correspondencia de artefactos. Salida: [VERIFICACION_FASE_02.json](../gestion/fase_02/VERIFICACION_FASE_02.json). No basta que ese cálculo pase: la base de DF se fundamenta en las reglas anteriores y en la revisión conceptual del dominio.

Las anomalías se eliminan por separar hechos y conservar las FKs, no mediante valores repetidos con diferentes IDs. Las uniones futuras deben respetar grano y vigencia; aun con tablas en 3FN, un join mal formulado puede duplicar un agregado. La ejecución y pruebas de integridad reales pertenecen a 03/04.
