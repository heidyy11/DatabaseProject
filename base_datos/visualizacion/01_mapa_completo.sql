-- Ejecutar en Query Tool de pgAdmin; abrir el visor de la columna geom.
-- Referencia OFICIAL del sector. Los predios/avalúos académicos no se localizan sobre lotes reales.
SELECT tipo_objeto, identificador, codigo_origen, codigo_manzana, codigo_fuente, geom
FROM cartografia.v_objetos_mapa
ORDER BY tipo_objeto, identificador;
