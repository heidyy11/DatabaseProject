"""Genera documentación del modelo; no crea una base ni datos de muestra."""
from pathlib import Path
import json
from html import escape

RAIZ = Path(__file__).resolve().parents[2]
modelo = json.loads((RAIZ / "documentacion/modelo_datos.json").read_text(encoding="utf-8"))
tablas = {t["nombre"]: t for t in modelo["tablas"]}
relaciones = modelo["relaciones"]


def claves(t):
    return [t["pk"]] + t["unicas"]


def marcas(t, campo):
    result = []
    if campo in t["pk"]:
        result.append("PK")
    if any(campo in r["campos_hija"] for r in relaciones if r["hija"] == t["nombre"]):
        result.append("FK")
    if any(campo in k for k in t["unicas"]):
        result.append("UK*" if any(campo in k and len(k) > 1 for k in t["unicas"]) else "UK")
    return ", ".join(result) or "-"


def escribir(nombre, lineas):
    (RAIZ / nombre).write_text("\n".join(lineas) + "\n", encoding="utf-8")


dic = ["# Diccionario de datos", "", "Diseño de fase 02, 2026-11-29. Fuente estructural: [modelo_datos.json](modelo_datos.json). No es DDL ejecutado.", "", "PK: primaria; UK: alternativa única; FK: foránea. UK* participa en una clave compuesta, no es único aisladamente. Todos los componentes PK/UK son NOT NULL. La justificación de reglas está en [REGLAS_NEGOCIO.md](REGLAS_NEGOCIO.md) y de normalización en [NORMALIZACION.md](NORMALIZACION.md).", "", "Los tipos son objetivo para PostgreSQL/PostGIS en fase 03. Identidades positivas, texto normalizado sin vacíos, números finitos y referencias RESTRICT son reglas de diseño. Las comprobaciones entre tablas se implementarán según el catálogo de reglas; no se atribuyen a CHECK de fila.", ""]
for t in tablas.values():
    dic += [f"## {t['nombre']}", "", t["descripcion"], "", "| Atributo | Tipo previsto | Nulo | Claves | Definición | Dominio/regla |", "| --- | --- | --- | --- | --- | --- |"]
    for n, tipo, nulo, desc, dominio in t["campos"]:
        dic.append(f"| `{n}` | `{tipo}` | {'Sí' if nulo else 'No'} | {marcas(t,n)} | {desc} | {dominio} |")
    dic += ["", "Claves candidatas: " + "; ".join("(" + ", ".join(k) + ")" for k in claves(t)) + ".", ""]
    for r in relaciones:
        if r["hija"] == t["nombre"]:
            dic.append(f"- {r['id']}: ({', '.join(r['campos_hija'])}) → {r['padre']}({', '.join(r['campos_padre'])}); cada hija tiene exactamente un padre.")
    dic.append("")
dic += ["## Magnitudes y límites", "", "Las áreas académicas usan m² y los avalúos COP; vigencia es año. Las geometrías son MultiPolygon 2D/SRID 4326. `altura_origen` conserva el valor informado sin asumir metros; `pisos_origen` no produce por sí solo área construida. Ningún área oficial se almacena multiplicando grados cuadrados por una constante. Los valores sintéticos se distinguen por tabla, códigos y fuente SINTETICA; no se repite una etiqueta derivable en cada fila.", "", "El contexto Santa Fe/Bogotá/Colombia está documentado a nivel del proyecto; no se duplica en cada fila ni se introduce una jerarquía administrativa adicional que el alcance no requiere."]
escribir("documentacion/DICCIONARIO_DATOS.md", dic)

rel = ["# Modelo relacional", "", "Fase 02, 2026-11-29. Diseño revisable antes del DDL. Fuente estructural: [modelo_datos.json](modelo_datos.json).", "", "## Organización y alcance", "", "Dos esquemas lógicos dentro de una única base PostgreSQL: `predial` contiene la solución académica, fuentes y contexto compartido; `cartografia` contiene referencias oficiales de lotes/códigos/huellas. No son bases separadas ni microservicios. Los nombres definitivos del diseño son los siguientes; SQL de creación se hará solo en 03.", "", "El modelo tiene diez relaciones, conserva las seis tablas mínimas del profesor y añade lote, uso, agrupación cartográfica y huella por justificación del dominio/3FN. Los predios académicos no apuntan a lotes reales. No se guardan indicadores económicos agregados en esta versión.", ""]
for t in tablas.values():
    rel += [f"## {t['nombre']}", "", "`" + t["nombre"] + "(" + ", ".join(c[0] for c in t["campos"]) + ")`", "", t["descripcion"], "", "- PK: " + ", ".join(t["pk"]) + "."]
    for k in t["unicas"]:
        rel.append("- UNIQUE y clave candidata alternativa: (" + ", ".join(k) + ").")
    for r in relaciones:
        if r["hija"] == t["nombre"]:
            rel.append(f"- FK {r['id']}: ({', '.join(r['campos_hija'])}) → {r['padre']}({', '.join(r['campos_padre'])}).")
    rel.append("")
