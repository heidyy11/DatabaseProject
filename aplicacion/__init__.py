"""Aplicación académica mínima: consulta y registro de predios ficticios."""
import hmac
import secrets

from flask import Flask, flash, redirect, render_template, request, session, url_for
from psycopg import Error as ErrorPostgres
from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation
from werkzeug.exceptions import HTTPException, SecurityError

from consultas.ejecutar import parametros_consulta
from .configuracion import cargar_configuracion
from . import repositorio
from .validaciones import PREFIJO_DIRECCION, validar_registro


def create_app(config_pruebas=None):
    app = Flask(__name__)
    app.config.update(cargar_configuracion())
    if config_pruebas:
        app.config.update(config_pruebas)

    @app.template_filter("numero_es")
    def numero_es(valor):
        return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")

    def token_csrf():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = token_csrf

    @app.after_request
    def cabeceras(respuesta):
        respuesta.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'none'; style-src 'self'; img-src 'self' data:; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["Referrer-Policy"] = "same-origin"
        respuesta.headers["X-Frame-Options"] = "DENY"
        if respuesta.mimetype == "text/html":
            respuesta.headers["Cache-Control"] = "no-store"
        return respuesta

    def servicio_no_disponible(error):
        app.logger.warning("Operación de datos no disponible (%s)", type(error).__name__)
        return render_template("error.html", codigo=503, titulo="No pudimos completar la operación", mensaje="La conexión con los datos no está disponible. Inténtalo de nuevo en unos momentos."), 503

    @app.get("/")
    def predios():
        criterio = request.args.get("criterio", "codigo")
        termino = request.args.get("termino", "")
        errores = {}
        buscando = bool(request.args)
        if buscando:
            if set(request.args) - {"criterio", "termino"} or any(len(request.args.getlist(k)) != 1 for k in request.args):
                errores["termino"] = "La búsqueda contiene parámetros no válidos."
            else:
                try:
                    parametros = parametros_consulta("SQL-02", {"criterio": criterio, "termino": termino})
                    criterio, termino = parametros["criterio"], parametros["termino"]
                except ValueError:
                    errores["termino"] = "Elige código o dirección y escribe entre 1 y 180 caracteres."
        try:
            filas = [] if errores else repositorio.buscar_predios(criterio, termino) if buscando else repositorio.listar_predios()
        except ErrorPostgres as error:
            return servicio_no_disponible(error)
        return render_template("predios.html", filas=filas, criterio=criterio, termino=termino, errores=errores, buscando=buscando), 422 if errores else 200

    @app.route("/predios/nuevo", methods=["GET", "POST"])
    def nuevo_predio():
        valores = {"codigo_predio": "", "direccion": PREFIJO_DIRECCION, "manzana_id": "", "area_terreno_m2": ""}
        errores = {}
        estado_http = 200
        if request.method == "POST":
            recibido = request.form.get("csrf_token", "")
            esperado = session.get("csrf_token", "")
            if len(request.form.getlist("csrf_token")) != 1 or not recibido.isascii() or not esperado or not hmac.compare_digest(recibido, esperado):
                return render_template("error.html", codigo=400, titulo="El formulario necesita actualizarse", mensaje="Por seguridad, abre de nuevo el formulario antes de registrar el predio."), 400
            valores, datos, errores = validar_registro(request.form)
            if errores:
                estado_http = 422
            else:
                try:
                    registro = repositorio.registrar_predio(datos)
                except UniqueViolation:
                    errores["codigo_predio"] = "Ese código ya está registrado. Utiliza otro código académico."
                    estado_http = 409
                except repositorio.ManzanaInvalida:
                    errores["manzana_id"] = "Selecciona una manzana válida de La Merced."
                    estado_http = 422
                except (CheckViolation, ForeignKeyViolation):
                    errores["formulario"] = "No se pudo guardar con esos datos. Revisa los campos y vuelve a intentarlo."
                    estado_http = 422
                except (ErrorPostgres, repositorio.ConfiguracionDatosInvalida) as error:
                    return servicio_no_disponible(error)
                else:
                    flash("Predio " + registro["codigo_predio"] + " registrado correctamente.", "exito")
                    return redirect(url_for("predios", criterio="codigo", termino=registro["codigo_predio"]), code=303)
        try:
            manzanas = repositorio.listar_manzanas()
        except ErrorPostgres as error:
            return servicio_no_disponible(error)
        return render_template("nuevo_predio.html", valores=valores, errores=errores, manzanas=manzanas), estado_http

    @app.errorhandler(HTTPException)
    def error_http(error):
        if isinstance(error, SecurityError):
            # Un Host rechazado no dispone de adaptador URL para renderizar enlaces.
            return "El nombre de servidor de la solicitud no está permitido.", 400
        textos = {404: ("Página no encontrada", "El enlace no corresponde a una página disponible."), 405: ("Método no permitido", "Accede mediante los formularios de la aplicación."), 413: ("Formulario demasiado grande", "Envía únicamente los campos indicados en el formulario.")}
        titulo, mensaje = textos.get(error.code, ("No se pudo procesar la solicitud", "Vuelve al listado e inténtalo de nuevo."))
        return render_template("error.html", codigo=error.code, titulo=titulo, mensaje=mensaje), error.code

    @app.errorhandler(Exception)
    def error_inesperado(error):
        app.logger.error("Error de operación (%s)", type(error).__name__)
        return render_template("error.html", codigo=500, titulo="Ocurrió un error al procesar la solicitud", mensaje="Vuelve a intentarlo. Si el problema continúa, revisa la configuración local."), 500

    return app
