-- SQL-05. Área de terreno de predios académicos, sin unir construcciones.
-- Promedio presentado con dos decimales. Sin predios: cantidad 0 y áreas NULL.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           NULL::text AS codigo_manzana
    -- PARAMETROS_FIN
)
SELECT q.codigo_sector, q.codigo_manzana AS filtro_manzana,
       COUNT(p.predio_id) AS cantidad_predios,
       SUM(p.area_terreno_m2) AS area_total_m2,
       ROUND(AVG(p.area_terreno_m2), 2) AS area_promedio_m2,
       'SINTETICA'::text AS naturaleza_areas
FROM parametros q
LEFT JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
LEFT JOIN predial.manzana m ON m.barrio_id = b.barrio_id
    AND (q.codigo_manzana IS NULL OR m.codigo_manzana = q.codigo_manzana)
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY q.codigo_sector, q.codigo_manzana;
