"""Acceso real a PostgreSQL; consultas académicas reutilizadas y escritura atómica."""
import psycopg
from flask import current_app
from psycopg.rows import dict_row

from consultas.ejecutar import ejecutar_consulta

SECTOR = "008103"
FUENTE_MANUAL = "ACAD_REGISTRO_MANUAL_V1"


class ManzanaInvalida(ValueError):
    pass


class ConfiguracionDatosInvalida(RuntimeError):
    pass


def conectar_web():
    return psycopg.connect(**current_app.config["DB_PARAMS"], row_factory=dict_row)


def listar_predios():
    with conectar_web() as c:
        c.execute("SET TRANSACTION READ ONLY")
        return ejecutar_consulta(c, "SQL-01", {"codigo_sector": SECTOR})[2]


def buscar_predios(criterio, termino):
    with conectar_web() as c:
        c.execute("SET TRANSACTION READ ONLY")
        return ejecutar_consulta(c, "SQL-02", {"codigo_sector": SECTOR, "criterio": criterio, "termino": termino})[2]


def listar_manzanas():
    with conectar_web() as c:
        c.execute("SET TRANSACTION READ ONLY")
        return c.execute("""SELECT m.manzana_id,m.codigo_manzana
            FROM predial.manzana m JOIN predial.barrio b USING(barrio_id)
            WHERE b.codigo_sector=%s ORDER BY m.codigo_manzana""", (SECTOR,)).fetchall()


def registrar_predio(datos):
    with conectar_web() as c:
        fuente = c.execute("SELECT fuente_id FROM predial.fuente_informacion WHERE codigo=%s AND naturaleza=%s", (FUENTE_MANUAL, "SINTETICA")).fetchone()
        if fuente is None:
            raise ConfiguracionDatosInvalida("No está disponible la fuente de registro académico manual.")
        fila = c.execute("""INSERT INTO predial.predio
            (codigo_predio,direccion,manzana_id,area_terreno_m2,fuente_id)
            SELECT %s,%s,m.manzana_id,%s,%s
            FROM predial.manzana m JOIN predial.barrio b USING(barrio_id)
            WHERE m.manzana_id=%s AND b.codigo_sector=%s
            RETURNING predio_id,codigo_predio""", (datos["codigo_predio"], datos["direccion"], datos["area_terreno_m2"], fuente["fuente_id"], datos["manzana_id"], SECTOR)).fetchone()
        if fila is None:
            raise ManzanaInvalida("La manzana seleccionada no pertenece a La Merced.")
        return fila  # El contexto confirma la transacción al salir; errores revierten.
