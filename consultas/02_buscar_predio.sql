-- SQL-02. Código exacto canónico o fragmento literal de dirección.
-- criterio: 'codigo' o 'direccion'. Porcentaje y subrayado se buscan literalmente.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           'codigo'::text AS criterio,
           'ACAD-P-0001'::text AS termino
    -- PARAMETROS_FIN
)
SELECT p.predio_id, p.codigo_predio, p.direccion, p.area_terreno_m2,
       m.codigo_manzana, b.codigo_sector, b.nombre AS barrio,
       f.codigo AS codigo_fuente, f.naturaleza
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
JOIN predial.fuente_informacion f ON f.fuente_id = p.fuente_id
WHERE NULLIF(btrim(q.termino), '') IS NOT NULL
  AND ((q.criterio = 'codigo' AND p.codigo_predio = upper(btrim(q.termino)))
    OR (q.criterio = 'direccion'
        AND strpos(lower(p.direccion), lower(btrim(q.termino))) > 0))
ORDER BY m.codigo_manzana, p.codigo_predio;
