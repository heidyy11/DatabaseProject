"""Dominios del formulario, consistentes con el diccionario y el DDL."""
from decimal import Decimal
import re
import unicodedata

PREFIJO_DIRECCION = "DIRECCIÓN ACADÉMICA "
CAMPOS = {"codigo_predio", "direccion", "manzana_id", "area_terreno_m2", "csrf_token"}


def validar_registro(formulario):
    errores = {}
    valores = {k: formulario.get(k, "").strip() for k in CAMPOS if k != "csrf_token"}
    if set(formulario) - CAMPOS or any(len(formulario.getlist(k)) != 1 for k in formulario):
        errores["formulario"] = "Los datos enviados no corresponden al formulario. Recarga la página e inténtalo de nuevo."
    codigo = valores["codigo_predio"].upper()
    if not re.fullmatch(r"ACAD-P-[0-9]{4,25}", codigo):
        errores["codigo_predio"] = "Usa ACAD-P- seguido de entre 4 y 25 dígitos."
    direccion = unicodedata.normalize("NFC", valores["direccion"])
    if direccion.upper().startswith(PREFIJO_DIRECCION):
        direccion = PREFIJO_DIRECCION + direccion[len(PREFIJO_DIRECCION):]
    if not direccion.startswith(PREFIJO_DIRECCION) or not direccion[len(PREFIJO_DIRECCION):].strip():
        errores["direccion"] = "Conserva el prefijo DIRECCIÓN ACADÉMICA y añade una referencia ficticia."
    elif len(direccion) > 160 or any(ord(c) < 32 or ord(c) == 127 for c in direccion):
        errores["direccion"] = "Usa una sola línea de hasta 160 caracteres."
    manzana = valores["manzana_id"]
    if not re.fullmatch(r"[0-9]{1,19}", manzana) or not (0 < int(manzana) <= 9223372036854775807):
        errores["manzana_id"] = "Selecciona una manzana de La Merced."
    area = valores["area_terreno_m2"]
    area_decimal = None
    if len(area) > 24 or not re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", area):
        errores["area_terreno_m2"] = "Escribe un área positiva con hasta dos decimales, sin separador de miles."
    else:
        area_decimal = Decimal(area.replace(",", "."))
        if not (0 < area_decimal <= Decimal("9999999999.99")):
            errores["area_terreno_m2"] = "El área debe ser mayor que cero y no superar 9999999999,99 m²."
    datos = {"codigo_predio": codigo, "direccion": direccion, "manzana_id": int(manzana) if "manzana_id" not in errores else None, "area_terreno_m2": area_decimal}
    return valores, datos, errores
