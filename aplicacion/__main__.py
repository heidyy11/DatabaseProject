"""Servidor local WSGI sin depurador; detener con Ctrl+C."""
from waitress import serve
from . import create_app
import os

if __name__ == "__main__":
    host = os.environ.get("APP_HOST", "127.0.0.1")
    puerto = int(os.environ.get("PORT", "5055"))
    if host not in ["127.0.0.1", "0.0.0.0"] or not 1024 <= puerto <= 65535:
        raise RuntimeError("APP_HOST/PORT no tienen valores permitidos.")
    print(f"La Merced — servidor: http://{host}:{puerto}", flush=True)
    serve(create_app(), host=host, port=puerto, threads=4)
