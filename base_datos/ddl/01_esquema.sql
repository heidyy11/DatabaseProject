-- Esquema del proyecto La Merced. Generado desde modelo_datos.json.
-- Aplicar solo en una base dedicada sin esquemas predial/cartografia existentes.
BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA public;
CREATE SCHEMA predial;
CREATE SCHEMA cartografia;

CREATE TABLE predial.fuente_informacion (
    fuente_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo varchar(60) NOT NULL,
    nombre varchar(180) NOT NULL,
    entidad_responsable varchar(180) NOT NULL,
    url text,
    fecha_consulta date NOT NULL,
    fecha_datos date,
    version_datos varchar(100) NOT NULL,
    naturaleza varchar(9) NOT NULL,
    licencia_codigo varchar(40) NOT NULL,
    condiciones_uso text NOT NULL,
    metodo_obtencion text NOT NULL,
    CONSTRAINT pk_fuente_informacion PRIMARY KEY (fuente_id),
    CONSTRAINT uq_fuente_informacion_01 UNIQUE (codigo),
    CONSTRAINT ck_id_fuente_id CHECK (fuente_id>0),
    CONSTRAINT ck_texto_codigo CHECK (codigo=btrim(codigo) AND codigo<>''),
    CONSTRAINT ck_texto_nombre CHECK (nombre=btrim(nombre) AND nombre<>''),
    CONSTRAINT ck_texto_entidad_responsable CHECK (entidad_responsable=btrim(entidad_responsable) AND entidad_responsable<>''),
    CONSTRAINT ck_texto_url CHECK (url=btrim(url) AND url<>''),
    CONSTRAINT ck_texto_version_datos CHECK (version_datos=btrim(version_datos) AND version_datos<>''),
    CONSTRAINT ck_texto_naturaleza CHECK (naturaleza=btrim(naturaleza) AND naturaleza<>''),
    CONSTRAINT ck_texto_licencia_codigo CHECK (licencia_codigo=btrim(licencia_codigo) AND licencia_codigo<>''),
    CONSTRAINT ck_texto_condiciones_uso CHECK (condiciones_uso=btrim(condiciones_uso) AND condiciones_uso<>''),
    CONSTRAINT ck_texto_metodo_obtencion CHECK (metodo_obtencion=btrim(metodo_obtencion) AND metodo_obtencion<>''),
    CONSTRAINT ck_fuente_codigo CHECK (codigo ~ '^[A-Z0-9][A-Z0-9_-]*$'),
    CONSTRAINT ck_fuente_naturaleza CHECK (naturaleza IN ('OFICIAL','SINTETICA')),
    CONSTRAINT ck_fuente_url CHECK (url IS NULL OR url ~ '^https?://[^[:space:]]+$'),
    CONSTRAINT ck_fuente_url_oficial CHECK (naturaleza <> 'OFICIAL' OR url IS NOT NULL)
);
COMMENT ON TABLE predial.fuente_informacion IS 'Recurso/versionado de origen o procedimiento sintético reproducible. Una nueva captura o cambio de método crea otra fuente; no se reescribe la procedencia usada.';

CREATE TABLE predial.barrio (
    barrio_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo_sector varchar(6) NOT NULL,
    nombre varchar(100) NOT NULL,
    geom geometry(MultiPolygon,4326) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_barrio PRIMARY KEY (barrio_id),
    CONSTRAINT uq_barrio_01 UNIQUE (codigo_sector),
    CONSTRAINT ck_id_barrio_id CHECK (barrio_id>0),
    CONSTRAINT ck_texto_codigo_sector CHECK (codigo_sector=btrim(codigo_sector) AND codigo_sector<>''),
    CONSTRAINT ck_texto_nombre CHECK (nombre=btrim(nombre) AND nombre<>''),
    CONSTRAINT ck_geometria CHECK (NOT public.ST_IsEmpty(geom) AND public.ST_IsValid(geom) AND public.ST_NDims(geom)=2),
    CONSTRAINT ck_sector_codigo CHECK (codigo_sector ~ '^[0-9]{6}$')
);
COMMENT ON TABLE predial.barrio IS 'Unidad territorial operativa del proyecto, identificada por sector catastral; geometría oficial de contexto.';

