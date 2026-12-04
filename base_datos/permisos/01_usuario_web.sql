-- Requiere el rol dedicado merced_web creado por entorno/preparar_web.py.
-- Aplicar solo en la base la_merced; no altera tablas/datos ni roles ajenos.
BEGIN;
GRANT CONNECT ON DATABASE la_merced TO merced_web;
GRANT USAGE ON SCHEMA predial TO merced_web;
GRANT SELECT ON predial.barrio, predial.manzana,
    predial.predio, predial.fuente_informacion TO merced_web;
GRANT INSERT (codigo_predio,direccion,manzana_id,area_terreno_m2,fuente_id)
    ON predial.predio TO merced_web;
GRANT USAGE ON SEQUENCE predial.predio_predio_id_seq TO merced_web;
COMMIT;
