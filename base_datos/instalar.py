"""Instala esquema y carga en la base dedicada, o comprueba reejecución idéntica."""
import hashlib
import json
import sys
from datetime import datetime, timezone

from comun import RAIZ, conectar, configuracion, guardar_json, sha256

ARCHIVOS=["base_datos/ddl/01_esquema.sql","base_datos/ddl/02_integridad.sql","base_datos/ddl/03_vistas_cartograficas.sql","base_datos/carga/03_cargar_datos.sql"]


def firma_esquema(c):
    consultas={
        "columnas":"SELECT n.nspname,c.relname,a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,a.attidentity FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('predial','cartografia') AND c.relkind='r' AND a.attnum>0 AND NOT a.attisdropped ORDER BY 1,2,a.attnum",
        "restricciones":"SELECT n.nspname,t.relname,c.conname,c.contype,pg_get_constraintdef(c.oid) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname IN ('predial','cartografia') ORDER BY 1,2,3",
        "indices":"SELECT schemaname,tablename,indexname,indexdef FROM pg_indexes WHERE schemaname IN ('predial','cartografia') ORDER BY 1,2,3",
        "disparadores":"SELECT n.nspname,c.relname,t.tgname,pg_get_triggerdef(t.oid) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('predial','cartografia') AND NOT t.tgisinternal ORDER BY 1,2,3",
        "funciones":"SELECT n.nspname,p.proname,pg_get_functiondef(p.oid) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname IN ('predial','cartografia') ORDER BY 1,2",
        "vistas":"SELECT schemaname,viewname,definition FROM pg_views WHERE schemaname IN ('predial','cartografia') ORDER BY 1,2"
    }
    resultado={}
    for nombre,q in consultas.items():resultado[nombre]=c.execute(q).fetchall()
    return resultado


def resumen_contenido(c):
    modelo=json.loads((RAIZ/"documentacion/modelo_datos.json").read_text(encoding="utf-8"))
    resultado={}
    for t in modelo["tablas"]:
        expr="to_jsonb(t)"
        if any(x[0]=="geom" for x in t["campos"]):expr="(to_jsonb(t)-'geom') || jsonb_build_object('geom',encode(public.ST_AsEWKB(t.geom),'hex'))"
        filas=[r[0] for r in c.execute(f"SELECT {expr} FROM {t['nombre']} t ORDER BY {','.join(t['pk'])}").fetchall()]
        huella=hashlib.sha256(json.dumps(filas,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        resultado[t["nombre"]]={"filas":len(filas),"sha256":huella}
    return resultado


def firma(d):return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()


def estado(c):
    esquema=firma_esquema(c)
    return {"contenidos":resumen_contenido(c),"esquema_sha256":firma(esquema),"estructura":esquema}


def main():
    if configuracion().get("PGDATABASE")!="la_merced":raise RuntimeError("El instalador exige base dedicada la_merced; no ejecuta sobre otras bases.")
    archivos={n:sha256(RAIZ/n) for n in ARCHIVOS}
    previa=RAIZ/"tmp/local/instalacion_verificada.json"
    with conectar(autocommit=True) as c:
        with c.transaction():
            c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            c.execute("SELECT pg_advisory_xact_lock(8103,3)")
            existen=c.execute("SELECT count(*) FROM pg_namespace WHERE nspname IN ('predial','cartografia')").fetchone()[0]
            if existen:
                if not previa.exists():raise RuntimeError("Esquemas existentes sin estado verificable del proyecto: no se sobrescriben.")
                antes=json.loads(previa.read_text(encoding="utf-8"));actual=estado(c)
                if antes["archivos"]!=archivos or antes["contenidos"]!=actual["contenidos"] or antes["esquema_sha256"]!=actual["esquema_sha256"]:
                    raise RuntimeError("Estado diferente de la carga verificada; se conserva sin cambios. Revisar antes de reejecutar.")
                salida={"estado":"YA_INSTALADO_IDENTICO","fecha_utc":datetime.now(timezone.utc).isoformat(),"contenidos":actual["contenidos"],"esquema_sha256":actual["esquema_sha256"],"sin_modificaciones":True}
                guardar_json(RAIZ/"evidencias/fase_03/REEJECUCION.json",salida)
                print(json.dumps(salida,ensure_ascii=False,indent=2));return
            for n in ARCHIVOS:
                texto=(RAIZ/n).read_text(encoding="utf-8")
                # Los archivos se pueden ejecutar solos. Aquí comparten una única transacción.
                texto="\n".join(x for x in texto.splitlines() if x.strip() not in ["BEGIN;","COMMIT;"])
                c.execute(texto,prepare=False)
            actual=estado(c)
            versiones=c.execute("SELECT current_database(),current_user,version(),public.PostGIS_Full_Version()").fetchone()
        salida={"estado":"INSTALADO","fecha_utc":datetime.now(timezone.utc).isoformat(),"archivos":archivos,"versiones":{"base":versiones[0],"usuario":versiones[1],"postgresql":versiones[2],"postgis":versiones[3]},**actual}
        guardar_json(previa,salida)
        guardar_json(RAIZ/"evidencias/fase_03/INSTALACION.json",salida)
        print(json.dumps({k:v for k,v in salida.items() if k not in ["estructura"]},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