CREATE TABLE predial.manzana (
    manzana_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    barrio_id bigint NOT NULL,
    codigo_manzana varchar(9) NOT NULL,
    geom geometry(MultiPolygon,4326) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_manzana PRIMARY KEY (manzana_id),
    CONSTRAINT uq_manzana_01 UNIQUE (codigo_manzana),
    CONSTRAINT ck_id_manzana_id CHECK (manzana_id>0),
    CONSTRAINT ck_texto_codigo_manzana CHECK (codigo_manzana=btrim(codigo_manzana) AND codigo_manzana<>''),
    CONSTRAINT ck_geometria CHECK (NOT public.ST_IsEmpty(geom) AND public.ST_IsValid(geom) AND public.ST_NDims(geom)=2),
    CONSTRAINT ck_manzana_codigo CHECK (codigo_manzana ~ '^[0-9]{9}$')
);
COMMENT ON TABLE predial.manzana IS 'Manzana oficial dentro del barrio; compartida como contexto territorial por cartografía y predios académicos.';

CREATE TABLE cartografia.lote (
    lote_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    manzana_id bigint NOT NULL,
    codigo_lote varchar(12) NOT NULL,
    geom geometry(MultiPolygon,4326) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_lote PRIMARY KEY (lote_id),
    CONSTRAINT uq_lote_01 UNIQUE (codigo_lote),
    CONSTRAINT ck_id_lote_id CHECK (lote_id>0),
    CONSTRAINT ck_texto_codigo_lote CHECK (codigo_lote=btrim(codigo_lote) AND codigo_lote<>''),
    CONSTRAINT ck_geometria CHECK (NOT public.ST_IsEmpty(geom) AND public.ST_IsValid(geom) AND public.ST_NDims(geom)=2),
    CONSTRAINT ck_lote_codigo CHECK (codigo_lote ~ '^[0-9]{12}$')
);
COMMENT ON TABLE cartografia.lote IS 'Lote oficial de referencia cartográfica. No equivale a un predio académico ni recibe avalúos sintéticos.';

CREATE TABLE cartografia.construccion_cartografica (
    codigo_construccion_origen varchar(25) NOT NULL,
    lote_id bigint NOT NULL,
    CONSTRAINT pk_construccion_cartografica PRIMARY KEY (codigo_construccion_origen),
    CONSTRAINT ck_texto_codigo_construccion_origen CHECK (codigo_construccion_origen=btrim(codigo_construccion_origen) AND codigo_construccion_origen<>''),
    CONSTRAINT ck_grupo_codigo CHECK (codigo_construccion_origen ~ '^[0-9]{25}$')
);
COMMENT ON TABLE cartografia.construccion_cartografica IS 'Agrupación por código de construcción de la fuente y su lote. El nombre no certifica un edificio físico único. Se obtiene de huellas de la instantánea seleccionada.';

CREATE TABLE cartografia.huella_construccion (
    huella_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo_construccion_origen varchar(25) NOT NULL,
    fuente_id bigint NOT NULL,
    objectid_origen bigint NOT NULL,
    pisos_origen smallint,
    altura_origen double precision,
    geom geometry(MultiPolygon,4326) NOT NULL,
    CONSTRAINT pk_huella_construccion PRIMARY KEY (huella_id),
    CONSTRAINT uq_huella_construccion_01 UNIQUE (fuente_id, objectid_origen),
    CONSTRAINT ck_id_huella_id CHECK (huella_id>0),
    CONSTRAINT ck_texto_codigo_construccion_origen CHECK (codigo_construccion_origen=btrim(codigo_construccion_origen) AND codigo_construccion_origen<>''),
    CONSTRAINT ck_geometria CHECK (NOT public.ST_IsEmpty(geom) AND public.ST_IsValid(geom) AND public.ST_NDims(geom)=2),
    CONSTRAINT ck_objectid_positivo CHECK (objectid_origen > 0),
    CONSTRAINT ck_altura_finita CHECK (altura_origen NOT IN ('NaN'::double precision,'Infinity'::double precision,'-Infinity'::double precision))
);
COMMENT ON TABLE cartografia.huella_construccion IS 'Una fila geométrica del servicio de construcción, sin fusionar filas por código. Procedencia inequívoca por fuente y OBJECTID.';

