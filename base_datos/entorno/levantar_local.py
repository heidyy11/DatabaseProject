"""Instancia dedicada, persistente y solo en 127.0.0.1; requiere Podman operativo."""
from pathlib import Path
import argparse
import json
import os
import re
import secrets
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import RAIZ, configuracion, guardar_json

NOMBRE = "la-merced-postgis"
VOLUMEN = "la-merced-pg18-datos"
IMAGEN = "docker.io/postgis/postgis@sha256:324d407ed74cdd21902734dcd4ff635c3e448bd349d7f87e1e0f930291fa154a"


def ejecutar(*argumentos):
    return subprocess.run(["podman", *argumentos], check=True, capture_output=True, text=True, encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--imagen", default=IMAGEN)
    p.add_argument("--nombre", default=NOMBRE, help="Contenedor del proyecto; permite una reproducción aislada.")
    p.add_argument("--volumen", default=VOLUMEN)
    p.add_argument("--puerto", type=int, help="Puerto de la copia local; debe coincidir con su configuración si existe.")
    args = p.parse_args()
    if not all(re.fullmatch(r"la-merced-[a-z0-9-]+", n) for n in [args.nombre,args.volumen]):
        raise RuntimeError("Los nombres deben pertenecer al espacio la-merced- del proyecto.")
    if args.puerto is not None and not 1024 <= args.puerto <= 65535:
        raise RuntimeError("Puerto local fuera del intervalo 1024–65535.")
    nombre, volumen = args.nombre, args.volumen
    env = RAIZ / ".env.local"
    if not env.exists():
        env.write_text("# Credenciales locales; excluidas de Git. No publicar.\nPGHOST=127.0.0.1\nPGPORT=" + str(args.puerto or 55433) + "\nPGDATABASE=la_merced\nPGUSER=merced_admin\nPGPASSWORD=" + secrets.token_urlsafe(24) + "\n", encoding="utf-8")
    c = configuracion()
    if c.get("PGHOST") != "127.0.0.1" or c.get("PGDATABASE") != "la_merced":
        raise RuntimeError("Este lanzador solo prepara la instancia local dedicada la_merced.")
    if args.puerto is not None and int(c["PGPORT"]) != args.puerto:
        raise RuntimeError("El puerto solicitado difiere del archivo local; se conserva el entorno existente.")
    contenedores = json.loads(ejecutar("ps", "-a", "--format", "json").stdout)
    existentes = [x for x in contenedores if nombre in x.get("Names", [])]
    if existentes:
        inspeccion = json.loads(ejecutar("inspect", nombre).stdout)[0]
        if inspeccion.get("Config", {}).get("Labels", {}).get("proyecto") != "la_merced":
            raise RuntimeError("El nombre ya existe y no pertenece al proyecto; no se modifica.")
        enlaces = inspeccion.get("HostConfig", {}).get("PortBindings", {}).get("5432/tcp", [])
        montajes = inspeccion.get("Mounts", [])
        if not any(e.get("HostIp")=="127.0.0.1" and e.get("HostPort")==c["PGPORT"] for e in enlaces) or not any(m.get("Name")==volumen and m.get("Destination")=="/var/lib/postgresql" for m in montajes):
            raise RuntimeError("Puerto/volumen del contenedor no coincide con esta copia; no se reutiliza.")
        ejecutar("start", nombre)
    else:
        ejecutar("volume", "create", volumen)
        # --env-file evita incluir secretos en los argumentos o en la salida.
        secreto = RAIZ / "tmp/local/postgres.env"
        secreto.parent.mkdir(parents=True, exist_ok=True)
        secreto.write_text("POSTGRES_DB=" + c["PGDATABASE"] + "\nPOSTGRES_USER=" + c["PGUSER"] + "\nPOSTGRES_PASSWORD=" + c["PGPASSWORD"] + "\n", encoding="utf-8")
        ejecutar("run", "-d", "--name", nombre, "--label", "proyecto=la_merced", "--publish", "127.0.0.1:" + c["PGPORT"] + ":5432", "--env-file", str(secreto), "--volume", volumen + ":/var/lib/postgresql", args.imagen)
    for _ in range(30):
        r = subprocess.run(["podman", "exec", nombre, "pg_isready", "-U", c["PGUSER"], "-d", c["PGDATABASE"]], capture_output=True)
        if r.returncode == 0:
            break
        time.sleep(1)
    else:
        raise RuntimeError("La instancia no quedó lista en 30 segundos; revisar logs locales.")
    inspeccion = json.loads(ejecutar("inspect", nombre).stdout)[0]
    imagen = json.loads(ejecutar("image", "inspect", args.imagen).stdout)[0]
    pgpass = RAIZ / "tmp/local/pgpass.conf"
    pgpass.write_text(":".join(c[x] for x in ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]) + "\n", encoding="utf-8")
    # Se registra un servidor de proyecto con PassFile, sin contraseña en JSON.
    etiqueta = "La Merced - proyecto académico" if nombre == NOMBRE else "La Merced - " + nombre
    servidor = {"Servers":{"1":{"Name":etiqueta,"Group":"Proyecto La Merced","Host":c["PGHOST"],"Port":int(c["PGPORT"]),"MaintenanceDB":c["PGDATABASE"],"Username":c["PGUSER"],"SSLMode":"prefer","PassFile":str(pgpass)}}}
    # Escapes ASCII compatibles también con el lector CLI de Windows cp1252.
    (RAIZ/"tmp/local/servidor_pgadmin.json").write_text(json.dumps(servidor,ensure_ascii=True,indent=2)+"\n",encoding="ascii")
    info = {"contenedor":nombre,"volumen":volumen,"imagen_solicitada":args.imagen,"image_id":inspeccion.get("Image"),"digests":imagen.get("RepoDigests"),"host":c["PGHOST"],"puerto":int(c["PGPORT"]),"base":c["PGDATABASE"],"usuario":c["PGUSER"],"credenciales":".env.local y tmp/local/pgpass.conf (no versionados)","servidores_existentes":"No modificados"}
    guardar_json(RAIZ/"evidencias/fase_03/ENTORNO_LOCAL.json",info)
    print(json.dumps(info,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
