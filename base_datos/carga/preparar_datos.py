"""Descarga cartografía abierta completa y produce muestra/SQL reproducibles.

Sin --descargar se reutiliza la instantánea local: no mezcla versiones en silencio.
No se conecta a PostgreSQL. La carga transaccional se aplica después de revisar.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from collections import defaultdict
import argparse
import hashlib
import json
import math
import random
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import RAIZ, guardar_json, sha256
from psycopg import sql

OFICIALES=RAIZ/"datos/oficiales"
MUESTRA=RAIZ/"datos/muestra"
SERVICIO="https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/"
CAPAS={
 "sector":("sectorcatastral","sector-catastral","SCACODIGO='008103'",["OBJECTID","SCACODIGO","SCANOMBRE","SCATIPO"]),
 "manzanas":("manzana","manzana","SECCODIGO='008103'",["OBJECTID","MANCODIGO","SECCODIGO"]),
 "lotes":("lote","lote","MANZCODIGO LIKE '008103%'",["OBJECTID","LOTCODIGO","MANZCODIGO"]),
 "huellas":("construccion","construccion","LOTECODIGO LIKE '008103%'",["OBJECTID","CONCODIGO","LOTECODIGO","CONNPISOS","CONALTURA"])
}


def pedir(url,destino):
    req=urllib.request.Request(url,headers={"User-Agent":"ProyectoAcademicoLaMerced/1.0"})
    with urllib.request.urlopen(req,timeout=45) as r:
        contenido=r.read(20_000_000)
        estado=r.status
    d=json.loads(contenido)
    if d.get("error") or d.get("success") is False:
        raise RuntimeError("Error lógico de la fuente: "+str(d.get("error")))
    destino.parent.mkdir(parents=True,exist_ok=True)
    destino.write_bytes(contenido)
    return d,{"url":url,"http":estado,"archivo":str(destino.relative_to(RAIZ)).replace('\\','/'),"bytes":len(contenido),"sha256":sha256(destino),"consulta_utc":datetime.now(timezone.utc).isoformat()}


def descargar_capa(item):
    nombre,(servicio,paquete,filtro,campos)=item
    registros=[]
    base=SERVICIO+servicio+"/MapServer/0"
    metadata,e=pedir(base+"?f=pjson",OFICIALES/"respuestas"/(nombre+"_metadata.json"));registros.append(e)
    if metadata.get("sourceSpatialReference",{}).get("wkid")!=4326:
        raise RuntimeError("Referencia inesperada en servicio; revisar antes de etiquetar "+nombre)
    catalogo,e=pedir("https://datosabiertos.bogota.gov.co/api/3/action/package_show?"+urllib.parse.urlencode({"id":paquete}),OFICIALES/"respuestas"/(nombre+"_catalogo.json"));registros.append(e)
    catalogo=catalogo["result"]
    def cuenta(sufijo):
        d,e=pedir(base+"/query?"+urllib.parse.urlencode({"where":filtro,"returnCountOnly":"true","f":"json"}),OFICIALES/"respuestas"/(nombre+"_conteo_"+sufijo+".json"));registros.append(e)
        return d["count"]
    esperado=cuenta("antes")
    elementos=[];offset=0;ultima_excedida=False
    while True:
        params={"where":filtro,"outFields":",".join(campos),"returnGeometry":"true","outSR":4326,"returnZ":"false","returnM":"false","orderByFields":"OBJECTID","resultOffset":offset,"resultRecordCount":1000,"f":"geojson"}
        d,e=pedir(base+"/query?"+urllib.parse.urlencode(params),OFICIALES/"respuestas"/(nombre+f"_{offset:06d}.geojson"));registros.append(e)
        pagina=d.get("features",[])
        elementos.extend(pagina)
        ultima_excedida=d.get("exceededTransferLimit",False)
        if not ultima_excedida:
            break
        if not pagina:
            raise RuntimeError("Paginación sin progreso: "+nombre)
        offset+=len(pagina)
    final=cuenta("despues")
    ids=[x["properties"].get("OBJECTID",x.get("id")) for x in elementos]
    if esperado!=final or len(elementos)!=esperado or len(set(ids))!=len(ids) or ultima_excedida:
        raise RuntimeError("Extracción incompleta o cambiante: "+nombre)
    for f in elementos:
        g=f.get("geometry")
        if not g or g["type"] not in ["Polygon","MultiPolygon"]:
            raise RuntimeError("Geometría ausente o de otro tipo en "+nombre)
        def puntos(v):
            if v and isinstance(v[0],(int,float)):
                if len(v)!=2 or not all(math.isfinite(n) for n in v) or not(-180<=v[0]<=180 and -90<=v[1]<=90):
                    raise RuntimeError("Coordenadas inesperadas; no se fuerzan ni reproyectan en silencio")
            else:
                for x in v:puntos(x)
        puntos(g["coordinates"])
    archivo=OFICIALES/(nombre+".geojson")
    guardar_json(archivo,{"type":"FeatureCollection","features":elementos})
    return nombre,{"servicio":base,"filtro":filtro,"campos":campos,"srid_salida":4326,"filas":esperado,"archivo":str(archivo.relative_to(RAIZ)).replace('\\','/'),"sha256":sha256(archivo),"fecha_dato_declarada":catalogo.get("inf_citation_date"),"fecha_metadatos":catalogo.get("metadata_modified"),"licencia_catalogo":catalogo.get("license_id"),"respuestas":registros}


def instantanea(descargar):
    archivo=OFICIALES/"MANIFIESTO.json"
    if descargar:
        if archivo.exists():
            raise RuntimeError("Ya existe instantánea: se conserva. Para otra edición use otra copia del proyecto y revisión explícita.")
        capas=dict(ThreadPoolExecutor(max_workers=4).map(descargar_capa,CAPAS.items()))
        fecha=datetime.now(timezone(timedelta(hours=-5))).date().isoformat()
        identidad=hashlib.sha256("".join(capas[n]["sha256"] for n in sorted(capas)).encode()).hexdigest()[:12]
        d={"fecha_consulta":fecha,"zona_horaria":"America/Bogota","captura_id":identidad,"ambito":"008103 LA MERCED, Santa Fe","naturaleza":"OFICIAL","tratamiento":"Extracción por atributos con salida 4326; en carga Polygon se promueve a MultiPolygon. No se fusionan huellas ni se reparan geometrías silenciosamente.","capas":capas}
        guardar_json(archivo,d)
    if not archivo.exists():
        raise RuntimeError("Primera preparación requiere --descargar")
    d=json.loads(archivo.read_text(encoding="utf-8"))
    for c in d["capas"].values():
        if sha256(RAIZ/c["archivo"])!=c["sha256"]:
            raise RuntimeError("Archivo oficial modificado; revisar manifiesto")
    return d


def propiedades(nombre):
    return json.loads((OFICIALES/(nombre+".geojson")).read_text(encoding="utf-8"))["features"]


def validar_vinculos():
    sector=propiedades("sector");manzanas=propiedades("manzanas");lotes=propiedades("lotes");huellas=propiedades("huellas")
    if len(sector)!=1 or sector[0]["properties"]["SCACODIGO"]!="008103":raise RuntimeError("Sector equivocado")
    ms={x["properties"]["MANCODIGO"] for x in manzanas}
    ls={x["properties"]["LOTCODIGO"] for x in lotes}
    if len(ms)!=len(manzanas) or len(ls)!=len(lotes):raise RuntimeError("Códigos de padre duplicados")
    if not all(x["properties"]["SECCODIGO"]=="008103" for x in manzanas):raise RuntimeError("Manzana fuera de ámbito")
    if not all(x["properties"]["MANZCODIGO"] in ms for x in lotes):raise RuntimeError("Lote sin manzana")
    grupos=defaultdict(set)
    for f in huellas:
        p=f["properties"]
        if p["LOTECODIGO"] not in ls:raise RuntimeError("Huella sin lote")
        grupos[p["CONCODIGO"]].add(p["LOTECODIGO"])
    if any(len(v)!=1 for v in grupos.values()):raise RuntimeError("Código de construcción con múltiples lotes; revisar diseño")
    return grupos


def academicos(manzanas):
    rng=random.Random(8103)
    usos=[{"codigo":c,"nombre":n} for c,n in [("RESIDENCIAL","Residencial"),("COMERCIAL","Comercial"),("INSTITUCIONAL","Institucional"),("MIXTO","Mixto")]]
    codigos=sorted(x["properties"]["MANCODIGO"] for x in manzanas)[:3]
    if len(codigos)!=3:raise RuntimeError("Faltan tres manzanas oficiales para contexto")
    predios=[]
    for i in range(15):
        predios.append({"codigo_predio":f"ACAD-P-{i+1:04d}","direccion":f"DIRECCIÓN ACADÉMICA M{i//5+1:03d}-P{i%5+1:02d} (FICTICIA)","codigo_manzana":codigos[i//5],"area_terreno_m2":str(Decimal(rng.randrange(8000,35001))/100)})
    construcciones=[]
    for i,pindice in enumerate([0,0,1,5,6,10,11,14]):
        construcciones.append({"codigo_construccion":f"ACAD-C-{i+1:04d}","codigo_predio":predios[pindice]["codigo_predio"],"codigo_uso":usos[i%4]["codigo"],"area_construida_m2":str(Decimal(rng.randrange(4500,42001))/100)})
    avaluos=[]
    for p in predios:
        construida=sum((Decimal(c["area_construida_m2"]) for c in construcciones if c["codigo_predio"]==p["codigo_predio"]),Decimal(0))
        valor=(Decimal(p["area_terreno_m2"])*Decimal(1500000)+construida*Decimal(1100000)).quantize(Decimal("0.01"))
        avaluos.append({"codigo_predio":p["codigo_predio"],"vigencia":2026,"valor_cop":str(valor)})
    d={"naturaleza":"SINTETICA","advertencia":"Datos ficticios académicos. No representan inmuebles ni avalúos oficiales de La Merced.","version_generador":"1.0","semilla":8103,"metodo":"Random(8103) con áreas en centésimas; valor académico = área terreno*1500000 + suma áreas construidas*1100000 COP. Coeficientes arbitrarios académicos, no estimaciones del mercado.","usos":usos,"predios":predios,"construcciones":construcciones,"avaluos":avaluos}
    guardar_json(MUESTRA/"muestra_academica.json",d)
    return d


def lit(v):
    return sql.Literal(v).as_string()


def fk(tabla,idcol,codcol,valor):
    return f"(SELECT {idcol} FROM {tabla} WHERE {codcol}={lit(valor)})"


def generar_sql(manifest,grupos,a):
    m=json.loads((RAIZ/"documentacion/modelo_datos.json").read_text(encoding="utf-8"))
    salida=["-- Carga íntegra de instantánea oficial y muestra sintética identificada.","-- Generada desde archivos conservados; no incluye contraseñas.","BEGIN;","SELECT pg_advisory_xact_lock(8103,3);","DO $carga$ BEGIN IF "+" OR ".join("EXISTS(SELECT FROM "+t["nombre"]+")" for t in m["tablas"])+" THEN RAISE EXCEPTION 'Carga rechazada: las tablas deben estar vacías. El lanzador solo reutiliza una carga verificada idéntica.'; END IF; END $carga$;"]
    def insertar(tabla,campos,valores):
        salida.append(f"INSERT INTO {tabla} ({','.join(campos)}) VALUES ({','.join(valores)});")
    codfuentes={}
    fecha=manifest["fecha_consulta"]
    columnas=["codigo","nombre","entidad_responsable","url","fecha_consulta","fecha_datos","version_datos","naturaleza","licencia_codigo","condiciones_uso","metodo_obtencion"]
    for n,c in manifest["capas"].items():
        codigo=f"OF_{n.upper()}_{fecha.replace('-','')}_{manifest['captura_id'].upper()}";codfuentes[n]=codigo
        licencia="PENDIENTE" if n=="manzanas" else c["licencia_catalogo"]
        condiciones="Atribuir UAECD/IDECA y cambios; catálogo publica "+str(c["licencia_catalogo"])+"."
        if n=="manzanas":condiciones+=" Página temática IDECA consultada en fase 01 publica CC BY-SA 4.0; discrepancia conservada para resolución antes de redistribuir derivados."
        datos=[codigo,"UAECD - "+n+" - captura "+fecha,"Unidad Administrativa Especial de Catastro Distrital - UAECD",c["servicio"],fecha,c["fecha_dato_declarada"],str(c["fecha_dato_declarada"])+" / captura "+manifest["captura_id"],"OFICIAL",licencia,condiciones,"REST, filtro "+c["filtro"]+", salida 4326; datos/oficiales/MANIFIESTO.json; sha256 "+c["sha256"]+". Promoción Polygon a MultiPolygon sin modificar vértices."]
        insertar("predial.fuente_informacion",columnas,[lit(x) for x in datos])
    for codigo,nombre,metodo in [("ACAD_GENERADOR_V1_8103","Generador académico de predios/construcciones/avalúos",a["metodo"]+"; semilla 8103; versión 1.0; sha256 muestra "+sha256(MUESTRA/"muestra_academica.json")),("ACAD_REGISTRO_MANUAL_V1","Registro académico manual futuro","Altas manuales ficticias mediante aplicación; no atribuir al generador de muestra ni a fuente oficial.")]:
        datos=[codigo,nombre,"Proyecto académico La Merced",None,fecha,None,"1.0","SINTETICA","ACADEMICO","Datos ficticios identificados; sin propietarios, CHIP ni direcciones de inmuebles reales.",metodo]
        insertar("predial.fuente_informacion",columnas,[lit(x) for x in datos])
    def fuente(nombre):return fk("predial.fuente_informacion","fuente_id","codigo",codfuentes[nombre])
    def geom(f):return "public.ST_Multi(public.ST_GeomFromGeoJSON("+lit(json.dumps(f["geometry"],separators=(',',':')))+"))::geometry(MultiPolygon,4326)"
    for f in propiedades("sector"):
        p=f["properties"];insertar("predial.barrio",["codigo_sector","nombre","geom","fuente_id"],[lit(p["SCACODIGO"]),lit(p["SCANOMBRE"]),geom(f),fuente("sector")])
    for f in propiedades("manzanas"):
        p=f["properties"];insertar("predial.manzana",["barrio_id","codigo_manzana","geom","fuente_id"],[fk("predial.barrio","barrio_id","codigo_sector",p["SECCODIGO"]),lit(p["MANCODIGO"]),geom(f),fuente("manzanas")])
    for f in propiedades("lotes"):
        p=f["properties"];insertar("cartografia.lote",["manzana_id","codigo_lote","geom","fuente_id"],[fk("predial.manzana","manzana_id","codigo_manzana",p["MANZCODIGO"]),lit(p["LOTCODIGO"]),geom(f),fuente("lotes")])
    for codigo,lotes in sorted(grupos.items()):
        insertar("cartografia.construccion_cartografica",["codigo_construccion_origen","lote_id"],[lit(codigo),fk("cartografia.lote","lote_id","codigo_lote",next(iter(lotes)))])
    for f in propiedades("huellas"):
        p=f["properties"];insertar("cartografia.huella_construccion",["codigo_construccion_origen","fuente_id","objectid_origen","pisos_origen","altura_origen","geom"],[lit(p["CONCODIGO"]),fuente("huellas"),lit(p["OBJECTID"]),lit(p.get("CONNPISOS")),lit(p.get("CONALTURA")),geom(f)])
    for u in a["usos"]:insertar("predial.uso",["codigo","nombre"],[lit(u["codigo"]),lit(u["nombre"])])
    sf=fk("predial.fuente_informacion","fuente_id","codigo","ACAD_GENERADOR_V1_8103")
    for p in a["predios"]:
        insertar("predial.predio",["codigo_predio","direccion","manzana_id","area_terreno_m2","fuente_id"],[lit(p["codigo_predio"]),lit(p["direccion"]),fk("predial.manzana","manzana_id","codigo_manzana",p["codigo_manzana"]),lit(Decimal(p["area_terreno_m2"])),sf])
    for c in a["construcciones"]:
        insertar("predial.construccion",["codigo_construccion","predio_id","uso_id","area_construida_m2","fuente_id"],[lit(c["codigo_construccion"]),fk("predial.predio","predio_id","codigo_predio",c["codigo_predio"]),fk("predial.uso","uso_id","codigo",c["codigo_uso"]),lit(Decimal(c["area_construida_m2"])),sf])
    for v in a["avaluos"]:
        insertar("predial.avaluo_predial",["predio_id","vigencia","valor_cop","fuente_id"],[fk("predial.predio","predio_id","codigo_predio",v["codigo_predio"]),lit(v["vigencia"]),lit(Decimal(v["valor_cop"])),sf])
    salida += ["COMMIT;",""]
    archivo=RAIZ/"base_datos/carga/03_cargar_datos.sql";archivo.write_text("\n".join(salida),encoding="utf-8")
    guardar_json(MUESTRA/"MANIFIESTO.json",{"naturaleza":"SINTETICA","semilla":8103,"version":"1.0","archivo":"datos/muestra/muestra_academica.json","sha256":sha256(MUESTRA/"muestra_academica.json"),"filas":{"predios":15,"construcciones":8,"avaluos":15,"usos":4},"vigencia":2026,"sql_carga_sha256":sha256(archivo),"fecha_preparacion":fecha,"advertencia":a["advertencia"]})


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--descargar",action="store_true");args=parser.parse_args()
    manifest=instantanea(args.descargar);grupos=validar_vinculos();a=academicos(propiedades("manzanas"));generar_sql(manifest,grupos,a)
    print(json.dumps({"captura":manifest["captura_id"],"fecha":manifest["fecha_consulta"],"capas":{n:c["filas"] for n,c in manifest["capas"].items()},"grupos_codigo":len(grupos),"predios_academicos":15,"construcciones_academicas":8,"avaluos_academicos_2026":15,"sql_generado":"base_datos/carga/03_cargar_datos.sql"},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
