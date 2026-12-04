-- Reglas entre tablas y claves estables, correspondientes a RN-03/07/08/24.
BEGIN;
CREATE FUNCTION predial.validar_fuente() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,predial AS $func$
DECLARE clase text;
BEGIN
 SELECT naturaleza INTO clase FROM predial.fuente_informacion WHERE fuente_id=NEW.fuente_id;
 IF NOT FOUND THEN
  RAISE EXCEPTION 'Fuente inexistente' USING ERRCODE='23503', CONSTRAINT='fk_fuente_existente';
 END IF;
 IF clase<>TG_ARGV[0] THEN
  RAISE EXCEPTION 'Naturaleza de fuente incompatible con %', TG_TABLE_NAME USING ERRCODE='23514', CONSTRAINT='ck_naturaleza_fuente';
 END IF;
 RETURN NEW;
END $func$;

CREATE FUNCTION predial.fuente_inmutable() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $func$
BEGIN
 IF NEW IS DISTINCT FROM OLD THEN
  RAISE EXCEPTION 'Fuente inmutable: cree una nueva captura/corrección documentada' USING ERRCODE='23514', CONSTRAINT='ck_fuente_inmutable';
 END IF;
 RETURN NEW;
END $func$;

CREATE FUNCTION predial.claves_inmutables() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $func$
DECLARE clave text;
BEGIN
 FOREACH clave IN ARRAY TG_ARGV LOOP
  IF to_jsonb(NEW)->clave IS DISTINCT FROM to_jsonb(OLD)->clave THEN
   RAISE EXCEPTION 'Clave inmutable: %.%', TG_TABLE_NAME,clave USING ERRCODE='23514', CONSTRAINT='ck_clave_inmutable';
  END IF;
 END LOOP;
 RETURN NEW;
END $func$;

CREATE FUNCTION predial.validar_pertenencia_codigo() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,predial,cartografia AS $func$
DECLARE padre text; hijo text; longitud integer;
BEGIN
 IF TG_TABLE_NAME='manzana' THEN
  SELECT codigo_sector INTO padre FROM predial.barrio WHERE barrio_id=NEW.barrio_id;
  hijo:=NEW.codigo_manzana; longitud:=6;
 ELSIF TG_TABLE_NAME='lote' THEN
  SELECT codigo_manzana INTO padre FROM predial.manzana WHERE manzana_id=NEW.manzana_id;
  hijo:=NEW.codigo_lote; longitud:=9;
 ELSIF TG_TABLE_NAME='construccion_cartografica' THEN
  SELECT codigo_lote INTO padre FROM cartografia.lote WHERE lote_id=NEW.lote_id;
  hijo:=NEW.codigo_construccion_origen; longitud:=12;
 END IF;
 IF padre IS NOT NULL AND left(hijo,longitud)<>padre THEN
  RAISE EXCEPTION 'Código incompatible con su padre en %',TG_TABLE_NAME USING ERRCODE='23514', CONSTRAINT='ck_pertenencia_codigo';
 END IF;
 RETURN NEW;
END $func$;

CREATE TRIGGER tr_05_fuente_inmutable BEFORE UPDATE ON predial.fuente_informacion FOR EACH ROW EXECUTE FUNCTION predial.fuente_inmutable();
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON predial.barrio FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('OFICIAL');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON predial.manzana FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('OFICIAL');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON cartografia.lote FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('OFICIAL');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON cartografia.huella_construccion FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('OFICIAL');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON predial.predio FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('SINTETICA');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON predial.construccion FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('SINTETICA');
CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON predial.avaluo_predial FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('SINTETICA');
CREATE TRIGGER tr_20_pertenencia BEFORE INSERT OR UPDATE ON predial.manzana FOR EACH ROW EXECUTE FUNCTION predial.validar_pertenencia_codigo();
CREATE TRIGGER tr_20_pertenencia BEFORE INSERT OR UPDATE ON cartografia.lote FOR EACH ROW EXECUTE FUNCTION predial.validar_pertenencia_codigo();
CREATE TRIGGER tr_20_pertenencia BEFORE INSERT OR UPDATE ON cartografia.construccion_cartografica FOR EACH ROW EXECUTE FUNCTION predial.validar_pertenencia_codigo();
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.barrio FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('barrio_id','codigo_sector');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.manzana FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('manzana_id','codigo_manzana');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON cartografia.lote FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('lote_id','codigo_lote');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON cartografia.construccion_cartografica FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('codigo_construccion_origen');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON cartografia.huella_construccion FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('huella_id','fuente_id','objectid_origen');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.uso FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('uso_id','codigo','nombre');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.predio FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('predio_id','codigo_predio');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.construccion FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('construccion_id','codigo_construccion');
CREATE TRIGGER tr_30_claves BEFORE UPDATE ON predial.avaluo_predial FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables('avaluo_id','predio_id','vigencia');
COMMIT;
