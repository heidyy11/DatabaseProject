-- Ejecutar cada sentencia por separado. Son comprobaciones cartográficas de fase 03.
SELECT tipo_objeto, registros
FROM cartografia.v_conteos_cartograficos ORDER BY tipo_objeto;

SELECT identificador, codigo_origen, geom
FROM cartografia.v_objetos_mapa WHERE tipo_objeto='MANZANA'
ORDER BY codigo_origen;

SELECT identificador, codigo_origen, geom
FROM cartografia.v_objetos_mapa WHERE tipo_objeto='LOTE'
ORDER BY codigo_origen;

SELECT identificador, codigo_origen, geom
FROM cartografia.v_objetos_mapa WHERE tipo_objeto='HUELLA'
ORDER BY identificador;
