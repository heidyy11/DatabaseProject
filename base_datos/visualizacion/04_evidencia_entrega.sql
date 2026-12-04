-- Lectura para evidencias. Ejecutar cada SELECT por separado en pgAdmin.
SELECT current_database() AS base, current_setting('server_version') AS postgresql,
       postgis_lib_version() AS postgis;

SELECT 'Barrio/sector' AS objeto, count(*) AS cantidad FROM predial.barrio
UNION ALL SELECT 'Manzanas', count(*) FROM predial.manzana
UNION ALL SELECT 'Lotes oficiales', count(*) FROM cartografia.lote
UNION ALL SELECT 'Huellas oficiales', count(*) FROM cartografia.huella_construccion
UNION ALL SELECT 'Grupos de código', count(*) FROM cartografia.construccion_cartografica
UNION ALL SELECT 'Predios académicos', count(*) FROM predial.predio
UNION ALL SELECT 'Construcciones académicas', count(*) FROM predial.construccion
UNION ALL SELECT 'Avalúos académicos', count(*) FROM predial.avaluo_predial;

SELECT count(*) AS geometrias, bool_and(ST_IsValid(geom)) AS todas_validas,
       min(ST_SRID(geom)) AS srid_minimo, max(ST_SRID(geom)) AS srid_maximo
FROM cartografia.v_objetos_mapa;

SELECT vigencia, count(*) AS avaluos, sum(valor_cop) AS total_cop
FROM predial.avaluo_predial GROUP BY vigencia ORDER BY vigencia;
