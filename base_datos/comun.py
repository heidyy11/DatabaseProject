"""Configuración compartida; no imprime contraseñas ni modifica servidores ajenos."""
from pathlib import Path
import hashlib
import json
import os

RAIZ = Path(__file__).resolve().parents[1]


def configuracion():
    valores = {}
    archivo = RAIZ / ".env.local"
    if archivo.exists():
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                valores[clave.strip()] = valor.strip()
    for clave in ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]:
        if clave in os.environ:
            valores[clave] = os.environ[clave]
    return valores


def conectar(autocommit=False):
    import psycopg
    c = configuracion()
    faltantes = [x for x in ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"] if not c.get(x)]
    if faltantes:
        raise RuntimeError("Falta configuración local: " + ", ".join(faltantes))
    return psycopg.connect(host=c["PGHOST"], port=int(c["PGPORT"]), dbname=c["PGDATABASE"], user=c["PGUSER"], password=c["PGPASSWORD"], connect_timeout=10, autocommit=autocommit)


def sha256(archivo):
    return hashlib.sha256(Path(archivo).read_bytes()).hexdigest()


def guardar_json(archivo, contenido):
    p = Path(archivo)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(contenido, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
