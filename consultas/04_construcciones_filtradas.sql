-- SQL-04. Filtros opcionales combinados con AND; límites de área inclusivos, m².
-- NULL desactiva el filtro. predio_id/uso_id son identidades de la base actual.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           NULL::bigint AS predio_id,
           NULL::smallint AS uso_id,
           NULL::numeric AS area_min_m2,
           NULL::numeric AS area_max_m2
    -- PARAMETROS_FIN
)
SELECT c.construccion_id, c.codigo_construccion,
       p.predio_id, p.codigo_predio, p.direccion, m.codigo_manzana,
       u.uso_id, u.codigo AS codigo_uso, u.nombre AS uso,
       c.area_construida_m2, f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.construccion c ON c.predio_id = p.predio_id
JOIN predial.uso u ON u.uso_id = c.uso_id
JOIN predial.fuente_informacion f ON f.fuente_id = c.fuente_id
WHERE (q.predio_id IS NULL OR c.predio_id = q.predio_id)
  AND (q.uso_id IS NULL OR c.uso_id = q.uso_id)
  AND (q.area_min_m2 IS NULL OR c.area_construida_m2 >= q.area_min_m2)
  AND (q.area_max_m2 IS NULL OR c.area_construida_m2 <= q.area_max_m2)
ORDER BY p.codigo_predio, c.codigo_construccion;
