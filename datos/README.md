# Datos oficiales y muestra académica

Captura 2026-12-01, ámbito **008103 LA MERCED, Santa Fe, Bogotá**. Los documentos de investigación de 01 son históricos; la instantánea usada en la instalación es la de esta carpeta.

`oficiales/` contiene GeoJSON de sector (1), manzanas (9), lotes (125) y huellas (516), más respuestas REST/catálogos y [manifiesto](oficiales/MANIFIESTO.json) de URLs, filtros, fechas, formatos, licencia declarada y SHA-256. Entidad productora: UAECD; difusión mediante Catastro Bogotá/IDECA/Datos Abiertos Bogotá. Los campos extraídos se limitan a códigos, referencias, pisos/altura y geometría; no incluyen propietarios ni identificadores personales. Las capas declaran fecha de datos 2026-10-25. Se conservan 123 grupos de código sin reducir las 516 filas geométricas.

`muestra/` contiene [muestra_academica.json](muestra/muestra_academica.json) y [manifiesto](muestra/MANIFIESTO.json): quince predios, ocho construcciones, quince avalúos en COP de vigencia 2026 y cuatro usos. **Todo este conjunto es sintético**, sin relación con inmuebles individuales reales. Solo comparte tres manzanas oficiales como contexto. No tiene CHIP, dirección real ni FK a lote oficial.

El generador `base_datos/carga/preparar_datos.py` versión 1.0 usa `Random(8103)` y áreas en centésimas de m². Los predios se reparten 5/5/5 en las primeras tres manzanas ordenadas por código. El valor ficticio es `área_terreno × 1500000 + suma_áreas_construidas × 1100000` COP. Los coeficientes son arbitrarios académicos: **no estiman precios ni avalúos oficiales**. El catálogo de usos también es académico, no clasificación oficial del servicio.

La fuente `ACAD_GENERADOR_V1_8103` registra procedimiento, versión, semilla y hash de muestra. `ACAD_REGISTRO_MANUAL_V1` queda preparada para futuras altas académicas manuales; no atribuye esas altas al generador. Regenerar desde la instantánea conservada produjo hashes idénticos de muestra y carga; [evidencia](../evidencias/fase_03/REPRODUCIBILIDAD.json).

Los indicadores agregados económicos de manzana no se incorporaron. Los conteos de capas y áreas de diferencias de borde son datos derivados de diagnóstico, almacenados/documentados aparte; no son avalúos individuales.

Condiciones: atribuir UAECD/IDECA y documentar cambios. Hay discrepancia de licencia de manzana entre CC BY 4.0 y CC BY-SA 4.0, tratada operativamente mediante atribución y CompartirIgual para las contribuciones cartográficas derivadas de manzana; se conserva la discrepancia sin inventar aclaración oficial. Véase LICENCIAS_Y_ATRIBUCION.md y documentacion/CONDICIONES_CARTOGRAFIA_PUBLICACION.md. No se presenta la descarga como permiso irrestricto de publicación. La falta de publicación se refiere a la fase 03 histórica. La selección para la entrega en repositorio de fase 07 se documenta en las condiciones y conserva las atribuciones.
