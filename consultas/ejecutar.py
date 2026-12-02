"""Ejecuta/exporta las ocho consultas canónicas con parámetros separados del SQL.

Los .sql se ejecutan sin adaptación en pgAdmin. En Python solo se sustituye
la SELECT de parámetros entre marcadores por placeholders tipados; las
uniones/filtros/agregaciones del mismo archivo permanecen sin cambios.
"""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import argparse
import csv
import json
import re
import sys

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "base_datos"))
from comun import conectar, guardar_json, sha256
from instalar import estado
from psycopg.rows import dict_row

CATALOGO = json.loads((R / "consultas/catalogo.json").read_text(encoding="utf-8"))
CONSULTAS = {q["id"]: q for q in CATALOGO["consultas"]}
PATRON = re.compile(r"(-- PARAMETROS_INICIO\s*\n).*?(\s*-- PARAMETROS_FIN)", re.S)


def parametros_consulta(identificador, cambios=None):
    q = CONSULTAS[identificador]
    especificaciones = {p["nombre"]: p for p in q["parametros"]}
    cambios = {} if cambios is None else cambios
    if not isinstance(cambios, dict) or set(cambios) - set(especificaciones):
        raise ValueError("Parámetros desconocidos o formato distinto de un objeto JSON.")
    valores = {p["nombre"]: p["defecto"] for p in q["parametros"]}
    valores.update(cambios)
    for nombre, valor in valores.items():
        tipo = especificaciones[nombre]["tipo"]
        if valor is None:
            if tipo in ["id_bigint", "id_smallint", "area", "manzana"]:
                continue
            raise ValueError(nombre + " es obligatorio y no admite NULL.")
        if tipo in ["sector", "manzana", "criterio", "termino"]:
            if not isinstance(valor, str):
                raise ValueError(nombre + " debe ser texto.")
            valor = valor.strip()
            if tipo in ["sector", "manzana"]:
                if not re.fullmatch(r"[0-9]{6}" if tipo == "sector" else r"[0-9]{9}", valor):
                    raise ValueError(nombre + " tiene formato inválido.")
            elif tipo == "criterio":
                valor = valor.lower()
                if valor not in ["codigo", "direccion"]:
                    raise ValueError("criterio debe ser codigo o direccion.")
            elif not (1 <= len(valor) <= 180) or "\x00" in valor:
                raise ValueError("termino requiere 1–180 caracteres y no admite NUL.")
        elif tipo == "area":
            if isinstance(valor, (bool, float)) or not isinstance(valor, (str, int, Decimal)):
                raise ValueError(nombre + " debe ser decimal exacto; usar texto en JSON.")
            try:
                valor = Decimal(valor)
            except InvalidOperation as exc:
                raise ValueError(nombre + " debe ser decimal.") from exc
            if not valor.is_finite() or not (0 <= valor <= Decimal("9999999999.99")):
                raise ValueError(nombre + " debe ser finito, no negativo y compatible con el dominio de área.")
        else:
            limites = {"id_bigint": (1, 9223372036854775807), "id_smallint": (1, 32767), "vigencia": (1900, 9999), "umbral": (0, 2147483647)}
            minimo, maximo = limites[tipo]
            if type(valor) is not int or not (minimo <= valor <= maximo):
                raise ValueError(nombre + " debe ser entero dentro de su dominio.")
        valores[nombre] = valor
    if "area_min_m2" in valores and valores["area_min_m2"] is not None and valores["area_max_m2"] is not None and valores["area_min_m2"] > valores["area_max_m2"]:
        raise ValueError("El área mínima no puede superar la máxima.")
    return valores


def sql_parametrizado(identificador):
    q = CONSULTAS[identificador]
    texto = (R / "consultas" / q["archivo"]).read_text(encoding="utf-8")
    if len(PATRON.findall(texto)) != 1:
        raise ValueError("El SQL debe contener exactamente un bloque de parámetros.")
    for p in q["parametros"]:
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", p["nombre"]) or p["cast"] not in ["text", "bigint", "smallint", "numeric", "integer"]:
            raise ValueError("Metadato SQL no permitido.")
    seleccion = "    SELECT " + ",\n           ".join("%(" + p["nombre"] + ")s::" + p["cast"] + " AS " + p["nombre"] for p in q["parametros"])
    return PATRON.sub(lambda m: m[1] + seleccion + "\n" + m[2], texto)