rel += ["## Cardinalidades y opcionalidad", "", "En cada fila siguiente un padre admite **0..N hijas** y cada hija exige **exactamente 1 padre**. No hay FK nullable. La ausencia de hijas es válida durante registro/carga; los mínimos y cobertura de entrega se verifican sobre la muestra completa, no con CHECK global de conteos.", "", "| ID | Padre | Hija | Rol | Procedencia exigida |", "| --- | --- | --- | --- | --- |"]
for r in relaciones:
    rel.append(f"| {r['id']} | `{r['padre']}` | `{r['hija']}` | {r['rol']} | {r.get('naturaleza','No aplica clasificación de fuente en esta FK')} |")
rel += ["", "## Restricciones e implementación posterior", "", "- PK/UK/NOT NULL, FK y dominios de fila definidos en el diccionario; FK con borrado y actualización de clave RESTRICT. No hay eliminación en cascada de datos académicos por borrar contexto.", "- Fuente OFICIAL para barrio/manzana/lote/huella; SINTETICA para predio/construcción/avalúo. Se planifica validación compartida en disparadores para estos vínculos y protección de naturaleza de fuente referenciada; una FK simple no comprueba esa clasificación.", "- Correspondencia de prefijos de códigos con el padre: validación entre tablas en carga y disparador compartido para evitar referencias a padres de otro ámbito. No se guarda código del padre duplicado en la hija cuando ya hay FK interna.", "- Las geometrías requieren tipo/SRID, dimensión 2, validez y no vaciedad. Contención/solapes entre capas se revisarán como calidad de carga: no se rechaza automáticamente una fuente por diferencias de borde sin investigar tolerancia.", "- Una sola valoración seleccionada por (predio_id, vigencia); fuentes alternativas del mismo año no se acumulan. Para esta versión no se modela multifuente histórica de avalúo individual ni revisiones oficiales.", "- Fuente/captura documenta transformación y manifiesto. El modelo no implementa archivo multitemporal de versiones catastrales; se mantiene una instantánea de referencia por entrega, con los originales conservados fuera de las tablas operativas.", "", "## Índices previstos, sujetos a comprobación en 03", "", "PK y UK ya justifican índices de identidad/búsqueda exacta; no duplicarlos. Evaluar B-tree para FKs hijas no cubiertas por índices existentes; el UNIQUE (predio_id,vigencia) cubre su primer componente. Evaluar GiST en las cuatro geometrías para consultas/revisión cartográfica. Búsqueda parcial por dirección con ILIKE sobre quince registros no justifica instalar pg_trgm por defecto. No crear índices sobre cada columna sin necesidad.", "", "## Magnitudes y rutas de consulta", "", "SQL-05 usará área de terreno del predio académico; las áreas geodésicas de lotes oficiales son una magnitud separada y derivada. SQL-06/07 filtran una vigencia explícita y no unen huellas. Predios nuevos pueden no tener construcciones ni avalúo; no se inventa cero para el faltante. Cobertura de avalúos se informa junto a suma/promedio. Véase [COBERTURA_CONSULTAS_FORMULARIOS.md](COBERTURA_CONSULTAS_FORMULARIOS.md)."]
escribir("documentacion/MODELO_RELACIONAL.md", rel)

mer = ["erDiagram"]
for t in tablas.values():
    mer.append("    " + t["nombre"].replace(".", "_") + " {")
    for n, tipo, _, _, _ in t["campos"]:
        m = marcas(t,n).replace("*", "")
        mer.append(f"        {tipo.split('(')[0].replace(' ','_')} {n}" + (" " + m.replace(", ",",") if m != "-" else ""))
    mer.append("    }")
for r in relaciones:
    mer.append(f"    {r['padre'].replace('.','_')} ||--o{{ {r['hija'].replace('.','_')} : {r['rol']}")
escribir("diagramas/modelo_er.mmd", mer)

# Exportación vectorial local. Cardinalidades se toman del mismo manifiesto.
positions = {
    "predial.barrio": (60,160,360), "predial.manzana": (60,460,360),
    "cartografia.lote": (60,760,360), "cartografia.construccion_cartografica": (60,1060,360),
    "cartografia.huella_construccion": (60,1330,360), "predial.uso": (650,160,360),
    "predial.predio": (650,460,360), "predial.construccion": (650,800,360),
    "predial.avaluo_predial": (650,1160,360), "predial.fuente_informacion": (1220,160,400)
}
heights = {n: 66 + len(t["campos"]) * 22 for n,t in tablas.items()}
colors = {"oficial":"#dcecf9","academica":"#ece3fb","catalogo":"#fff0c9","procedencia":"#d7f1e6","agrupacion":"#dcecf9"}
s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1700" viewBox="0 0 1680 1700">', '<rect width="1680" height="1700" fill="#fbfcfe"/>', '<defs><marker id="fin" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10" fill="#345675"/></marker></defs>', '<style>text{font-family:Segoe UI,Arial,sans-serif;fill:#19334b} .campo{font-size:14px} .titulo{font-size:15px;font-weight:600} .etiqueta{font-size:13px;paint-order:stroke;stroke:#fbfcfe;stroke-width:5px;stroke-linejoin:round}</style>', '<text x="60" y="36" font-size="25" font-weight="700">La Merced · Modelo entidad-relación</text>', '<text x="60" y="63" font-size="15">Fase 02 · Geometrías oficiales de referencia y muestra académica independiente · 2026-11-29</text>']


