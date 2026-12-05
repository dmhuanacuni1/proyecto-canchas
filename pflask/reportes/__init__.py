from flask import Blueprint

reportes_bp = Blueprint("reportes", __name__, url_prefix="/api/reportes")

from . import routes  