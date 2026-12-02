-- SQL-07. Suma/promedio por manzana de UNA vigencia; cobertura explícita.
-- COUNT sobre identidades; NULL económico se conserva. No unir construcciones.
WITH parametros AS (
    -- PARAMETROS_INICIO
    SELECT '008103'::text AS codigo_sector,
           2026::integer AS vigencia
    -- PARAMETROS_FIN
)
SELECT b.codigo_sector, m.codigo_manzana, q.vigencia AS vigencia_consultada,
       COUNT(p.predio_id) AS predios_totales,
       COUNT(a.avaluo_id) AS predios_con_avaluo,
       COUNT(p.predio_id) - COUNT(a.avaluo_id) AS predios_sin_avaluo,
       ROUND(100.0 * COUNT(a.avaluo_id) / NULLIF(COUNT(p.predio_id), 0), 2)
           AS cobertura_porcentaje,
       SUM(a.valor_cop) AS suma_avaluos_cop,
       ROUND(AVG(a.valor_cop), 2) AS avaluo_promedio_cop,
       'SINTETICA'::text AS naturaleza_avaluos
FROM parametros q
JOIN predial.barrio b ON b.codigo_sector = q.codigo_sector
JOIN predial.manzana m ON m.barrio_id = b.barrio_id
LEFT JOIN predial.predio p ON p.manzana_id = m.manzana_id
LEFT JOIN predial.avaluo_predial a ON a.predio_id = p.predio_id
    AND a.vigencia = q.vigencia
GROUP BY b.codigo_sector, m.manzana_id, m.codigo_manzana, q.vigencia
ORDER BY m.codigo_manzana;
