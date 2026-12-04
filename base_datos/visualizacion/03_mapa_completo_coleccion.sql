-- Ejecutar en una pestaña Query Tool NUEVA sobre la base la_merced.
-- Abrir el icono geométrico del encabezado mapa_completo en Data Output.
-- Una fila contiene las 651 geometrías; Home ajusta el ámbito completo.
-- Solo visualización: no modifica ni disuelve las geometrías almacenadas.
SELECT
    'La Merced' AS barrio,
    COUNT(*) AS objetos_incluidos,
    ST_Collect(geom) AS mapa_completo
FROM cartografia.v_objetos_mapa;