CREATE TABLE predial.uso (
    uso_id smallint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo varchar(30) NOT NULL,
    nombre varchar(80) NOT NULL,
    CONSTRAINT pk_uso PRIMARY KEY (uso_id),
    CONSTRAINT uq_uso_01 UNIQUE (codigo),
    CONSTRAINT uq_uso_02 UNIQUE (nombre),
    CONSTRAINT ck_id_uso_id CHECK (uso_id>0),
    CONSTRAINT ck_texto_codigo CHECK (codigo=btrim(codigo) AND codigo<>''),
    CONSTRAINT ck_texto_nombre CHECK (nombre=btrim(nombre) AND nombre<>''),
    CONSTRAINT ck_uso_codigo CHECK (codigo ~ '^[A-Z][A-Z_]*$')
);
COMMENT ON TABLE predial.uso IS 'Catálogo controlado por el proyecto para la muestra académica; no se presenta como código oficial de uso catastral.';

CREATE TABLE predial.predio (
    predio_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo_predio varchar(32) NOT NULL,
    direccion varchar(160) NOT NULL,
    manzana_id bigint NOT NULL,
    area_terreno_m2 numeric(12,2) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_predio PRIMARY KEY (predio_id),
    CONSTRAINT uq_predio_01 UNIQUE (codigo_predio),
    CONSTRAINT ck_id_predio_id CHECK (predio_id>0),
    CONSTRAINT ck_texto_codigo_predio CHECK (codigo_predio=btrim(codigo_predio) AND codigo_predio<>''),
    CONSTRAINT ck_texto_direccion CHECK (direccion=btrim(direccion) AND direccion<>''),
    CONSTRAINT ck_predio_codigo CHECK (codigo_predio ~ '^ACAD-P-[0-9]{4,25}$'),
    CONSTRAINT ck_predio_direccion CHECK (direccion LIKE 'DIRECCIÓN ACADÉMICA %'),
    CONSTRAINT ck_area_terreno CHECK (area_terreno_m2 > 0 AND area_terreno_m2 NOT IN ('NaN'::numeric,'Infinity'::numeric))
);
COMMENT ON TABLE predial.predio IS 'Predio sintético de muestra dentro de una manzana real de contexto; no identifica un inmueble real ni enlaza a lote oficial.';

CREATE TABLE predial.construccion (
    construccion_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    codigo_construccion varchar(32) NOT NULL,
    predio_id bigint NOT NULL,
    uso_id smallint NOT NULL,
    area_construida_m2 numeric(12,2) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_construccion PRIMARY KEY (construccion_id),
    CONSTRAINT uq_construccion_01 UNIQUE (codigo_construccion),
    CONSTRAINT ck_id_construccion_id CHECK (construccion_id>0),
    CONSTRAINT ck_texto_codigo_construccion CHECK (codigo_construccion=btrim(codigo_construccion) AND codigo_construccion<>''),
    CONSTRAINT ck_construccion_codigo CHECK (codigo_construccion ~ '^ACAD-C-[0-9]{4,25}$'),
    CONSTRAINT ck_area_construida CHECK (area_construida_m2 > 0 AND area_construida_m2 NOT IN ('NaN'::numeric,'Infinity'::numeric))
);
COMMENT ON TABLE predial.construccion IS 'Construcción sintética ligada a un solo predio académico para cumplir el taller. No se confunde con huella oficial.';

