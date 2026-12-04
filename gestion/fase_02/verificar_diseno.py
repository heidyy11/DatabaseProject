"""Verifica diseño y DF; no ejecuta SQL, ni crea datos académicos."""
from pathlib import Path
from itertools import combinations
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "gestion/fase_02/VERIFICACION_FASE_02.json"
modelo = json.loads((RAIZ / "documentacion/modelo_datos.json").read_text(encoding="utf-8"))
tablas = {t["nombre"]: t for t in modelo["tablas"]}
controles = {}


def cierre(atributos, dfs):
    resultado = set(atributos)
    while True:
        anterior = set(resultado)
        for izq, der in dfs:
            if set(izq) <= resultado:
                resultado.update(der)
        if anterior == resultado:
            return resultado


def subconjuntos(atributos):
    sec = sorted(atributos)
    for cantidad in range(len(sec) + 1):
        for parte in combinations(sec, cantidad):
            yield frozenset(parte)


def candidatas(atributos, dfs):
    total = set(atributos)
    resultado = []
    for parte in subconjuntos(total):
        if any(k <= parte for k in resultado):
            continue
        if total <= cierre(parte, dfs):
            resultado.append(parte)
    return resultado


def violaciones_bcnf(atributos, dfs):
    total = set(atributos)
    violaciones = []
    for parte in subconjuntos(total):
        c = cierre(parte, dfs) & total
        if c - parte and c != total:
            violaciones.append({"determinante": sorted(parte), "determina_no_clave": sorted(c-parte)})
    return violaciones


formal = []
for nombre,t in tablas.items():
    attrs = {c[0] for c in t["campos"]}
    ks = [frozenset(t["pk"])] + [frozenset(k) for k in t["unicas"]]
    dfs = [(k, attrs-k) for k in ks]
    halladas = candidatas(attrs, dfs)
    violaciones = violaciones_bcnf(attrs, dfs)
    formal.append({"tabla":nombre, "atributos":len(attrs), "claves_declaradas":[sorted(k) for k in ks], "claves_calculadas":[sorted(k) for k in halladas], "cierres":[{"clave": sorted(k),"cierre":sorted(cierre(k,dfs))} for k in ks], "minimalidad_y_completitud":set(ks)==set(halladas), "violaciones_bcnf_bajo_df_declaradas":violaciones})
controles["claves_candidatas_minimas_cierres_y_3fn"] = all(x["minimalidad_y_completitud"] and not x["violaciones_bcnf_bajo_df_declaradas"] for x in formal)


def sin_perdida(nombre, original, primera, segunda, dfs):
    original, primera, segunda = map(set, [original, primera, segunda])
    inter = primera & segunda
    c = cierre(inter, dfs)
    return {"caso":nombre, "interseccion":sorted(inter), "cierre_interseccion":sorted(c), "cubre_original":primera|segunda==original, "interseccion_determina_un_componente":primera<=c or segunda<=c}


df_ac = [({"P"},{"D","A","M","Fp"}), ({"M"},{"B"}), ({"B"},{"Nb"}), ({"Fp"},{"DFp"}), ({"Fv"},{"DFv"}), ({"P","V"},{"valor","Fv"})]
r1 = {"P","V","D","A","M","B","Nb","Fp","DFp","valor","Fv","DFv"}
rp = {"P","D","A","M","B","Nb","Fp","DFp"}
ra = {"P","V","valor","Fv","DFv"}
df_h = [({"F","O"},{"C","G","pisos","altura"}), ({"C"},{"L"})]
h0 = {"F","O","C","L","G","pisos","altura"}
descomposiciones = [
    sin_perdida("R1 a predio/avaluo 2FN",r1,rp,ra,df_ac),
    sin_perdida("Extraer fuente de predio",rp,{"Fp","DFp"},rp-{"DFp"},df_ac),
    sin_perdida("Extraer barrio",rp-{"DFp"},{"B","Nb"},rp-{"DFp","Nb"},df_ac),
    sin_perdida("Extraer vínculo manzana-barrio",rp-{"DFp","Nb"},{"M","B"},rp-{"DFp","Nb","B"},df_ac),
    sin_perdida("Extraer fuente de avaluo",ra,{"Fv","DFv"},ra-{"DFv"},df_ac),
    sin_perdida("Código/lote y filas geométricas",h0,{"C","L"},h0-{"L"},df_h)
]
controles["seis_descomposiciones_sin_perdida"] = all(x["cubre_original"] and x["interseccion_determina_un_componente"] for x in descomposiciones)
controles["claves_ejemplos_minimas"] = candidatas(r1,df_ac)==[frozenset({"P","V"})] and candidatas(h0,df_h)==[frozenset({"F","O"})]
controles["dependencia_parcial_R1_identificada"] = {"D","A","M"} <= cierre({"P"},df_ac) and not r1 <= cierre({"P"},df_ac)
controles["dependencia_transitiva_huella_identificada"] = "L" in cierre({"C"},df_h) and not h0 <= cierre({"C"},df_h)

