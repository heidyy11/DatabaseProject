-- Vistas mínimas para inspección en pgAdmin. No sustituyen las ocho consultas de fase 04.
BEGIN;
CREATE VIEW cartografia.v_objetos_mapa AS
 SELECT 'BARRIO'::text AS tipo_objeto, 'B:'||b.barrio_id AS identificador,
        b.codigo_sector::text AS codigo_origen, NULL::text AS codigo_manzana,
        f.codigo::text AS codigo_fuente, b.geom
 FROM predial.barrio b JOIN predial.fuente_informacion f USING(fuente_id)
 WHERE b.codigo_sector='008103'
 UNION ALL
 SELECT 'MANZANA','M:'||m.manzana_id,m.codigo_manzana,m.codigo_manzana,f.codigo,m.geom
 FROM predial.manzana m JOIN predial.barrio b USING(barrio_id)
 JOIN predial.fuente_informacion f ON f.fuente_id=m.fuente_id
 WHERE b.codigo_sector='008103'
 UNION ALL
 SELECT 'LOTE','L:'||l.lote_id,l.codigo_lote,m.codigo_manzana,f.codigo,l.geom
 FROM cartografia.lote l JOIN predial.manzana m USING(manzana_id)
 JOIN predial.barrio b USING(barrio_id)
 JOIN predial.fuente_informacion f ON f.fuente_id=l.fuente_id
 WHERE b.codigo_sector='008103'
 UNION ALL
 SELECT 'HUELLA','H:'||h.huella_id,h.codigo_construccion_origen,m.codigo_manzana,f.codigo,h.geom
 FROM cartografia.huella_construccion h
 JOIN cartografia.construccion_cartografica c USING(codigo_construccion_origen)
 JOIN cartografia.lote l USING(lote_id)
 JOIN predial.manzana m USING(manzana_id) JOIN predial.barrio b USING(barrio_id)
 JOIN predial.fuente_informacion f ON f.fuente_id=h.fuente_id
 WHERE b.codigo_sector='008103';

CREATE VIEW cartografia.v_conteos_cartograficos AS
 SELECT tipo_objeto,count(*) AS registros
 FROM cartografia.v_objetos_mapa GROUP BY tipo_objeto
 UNION ALL
 SELECT 'GRUPO_CODIGO',count(*)
 FROM cartografia.construccion_cartografica c JOIN cartografia.lote l USING(lote_id)
 JOIN predial.manzana m USING(manzana_id) JOIN predial.barrio b USING(barrio_id)
 WHERE b.codigo_sector='008103';
COMMENT ON VIEW cartografia.v_objetos_mapa IS 'Referencia oficial de La Merced. UNION ALL conserva cada huella; no contiene geometrías de predios académicos.';
COMMENT ON VIEW cartografia.v_conteos_cartograficos IS 'Conteos de referencia, no predios ni edificios únicos. La fuente y fecha se consultan en fuente_informacion/manifiesto.';
COMMIT;
