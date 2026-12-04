"""Pruebas reales de las ocho consultas, con oráculo independiente de la muestra.

Los escenarios de otras vigencias, cobertura parcial y altas temporales se
ejecutan en savepoints revertidos. No quedan registros de ensayo persistidos.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import json
import sys

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "consultas"))
from ejecutar import CONSULTAS, ejecutar_consulta, parametros_consulta
from comun import conectar, guardar_json, sha256
from instalar import estado


class RevertirEscenario(Exception):
    pass


def redondear(v):
    return v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def serializable(valor):
    # 159.20 y 159.2 son el mismo Decimal: conservar un formato canónico
    # solo en el registro de pruebas, sin cambiar los códigos de texto.
    if isinstance(valor, Decimal):
        return format(valor.normalize(), "f")
    if isinstance(valor, dict):
        return {k: serializable(v) for k, v in valor.items()}
    if isinstance(valor, (tuple, list)):
        return [serializable(v) for v in valor]
    return valor


def main():
    resultados = []
    muestra = json.loads((R / "datos/muestra/muestra_academica.json").read_text(encoding="utf-8"))
    predios = {p["codigo_predio"]: p for p in muestra["predios"]}
    valores = {v["codigo_predio"]: Decimal(v["valor_cop"]) for v in muestra["avaluos"]}
    areas = {p["codigo_predio"]: Decimal(p["area_terreno_m2"]) for p in muestra["predios"]}
    conteos = Counter(p["codigo_manzana"] for p in predios.values())
    total_area = sum(areas.values(), Decimal(0))

    def comprobar(identificador, actual, esperado):
        resultados.append({"id": identificador, "resultado": "APROBADO" if actual == esperado else "FALLIDO", "actual": serializable(actual), "esperado": serializable(esperado)})

    with conectar(autocommit=True) as c:
        with c.transaction():
            c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            c.execute("SELECT pg_advisory_xact_lock(8103,4)")
            inicial = estado(c)

            def filas(identificador, **cambios):
                return ejecutar_consulta(c, identificador, cambios)[2]

            def escenario(accion):
                try:
                    with c.transaction():
                        fuente_ensayo = c.execute("""INSERT INTO predial.fuente_informacion
                            (codigo,nombre,entidad_responsable,url,fecha_consulta,fecha_datos,
                             version_datos,naturaleza,licencia_codigo,condiciones_uso,metodo_obtencion)
                            VALUES ('ACAD_PRUEBAS_SQL04','Escenarios temporales de consultas',
                            'Proyecto académico La Merced',NULL,DATE '2026-12-01',NULL,'1.0',
                            'SINTETICA','ACADEMICO','Solo ensayos revertidos; sin inmuebles reales',
                            'Fixtures de pruebas/validar_fase_04.py; no atribuir al generador de muestra')
                            RETURNING fuente_id""").fetchone()[0]
                        accion(fuente_ensayo)
                        raise RevertirEscenario()
                except RevertirEscenario:
                    pass

            base = {identificador: filas(identificador) for identificador in CONSULTAS}
            for identificador in CONSULTAS:
                _, _, literal = ejecutar_consulta(c, identificador, literal=True)
                comprobar(identificador + "-LITERAL-PARAMETROS", base[identificador], literal)

            reales = {x["codigo_predio"]: (x["direccion"], x["codigo_manzana"], x["area_terreno_m2"], x["naturaleza"]) for x in base["SQL-01"]}
            esperados = {k: (p["direccion"], p["codigo_manzana"], areas[k], "SINTETICA") for k, p in predios.items()}
            comprobar("SQL-01-MUESTRA-COMPLETA", reales, esperados)
            comprobar("SQL-01-ORDEN-Y-UNICIDAD", [x["codigo_predio"] for x in base["SQL-01"]], sorted(predios))
            comprobar("SQL-01-SECTOR-SIN-DATOS", filas("SQL-01", codigo_sector="000000"), [])
            ids = {x["codigo_predio"]: x["predio_id"] for x in base["SQL-01"]}
            usos = {x["codigo_uso"]: x["uso_id"] for x in base["SQL-04"]}
            for criterio, termino, codigos, nombre in [
                ("codigo", "ACAD-P-0001", ["ACAD-P-0001"], "CODIGO"),
                ("codigo", " acad-p-0001 ", ["ACAD-P-0001"], "CODIGO-CANONICO"),
                ("direccion", "m001", sorted(k for k, p in predios.items() if "M001" in p["direccion"]), "DIRECCION-MULTIPLE"),
                ("direccion", "dirección académica m001-p01", ["ACAD-P-0001"], "DIRECCION-MAYUSCULAS-TILDES"),
                ("codigo", "ACAD-P-9999", [], "SIN-COINCIDENCIA"),
                ("codigo", "ACAD-P-0001' OR TRUE --", [], "COMILLAS-CODIGO"),
                ("direccion", "' OR TRUE --", [], "COMILLAS-DIRECCION"),
                ("direccion", "%", [], "PORCENTAJE-LITERAL"),
                ("direccion", "_", [], "SUBRAYADO-LITERAL"),
            ]:
                comprobar("SQL-02-" + nombre, [x["codigo_predio"] for x in filas("SQL-02", criterio=criterio, termino=termino)], codigos)
            comprobar("SQL-02-AMBITO", filas("SQL-02", codigo_sector="000000"), [])
            conteo_real = {x["codigo_manzana"]: x["cantidad_predios"] for x in base["SQL-03"]}
            comprobar("SQL-03-CONTEOS-Y-CEROS", conteo_real, {f"008103{i:03d}": conteos.get(f"008103{i:03d}", 0) for i in range(1, 10)})
            comprobar("SQL-03-CONCILIACION", sum(conteo_real.values()), len(predios))

            constr = muestra["construcciones"]
            comprobar("SQL-04-MUESTRA-COMPLETA", {x["codigo_construccion"]: (x["codigo_predio"], x["codigo_uso"], x["area_construida_m2"]) for x in base["SQL-04"]}, {x["codigo_construccion"]: (x["codigo_predio"], x["codigo_uso"], Decimal(x["area_construida_m2"])) for x in constr})
            opciones = [
                ("PREDIO", {"predio_id": ids["ACAD-P-0001"]}, lambda x: x["codigo_predio"] == "ACAD-P-0001"),
                ("USO", {"uso_id": usos["RESIDENCIAL"]}, lambda x: x["codigo_uso"] == "RESIDENCIAL"),
                ("AREA-MIN-INCLUSIVA", {"area_min_m2": "407.71"}, lambda x: Decimal(x["area_construida_m2"]) >= Decimal("407.71")),
                ("AREA-MAX-INCLUSIVA", {"area_max_m2": "83.58"}, lambda x: Decimal(x["area_construida_m2"]) <= Decimal("83.58")),
                ("AREA-IGUAL", {"area_min_m2": "407.71", "area_max_m2": "407.71"}, lambda x: Decimal(x["area_construida_m2"]) == Decimal("407.71")),
                ("RANGO", {"area_min_m2": "100", "area_max_m2": "350"}, lambda x: Decimal(100) <= Decimal(x["area_construida_m2"]) <= Decimal(350)),
                ("COMBINADOS-AND", {"predio_id": ids["ACAD-P-0001"], "uso_id": usos["RESIDENCIAL"], "area_min_m2": "400"}, lambda x: x["codigo_predio"] == "ACAD-P-0001" and x["codigo_uso"] == "RESIDENCIAL" and Decimal(x["area_construida_m2"]) >= 400),
                ("COMBINACION-SIN-COINCIDENCIA", {"predio_id": ids["ACAD-P-0001"], "uso_id": usos["MIXTO"]}, lambda x: False),
                ("PREDIO-INEXISTENTE", {"predio_id": 999999999}, lambda x: False),
            ]
            for nombre, cambios, predicado in opciones:
                esperado = [x["codigo_construccion"] for x in constr if predicado(x)]
                comprobar("SQL-04-" + nombre, [x["codigo_construccion"] for x in filas("SQL-04", **cambios)], esperado)

            def resumen_area(f):
                return (f["cantidad_predios"], f["area_total_m2"], f["area_promedio_m2"])

            comprobar("SQL-05-TOTAL-PROMEDIO", resumen_area(base["SQL-05"][0]), (15, total_area, redondear(total_area / 15)))
            for manzana in ["008103001", "008103002", "008103003"]:
                a = [areas[k] for k, p in predios.items() if p["codigo_manzana"] == manzana]
                comprobar("SQL-05-MANZANA-" + manzana, resumen_area(filas("SQL-05", codigo_manzana=manzana)[0]), (len(a), sum(a), redondear(sum(a) / len(a))))
            for nombre, cambios in [("MANZANA-VACIA", {"codigo_manzana": "008103004"}), ("MANZANA-INEXISTENTE", {"codigo_manzana": "999999999"}), ("SECTOR-INEXISTENTE", {"codigo_sector": "000000"})]:
                comprobar("SQL-05-" + nombre, resumen_area(filas("SQL-05", **cambios)[0]), (0, None, None))
            comprobar("SQL-06-VALORES-Y-FUENTES", {x["codigo_predio"]: (x["valor_cop"], x["vigencia_consultada"], x["naturaleza"], x["codigo_fuente"], x["estado_avaluo"]) for x in base["SQL-06"]}, {k: (v, 2026, "SINTETICA", "ACAD_GENERADOR_V1_8103", "CON_AVALUO") for k, v in valores.items()})
            sin_ano = filas("SQL-06", vigencia=2025)
            comprobar("SQL-06-ANO-SIN-DATOS-CONSERVA-PADRES", len(sin_ano), 15)
            comprobar("SQL-06-AUSENCIA-NO-ES-CERO", all(x["valor_cop"] is None and x["codigo_fuente"] is None and x["naturaleza"] is None and x["estado_avaluo"] == "SIN_AVALUO" for x in sin_ano), True)
            comprobar("SQL-06-FILTRO-PREDIO", [(x["codigo_predio"], x["valor_cop"]) for x in filas("SQL-06", predio_id=ids["ACAD-P-0001"])], [("ACAD-P-0001", valores["ACAD-P-0001"])])
            comprobar("SQL-06-SECTOR-SIN-DATOS", filas("SQL-06", codigo_sector="000000"), [])
            comprobar("SQL-07-NUEVE-MANZANAS", [x["codigo_manzana"] for x in base["SQL-07"]], [f"008103{i:03d}" for i in range(1, 10)])
            for x in base["SQL-07"]:
                v = [valores[k] for k, p in predios.items() if p["codigo_manzana"] == x["codigo_manzana"]]
                esperado = (len(v), len(v), 0, Decimal("100.00") if v else None, sum(v) if v else None, redondear(sum(v)/len(v)) if v else None)
                actual = (x["predios_totales"], x["predios_con_avaluo"], x["predios_sin_avaluo"], x["cobertura_porcentaje"], x["suma_avaluos_cop"], x["avaluo_promedio_cop"])
                comprobar("SQL-07-CONCILIACION-" + x["codigo_manzana"], actual, esperado)
            comprobar("SQL-07-SUMA-GLOBAL", sum(x["suma_avaluos_cop"] for x in base["SQL-07"] if x["suma_avaluos_cop"] is not None), sum(valores.values()))
            comprobar("SQL-07-ANO-SIN-DATOS", [(x["predios_totales"], x["predios_con_avaluo"], x["suma_avaluos_cop"], x["avaluo_promedio_cop"], x["cobertura_porcentaje"]) for x in filas("SQL-07", vigencia=2025)], [(5, 0, None, None, Decimal("0.00"))] * 3 + [(0, 0, None, None, None)] * 6)
            comprobar("SQL-07-SECTOR-SIN-DATOS", filas("SQL-07", codigo_sector="000000"), [])
            for umbral, esperado in [(0, sorted(conteos)), (4, sorted(conteos)), (5, []), (100, [])]:
                comprobar("SQL-08-UMBRAL-" + str(umbral), [x["codigo_manzana"] for x in filas("SQL-08", umbral=umbral)], esperado)

            manzana_id = c.execute("SELECT manzana_id FROM predial.manzana WHERE codigo_manzana='008103001'").fetchone()[0]

            def otro_ano(fuente):
                for codigo, valor in [("ACAD-P-0001", "100.00"), ("ACAD-P-0002", "100.01")]:
                    c.execute("INSERT INTO predial.avaluo_predial(predio_id,vigencia,valor_cop,fuente_id) VALUES(%s,2025,%s,%s)", (ids[codigo], Decimal(valor), fuente))
                comprobar("TEMP-ANO-06-2026-AISLADO", filas("SQL-06"), base["SQL-06"])
                comprobar("TEMP-ANO-07-2026-AISLADO", filas("SQL-07"), base["SQL-07"])
                r = filas("SQL-07", vigencia=2025)[0]
                comprobar("TEMP-ANO-07-COBERTURA-Y-REDONDEO", (r["predios_totales"], r["predios_con_avaluo"], r["predios_sin_avaluo"], r["cobertura_porcentaje"], r["suma_avaluos_cop"], r["avaluo_promedio_cop"]), (5, 2, 3, Decimal("40.00"), Decimal("200.01"), Decimal("100.01")))
                comprobar("TEMP-ANO-06-VALORES-Y-AUSENCIAS", {x["codigo_predio"]: x["valor_cop"] for x in filas("SQL-06", vigencia=2025)}, {k: Decimal("100.00") if k == "ACAD-P-0001" else Decimal("100.01") if k == "ACAD-P-0002" else None for k in predios})

            escenario(otro_ano)

            def cobertura_parcial(fuente):
                c.execute("DELETE FROM predial.avaluo_predial WHERE predio_id=%s AND vigencia=2026", (ids["ACAD-P-0001"],))
                r = filas("SQL-06", predio_id=ids["ACAD-P-0001"])[0]
                comprobar("TEMP-PARCIAL-06-CONSERVA-PREDIO", (r["codigo_predio"], r["valor_cop"], r["estado_avaluo"]), ("ACAD-P-0001", None, "SIN_AVALUO"))
                r = filas("SQL-07")[0]
                v = [valores[k] for k, p in predios.items() if p["codigo_manzana"] == "008103001" and k != "ACAD-P-0001"]
                comprobar("TEMP-PARCIAL-07-DENOMINADOR-CORRECTO", (r["predios_totales"], r["predios_con_avaluo"], r["predios_sin_avaluo"], r["cobertura_porcentaje"], r["suma_avaluos_cop"], r["avaluo_promedio_cop"]), (5, 4, 1, Decimal("80.00"), sum(v), redondear(sum(v)/4)))

            escenario(cobertura_parcial)

            def predio_sin_hijos(fuente):
                direccion = "DIRECCIÓN ACADÉMICA PRUEBA 100%_O'Brien\\X (FICTICIA)"
                nuevo = c.execute("INSERT INTO predial.predio(codigo_predio,direccion,manzana_id,area_terreno_m2,fuente_id) VALUES('ACAD-P-99999999',%s,%s,11.11,%s) RETURNING predio_id", (direccion, manzana_id, fuente)).fetchone()[0]
                for termino in ["%", "_", "O'Brien", "\\X"]:
                    comprobar("TEMP-LITERAL-" + termino, [x["codigo_predio"] for x in filas("SQL-02", criterio="direccion", termino=termino)], ["ACAD-P-99999999"])
                comprobar("TEMP-SIN-HIJOS-03", filas("SQL-03")[0]["cantidad_predios"], 6)
                comprobar("TEMP-SIN-HIJOS-05", resumen_area(filas("SQL-05")[0]), (16, total_area + Decimal("11.11"), redondear((total_area + Decimal("11.11"))/16)))
                r = filas("SQL-06", predio_id=nuevo)[0]
                comprobar("TEMP-SIN-HIJOS-06", (r["estado_avaluo"], r["valor_cop"]), ("SIN_AVALUO", None))
                r = filas("SQL-07")[0]
                comprobar("TEMP-SIN-HIJOS-07", (r["predios_totales"], r["predios_con_avaluo"], r["predios_sin_avaluo"], r["cobertura_porcentaje"]), (6, 5, 1, Decimal("83.33")))
                comprobar("TEMP-SIN-HIJOS-08-FRONTERA", [x["codigo_manzana"] for x in filas("SQL-08", umbral=5)], ["008103001"])

            escenario(predio_sin_hijos)

            def hijo_adicional(fuente):
                c.execute("INSERT INTO predial.construccion(codigo_construccion,predio_id,uso_id,area_construida_m2,fuente_id) VALUES('ACAD-C-99999999',%s,%s,99.99,%s)", (ids["ACAD-P-0001"], usos["RESIDENCIAL"], fuente))
                comprobar("TEMP-CONSTRUCCION-04-NUEVA-FILA", len(filas("SQL-04")), 9)
                comprobar("TEMP-CONSTRUCCION-05-SIN-MULTIPLICAR", filas("SQL-05"), base["SQL-05"])
                comprobar("TEMP-CONSTRUCCION-07-SIN-MULTIPLICAR", filas("SQL-07"), base["SQL-07"])

            escenario(hijo_adicional)
            invalidos = [
                ("SQL-06", {"vigencia": None}), ("SQL-06", {"vigencia": 1899}), ("SQL-07", {"vigencia": 10000}),
                ("SQL-07", {"vigencia": True}), ("SQL-06", {"vigencia": 2026.5}),
                ("SQL-08", {"umbral": -1}), ("SQL-08", {"umbral": 4.5}), ("SQL-08", {"umbral": "4"}),
                ("SQL-01", {"codigo_sector": "008103' OR TRUE"}), ("SQL-01", {"codigo_sector": None}),
                ("SQL-02", {"termino": "   "}), ("SQL-02", {"criterio": "otro"}), ("SQL-02", {"termino": "a\x00b"}),
                ("SQL-04", {"area_min_m2": "NaN"}), ("SQL-04", {"area_max_m2": "Infinity"}),
                ("SQL-04", {"area_min_m2": "-1"}), ("SQL-04", {"area_min_m2": "200", "area_max_m2": "100"}),
                ("SQL-04", {"predio_id": 0}), ("SQL-04", {"uso_id": 32768}),
                ("SQL-05", {"codigo_manzana": "cualquiera"}), ("SQL-01", {"campo_desconocido": "x"}),
            ]
            for i, (identificador, cambios) in enumerate(invalidos, 1):
                try:
                    parametros_consulta(identificador, cambios)
                    rechazado = False
                except ValueError:
                    rechazado = True
                comprobar("PARAM-INVALIDO-" + str(i).zfill(2), rechazado, True)
            final = estado(c)
            comprobar("ESTADO-FINAL-SIN-CAMBIOS", final, inicial)
    salida = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "alcance": "Consultas reales; oráculo de muestra/Decimal y escenarios temporales revertidos", "muestra_sha256": sha256(R / "datos/muestra/muestra_academica.json"), "sql_hashes": {k: sha256(R / "consultas" / v["archivo"]) for k, v in CONSULTAS.items()}, "escenarios_temporales": "Otra vigencia, cobertura parcial, predio sin hijos y construcción adicional: todos revertidos por savepoint, incluida su fuente propia ACAD_PRUEBAS_SQL04; no atribuidos al generador de muestra; secuencias pueden consumir números", "casos": resultados, "todos_aprobados": all(x["resultado"] == "APROBADO" for x in resultados), "resumen": {k: sum(x["resultado"] == k for x in resultados) for k in ["APROBADO", "FALLIDO"]}}
    guardar_json(R / "evidencias/consultas/PRUEBAS_FASE_04.json", salida)
    print(json.dumps({"todos_aprobados": salida["todos_aprobados"], "resumen": salida["resumen"], "fallos": [x["id"] for x in resultados if x["resultado"] == "FALLIDO"]}, ensure_ascii=False, indent=2))
    if not salida["todos_aprobados"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