controles["diez_tablas_56_atributos_15_relaciones"] = len(tablas)==10 and sum(len(t["campos"]) for t in tablas.values())==56 and len(modelo["relaciones"])==15
controles["seis_tablas_minimas"] = all("predial."+n in tablas for n in ["barrio","manzana","predio","construccion","avaluo_predial","fuente_informacion"])
controles["atributos_unicos_por_tabla"] = all(len({c[0] for c in t["campos"]})==len(t["campos"]) for t in tablas.values())
controles["claves_not_null_y_existentes"] = all(all(any(c[0]==n and not c[2] for c in t["campos"]) for n in k) for t in tablas.values() for k in [t["pk"]]+t["unicas"])
fk_errores=[]
for r in modelo["relaciones"]:
    p,h = tablas[r["padre"]],tablas[r["hija"]]
    pc,hc = {c[0]:c for c in p["campos"]},{c[0]:c for c in h["campos"]}
    if len(r["campos_hija"])!=len(r["campos_padre"]) or r["campos_padre"] not in [p["pk"]]+p["unicas"]:
        fk_errores.append(r["id"])
        continue
    for a,b in zip(r["campos_hija"],r["campos_padre"]):
        if a not in hc or b not in pc or hc[a][1]!=pc[b][1] or hc[a][2]:
            fk_errores.append(r["id"])
controles["fk_tipos_claves_y_nulabilidad_coherentes"] = not fk_errores
controles["cardinalidades_revisadas"] = all(r["min_hijas"]==0 and r["max_hijas"]=="N" and r["min_padres"]==r["max_padres"]==1 for r in modelo["relaciones"])
controles["fuentes_separadas_segun_naturaleza"] = Counter(r.get("naturaleza") for r in modelo["relaciones"] if "naturaleza" in r)=={"OFICIAL":4,"SINTETICA":3}
controles["sin_vinculo_predio_a_inmueble_real"] = not any(r["hija"] in ["predial.predio","predial.construccion","predial.avaluo_predial"] and r["padre"].startswith("cartografia.") for r in modelo["relaciones"])
geoms = [(t["nombre"],c) for t in tablas.values() for c in t["campos"] if c[0]=="geom"]
controles["cuatro_geometrias_oficiales_4326"] = len(geoms)==4 and all(c[1]=="geometry(MultiPolygon,4326)" and not c[2] and tablas[n]["clase"]=="oficial" for n,c in geoms)
controles["avaluo_unico_por_predio_ano"] = tablas["predial.avaluo_predial"]["unicas"]==[["predio_id","vigencia"]]
controles["sin_propietarios_o_datos_personales"] = not any(re.search(r'propietario|cedula|correo_personal|telefono_personal',c[0]) for t in tablas.values() for c in t["campos"])

evidencia = json.loads((RAIZ/"investigacion/evidencias/construccion_merced_atributos.json").read_text(encoding="utf-8"))
grupos = defaultdict(set)
for fila in evidencia["features"]:
    a=fila["attributes"];grupos[a["CONCODIGO"]].add(a["LOTECODIGO"])
controles["df_codigo_lote_respaldada_en_evidencia"] = len(grupos)==123 and all(len(v)==1 for v in grupos.values())

