-- SQL-08. GROUP BY + HAVING: comparación estricta, cantidad > umbral.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           4::integer AS umbral
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, m.codigo_manzana,
       COUNT(p.predio_id) AS cantidad_predios, q.umbral AS umbral_consultado,
       'SINTETICA'::text AS naturaleza_predios
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
GROUP BY b.codigo_sector, m.manzana_id, m.codigo_manzana, q.umbral
HAVING COUNT(p.predio_id) > q.umbral
ORDER BY m.codigo_manzana;
