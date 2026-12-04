"""Pruebas HTTP/Flask sobre PostgreSQL real con el usuario web restringido.

Un predio se confirma mediante POST y se comprueba desde otra conexión.
Finalmente se retira solo ese registro de ensayo identificado, con el usuario
administrador. Los fallos de conexión se inyectan explícitamente y se rotulan.
"""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch
import importlib.metadata
import json
import re
import sys

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from aplicacion import create_app, repositorio
from base_datos.comun import conectar, guardar_json, sha256
from base_datos.instalar import estado
from psycopg import OperationalError
from werkzeug.datastructures import MultiDict

CODIGO = "ACAD-P-990005001"
DIRECCION = "DIRECCIÓN ACADÉMICA PRUEBA <script>alert(1)</script> O'Brien %_ (FICTICIA)"


def main():
    resultados = []
    creado = None
    datos_persistencia = None
    app = create_app({"TESTING": True})

    def comprobar(id, condicion, detalle=None):
        resultados.append({"id": id, "resultado": "APROBADO" if condicion else "FALLIDO", "detalle": detalle})

    def texto(respuesta):
        return respuesta.get_data(as_text=True)

    def csrf(cliente):
        r = cliente.get("/predios/nuevo")
        encontrado = re.search(r'name="csrf_token" value="([^"]+)"', texto(r))
        if not encontrado:
            raise RuntimeError("No hay token del formulario en una respuesta real.")
        return encontrado[1]

    with conectar() as c:
        inicial = estado(c)
        if c.execute("SELECT count(*) FROM predial.predio WHERE codigo_predio=%s", (CODIGO,)).fetchone()[0]:
            raise RuntimeError("El código de ensayo ya existe; no se modifica ni se borra.")
        manzana_id = c.execute("SELECT manzana_id FROM predial.manzana WHERE codigo_manzana='008103001'").fetchone()[0]
    base = {"codigo_predio": CODIGO, "direccion": DIRECCION, "manzana_id": str(manzana_id), "area_terreno_m2": "75,25"}
    cliente = app.test_client()
    try:
        r = cliente.get("/")
        comprobar("WEB-01-LISTADO-REAL", r.status_code == 200 and texto(r).count('<th scope="row"') == 15 and "ACAD-P-0001" in texto(r))
        comprobar("WEB-02-ROTULO-SINTETICO", "Muestra académica" in texto(r) and "Datos sintéticos" in texto(r))
        comprobar("WEB-03-CABECERAS", "script-src 'none'" in r.headers.get("Content-Security-Policy", "") and r.headers.get("X-Content-Type-Options") == "nosniff" and r.headers.get("Cache-Control") == "no-store")
        for nombre, cambios, cantidad in [
            ("CODIGO", {"criterio": "codigo", "termino": "ACAD-P-0001"}, 1),
            ("CODIGO-NORMALIZADO", {"criterio": "codigo", "termino": " acad-p-0001 "}, 1),
            ("DIRECCION", {"criterio": "direccion", "termino": "m001"}, 5),
            ("SIN-RESULTADO", {"criterio": "codigo", "termino": "ACAD-P-88888888"}, 0),
            ("INYECCION", {"criterio": "codigo", "termino": "ACAD-P-0001' OR TRUE --"}, 0),
            ("PORCENTAJE-LITERAL", {"criterio": "direccion", "termino": "%"}, 0),
        ]:
            r = cliente.get("/", query_string=cambios)
            comprobar("WEB-BUSCAR-" + nombre, r.status_code == 200 and texto(r).count('<th scope="row"') == cantidad, {"filas_html": texto(r).count('<th scope="row"'), "http": r.status_code})
        r = cliente.get("/", query_string={"criterio": "direccion", "termino": '<script>alert(1)</script>'})
        comprobar("WEB-BUSCAR-XSS-ESCAPADO", r.status_code == 200 and '<script>alert(1)</script>' not in texto(r) and "&lt;script&gt;" in texto(r))
        for nombre, cambios in [("VACIO", {"criterio": "codigo", "termino": " "}), ("CRITERIO", {"criterio": "otro", "termino": "x"}), ("LONGITUD", {"criterio": "codigo", "termino": "a" * 181}), ("PARAMETRO-AJENO", {"fuente_id": "1"})]:
            r = cliente.get("/", query_string=cambios)
            comprobar("WEB-BUSCAR-INVALIDO-" + nombre, r.status_code == 422)
        formulario = cliente.get("/predios/nuevo")
        comprobar("WEB-FORMULARIO-NUEVE-MANZANAS", formulario.status_code == 200 and len(re.findall(r'<option value="[0-9]+"', texto(formulario))) == 9)
        comprobar("WEB-FORMULARIO-FUENTE-NO-ELEGIBLE", 'name="fuente_id"' not in texto(formulario) and 'name="predio_id"' not in texto(formulario))
        cookie = formulario.headers.get("Set-Cookie", "")
        # Otro cliente nuevo garantiza que se emita la cookie en esta respuesta.
        cookie = app.test_client().get("/predios/nuevo").headers.get("Set-Cookie", "")
        comprobar("WEB-COOKIE-SESION", "HttpOnly" in cookie and "SameSite=Lax" in cookie)
        comprobar("WEB-CSRF-AUSENTE", cliente.post("/predios/nuevo", data=base).status_code == 400)
        comprobar("WEB-CSRF-INCORRECTO", cliente.post("/predios/nuevo", data={**base, "csrf_token": "incorrecto"}).status_code == 400)
        token = csrf(cliente)
        invalidos = [
            ("CODIGO", {"codigo_predio": "CHIP-REAL"}), ("CODIGO-VACIO", {"codigo_predio": ""}),
            ("CODIGO-LARGO", {"codigo_predio": "ACAD-P-" + "1" * 26}),
            ("DIRECCION-SIN-ROTULO", {"direccion": "Calle real"}),
            ("DIRECCION-SOLO-PREFIJO", {"direccion": "DIRECCIÓN ACADÉMICA "}),
            ("DIRECCION-LARGA", {"direccion": "DIRECCIÓN ACADÉMICA " + "x" * 160}),
            ("DIRECCION-CONTROL", {"direccion": "DIRECCIÓN ACADÉMICA x\nx"}),
            ("AREA-CERO", {"area_terreno_m2": "0"}), ("AREA-NEGATIVA", {"area_terreno_m2": "-1"}),
            ("AREA-NAN", {"area_terreno_m2": "NaN"}), ("AREA-INFINITO", {"area_terreno_m2": "Infinity"}),
            ("AREA-EXPONENTE", {"area_terreno_m2": "1e2"}), ("AREA-TRES-DECIMALES", {"area_terreno_m2": "1.234"}),
            ("AREA-DESBORDE", {"area_terreno_m2": "10000000000.00"}),
            ("MANZANA-VACIA", {"manzana_id": ""}), ("MANZANA-NEGATIVA", {"manzana_id": "-1"}),
            ("MANZANA-INEXISTENTE", {"manzana_id": "999999999"}),
            ("FUENTE-SUPLANTADA", {"fuente_id": "1"}),
        ]
        for nombre, cambios in invalidos:
            r = cliente.post("/predios/nuevo", data={**base, **cambios, "csrf_token": token})
            comprobar("WEB-REGISTRO-INVALIDO-" + nombre, r.status_code == 422 and "Revisa los campos" in texto(r), {"http": r.status_code})
        r = cliente.post("/predios/nuevo", data=MultiDict([*base.items(), ("csrf_token", token), ("manzana_id", str(manzana_id))]))
        comprobar("WEB-REGISTRO-PARAMETRO-DUPLICADO", r.status_code == 422)
        r = cliente.post("/predios/nuevo", data={**base, "codigo_predio": "ACAD-P-0001", "csrf_token": token})
        comprobar("WEB-REGISTRO-DUPLICADO", r.status_code == 409 and "ya está registrado" in texto(r) and 'value="75,25"' in texto(r))
        with app.app_context():
            with repositorio.conectar_web() as c:
                comprobar("WEB-USUARIO-RESTRINGIDO", c.execute("SELECT current_user AS usuario").fetchone()["usuario"] == "merced_web")
        r = cliente.post("/predios/nuevo", data={**base, "codigo_predio": CODIGO.lower(), "csrf_token": token})
        # Identificar el registro exclusivamente por código antes de cualquier comprobación
        # que pudiera fallar, para que la limpieza del ensayo sea segura.
        with conectar() as c:
            datos_persistencia = c.execute("""SELECT p.predio_id,p.codigo_predio,p.direccion,p.area_terreno_m2,
                m.codigo_manzana,f.codigo,f.naturaleza FROM predial.predio p
                JOIN predial.manzana m USING(manzana_id)
                JOIN predial.fuente_informacion f ON f.fuente_id=p.fuente_id
                WHERE p.codigo_predio=%s""", (CODIGO,)).fetchone()
        if datos_persistencia:
            creado = datos_persistencia[0]
        comprobar("WEB-REGISTRO-POST-REDIRECT-GET", r.status_code == 303 and "criterio=codigo" in r.headers.get("Location", ""))
        comprobar("WEB-PERSISTENCIA-OTRA-CONEXION", datos_persistencia is not None and datos_persistencia[1:] == (CODIGO, DIRECCION, Decimal("75.25"), "008103001", "ACAD_REGISTRO_MANUAL_V1", "SINTETICA"), datos_persistencia)
        if r.status_code == 303:
            destino = cliente.get(r.headers["Location"])
            comprobar("WEB-REGISTRO-RESULTADO-VISIBLE", destino.status_code == 200 and CODIGO in texto(destino) and "registrado correctamente" in texto(destino) and "Registro académico manual" in texto(destino))
            comprobar("WEB-REGISTRO-XSS-COMILLAS-COMO-TEXTO", "&lt;script&gt;" in texto(destino) and "<script>" not in texto(destino))
        with conectar() as c:
            sin_hijos = c.execute("SELECT (SELECT count(*) FROM predial.construccion WHERE predio_id=%s),(SELECT count(*) FROM predial.avaluo_predial WHERE predio_id=%s)", (creado, creado)).fetchone()
        comprobar("WEB-REGISTRO-SIN-HIJOS", sin_hijos == (0, 0))
        r = cliente.get("/", query_string={"criterio": "direccion", "termino": "O'Brien %_"})
        comprobar("WEB-BUSCAR-REGISTRO-NUEVO-LITERAL", r.status_code == 200 and texto(r).count('<th scope="row"') == 1 and CODIGO in texto(r))
        # Se fuerza una excepción en el punto de conexión; no se detiene PostgreSQL.
        with patch("aplicacion.repositorio.conectar_web", side_effect=OperationalError("Fallo controlado de prueba")):
            for nombre, ruta in [("LISTADO", "/"), ("BUSQUEDA", "/?criterio=codigo&termino=ACAD-P-0001"), ("FORMULARIO", "/predios/nuevo")]:
                r = cliente.get(ruta)
                comprobar("WEB-FALLO-INYECTADO-" + nombre, r.status_code == 503 and "no está disponible" in texto(r) and "Fallo controlado" not in texto(r) and "Traceback" not in texto(r))
        with patch("aplicacion.repositorio.registrar_predio", side_effect=OperationalError("Fallo controlado de escritura")):
            r = cliente.post("/predios/nuevo", data={**base, "csrf_token": token})
            comprobar("WEB-FALLO-INYECTADO-REGISTRO", r.status_code == 503 and "Fallo controlado" not in texto(r))
        comprobar("WEB-ERROR-404", cliente.get("/ruta-inexistente").status_code == 404)
        comprobar("WEB-METODO-405", cliente.delete("/predios/nuevo").status_code == 405)
        comprobar("WEB-LIMITE-CUERPO-413", cliente.post("/predios/nuevo", data={"csrf_token": token, "direccion": "x" * 20000}).status_code == 413)
        comprobar("WEB-CSS-SERVIDO", cliente.get("/static/estilos.css").status_code == 200)
    finally:
        if creado is not None:
            with conectar() as c:
                borrado = c.execute("""DELETE FROM predial.predio p USING predial.fuente_informacion f
                    WHERE p.predio_id=%s AND p.codigo_predio=%s AND p.direccion=%s
                    AND f.fuente_id=p.fuente_id AND f.codigo='ACAD_REGISTRO_MANUAL_V1'""", (creado, CODIGO, DIRECCION)).rowcount
                if borrado != 1:
                    raise RuntimeError("No se pudo retirar exactamente el registro propio de ensayo; revisar antes de continuar.")
    with conectar() as c:
        final = estado(c)
    comprobar("WEB-FINAL-FILAS-ESQUEMA-CONSERVADOS", inicial == final, "Retirado solo el predio confirmado de ensayo; secuencias pueden consumir números.")
    reporte = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "metodo": "Flask test_client con WSGI real y PostgreSQL real bajo merced_web; pruebas iniciales de fase 05", "persistencia": {"commit_real": creado is not None, "comprobado_desde_conexion_independiente": datos_persistencia is not None, "predio_ensayo": datos_persistencia, "retirado_al_final": creado is not None}, "errores_operacion": "Excepciones inyectadas explícitamente en la conexión/escritura; PostgreSQL no se detuvo", "versiones": {k: importlib.metadata.version(k) for k in ["Flask", "psycopg", "waitress"]}, "esquema_sha256": final["esquema_sha256"], "contenidos_finales": final["contenidos"], "casos": resultados, "todos_aprobados": all(x["resultado"] == "APROBADO" for x in resultados), "resumen": {k: sum(x["resultado"] == k for x in resultados) for k in ["APROBADO", "FALLIDO"]}}
    guardar_json(R / "evidencias/fase_05/PRUEBAS_APLICACION.json", reporte)
    print(json.dumps({"todos_aprobados": reporte["todos_aprobados"], "resumen": reporte["resumen"], "fallos": [x for x in resultados if x["resultado"] == "FALLIDO"]}, ensure_ascii=False, indent=2))
    if not reporte["todos_aprobados"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