def camino(points, etiqueta, lx, ly, source=False):
    d = "M " + " L ".join(f"{x},{y}" for x,y in points)
    style = ' stroke="#789b8b" stroke-dasharray="6 5"' if source else ' stroke="#345675"'
    s.append(f'<path d="{d}" fill="none"{style} stroke-width="1.8" marker-end="url(#fin)"/>')
    s.append(f'<text class="etiqueta" x="{lx}" y="{ly}">{escape(etiqueta)}</text>')


for i,n in enumerate(["predial.barrio","predial.manzana","cartografia.lote","cartografia.huella_construccion"]):
    x,y,w=positions[n];gx=470+i*22;top=80+i*16;px=1250+i*50
    camino([(px,160),(px,top),(gx,top),(gx,y+72),(x+w,y+72)],"1 fuente → 0..N",x+w+7,y+64,True)
for i,n in enumerate(["predial.predio","predial.construccion","predial.avaluo_predial"]):
    x,y,w=positions[n];gx=1190-i*22;sy=365+i*40;ty=y+heights[n]-25
    camino([(1220,sy),(gx,sy),(gx,ty),(x+w,ty)],"1 fuente → 0..N",x+w+8,ty-10,True)
for parent,child in [("predial.barrio","predial.manzana"),("predial.manzana","cartografia.lote"),("cartografia.lote","cartografia.construccion_cartografica"),("cartografia.construccion_cartografica","cartografia.huella_construccion"),("predial.predio","predial.construccion")]:
    x,y,w=positions[parent];cx,cy,cw=positions[child];start=y+heights[parent];mid=(start+cy)/2
    camino([(x+w/2,start),(cx+cw/2,cy)],"1 → 0..N",x+w/2+12,mid)
camino([(420,558),(650,558)],"1 → 0..N · contexto",435,587)
camino([(650,640),(590,640),(590,1245),(650,1245)],"1 → 0..N",465,1130)
camino([(1010,235),(1100,235),(1100,875),(1010,875)],"1 uso → 0..N",1025,713)
for name,t in tablas.items():
    x,y,w=positions[name];h=heights[name]
    s += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="white" stroke="#9bb0c3"/>', f'<path d="M{x+8},{y} H{x+w-8} Q{x+w},{y} {x+w},{y+8} V{y+38} H{x} V{y+8} Q{x},{y} {x+8},{y}" fill="{colors[t["clase"]]}"/>', f'<text class="titulo" x="{x+13}" y="{y+25}">{escape(name)}</text>']
    for i,c in enumerate(t["campos"]):
        n,tipo,nulo,_,_=c;mark=marcas(t,n);label=n+(" ["+mark+"]" if mark!="-" else "")+(" ?" if nulo else "")
        s.append(f'<text class="campo" x="{x+13}" y="{y+60+i*22}">{escape(label)}</text>')
s += ['<rect x="650" y="1440" width="970" height="165" rx="8" fill="#f0f4f8"/>','<text x="670" y="1468" font-size="16" font-weight="600">Lectura del diagrama</text>','<text x="670" y="1495" font-size="15">Cada hija exige 1 padre; un padre admite 0..N hijas. Flecha hacia la hija.</text>','<text x="670" y="1521" font-size="15">Azul: referencia oficial · Violeta: muestra académica · Verde: procedencia.</text>','<text x="670" y="1547" font-size="15">PK primaria · FK foránea · UK alternativa · UK* clave compuesta · ? permite NULL.</text>','<text x="670" y="1573" font-size="15">No hay relación entre predio académico y lote/huella de inmueble real.</text>','<text x="60" y="1655" font-size="15">Diseño lógico: tipos, restricciones y dependencias completas en el diccionario y el documento de normalización.</text>','<text x="60" y="1680" font-size="14">No es una captura de pgAdmin ni evidencia de una base implementada. Fuente estructural: documentacion/modelo_datos.json.</text>','</svg>']
escribir("diagramas/modelo_er.svg", s)
print(json.dumps({"tablas":len(tablas),"atributos":sum(len(t['campos']) for t in tablas.values()),"relaciones":len(relaciones),"archivos_generados":["DICCIONARIO_DATOS.md","MODELO_RELACIONAL.md","modelo_er.mmd","modelo_er.svg"]},ensure_ascii=False))