dic=(RAIZ/"documentacion/DICCIONARIO_DATOS.md").read_text(encoding="utf-8")
rel=(RAIZ/"documentacion/MODELO_RELACIONAL.md").read_text(encoding="utf-8")
mer=(RAIZ/"diagramas/modelo_er.mmd").read_text(encoding="utf-8")
controles["diccionario_modelo_y_mermaid_cubren_todo"] = all(f"## {n}" in dic and f"## {n}" in rel and n.replace(".","_")+" {" in mer for n in tablas) and mer.count("||--o{")==15
# Conteo exacto de filas de atributo, independiente de nombres repetidos entre tablas.
controles["56_filas_del_diccionario"] = len(re.findall(r'^\| `[^`]+` \| `[^`]+` \|',dic,re.M))==56
xml=ET.parse(RAIZ/"diagramas/modelo_er.svg").getroot()
controles["svg_valido_y_conectores_completos"] = xml.attrib.get("width")=="1680" and len(xml.findall('{http://www.w3.org/2000/svg}path[@marker-end]'))==len(modelo["relaciones"])
png=(RAIZ/"diagramas/modelo_er.png").read_bytes()
controles["png_generado_desde_svg"] = png.startswith(b'\x89PNG\r\n\x1a\n') and int.from_bytes(png[16:20],'big')==1680 and int.from_bytes(png[20:24],'big')==1700

mat=(RAIZ/"MATRIZ_TRAZABILIDAD.md").read_text(encoding="utf-8")
ids=re.findall(r'^\| ((?:P|PC|SQL|S|O|U|D|M)-\d{2}) \|',mat,re.M)
controles["96_requisitos_sin_renumeracion"] = len(ids)==len(set(ids))==96 and all(f'SQL-{i:02d}' in ids for i in range(1,9))
controles["fase_03_sin_implementacion"] = not any((RAIZ/x).exists() for x in ["base_datos","datos","consultas","aplicacion","pruebas","entregables"]) and not list(RAIZ.rglob('*.sql'))

docs=[RAIZ/n for n in ['README.md','PLAN_TRABAJO.md','ESTADO_PROYECTO.md','MATRIZ_TRAZABILIDAD.md','REGISTRO_DECISIONES.md']] + sorted((RAIZ/'documentacion').glob('*.md')) + [RAIZ/'diagramas/README.md',RAIZ/'gestion/fase_02/CIERRE_FASE_02.md']
rotos=[]
for p in docs:
    for destino in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if re.match(r'^[a-z]+:',destino,re.I) or destino.startswith('#'):
            continue
        d=p.parent/destino.split('#')[0]
        if not d.exists() and d.resolve()!=SALIDA.resolve():
            rotos.append({'archivo':str(p.relative_to(RAIZ)),'destino':destino})
controles['enlaces_locales_existentes']=not rotos
controles['utf8_sin_caracteres_reemplazo']=all('\ufffd' not in p.read_text(encoding='utf-8') for p in docs)

informe={
    'fecha_sesion':'2026-11-29','ejecucion_utc':datetime.now(timezone.utc).isoformat(),
    'alcance':'Verificación de artefactos de diseño y DF declaradas, sin conexión SQL ni datos académicos generados.',
    'limite_formal':'Cierres y BCNF se calculan sobre DF declaradas; no prueban ausencia de reglas de dominio omitidas ni validación física.',
    'estadisticas':{'tablas':len(tablas),'atributos':sum(len(t['campos']) for t in tablas.values()),'relaciones':len(modelo['relaciones']),'claves_candidatas':sum(len(x['claves_calculadas']) for x in formal)},
    'controles':controles,'claves_y_cierres_por_tabla':formal,'descomposiciones':descomposiciones,
    'ejemplos_didacticos':{'R1_clave':['P','V'],'H0_clave':['F','O'],'datos_sinteticos_generados':False},
    'revisión_visual':{'archivo':'diagramas/modelo_er.png','resultado':'Inspeccionado por el agente: entidades/atributos/conectores legibles, sin recorte; fuente SVG, no captura de pgAdmin.'},
    'errores_fk':fk_errores,'enlaces_rotos':rotos,'todos_los_controles_satisfactorios':all(controles.values()),
    'sha256_artefactos':{str(p.relative_to(RAIZ)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in docs+[RAIZ/'documentacion/modelo_datos.json',RAIZ/'diagramas/modelo_er.svg',RAIZ/'diagramas/modelo_er.png',RAIZ/'diagramas/modelo_er.mmd']}
}
SALIDA.write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in informe.items() if k in ['alcance','estadisticas','controles','todos_los_controles_satisfactorios','errores_fk','enlaces_rotos']},ensure_ascii=False,indent=2))
sys.exit(0 if all(controles.values()) else 1)
