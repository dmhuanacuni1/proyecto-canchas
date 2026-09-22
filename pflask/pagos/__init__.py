# pflask/pagos/__init__.py
"""
Módulo de Gestión de Pagos y Comprobantes.
Registra el blueprint y configura la carpeta de comprobantes subidos.
"""
import os
from flask import Blueprint

# Blueprint con prefijo /api (todos los endpoints empiezan con /api)
pagos_bp = Blueprint("pagos", __name__, url_prefix="/api")

# Carpeta física donde se guardan los comprobantes subidos
_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UPLOAD_FOLDER = os.path.join(_BASE_DIR, "uploads", "comprobantes")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def register_pagos(app):
    """Registra el módulo de pagos en la aplicación Flask."""
    app.config.setdefault("UPLOAD_FOLDER_COMPROBANTES", UPLOAD_FOLDER)
    app.config.setdefault("MAX_CONTENT_LENGTH", 5 * 1024 * 1024)  # 5 MB (RF-GP02)
    app.register_blueprint(pagos_bp)


# Importar las rutas al final (evita importaciones circulares)
from . import routes  # noqa: E402, F401