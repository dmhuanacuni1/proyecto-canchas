from datetime import datetime
from flask import jsonify, request, send_file
from . import reportes_bp
from .services import REPORTES
from .exporters import exportar_excel, exportar_pdf


def _parsear_fechas():
    fi = request.args.get("fecha_inicio")
    ff = request.args.get("fecha_fin")
    if not fi or not ff:
        raise ValueError("Debe indicar fecha_inicio y fecha_fin")
    try:
        fi_dt = datetime.strptime(fi, "%Y-%m-%d").date()
        ff_dt = datetime.strptime(ff, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Formato de fecha inválido. Use YYYY-MM-DD")
    return fi_dt, ff_dt


@reportes_bp.get("/<tipo>")
def obtener_reporte(tipo):
    if tipo not in REPORTES:
        return jsonify({"error": "Tipo de reporte no válido"}), 400
    try:
        fi, ff = _parsear_fechas()
        filas = REPORTES[tipo](fi, ff)
        return jsonify({
            "tipo": tipo,
            "fecha_inicio": fi.isoformat(),
            "fecha_fin": ff.isoformat(),
            "total_registros": len(filas),
            "filas": filas,
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Error interno", "detalle": str(e)}), 500


@reportes_bp.get("/<tipo>/exportar")
def exportar_reporte(tipo):
    if tipo not in REPORTES:
        return jsonify({"error": "Tipo de reporte no válido"}), 400

    formato = request.args.get("formato", "pdf").lower()
    try:
        fi, ff = _parsear_fechas()
        filas = REPORTES[tipo](fi, ff)

        if formato == "excel":
            buffer = exportar_excel(tipo, filas, fi, ff)
            return send_file(
                buffer,
                as_attachment=True,
                download_name=f"reporte_{tipo}_{fi}_{ff}.xlsx",
                mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        elif formato == "pdf":
            buffer = exportar_pdf(tipo, filas, fi, ff)
            return send_file(
                buffer,
                as_attachment=True,
                download_name=f"reporte_{tipo}_{fi}_{ff}.pdf",
                mimetype="application/pdf",
            )
        return jsonify({"error": "Formato no válido. Use pdf o excel"}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Error interno", "detalle": str(e)}), 500