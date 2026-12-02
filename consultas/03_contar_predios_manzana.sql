-- SQL-03. Incluye manzanas con cero predios académicos.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, b.nombre AS barrio, m.codigo_manzana,
       COUNT(p.predio_id) AS cantidad_predios,
       'SINTETICA'::text AS naturaleza_predios
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY b.codigo_sector, b.nombre, m.manzana_id, m.codigo_manzana
ORDER BY m.codigo_manzana;
