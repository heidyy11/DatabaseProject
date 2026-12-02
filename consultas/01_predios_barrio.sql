-- SQL-01. Predios académicos del barrio y sus direcciones.
-- Editar únicamente los valores de la CTE parametros para uso manual en pgAdmin.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, b.nombre AS barrio, m.codigo_manzana,
       p.predio_id, p.codigo_predio, p.direccion, p.area_terreno_m2,
       f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.fuente_informacion f ON f.fuente_id = p.fuente_id
ORDER BY m.codigo_manzana, p.codigo_predio;
