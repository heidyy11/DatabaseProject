"""Pruebas PostgreSQL reales; cada caso de escritura se revierte.

No produce las ocho consultas de fase 04. Verifica esquema, carga, dominios,
referencias, separación de origen y geometría; conserva SQLSTATE auténticos.
"""
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone
from collections import Counter
import json
import sys
import psycopg

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"base_datos"))
from comun import RAIZ,conectar,guardar_json
from instalar import estado

class RevertirPrueba(Exception):pass
class FaltaRechazo(Exception):pass


def main():
    resultados=[]
    with conectar(autocommit=True) as c:
        inicial=estado(c)
        def comprobar(id,condicion,detalle):
            resultados.append({"id":id,"resultado":"APROBADO" if condicion else "FALLIDO","detalle":detalle})
        def rechaza(id,q,params,esperados):
            try:
                with c.transaction():
                    c.execute(q,params)
                    raise FaltaRechazo()
            except psycopg.Error as e:
                resultados.append({"id":id,"resultado":"APROBADO" if e.sqlstate in esperados else "FALLIDO","sqlstate":e.sqlstate,"restriccion":e.diag.constraint_name,"esperados":esperados,"revertido":True})
            except FaltaRechazo:
                resultados.append({"id":id,"resultado":"FALLIDO","detalle":"La base no rechazó el caso; la escritura se revirtió","revertido":True})
        def acepta(id,accion):
            try:
                with c.transaction():
                    detalle=accion()
                    raise RevertirPrueba(detalle)
            except RevertirPrueba as e:
                resultados.append({"id":id,"resultado":"APROBADO","detalle":str(e),"revertido":True})
            except Exception as e:
                resultados.append({"id":id,"resultado":"FALLIDO","detalle":str(e),"revertido":True})

        modelo=json.loads((RAIZ/"documentacion/modelo_datos.json").read_text(encoding="utf-8"))
        esperadas={(t["nombre"],col[0]):(col[1],not col[2]) for t in modelo["tablas"] for col in t["campos"]}
        reales={(esquema+"."+tabla,col):(tipo.replace("character varying","varchar"),nn) for esquema,tabla,col,tipo,nn,ident in inicial["estructura"]["columnas"]}
        comprobar("VAL-01-COLUMNAS",esperadas==reales,{"esperadas":len(esperadas),"reales":len(reales)})
        restr=Counter(x[3] for x in inicial["estructura"]["restricciones"])
        comprobar("VAL-01-CLAVES",restr['p']==10 and restr['u']==10 and restr['f']==15,dict(restr))
        comprobar("VAL-01-TRIGGERS",len(inicial["estructura"]["disparadores"])==20,{"disparadores":len(inicial["estructura"]["disparadores"])})
        contar=lambda tabla: c.execute("SELECT count(*) FROM "+tabla).fetchone()[0]
        esperado={"predial.barrio":1,"predial.manzana":9,"cartografia.lote":125,"cartografia.construccion_cartografica":123,"cartografia.huella_construccion":516,"predial.predio":15,"predial.construccion":8,"predial.avaluo_predial":15,"predial.uso":4,"predial.fuente_informacion":6}
        comprobar("VAL-11-12-CONTEOS",all(contar(t)==n for t,n in esperado.items()),{t:contar(t) for t in esperado})
        cob=c.execute("SELECT count(DISTINCT manzana_id),(SELECT count(*) FROM predial.predio p WHERE NOT EXISTS(SELECT FROM predial.avaluo_predial a WHERE a.predio_id=p.predio_id AND vigencia=2026)) FROM predial.predio").fetchone()
        comprobar("VAL-12-COBERTURA",cob==(3,0),{"manzanas_con_muestra":cob[0],"predios_sin_avaluo_2026":cob[1]})

        sint=c.execute("SELECT fuente_id FROM predial.fuente_informacion WHERE codigo='ACAD_GENERADOR_V1_8103'").fetchone()[0]
        of=c.execute("SELECT fuente_id FROM predial.fuente_informacion WHERE naturaleza='OFICIAL' ORDER BY fuente_id LIMIT 1").fetchone()[0]
        manz=c.execute("SELECT manzana_id FROM predial.manzana ORDER BY codigo_manzana").fetchall()
        pid=c.execute("SELECT predio_id FROM predial.predio ORDER BY codigo_predio LIMIT 1").fetchone()[0]
        ins="INSERT INTO predial.predio(codigo_predio,direccion,manzana_id,area_terreno_m2,fuente_id) VALUES (%s,%s,%s,%s,%s) RETURNING predio_id"
        base=["ACAD-P-9000","DIRECCIÓN ACADÉMICA PRUEBA REVERTIDA",manz[0][0],Decimal('100'),sint]
        duplicado=base.copy();duplicado[0]="ACAD-P-0001"
        rechaza("VAL-02-PREDIO-DUPLICADO",ins,duplicado,["23505"])
        rechaza("VAL-02-LOTE-DUPLICADO","INSERT INTO cartografia.lote(manzana_id,codigo_lote,geom,fuente_id) SELECT manzana_id,codigo_lote,geom,fuente_id FROM cartografia.lote LIMIT 1",None,["23505"])
        fuente_errada=base.copy();fuente_errada[-1]=of
        rechaza("VAL-05-FUENTE-OFICIAL-EN-PREDIO",ins,fuente_errada,["23514"])
        rechaza("VAL-05-FUENTE-SINTETICA-EN-BARRIO","UPDATE predial.barrio SET fuente_id=%s",[sint],["23514"])
        rechaza("VAL-05-CAMBIO-NATURALEZA","UPDATE predial.fuente_informacion SET naturaleza='OFICIAL' WHERE fuente_id=%s",[sint],["23514"])
        rechaza("VAL-05-METADATOS-INMUTABLES","UPDATE predial.fuente_informacion SET metodo_obtencion=metodo_obtencion||' alterado' WHERE fuente_id=%s",[sint],["23514"])
        huerfano=base.copy();huerfano[2]=-1
        rechaza("VAL-01-FK-HUERFANA",ins,huerfano,["23503"])
        rechaza("VAL-01-BORRADO-PADRE","DELETE FROM predial.manzana WHERE manzana_id=%s",[manz[0][0]],["23001","23503"])
        rechaza("VAL-06-MANZANA-PREFIJO","INSERT INTO predial.manzana(barrio_id,codigo_manzana,geom,fuente_id) SELECT barrio_id,'999999999',geom,fuente_id FROM predial.manzana LIMIT 1",None,["23514"])
        rechaza("VAL-06-LOTE-PREFIJO","INSERT INTO cartografia.lote(manzana_id,codigo_lote,geom,fuente_id) SELECT %s,'008103001999',geom,fuente_id FROM cartografia.lote LIMIT 1",[manz[1][0]],["23514"])
        rechaza("VAL-04-GRUPO-LOTE","INSERT INTO cartografia.construccion_cartografica(codigo_construccion_origen,lote_id) SELECT '9999999999990000000000000',lote_id FROM cartografia.lote LIMIT 1",None,["23514"])
        rechaza("VAL-06-CODIGO-PADRE-INMUTABLE","UPDATE predial.barrio SET codigo_sector='999999'",None,["23514"])
        for nombre,valor,errores in [("CERO",Decimal('0'),['23514']),("NEGATIVO",Decimal('-1'),['23514']),("NULO",None,['23502']),("NAN",Decimal('NaN'),['23514']),("INFINITO",Decimal('Infinity'),['22003','23514']),("DESBORDE",Decimal('1000000000000'),['22003'])]:
            p=base.copy();p[3]=valor;rechaza("VAL-07-AREA-"+nombre,ins,p,errores)
        for nombre,valor,errores in [("CERO",Decimal('0'),['23514']),("NEGATIVO",Decimal('-1'),['23514']),("NULO",None,['23502']),("NAN",Decimal('NaN'),['23514']),("INFINITO",Decimal('Infinity'),['22003','23514'])]:
            rechaza("VAL-07-AVALUO-"+nombre,"INSERT INTO predial.avaluo_predial(predio_id,vigencia,valor_cop,fuente_id) VALUES (%s,2025,%s,%s)",[pid,valor,sint],errores)
        rechaza("VAL-07-CONSTRUCCION-NAN","UPDATE predial.construccion SET area_construida_m2='NaN'::numeric",None,["23514"])
        rechaza("VAL-07-VIGENCIA","INSERT INTO predial.avaluo_predial(predio_id,vigencia,valor_cop,fuente_id) VALUES (%s,1800,100,%s)",[pid,sint],["23514"])
        rechaza("VAL-08-DUPLICADO-ANUAL","INSERT INTO predial.avaluo_predial(predio_id,vigencia,valor_cop,fuente_id) VALUES (%s,2026,100,%s)",[pid,sint],["23505"])
        def otro_ano():
            anterior=c.execute("SELECT valor_cop FROM predial.avaluo_predial WHERE predio_id=%s AND vigencia=2026",[pid]).fetchone()[0]
            c.execute("INSERT INTO predial.avaluo_predial(predio_id,vigencia,valor_cop,fuente_id) VALUES (%s,2025,100,%s)",[pid,sint])
            actual=c.execute("SELECT valor_cop FROM predial.avaluo_predial WHERE predio_id=%s AND vigencia=2026",[pid]).fetchone()[0]
            assert anterior==actual
            return "Otro año admitido; el valor 2026 permanece igual. Inserción revertida."
        acepta("VAL-08-OTRO-ANO",otro_ano)
        def sin_hijos():
            nuevo=c.execute(ins,base).fetchone()[0]
            hijos=c.execute("SELECT (SELECT count(*) FROM predial.construccion WHERE predio_id=%s)+(SELECT count(*) FROM predial.avaluo_predial WHERE predio_id=%s)",[nuevo,nuevo]).fetchone()[0]
            assert hijos==0
            return "Predio válido sin hijos, recuperado desde PostgreSQL; prueba revertida."
        acepta("VAL-09-PREDIO-SIN-HIJOS",sin_hijos)
        def huella_repetida():
            codigo,fuente,oid=c.execute("SELECT codigo_construccion_origen,fuente_id,objectid_origen FROM cartografia.huella_construccion ORDER BY huella_id LIMIT 1").fetchone()
            n=c.execute("SELECT count(*) FROM cartografia.huella_construccion WHERE codigo_construccion_origen=%s",[codigo]).fetchone()[0]
            nuevo=c.execute("SELECT max(objectid_origen)+1 FROM cartografia.huella_construccion").fetchone()[0]
            c.execute("INSERT INTO cartografia.huella_construccion(codigo_construccion_origen,fuente_id,objectid_origen,pisos_origen,altura_origen,geom) SELECT codigo_construccion_origen,fuente_id,%s,pisos_origen,altura_origen,geom FROM cartografia.huella_construccion WHERE objectid_origen=%s AND fuente_id=%s",[nuevo,oid,fuente])
            assert c.execute("SELECT count(*) FROM cartografia.huella_construccion WHERE codigo_construccion_origen=%s",[codigo]).fetchone()[0]==n+1
            return "Código repetido con otro OBJECTID admitido; no se fusionaron filas. Prueba revertida."
        acepta("VAL-03-CODIGO-REPETIDO",huella_repetida)
        rechaza("VAL-03-OBJECTID-DUPLICADO","INSERT INTO cartografia.huella_construccion(codigo_construccion_origen,fuente_id,objectid_origen,pisos_origen,altura_origen,geom) SELECT codigo_construccion_origen,fuente_id,objectid_origen,pisos_origen,altura_origen,geom FROM cartografia.huella_construccion LIMIT 1",None,["23505"])
        rechaza("VAL-10-GEOMETRIA-VACIA","UPDATE predial.barrio SET geom=public.ST_GeomFromText('MULTIPOLYGON EMPTY',4326)",None,["23514"])
        rechaza("VAL-10-GEOMETRIA-INVALIDA","UPDATE predial.barrio SET geom=public.ST_Multi(public.ST_GeomFromText('POLYGON((0 0,1 1,1 0,0 1,0 0))',4326))",None,["23514"])
        rechaza("VAL-10-SRID","UPDATE predial.barrio SET geom=public.ST_Transform(geom,3857)",None,["22023"])
        rechaza("VAL-10-TIPO","UPDATE predial.barrio SET geom=public.ST_GeomFromText('POINT(-74 4)',4326)",None,["22023"])
        rechaza("VAL-10-DIMENSION","UPDATE predial.barrio SET geom=public.ST_Force3D(geom)",None,["22023"])
        rechaza("VAL-10-ALTURA-NAN","UPDATE cartografia.huella_construccion SET altura_origen='NaN'::double precision",None,["23514"])
        raw=(RAIZ/"base_datos/carga/03_cargar_datos.sql").read_text(encoding="utf-8")
        raw="\n".join(x for x in raw.splitlines() if x.strip() not in ['BEGIN;','COMMIT;'])
        rechaza("VAL-14-SQL-NO-SOBRESCRIBE",raw,None,["P0001"])

        geo=c.execute("SELECT count(*),count(*) FILTER(WHERE NOT public.ST_IsValid(geom) OR public.ST_IsEmpty(geom) OR public.ST_SRID(geom)<>4326 OR public.ST_NDims(geom)<>2),count(DISTINCT identificador) FROM cartografia.v_objetos_mapa").fetchone()
        comprobar("VAL-10-11-GEOMETRIAS",geo==(651,0,651),{"geometrias":geo[0],"invalidas_vacias_otro_srid_dimension":geo[1],"identificadores_distintos":geo[2]})
        lotes_fuera=c.execute("SELECT count(*) FROM cartografia.lote l JOIN predial.manzana m USING(manzana_id) WHERE NOT public.ST_CoveredBy(l.geom,m.geom)").fetchone()[0]
        huellas_fuera=c.execute("SELECT count(*) FROM cartografia.huella_construccion h JOIN cartografia.construccion_cartografica c USING(codigo_construccion_origen) JOIN cartografia.lote l USING(lote_id) WHERE NOT public.ST_CoveredBy(h.geom,l.geom)").fetchone()[0]
        calidad={"lotes_no_cubiertos_exactamente_por_manzana":lotes_fuera,"huellas_no_cubiertas_exactamente_por_lote":huellas_fuera,"tratamiento":"Diagnóstico topológico; bordes/voladizos no se reparan ni se eliminan silenciosamente. No es conteo de registros inválidos."}
        final=estado(c)
        comprobar("VAL-14-PRUEBAS-SIN-CAMBIOS",inicial==final,"Contenido y estructura iguales antes/después. Las secuencias pueden consumir valores durante pruebas revertidas.")
    with conectar() as otra:
        persistencia=otra.execute("SELECT count(*) FROM predial.predio").fetchone()[0]
    comprobar("VAL-01-PERSISTENCIA-OTRA-CONEXION",persistencia==15,{"predios_recuperados":persistencia})
    informe={"fecha_utc":datetime.now(timezone.utc).isoformat(),"alcance":"Pruebas reales en PostgreSQL/PostGIS; escrituras de prueba revertidas. VAL-13 se documenta separadamente con evidencia de pgAdmin.","casos":resultados,"diagnostico_topologico":calidad,"todos_aprobados":all(r['resultado']=='APROBADO' for r in resultados),"resumen":dict(Counter(r['resultado'] for r in resultados))}
    guardar_json(RAIZ/"evidencias/fase_03/PRUEBAS_POSTGRESQL.json",informe)
    print(json.dumps({"resumen":informe["resumen"],"todos_aprobados":informe["todos_aprobados"],"diagnostico_topologico":calidad,"fallos":[r for r in resultados if r['resultado']!='APROBADO']},ensure_ascii=False,indent=2))
    sys.exit(0 if informe["todos_aprobados"] else 1)


if __name__=="__main__":main()
