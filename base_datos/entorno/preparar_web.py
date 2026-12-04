"""Prepara exclusivamente el usuario local de la aplicación, sin revelar secretos."""
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import RAIZ, conectar, configuracion, guardar_json, sha256
from psycopg import sql

ROL = "merced_web"
MARCA = "Proyecto La Merced: aplicación local fase 05"


def main():
    if configuracion().get("PGDATABASE") != "la_merced":
        raise RuntimeError("La preparación exige la base dedicada la_merced.")
    archivo = RAIZ / ".env.web.local"
    if not archivo.exists():
        archivo.write_text("# Privado: excluir de Git, ZIP y publicación.\nWEB_PGUSER=merced_web\nWEB_PGPASSWORD=" + secrets.token_urlsafe(32) + "\nAPP_SECRET_KEY=" + secrets.token_hex(32) + "\nAPP_COOKIE_SECURE=0\n", encoding="utf-8")
    valores = dict(linea.split("=", 1) for linea in archivo.read_text(encoding="utf-8").splitlines() if linea and not linea.startswith("#") and "=" in linea)
    if valores.get("WEB_PGUSER") != ROL or not valores.get("WEB_PGPASSWORD") or len(valores.get("APP_SECRET_KEY", "")) < 32:
        raise RuntimeError("Configuración web local incompleta o rol distinto del dedicado.")
    permisos = RAIZ / "base_datos/permisos/01_usuario_web.sql"
    with conectar() as c:
        rol = c.execute("SELECT rolname,rolsuper,rolcreatedb,rolcreaterole,shobj_description(oid,'pg_authid') FROM pg_roles WHERE rolname=%s", (ROL,)).fetchone()
        if rol:
            if rol[1] or rol[2] or rol[3] or rol[4] != MARCA:
                raise RuntimeError("El rol existente no coincide con la cuenta limitada del proyecto; no se modifica.")
            # No se cambia su contraseña en una reejecución.
        else:
            c.execute(sql.SQL("CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD {}").format(sql.Identifier(ROL), sql.Literal(valores["WEB_PGPASSWORD"])))
            c.execute(sql.SQL("COMMENT ON ROLE {} IS {}").format(sql.Identifier(ROL), sql.Literal(MARCA)))
        texto = "\n".join(x for x in permisos.read_text(encoding="utf-8").splitlines() if x.strip() not in ["BEGIN;", "COMMIT;"])
        c.execute(texto, prepare=False)
        fuente = c.execute("SELECT codigo,naturaleza FROM predial.fuente_informacion WHERE codigo='ACAD_REGISTRO_MANUAL_V1'").fetchone()
        if fuente != ("ACAD_REGISTRO_MANUAL_V1", "SINTETICA"):
            raise RuntimeError("Falta la fuente de registro académico manual validada en 03.")
    # Comprobar credenciales y permisos reales sin usar el administrador.
    import psycopg
    cfg = configuracion()
    with psycopg.connect(host=cfg["PGHOST"], port=int(cfg["PGPORT"]), dbname="la_merced", user=ROL, password=valores["WEB_PGPASSWORD"], connect_timeout=5) as c:
        privilegios = c.execute("""SELECT current_user,
            has_table_privilege(current_user,'predial.predio','SELECT'),
            has_column_privilege(current_user,'predial.predio','codigo_predio','INSERT'),
            has_table_privilege(current_user,'predial.predio','UPDATE'),
            has_table_privilege(current_user,'predial.predio','DELETE'),
            has_table_privilege(current_user,'predial.fuente_informacion','INSERT')""").fetchone()
        if privilegios != (ROL, True, True, False, False, False):
            raise RuntimeError("Privilegios web diferentes de los previstos; revisar sin ampliar permisos.")
    reporte = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "rol": ROL, "login_limitado_comprobado": True, "privilegios": {"leer_contexto_fuentes_predios": True, "insertar_columnas_predio": True, "actualizar_predio": False, "borrar_predio": False, "crear_fuentes": False}, "archivo_permisos_sha256": sha256(permisos), "secretos": ".env.web.local excluido de Git/entrega", "fuente_registro": fuente, "tablas_datos_modificados": False}
    guardar_json(RAIZ / "evidencias/fase_05/USUARIO_WEB.json", reporte)
    print(json.dumps(reporte, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