CREATE TABLE predial.avaluo_predial (
    avaluo_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    predio_id bigint NOT NULL,
    vigencia smallint NOT NULL,
    valor_cop numeric(16,2) NOT NULL,
    fuente_id bigint NOT NULL,
    CONSTRAINT pk_avaluo_predial PRIMARY KEY (avaluo_id),
    CONSTRAINT uq_avaluo_predial_01 UNIQUE (predio_id, vigencia),
    CONSTRAINT ck_id_avaluo_id CHECK (avaluo_id>0),
    CONSTRAINT ck_vigencia CHECK (vigencia BETWEEN 1900 AND 9999),
    CONSTRAINT ck_valor_cop CHECK (valor_cop > 0 AND valor_cop NOT IN ('NaN'::numeric,'Infinity'::numeric))
);
COMMENT ON TABLE predial.avaluo_predial IS 'Valor sintético total en COP de un predio académico para una vigencia anual; un valor seleccionado por predio/año, con fuente propia.';

ALTER TABLE predial.manzana ADD CONSTRAINT fk_rel_01 FOREIGN KEY (barrio_id) REFERENCES predial.barrio (barrio_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE cartografia.lote ADD CONSTRAINT fk_rel_02 FOREIGN KEY (manzana_id) REFERENCES predial.manzana (manzana_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE cartografia.construccion_cartografica ADD CONSTRAINT fk_rel_03 FOREIGN KEY (lote_id) REFERENCES cartografia.lote (lote_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE cartografia.huella_construccion ADD CONSTRAINT fk_rel_04 FOREIGN KEY (codigo_construccion_origen) REFERENCES cartografia.construccion_cartografica (codigo_construccion_origen) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.predio ADD CONSTRAINT fk_rel_05 FOREIGN KEY (manzana_id) REFERENCES predial.manzana (manzana_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.construccion ADD CONSTRAINT fk_rel_06 FOREIGN KEY (predio_id) REFERENCES predial.predio (predio_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.avaluo_predial ADD CONSTRAINT fk_rel_07 FOREIGN KEY (predio_id) REFERENCES predial.predio (predio_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.construccion ADD CONSTRAINT fk_rel_08 FOREIGN KEY (uso_id) REFERENCES predial.uso (uso_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.barrio ADD CONSTRAINT fk_rel_09 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.manzana ADD CONSTRAINT fk_rel_10 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE cartografia.lote ADD CONSTRAINT fk_rel_11 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE cartografia.huella_construccion ADD CONSTRAINT fk_rel_12 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.predio ADD CONSTRAINT fk_rel_13 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.construccion ADD CONSTRAINT fk_rel_14 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE predial.avaluo_predial ADD CONSTRAINT fk_rel_15 FOREIGN KEY (fuente_id) REFERENCES predial.fuente_informacion (fuente_id) ON DELETE RESTRICT ON UPDATE RESTRICT;
CREATE INDEX ix_rel_01 ON predial.manzana (barrio_id);
CREATE INDEX ix_rel_02 ON cartografia.lote (manzana_id);
CREATE INDEX ix_rel_03 ON cartografia.construccion_cartografica (lote_id);
CREATE INDEX ix_rel_04 ON cartografia.huella_construccion (codigo_construccion_origen);
CREATE INDEX ix_rel_05 ON predial.predio (manzana_id);
CREATE INDEX ix_rel_06 ON predial.construccion (predio_id);
CREATE INDEX ix_rel_08 ON predial.construccion (uso_id);
CREATE INDEX ix_rel_09 ON predial.barrio (fuente_id);
CREATE INDEX ix_rel_10 ON predial.manzana (fuente_id);
CREATE INDEX ix_rel_11 ON cartografia.lote (fuente_id);
CREATE INDEX ix_rel_13 ON predial.predio (fuente_id);
CREATE INDEX ix_rel_14 ON predial.construccion (fuente_id);
CREATE INDEX ix_rel_15 ON predial.avaluo_predial (fuente_id);
CREATE INDEX ix_barrio_geom ON predial.barrio USING gist (geom);
CREATE INDEX ix_manzana_geom ON predial.manzana USING gist (geom);
CREATE INDEX ix_lote_geom ON cartografia.lote USING gist (geom);
CREATE INDEX ix_huella_construccion_geom ON cartografia.huella_construccion USING gist (geom);
COMMIT;