def ejecutar_consulta(c, identificador, cambios=None, literal=False):
    parametros = parametros_consulta(identificador, cambios)
    with c.cursor(row_factory=dict_row) as cursor:
        if literal:
            if cambios:
                raise ValueError("El modo literal comprueba únicamente los ejemplos originales.")
            cursor.execute((R / "consultas" / CONSULTAS[identificador]["archivo"]).read_text(encoding="utf-8"))
        else:
            cursor.execute(sql_parametrizado(identificador), parametros)
        columnas = [x.name for x in cursor.description]
        return parametros, columnas, cursor.fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consulta", choices=CONSULTAS, help="Sin este argumento se ejecutan las ocho con sus ejemplos.")
    parser.add_argument("--parametros-archivo", type=Path, help="JSON de valores que sustituyen los ejemplos; exige --consulta.")
    parser.add_argument("--salida", type=Path, help="Por defecto evidencias/consultas/; usar otro destino para variantes.")
    args = parser.parse_args()
    if args.parametros_archivo and not args.consulta:
        parser.error("--parametros-archivo requiere --consulta")
    cambios = json.loads(args.parametros_archivo.read_text(encoding="utf-8"), parse_float=Decimal) if args.parametros_archivo else None
    # Las variantes no sobrescriben la evidencia canónica por accidente.
    if cambios is not None and args.salida is None:
        parser.error("Una variante requiere --salida, por ejemplo tmp/resultados_variante")
    destino = args.salida or R / "evidencias/consultas"
    if not destino.is_absolute():
        destino = R / destino
    destino.mkdir(parents=True, exist_ok=True)
    identificadores = [args.consulta] if args.consulta else list(CONSULTAS)
    informes = []
    with conectar() as c:
        c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        inicial = estado(c)
        versiones = c.execute("SELECT current_database(),current_user,version(),PostGIS_Full_Version()").fetchone()
        for identificador in identificadores:
            parametros, columnas, filas = ejecutar_consulta(c, identificador, cambios)
            equivalencia = None
            if cambios is None:
                _, columnas_l, filas_l = ejecutar_consulta(c, identificador, literal=True)
                equivalencia = columnas_l == columnas and filas_l == filas
                if not equivalencia:
                    raise RuntimeError("El SQL literal difiere de su ejecución parametrizada: " + identificador)
            informe = {"id": identificador, "fecha_utc": datetime.now(timezone.utc).isoformat(), "naturaleza": CATALOGO["naturaleza"], "parametros": parametros, "archivo_sql": "consultas/" + CONSULTAS[identificador]["archivo"], "sql_sha256": sha256(R / "consultas" / CONSULTAS[identificador]["archivo"]), "equivalencia_literal_parametrizada": equivalencia, "cantidad_filas": len(filas), "columnas": columnas, "filas": filas}
            guardar_json(destino / (identificador + ".json"), informe)
            csv_path = destino / (identificador + ".csv")
            with csv_path.open("w", encoding="utf-8-sig", newline="") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow(columnas)
                escritor.writerows([["\\N" if fila[k] is None else fila[k] for k in columnas] for fila in filas])
            informes.append({"id": identificador, "filas": len(filas), "sql_sha256": informe["sql_sha256"], "json_sha256": sha256(destino / (identificador + ".json")), "csv_sha256": sha256(csv_path), "equivalencia_literal_parametrizada": equivalencia})
        final = estado(c)
        if inicial != final:
            raise RuntimeError("La ejecución cambió el estado de la base.")
        guardar_json(destino / "MANIFIESTO.json", {"fecha_utc": datetime.now(timezone.utc).isoformat(), "ejecucion_real": True, "transaccion": "REPEATABLE READ READ ONLY", "versiones": versiones, "catalogo_sha256": sha256(R / "consultas/catalogo.json"), "base_contenidos": inicial["contenidos"], "esquema_sha256": inicial["esquema_sha256"], "sin_modificaciones": True, "resultados": informes, "nulos_csv": "\\N representa NULL, no cero; UTF-8 con BOM", "decimales_json": "Texto decimal exacto, sin conversión a float"})
    print(json.dumps({"destino": str(destino), "consultas": informes, "sin_modificaciones": True}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
