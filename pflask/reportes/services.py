from datetime import date
from sqlalchemy import text
from extensions import db


def _validar_rango(fecha_inicio, fecha_fin):
    if not isinstance(fecha_inicio, date) or not isinstance(fecha_fin, date):
        raise ValueError("Rango de fechas no válido")
    if fecha_inicio > fecha_fin:
        raise ValueError("Rango de fechas no válido")


# =====================================================================
# REPORTE 1: RESERVAS POR CANCHA
# =====================================================================
def reporte_reservas(fecha_inicio, fecha_fin):
    _validar_rango(fecha_inicio, fecha_fin)

    sql = text("""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva <> 'cancelada') AS total_reservas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'confirmada') AS confirmadas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'cancelada')  AS canceladas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'completada') AS completadas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'pendiente')  AS pendientes
        FROM cancha c
        LEFT JOIN reserva r
               ON r.id_cancha = c.id_cancha
              AND r.fecha_reserva BETWEEN :fi AND :ff
        GROUP BY c.id_cancha, c.nombre_cancha, c.tipo_deporte
        ORDER BY total_reservas DESC, c.nombre_cancha ASC
    """)

    filas = db.session.execute(sql, {"fi": fecha_inicio, "ff": fecha_fin}).mappings().all()
    return [dict(f) for f in filas]


# =====================================================================
# REPORTE 2: OCUPACIÓN POR CANCHA
# Jornada: 06:00 - 23:00 (17 horas), según app.py
# =====================================================================
JORNADA_HORAS = 17


def reporte_ocupacion(fecha_inicio, fecha_fin):
    _validar_rango(fecha_inicio, fecha_fin)

    dias = (fecha_fin - fecha_inicio).days + 1
    horas_disponibles = dias * JORNADA_HORAS

    sql = text("""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COALESCE(SUM(
                EXTRACT(EPOCH FROM (r.hora_fin - r.hora_inicio)) / 3600.0
            ) FILTER (WHERE r.estado_reserva NOT IN ('cancelada', 'expirada')), 0) AS horas_reservadas
        FROM cancha c
        LEFT JOIN reserva r
               ON r.id_cancha = c.id_cancha
              AND r.fecha_reserva BETWEEN :fi AND :ff
        GROUP BY c.id_cancha, c.nombre_cancha, c.tipo_deporte
        ORDER BY horas_reservadas DESC, c.nombre_cancha ASC
    """)

    filas = db.session.execute(sql, {"fi": fecha_inicio, "ff": fecha_fin}).mappings().all()

    resultado = []
    for f in filas:
        horas = float(f["horas_reservadas"] or 0)
        porcentaje = round((horas / horas_disponibles) * 100, 2) if horas_disponibles else 0
        resultado.append({
            "id_cancha": f["id_cancha"],
            "nombre_cancha": f["nombre_cancha"],
            "tipo_deporte": f["tipo_deporte"],
            "horas_reservadas": round(horas, 2),
            "horas_disponibles": horas_disponibles,
            "porcentaje_ocupacion": porcentaje,
        })
    return resultado


# =====================================================================
# REPORTE 3: INGRESOS POR CANCHA
# =====================================================================
def reporte_ingresos(fecha_inicio, fecha_fin):
    _validar_rango(fecha_inicio, fecha_fin)

    sql = text("""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COUNT(p.id_pago) AS cantidad_pagos,
            COALESCE(SUM(p.monto) FILTER (WHERE p.estado_pago = 'pagado'), 0) AS total_ingresos,
            COALESCE(SUM(p.monto) FILTER (WHERE p.estado_pago = 'pendiente'), 0) AS total_pendiente,
            COALESCE(SUM(p.monto) FILTER (WHERE p.estado_pago = 'reembolsado'), 0) AS total_reembolsado
        FROM cancha c
        LEFT JOIN reserva r ON r.id_cancha = c.id_cancha
        LEFT JOIN pago p
               ON p.id_reserva = r.id_reserva
              AND p.fecha_pago::date BETWEEN :fi AND :ff
        GROUP BY c.id_cancha, c.nombre_cancha, c.tipo_deporte
        ORDER BY total_ingresos DESC, c.nombre_cancha ASC
    """)

    filas = db.session.execute(sql, {"fi": fecha_inicio, "ff": fecha_fin}).mappings().all()

    return [
        {
            "id_cancha": f["id_cancha"],
            "nombre_cancha": f["nombre_cancha"],
            "tipo_deporte": f["tipo_deporte"],
            "cantidad_pagos": f["cantidad_pagos"],
            "total_ingresos": float(f["total_ingresos"] or 0),
            "total_pendiente": float(f["total_pendiente"] or 0),
            "total_reembolsado": float(f["total_reembolsado"] or 0),
        }
        for f in filas
    ]


REPORTES = {
    "reservas": reporte_reservas,
    "ocupacion": reporte_ocupacion,
    "ingresos": reporte_ingresos,
}