"""Materializa el diseño aprobado en SQL revisable. No se conecta a la base."""
from pathlib import Path
import json
import re

RAIZ = Path(__file__).resolve().parents[2]
M = json.loads((RAIZ / "documentacion/modelo_datos.json").read_text(encoding="utf-8"))


def literal(texto):
    return "'" + texto.replace("'", "''") + "'"


def main():
    salida = ["-- Esquema del proyecto La Merced. Generado desde modelo_datos.json.", "-- Aplicar solo en una base dedicada sin esquemas predial/cartografia existentes.", "BEGIN;", "CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA public;", "CREATE SCHEMA predial;", "CREATE SCHEMA cartografia;", ""]
    extras = {
        "fuente_informacion":["CONSTRAINT ck_fuente_codigo CHECK (codigo ~ '^[A-Z0-9][A-Z0-9_-]*$')", "CONSTRAINT ck_fuente_naturaleza CHECK (naturaleza IN ('OFICIAL','SINTETICA'))", "CONSTRAINT ck_fuente_url CHECK (url IS NULL OR url ~ '^https?://[^[:space:]]+$')", "CONSTRAINT ck_fuente_url_oficial CHECK (naturaleza <> 'OFICIAL' OR url IS NOT NULL)"],
        "barrio":["CONSTRAINT ck_sector_codigo CHECK (codigo_sector ~ '^[0-9]{6}$')"],
        "manzana":["CONSTRAINT ck_manzana_codigo CHECK (codigo_manzana ~ '^[0-9]{9}$')"],
        "lote":["CONSTRAINT ck_lote_codigo CHECK (codigo_lote ~ '^[0-9]{12}$')"],
        "construccion_cartografica":["CONSTRAINT ck_grupo_codigo CHECK (codigo_construccion_origen ~ '^[0-9]{25}$')"],
        "huella_construccion":["CONSTRAINT ck_objectid_positivo CHECK (objectid_origen > 0)", "CONSTRAINT ck_altura_finita CHECK (altura_origen NOT IN ('NaN'::double precision,'Infinity'::double precision,'-Infinity'::double precision))"],
        "uso":["CONSTRAINT ck_uso_codigo CHECK (codigo ~ '^[A-Z][A-Z_]*$')"],
        "predio":["CONSTRAINT ck_predio_codigo CHECK (codigo_predio ~ '^ACAD-P-[0-9]{4,25}$')", "CONSTRAINT ck_predio_direccion CHECK (direccion LIKE 'DIRECCIÓN ACADÉMICA %')", "CONSTRAINT ck_area_terreno CHECK (area_terreno_m2 > 0 AND area_terreno_m2 NOT IN ('NaN'::numeric,'Infinity'::numeric))"],
        "construccion":["CONSTRAINT ck_construccion_codigo CHECK (codigo_construccion ~ '^ACAD-C-[0-9]{4,25}$')", "CONSTRAINT ck_area_construida CHECK (area_construida_m2 > 0 AND area_construida_m2 NOT IN ('NaN'::numeric,'Infinity'::numeric))"],
        "avaluo_predial":["CONSTRAINT ck_vigencia CHECK (vigencia BETWEEN 1900 AND 9999)", "CONSTRAINT ck_valor_cop CHECK (valor_cop > 0 AND valor_cop NOT IN ('NaN'::numeric,'Infinity'::numeric))"]
    }
    for t in M["tablas"]:
        nombre = t["nombre"]; corto = nombre.split(".")[1]
        if not all(re.fullmatch(r"[a-z_][a-z0-9_]*", n) for n in nombre.split(".")):
            raise ValueError("Identificador inesperado en modelo")
        lineas=[]
        for n,tipo,nulo,_,_ in t["campos"]:
            identidad=" GENERATED ALWAYS AS IDENTITY" if n in t["pk"] and tipo in ["bigint","smallint"] else ""
            lineas.append(f"    {n} {tipo}{identidad}" + (" NOT NULL" if not nulo else ""))
        lineas.append(f"    CONSTRAINT pk_{corto} PRIMARY KEY ({', '.join(t['pk'])})")
        for i,k in enumerate(t["unicas"],1):
            lineas.append(f"    CONSTRAINT uq_{corto}_{i:02d} UNIQUE ({', '.join(k)})")
        for n,tipo,_,_,_ in t["campos"]:
            if tipo.startswith("varchar") or tipo=="text":
                lineas.append(f"    CONSTRAINT ck_texto_{n} CHECK ({n}=btrim({n}) AND {n}<>'')")
            if n in t["pk"] and tipo in ["bigint","smallint"]:
                lineas.append(f"    CONSTRAINT ck_id_{n} CHECK ({n}>0)")
            if n=="geom":
                lineas.append("    CONSTRAINT ck_geometria CHECK (NOT public.ST_IsEmpty(geom) AND public.ST_IsValid(geom) AND public.ST_NDims(geom)=2)")
        lineas += ["    " + x for x in extras[corto]]
        salida += ["CREATE TABLE " + nombre + " (", ",\n".join(lineas), ");", "COMMENT ON TABLE " + nombre + " IS " + literal(t["descripcion"]) + ";", ""]
    for r in M["relaciones"]:
        salida.append(f"ALTER TABLE {r['hija']} ADD CONSTRAINT fk_{r['id'].lower().replace('-','_')} FOREIGN KEY ({', '.join(r['campos_hija'])}) REFERENCES {r['padre']} ({', '.join(r['campos_padre'])}) ON DELETE RESTRICT ON UPDATE RESTRICT;")
    for r in M["relaciones"]:
        t=next(t for t in M["tablas"] if t["nombre"]==r["hija"])
        if not any(k[:len(r["campos_hija"])]==r["campos_hija"] for k in [t["pk"]]+t["unicas"]):
            salida.append(f"CREATE INDEX ix_{r['id'].lower().replace('-','_')} ON {r['hija']} ({', '.join(r['campos_hija'])});")
    for t in M["tablas"]:
        if any(c[0]=="geom" for c in t["campos"]):
            salida.append(f"CREATE INDEX ix_{t['nombre'].split('.')[1]}_geom ON {t['nombre']} USING gist (geom);")
    salida += ["COMMIT;", ""]
    (RAIZ/"base_datos/ddl/01_esquema.sql").write_text("\n".join(salida),encoding="utf-8")
    triggers = ["-- Reglas entre tablas y claves estables, correspondientes a RN-03/07/08/24.", "BEGIN;", '''CREATE FUNCTION predial.validar_fuente() RETURNS trigger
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
''']
    triggers.append("CREATE TRIGGER tr_05_fuente_inmutable BEFORE UPDATE ON predial.fuente_informacion FOR EACH ROW EXECUTE FUNCTION predial.fuente_inmutable();")
    for r in M["relaciones"]:
        if "naturaleza" in r:
            triggers.append(f"CREATE TRIGGER tr_10_fuente BEFORE INSERT OR UPDATE ON {r['hija']} FOR EACH ROW EXECUTE FUNCTION predial.validar_fuente('{r['naturaleza']}');")
    for n in ["predial.manzana","cartografia.lote","cartografia.construccion_cartografica"]:
        triggers.append(f"CREATE TRIGGER tr_20_pertenencia BEFORE INSERT OR UPDATE ON {n} FOR EACH ROW EXECUTE FUNCTION predial.validar_pertenencia_codigo();")
    for t in M["tablas"]:
        if t["nombre"]=="predial.fuente_informacion":
            continue
        nombres=list(dict.fromkeys(n for k in [t["pk"]]+t["unicas"] for n in k))
        triggers.append(f"CREATE TRIGGER tr_30_claves BEFORE UPDATE ON {t['nombre']} FOR EACH ROW EXECUTE FUNCTION predial.claves_inmutables({','.join(literal(n) for n in nombres)});")
    triggers += ["COMMIT;", ""]
    (RAIZ/"base_datos/ddl/02_integridad.sql").write_text("\n".join(triggers),encoding="utf-8")
    print("DDL generado: diez tablas, quince FKs y reglas RN previstas.")


if __name__=="__main__":
    main()
