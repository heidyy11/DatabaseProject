-- SQL-06. Cada predio y su avalúo del año elegido, con fuente y cobertura.
-- El año se filtra en ON para conservar predios sin avalúo. Valor ausente = NULL.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           2026::integer AS vigencia,
           NULL::bigint AS predio_id
    -- PARAMETROS_FIN
)
SELECT p.predio_id, p.codigo_predio, p.direccion, m.codigo_manzana,
       q.vigencia AS vigencia_consultada, a.valor_cop,
       'COP'::text AS moneda, f.codigo AS codigo_fuente,
       f.nombre AS fuente, f.naturaleza,
       CASE WHEN a.avaluo_id IS NULL THEN 'SIN_AVALUO'
            ELSE 'CON_AVALUO' END AS estado_avaluo
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
JOIN predial.predio p ON p.manzana_id = m.manzana_id
LEFT JOIN predial.avaluo_predial a ON a.predio_id = p.predio_id
    AND a.vigencia = q.vigencia
LEFT JOIN predial.fuente_informacion f ON f.fuente_id = a.fuente_id
WHERE q.predio_id IS NULL OR p.predio_id = q.predio_id
ORDER BY m.codigo_manzana, p.codigo_predio;
