"""Configuración privada por entorno; sin valores secretos de reserva en código."""
from pathlib import Path
import os

from base_datos.comun import configuracion

RAIZ = Path(__file__).resolve().parents[1]


def cargar_configuracion():
    archivo = RAIZ / ".env.web.local"
    valores = {}
    if archivo.exists():
        valores = dict(linea.split("=", 1) for linea in archivo.read_text(encoding="utf-8").splitlines() if linea and not linea.startswith("#") and "=" in linea)
    for clave in ["WEB_PGUSER", "WEB_PGPASSWORD", "APP_SECRET_KEY", "APP_COOKIE_SECURE", "APP_TRUSTED_HOSTS", "WEB_PGSSLMODE"]:
        if clave in os.environ:
            valores[clave] = os.environ[clave]
    if not valores.get("WEB_PGUSER") or not valores.get("WEB_PGPASSWORD") or len(valores.get("APP_SECRET_KEY", "")) < 32:
        raise RuntimeError("Falta configuración web. Ejecuta base_datos/entorno/preparar_web.py o define las variables WEB_PGUSER, WEB_PGPASSWORD y APP_SECRET_KEY.")
    base = configuracion()
    conexion = {"host": base.get("PGHOST", "127.0.0.1"), "port": int(base.get("PGPORT", "55433")), "dbname": base.get("PGDATABASE", "la_merced"), "user": valores["WEB_PGUSER"], "password": valores["WEB_PGPASSWORD"], "connect_timeout": 10, "application_name": "la_merced_web"}
    if valores.get("WEB_PGSSLMODE"):
        if valores["WEB_PGSSLMODE"] not in ["require", "verify-full"]:
            raise RuntimeError("WEB_PGSSLMODE debe exigir TLS: require o verify-full.")
        conexion["sslmode"] = valores["WEB_PGSSLMODE"]
    return {
        "SECRET_KEY": valores["APP_SECRET_KEY"],
        "DB_PARAMS": conexion,
        "TRUSTED_HOSTS": [h.strip() for h in valores["APP_TRUSTED_HOSTS"].split(",") if h.strip()] if valores.get("APP_TRUSTED_HOSTS") else None,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": valores.get("APP_COOKIE_SECURE", "0") == "1",
        "MAX_CONTENT_LENGTH": 16384,
        "MAX_FORM_PARTS": 10,
        "DEBUG": False,
        "TESTING": False,
    }
