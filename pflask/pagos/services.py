# pflask/pagos/services.py
"""
Servicios y utilidades del módulo de pagos:
- Validadores de datos
- Manejo de archivos subidos (comprobantes)
- Cálculo de expiración (RF-GP07)
"""
import os
import uuid
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from flask import current_app, jsonify
from werkzeug.utils import secure_filename


# =========================================================
# CONFIGURACIÓN (RF-GP07 y RF-GP02)
# =========================================================
TIEMPO_TOLERANCIA_MINUTOS = 30          # minutos de gracia para pagar digital
MAX_TAMANO_COMPROBANTE_KB = 5 * 1024    # 5 MB
TIPOS_COMPROBANTE_PERMITIDOS = {"jpg", "jpeg", "png", "pdf"}


# =========================================================
# RESPUESTAS JSON UNIFORMES
# =========================================================
def error_json(mensaje, detalle=None, codigo=400):
    payload = {"error": mensaje}
    if detalle:
        payload["detalle"] = detalle
    return jsonify(payload), codigo


# =========================================================
# VALIDADORES
# =========================================================
def convertir_monto(valor, nombre="monto"):
    if valor is None:
        raise ValueError(f"{nombre} es obligatorio.")
    try:
        monto = Decimal(str(valor))
    except (InvalidOperation, TypeError):
        raise ValueError(f"{nombre} debe ser un número válido.")
    if monto <= 0:
        raise ValueError(f"{nombre} debe ser mayor que 0.")
    return monto


def convertir_id_entero(valor, nombre="id"):
    if valor is None:
        raise ValueError(f"{nombre} es obligatorio.")
    try:
        v = int(valor)
    except (ValueError, TypeError):
        raise ValueError(f"{nombre} debe ser un entero.")
    if v <= 0:
        raise ValueError(f"{nombre} debe ser mayor que 0.")
    return v


def parsear_fecha(valor, nombre="fecha"):
    if not valor:
        raise ValueError(f"{nombre} es obligatoria.")
    try:
        return datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        try:
            return datetime.strptime(str(valor), "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"{nombre} debe estar en formato ISO (YYYY-MM-DD o ISO 8601).")


# =========================================================
# EXPIRACIÓN (RF-GP07)
# =========================================================
def calcular_fecha_expiracion(desde=None):
    base = desde or datetime.utcnow()
    return base + timedelta(minutes=TIEMPO_TOLERANCIA_MINUTOS)


# =========================================================
# SUBIDA DE COMPROBANTES (RF-GP02)
# =========================================================
def guardar_comprobante(archivo_storage):
    """
    Recibe un werkzeug.FileStorage y lo guarda en disco.
    Devuelve (ruta_relativa, tipo, tamano_kb).
    Lanza ValueError si algo no cumple las reglas.
    """
    if not archivo_storage or not archivo_storage.filename:
        raise ValueError("Debes adjuntar un archivo.")

    nombre_original = secure_filename(archivo_storage.filename)

    if "." not in nombre_original:
        raise ValueError("El archivo no tiene extensión válida.")

    extension = nombre_original.rsplit(".", 1)[1].lower()

    if extension not in TIPOS_COMPROBANTE_PERMITIDOS:
        raise ValueError(
            f"Tipo de archivo no permitido. Use: {', '.join(sorted(TIPOS_COMPROBANTE_PERMITIDOS))}."
        )

    # Validar tamaño (leer los bytes)
    archivo_storage.stream.seek(0, os.SEEK_END)
    tamano_bytes = archivo_storage.stream.tell()
    archivo_storage.stream.seek(0)

    tamano_kb = tamano_bytes // 1024
    if tamano_kb > MAX_TAMANO_COMPROBANTE_KB:
        raise ValueError(
            f"El archivo supera el límite de {MAX_TAMANO_COMPROBANTE_KB // 1024} MB."
        )

    # Generar nombre único y guardar
    carpeta = current_app.config["UPLOAD_FOLDER_COMPROBANTES"]
    os.makedirs(carpeta, exist_ok=True)

    nombre_unico = f"{uuid.uuid4().hex}.{extension}"
    ruta_fisica  = os.path.join(carpeta, nombre_unico)
    archivo_storage.save(ruta_fisica)

    # Guardamos la ruta relativa (para no depender del SO)
    ruta_relativa = f"uploads/comprobantes/{nombre_unico}"
    return ruta_relativa, extension, tamano_kb