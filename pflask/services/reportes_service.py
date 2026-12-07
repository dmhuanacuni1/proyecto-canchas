"""Reportes del administrador.

Reglas del documento de requisitos:
- Tipos: reservas, ocupacion e ingresos.
- Filtros: rango de fechas (fin >= inicio), cancha, cliente y estado.
- INGRESOS = pagos aprobados - devoluciones (no es la suma de reservas).
- OCUPACION = horas reservadas confirmadas / horas disponibles.
- Sin datos -> mensaje "sin datos".
"""
from datetime import date, datetime, timedelta

from sqlalchemy import text

from extensions import db
from models.reporte import Reporte
from models.administrador import Administrador
from models.cancha import Cancha
from models.bloqueo import Bloqueo
from models.evento import Evento
from services.tarifas_service import obtener_horario_dia

TIPOS_REPORTE = (
    "reservas",
    "ocupacion",
    "ingresos",
    "estado_canchas",
    "control_pagos",
    "actividad_clientes",
)

# Estados reales de la base. El documento los llama reservada, confirmada,
# cancelada y finalizada; "expirada" es el quinto estado que agregamos para
# que las reservas no cobradas no queden invisibles.
ESTADOS_REPORTE = ("pendiente", "confirmada", "completada", "cancelada", "expirada")
ETIQUETA_ESTADO = {
    "pendiente": "reservada",
    "confirmada": "confirmada",
    "completada": "finalizada",
    "cancelada": "cancelada",
    "expirada": "expirada",
}

# Solo estas reservas cuentan como ocupacion: una reserva pendiente o expirada
# no ocupa la cancha porque nunca se cobro.
ESTADOS_OCUPAN = ("confirmada", "completada")

def _validar_rango(fecha_inicio, fecha_fin):
    if not fecha_inicio or not fecha_fin:
        raise ValueError("Debe indicar fecha_inicio y fecha_fin (AAAA-MM-DD).")
    if fecha_inicio > fecha_fin:
        raise ValueError("La fecha de inicio no puede ser mayor que la fecha fin.")


def _validar_filtros(tipo, estado, id_cancha, id_cliente):
    if tipo and tipo not in TIPOS_REPORTE:
        raise ValueError(f"Tipo no válido. Use: {', '.join(TIPOS_REPORTE)}.")
    if estado and estado not in ESTADOS_REPORTE:
        raise ValueError(
            f"Estado no válido. Use: {', '.join(ESTADOS_REPORTE)}."
        )
    if id_cancha is not None and int(id_cancha) <= 0:
        raise ValueError("id_cancha debe ser un entero mayor que 0.")
    if id_cliente is not None and int(id_cliente) <= 0:
        raise ValueError("id_cliente debe ser un entero mayor que 0.")


def _normalizar_filtros(filtros):
    """Lee los filtros opcionales y los deja listos para el WHERE."""
    f = filtros or {}
    id_cancha = f.get("id_cancha")
    id_cliente = f.get("id_cliente")
    return {
        "id_cancha": int(id_cancha) if id_cancha not in (None, "") else None,
        "id_cliente": int(id_cliente) if id_cliente not in (None, "") else None,
        "estado": f.get("estado") or None,
    }

def _horas_disponibles(cancha_id, fecha_inicio, fecha_fin):
    """Calcula las horas disponibles considerando horarios,
    bloqueos activos y eventos deportivos.
    """

    cancha = db.session.get(Cancha, cancha_id)

    if not cancha:
        return 0

    bloqueos = Bloqueo.query.filter(
        Bloqueo.id_cancha == cancha_id,
        Bloqueo.estado == "activo",
        Bloqueo.fecha_inicio <= fecha_fin,
        Bloqueo.fecha_fin >= fecha_inicio,
    ).all()

    eventos = Evento.query.filter(
        Evento.id_cancha == cancha_id,
        Evento.fecha_evento >= fecha_inicio,
        Evento.fecha_evento <= fecha_fin,
    ).all()

    total_horas = 0.0
    cursor = fecha_inicio

    horarios = {
        dia: obtener_horario_dia(cancha_id, dia)
        for dia in range(7)
    }

    while cursor <= fecha_fin:

        horario = horarios[cursor.weekday()]

        if horario:

            apertura, cierre = horario

            inicio = datetime.combine(cursor, apertura)
            fin = datetime.combine(cursor, cierre)

            if fin > inicio:

                horas_dia = (
                    fin - inicio
                ).total_seconds() / 3600

                intervalos = []

                # Bloqueos activos.
                for bloqueo in bloqueos:

                    if bloqueo.fecha_inicio <= cursor <= bloqueo.fecha_fin:

                        ini = max(
                            inicio,
                            datetime.combine(
                                cursor, bloqueo.hora_inicio
                            ),
                        )

                        fin_intervalo = min(
                            fin,
                            datetime.combine(
                                cursor, bloqueo.hora_fin
                            ),
                        )

                        if ini < fin_intervalo:
                            intervalos.append(
                                (ini, fin_intervalo)
                            )

                # Eventos deportivos.
                for evento in eventos:

                    if evento.fecha_evento == cursor:

                        ini = max(
                            inicio,
                            datetime.combine(
                                cursor, evento.hora_inicio
                            ),
                        )

                        fin_intervalo = min(
                            fin,
                            datetime.combine(
                                cursor, evento.hora_fin
                            ),
                        )

                        if ini < fin_intervalo:
                            intervalos.append(
                                (ini, fin_intervalo)
                            )

                # Unir intervalos superpuestos.
                intervalos.sort()
                unidos = []

                for ini, fin_intervalo in intervalos:

                    if unidos and ini <= unidos[-1][1]:

                        unidos[-1] = (
                            unidos[-1][0],
                            max(
                                unidos[-1][1],
                                fin_intervalo
                            ),
                        )

                    else:

                        unidos.append(
                            (ini, fin_intervalo)
                        )

                horas_no_disponibles = sum(
                    (b - a).total_seconds() / 3600
                    for a, b in unidos
                )

                total_horas += max(
                    horas_dia - horas_no_disponibles,
                    0
                )

        if cursor == fecha_fin:
            break

        cursor += timedelta(days=1)

    return round(total_horas, 2)


# =====================================================================
# CRUD de la tabla reporte (metadatos)
# =====================================================================
def listar_reportes():
    return Reporte.query.order_by(Reporte.fecha_generado.desc()).all()


def obtener_reporte_por_id(id_reporte):
    reporte = db.session.get(Reporte, id_reporte)
    if not reporte:
        raise ValueError("El reporte no existe.")
    return reporte


def generar_reporte(datos):
    if datos.get("id_administrador"):
        administrador = db.session.get(Administrador, datos["id_administrador"])
        if not administrador:
            raise ValueError("El administrador indicado no existe.")

    nuevo = Reporte(
        tipo=datos["tipo"],
        fecha_generado=datos.get("fecha_generado") or date.today(),
        descripcion=datos.get("descripcion"),
        id_administrador=datos.get("id_administrador") or None,
    )
    db.session.add(nuevo)
    db.session.commit()
    return nuevo


def registrar_generacion(tipo, id_administrador, descripcion=None):
    """Rastro automatico: deja constancia cada vez que se genera un reporte."""
    if not id_administrador:
        return None
    if not db.session.get(Administrador, id_administrador):
        return None
    nuevo = Reporte(
        tipo=tipo,
        fecha_generado=date.today(),
        descripcion=descripcion,
        id_administrador=id_administrador,
    )
    db.session.add(nuevo)
    db.session.commit()
    return nuevo


def eliminar_reporte(id_reporte):
    reporte = obtener_reporte_por_id(id_reporte)
    db.session.delete(reporte)
    db.session.commit()
    return True


# =====================================================================
# REPORTES
# =====================================================================
def reporte_reservas(fecha_inicio, fecha_fin, filtros=None):
    _validar_rango(fecha_inicio, fecha_fin)
    f = _normalizar_filtros(filtros)
    _validar_filtros("reservas", f["estado"], f["id_cancha"], f["id_cliente"])

    condiciones = ["r.id_reserva IS NOT NULL"]
    params = {"fi": fecha_inicio, "ff": fecha_fin}
    if f["id_cancha"]:
        condiciones.append("r.id_cancha = :cancha")
        params["cancha"] = f["id_cancha"]
    if f["id_cliente"]:
        condiciones.append("r.id_cliente = :cliente")
        params["cliente"] = f["id_cliente"]
    if f["estado"]:
        condiciones.append("r.estado_reserva = :estado")
        params["estado"] = f["estado"]

    sql = text(f"""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COUNT(r.id_reserva) AS total,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'pendiente')  AS reservadas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'confirmada') AS confirmadas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'completada') AS finalizadas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'cancelada')  AS canceladas,
            COUNT(r.id_reserva) FILTER (WHERE r.estado_reserva = 'expirada')   AS expiradas
        FROM cancha c
        JOIN reserva r
               ON r.id_cancha = c.id_cancha
              AND r.fecha_reserva BETWEEN :fi AND :ff
        WHERE {' AND '.join(condiciones)}
        GROUP BY c.id_cancha, c.nombre_cancha, c.tipo_deporte
        ORDER BY total DESC, c.nombre_cancha ASC
    """)
    filas = db.session.execute(sql, params).mappings().all()
    return [dict(f) for f in filas]


def reporte_ocupacion(fecha_inicio, fecha_fin, filtros=None):
    _validar_rango(fecha_inicio, fecha_fin)

    f = _normalizar_filtros(filtros)

    _validar_filtros(
        "ocupacion",
        f["estado"],
        f["id_cancha"],
        f["id_cliente"],
    )

    condiciones_join = [
        "r.id_cancha = c.id_cancha",
        "r.fecha_reserva BETWEEN :fi AND :ff",
        "r.estado_reserva IN ('confirmada', 'completada')",
    ]

    condiciones_where = ["1 = 1"]

    params = {
        "fi": fecha_inicio,
        "ff": fecha_fin,
    }

    if f["id_cancha"]:
        condiciones_where.append("c.id_cancha = :cancha")
        params["cancha"] = f["id_cancha"]

    if f["id_cliente"]:
        condiciones_join.append("r.id_cliente = :cliente")
        params["cliente"] = f["id_cliente"]

    if f["estado"]:
        condiciones_join.append("r.estado_reserva = :estado")
        params["estado"] = f["estado"]

    sql = text(f"""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COUNT(r.id_reserva) AS reservas_confirmadas,
            COALESCE(
                SUM(
                    EXTRACT(EPOCH FROM
                        (r.hora_fin - r.hora_inicio)
                    ) / 3600.0
                ), 0
            ) AS horas_reservadas
        FROM cancha c
        LEFT JOIN reserva r
            ON {' AND '.join(condiciones_join)}
        WHERE {' AND '.join(condiciones_where)}
        GROUP BY
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte
        ORDER BY
            horas_reservadas DESC,
            c.nombre_cancha ASC
    """)

    filas = db.session.execute(
        sql, params
    ).mappings().all()

    resultado = []

    for fila in filas:

        horas = float(fila["horas_reservadas"] or 0)

        disponibles = _horas_disponibles(
            fila["id_cancha"],
            fecha_inicio,
            fecha_fin,
        )

        porcentaje = (
            round((horas / disponibles) * 100, 2)
            if disponibles > 0
            else 0
        )

        resultado.append({
            "id_cancha": fila["id_cancha"],
            "nombre_cancha": fila["nombre_cancha"],
            "tipo_deporte": fila["tipo_deporte"],
            "reservas_confirmadas": fila["reservas_confirmadas"],
            "horas_reservadas": round(horas, 2),
            "horas_disponibles": disponibles,
            "porcentaje_ocupacion": porcentaje,
        })

    return resultado


def reporte_ingresos(fecha_inicio, fecha_fin, filtros=None):
    _validar_rango(fecha_inicio, fecha_fin)
    f = _normalizar_filtros(filtros)
    _validar_filtros("ingresos", f["estado"], f["id_cancha"], f["id_cliente"])

    # Ingresos = pagos aprobados - devoluciones. Se fecha por la reserva, que es
    # lo que el administrador compara al cobrar el mismo rango en los 3 reportes.
    condiciones = ["p.id_pago IS NOT NULL"]
    params = {"fi": fecha_inicio, "ff": fecha_fin}
    if f["id_cancha"]:
        condiciones.append("r.id_cancha = :cancha")
        params["cancha"] = f["id_cancha"]
    if f["id_cliente"]:
        condiciones.append("r.id_cliente = :cliente")
        params["cliente"] = f["id_cliente"]
    if f["estado"]:
        # El estado del filtro es el de la reserva, no el del pago.
        condiciones.append("r.estado_reserva = :estado")
        params["estado"] = f["estado"]

    sql = text(f"""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            COUNT(p.id_pago) AS cantidad_pagos,
            COALESCE(SUM(p.monto) FILTER (WHERE p.estado_pago IN ('aprobado', 'devuelto')), 0)
    - COALESCE(SUM(p.monto_devuelto) FILTER (
        WHERE p.estado_pago IN ('aprobado', 'devuelto')), 0) AS total_ingresos,
            COALESCE(SUM(p.monto) FILTER (
                WHERE p.estado_pago IN ('pendiente', 'pendiente_validacion')), 0) AS total_pendiente,
            COALESCE(SUM(p.monto_devuelto) FILTER (
                WHERE p.estado_pago IN ('aprobado', 'devuelto')), 0) AS total_reembolsado
        FROM cancha c
        JOIN reserva r
               ON r.id_cancha = c.id_cancha
              AND r.fecha_reserva BETWEEN :fi AND :ff
        JOIN pago p ON p.id_reserva = r.id_reserva
        WHERE {' AND '.join(condiciones)}
        GROUP BY c.id_cancha, c.nombre_cancha, c.tipo_deporte
        ORDER BY total_ingresos DESC, c.nombre_cancha ASC
    """)
    filas = db.session.execute(sql, params).mappings().all()
    return [
        {
            "id_cancha": f["id_cancha"],
            "nombre_cancha": f["nombre_cancha"],
            "tipo_deporte": f["tipo_deporte"],
            "cantidad_pagos": f["cantidad_pagos"],
            "total_ingresos": round(float(f["total_ingresos"] or 0), 2),
            "total_pendiente": round(float(f["total_pendiente"] or 0), 2),
            "total_reembolsado": round(float(f["total_reembolsado"] or 0), 2),
        }
        for f in filas
    ]


def reporte_estado_canchas(fecha_inicio, fecha_fin, filtros=None):
    """Estado operativo de las canchas en el momento de la consulta."""

    from datetime import timezone

    _validar_rango(fecha_inicio, fecha_fin)

    f = _normalizar_filtros(filtros)

    if f["id_cancha"] is not None and f["id_cancha"] <= 0:
        raise ValueError("id_cancha debe ser mayor que 0.")

    if f["id_cliente"] or f["estado"]:
        raise ValueError(
            "El reporte de estado actual solo admite el filtro de cancha."
        )

    # Hora local de Bolivia (UTC-4).
    ahora = datetime.now(timezone(timedelta(hours=-4)))
    hoy = ahora.date()
    hora_actual = ahora.time().replace(tzinfo=None)

    if fecha_inicio != hoy or fecha_fin != hoy:
        raise ValueError(
            "El estado actual de canchas debe consultarse con la fecha de hoy."
        )

    condiciones = ["1 = 1"]

    params = {
        "hoy": hoy,
        "hora": hora_actual,
        "ahora": ahora.replace(tzinfo=None),
    }

    if f["id_cancha"]:
        condiciones.append("c.id_cancha = :cancha")
        params["cancha"] = f["id_cancha"]

    sql = text(f"""
        SELECT
            c.id_cancha,
            c.nombre_cancha,
            c.tipo_deporte,
            c.estado,

            EXISTS (
                SELECT 1
                FROM reserva r
                WHERE r.id_cancha = c.id_cancha
                  AND r.fecha_reserva = :hoy
                  AND r.hora_inicio <= :hora
                  AND r.hora_fin > :hora
                  AND r.estado_reserva = 'confirmada'
            ) AS en_uso,

            EXISTS (
                SELECT 1
                FROM reserva r
                WHERE r.id_cancha = c.id_cancha
                  AND r.fecha_reserva = :hoy
                  AND r.hora_inicio <= :hora
                  AND r.hora_fin > :hora
                  AND r.estado_reserva = 'pendiente'
                  AND (
                      r.expira_en IS NULL
                      OR r.expira_en > :ahora
                  )
            ) AS reservada,

            EXISTS (
                SELECT 1
                FROM bloqueo b
                WHERE b.id_cancha = c.id_cancha
                  AND b.estado = 'activo'
                  AND b.fecha_inicio <= :hoy
                  AND b.fecha_fin >= :hoy
                  AND b.hora_inicio <= :hora
                  AND b.hora_fin > :hora
            ) AS bloqueada,

            EXISTS (
                SELECT 1
                FROM evento e
                WHERE e.id_cancha = c.id_cancha
                  AND e.fecha_evento = :hoy
                  AND e.hora_inicio <= :hora
                  AND e.hora_fin > :hora
            ) AS en_evento

        FROM cancha c
        WHERE {' AND '.join(condiciones)}
        ORDER BY c.nombre_cancha ASC
    """)

    filas = db.session.execute(
        sql, params
    ).mappings().all()

    resultado = []

    for fila in filas:

        estado = (fila["estado"] or "").lower()

        horario = obtener_horario_dia(
            fila["id_cancha"],
            hoy.weekday(),
        )

        dentro_horario = bool(
            horario
            and horario[0] <= hora_actual < horario[1]
        )

        activa = estado in (
            "disponible",
            "ocupada",
        )

        if estado in ("inactivo", "fuera_servicio"):
            estado_actual = "Inactiva"

        elif estado == "mantenimiento":
            estado_actual = "Mantenimiento"

        elif not activa:
            estado_actual = "Estado desconocido"

        elif fila["en_uso"]:
            estado_actual = "En uso"

        elif fila["en_evento"]:
            estado_actual = "En evento"

        elif fila["bloqueada"]:
            estado_actual = "Bloqueada"

        elif fila["reservada"]:
            estado_actual = "Reservada"

        elif not dentro_horario:
            estado_actual = "Cerrada"

        else:
            estado_actual = "Disponible"

        resultado.append({
            "id_cancha": fila["id_cancha"],
            "nombre_cancha": fila["nombre_cancha"],
            "tipo_deporte": fila["tipo_deporte"],
            "estado_administrativo": estado,
            "activa": "Sí" if activa else "No",
            "estado_actual": estado_actual,
            "hora_consulta": ahora.strftime(
                "%d/%m/%Y %H:%M:%S"
            ),
        })

    return resultado


def reporte_control_pagos(fecha_inicio, fecha_fin, filtros=None):
    """Identifica a los responsables de validar los pagos."""

    _validar_rango(fecha_inicio, fecha_fin)

    f = _normalizar_filtros(filtros)

    _validar_filtros(
        "ingresos",
        f["estado"],
        f["id_cancha"],
        f["id_cliente"],
    )

    estado_pago = (filtros or {}).get("estado_pago")

    estados_validos = (
        "pendiente",
        "pendiente_validacion",
        "aprobado",
        "rechazado",
        "expirado",
        "devuelto",
    )

    if estado_pago and estado_pago not in estados_validos:
        raise ValueError("Estado de pago no valido.")

    condiciones = [
        "p.fecha_pago >= :fi",
        "p.fecha_pago < :ff_exclusiva",
    ]

    params = {
        "fi": fecha_inicio,
        "ff_exclusiva": fecha_fin + timedelta(days=1),
    }

    if f["id_cancha"]:
        condiciones.append("r.id_cancha = :cancha")
        params["cancha"] = f["id_cancha"]

    if f["id_cliente"]:
        condiciones.append("r.id_cliente = :cliente")
        params["cliente"] = f["id_cliente"]

    if f["estado"]:
        condiciones.append("r.estado_reserva = :estado")
        params["estado"] = f["estado"]

    if estado_pago:
        condiciones.append("p.estado_pago = :estado_pago")
        params["estado_pago"] = estado_pago

    sql = text(f"""
        SELECT
            p.id_pago,
            r.id_reserva,
            r.id_cliente,

            COALESCE(
                NULLIF(
                    CONCAT_WS(
                        ' ',
                        pc.nombre,
                        pc.apellido
                    ),
                    ''
                ),
                'Sin registro'
            ) AS cliente,

            c.nombre_cancha,
            p.metodo_pago,
            p.monto,
            p.estado_pago,
            p.fecha_pago,
            p.fecha_validacion,
            p.id_usuario_validador,

            COALESCE(
                NULLIF(
                    CONCAT_WS(
                        ' ',
                        pv.nombre,
                        pv.apellido
                    ),
                    ''
                ),
                uv.username,
                'Sin registro'
            ) AS responsable,

            uv.rol AS rol_responsable,
            p.motivo_rechazo,
            p.monto_devuelto

        FROM pago p

        JOIN reserva r
            ON r.id_reserva = p.id_reserva

        JOIN cancha c
            ON c.id_cancha = r.id_cancha

        LEFT JOIN cliente cl
            ON cl.id_cliente = r.id_cliente

        LEFT JOIN usuario uc
            ON uc.id_usuario = cl.id_usuario

        LEFT JOIN persona pc
            ON pc.id_persona = uc.id_persona

        LEFT JOIN usuario uv
            ON uv.id_usuario = p.id_usuario_validador

        LEFT JOIN persona pv
            ON pv.id_persona = uv.id_persona

        WHERE {' AND '.join(condiciones)}

        ORDER BY p.fecha_pago DESC, p.id_pago DESC
    """)

    filas = db.session.execute(
        sql, params
    ).mappings().all()

    resultado = []

    etiquetas = {
        "pendiente": "Pendiente",
        "pendiente_validacion": "Pendiente de validacion",
        "aprobado": "Aprobado",
        "rechazado": "Rechazado",
        "expirado": "Expirado",
        "devuelto": "Devuelto",
    }

    for fila in filas:

        estado = fila["estado_pago"]

        if estado in ("aprobado", "devuelto"):
            decision = "Aprobacion"

        elif estado == "rechazado":
            decision = "Rechazo"

        else:
            decision = "Sin decision registrada"

        responsable = fila["responsable"]

        if estado not in (
            "aprobado",
            "rechazado",
            "devuelto",
        ):
            responsable = "No aplica"

        resultado.append({
            "id_pago": fila["id_pago"],
            "id_reserva": fila["id_reserva"],
            "id_cliente": fila["id_cliente"],
            "cliente": fila["cliente"],
            "cancha": fila["nombre_cancha"],
            "metodo_pago": fila["metodo_pago"],
            "monto": round(
                float(fila["monto"] or 0), 2
            ),
            "estado_pago": etiquetas.get(estado, estado),
            "decision": decision,
            "id_usuario_validador": fila["id_usuario_validador"],
            "responsable": responsable,
            "rol_responsable": (
                fila["rol_responsable"]
                if responsable not in ("No aplica", "Sin registro")
                else "-"
            ),
            "fecha_pago": (
                fila["fecha_pago"].strftime("%d/%m/%Y %H:%M")
                if fila["fecha_pago"]
                else "-"
            ),
            "fecha_validacion": (
                fila["fecha_validacion"].strftime(
                    "%d/%m/%Y %H:%M"
                )
                if fila["fecha_validacion"]
                else "-"
            ),
            "motivo_rechazo": (
                fila["motivo_rechazo"] or "-"
            ),
            "monto_devuelto": round(
                float(fila["monto_devuelto"] or 0), 2
            ),
        })

    return resultado


def reporte_actividad_clientes(fecha_inicio, fecha_fin, filtros=None):
    """Actividad de los clientes y movimientos economicos asociados."""

    _validar_rango(fecha_inicio, fecha_fin)

    f = _normalizar_filtros(filtros)

    _validar_filtros(
        "reservas",
        f["estado"],
        f["id_cancha"],
        f["id_cliente"],
    )

    estado_cliente = (filtros or {}).get("estado_cliente")

    condiciones_reserva = [
        "r.fecha_reserva BETWEEN :fi AND :ff"
    ]

    condiciones_cliente = ["1 = 1"]

    params = {
        "fi": fecha_inicio,
        "ff": fecha_fin,
    }

    if f["id_cancha"]:
        condiciones_reserva.append(
            "r.id_cancha = :cancha"
        )
        params["cancha"] = f["id_cancha"]

    if f["estado"]:
        condiciones_reserva.append(
            "r.estado_reserva = :estado"
        )
        params["estado"] = f["estado"]

    if f["id_cliente"]:
        condiciones_cliente.append(
            "cl.id_cliente = :cliente"
        )
        params["cliente"] = f["id_cliente"]

    if estado_cliente:
        condiciones_cliente.append(
            "u.estado = :estado_cliente"
        )
        params["estado_cliente"] = estado_cliente

    sql = text(f"""
        WITH reservas_filtradas AS (

            SELECT
                r.id_reserva,
                r.id_cliente,
                r.estado_reserva

            FROM reserva r

            WHERE {' AND '.join(condiciones_reserva)}

        ),

        resumen_reservas AS (

            SELECT
                id_cliente,

                COUNT(*) AS total_reservas,

                COUNT(*) FILTER (
                    WHERE estado_reserva = 'pendiente'
                ) AS reservadas,

                COUNT(*) FILTER (
                    WHERE estado_reserva = 'confirmada'
                ) AS confirmadas,

                COUNT(*) FILTER (
                    WHERE estado_reserva = 'completada'
                ) AS finalizadas,

                COUNT(*) FILTER (
                    WHERE estado_reserva = 'cancelada'
                ) AS canceladas,

                COUNT(*) FILTER (
                    WHERE estado_reserva = 'expirada'
                ) AS expiradas

            FROM reservas_filtradas

            GROUP BY id_cliente

        ),

        resumen_pagos AS (

            SELECT

                r.id_cliente,

                COALESCE(
                    SUM(p.monto) FILTER (
                        WHERE p.estado_pago IN (
                            'aprobado',
                            'devuelto'
                        )
                    ), 0
                ) AS total_pagado,

                COALESCE(
                    SUM(p.monto_devuelto) FILTER (
                        WHERE p.estado_pago IN (
                            'aprobado',
                            'devuelto'
                        )
                    ), 0
                ) AS total_reembolsado

            FROM reservas_filtradas r

            JOIN pago p
                ON p.id_reserva = r.id_reserva

            GROUP BY r.id_cliente

        )

        SELECT

            cl.id_cliente,

            CONCAT_WS(
                ' ',
                per.nombre,
                per.apellido
            ) AS nombre_cliente,

            u.estado AS estado_cliente,

            cl.fecha_afiliacion,

            COALESCE(
                cl.deporte_pref,
                'Sin preferencia'
            ) AS deporte_preferido,

            COALESCE(
                rr.total_reservas, 0
            ) AS total_reservas,

            COALESCE(
                rr.reservadas, 0
            ) AS reservadas,

            COALESCE(
                rr.confirmadas, 0
            ) AS confirmadas,

            COALESCE(
                rr.finalizadas, 0
            ) AS finalizadas,

            COALESCE(
                rr.canceladas, 0
            ) AS canceladas,

            COALESCE(
                rr.expiradas, 0
            ) AS expiradas,

            COALESCE(
                rp.total_pagado, 0
            ) AS total_pagado,

            COALESCE(
                rp.total_reembolsado, 0
            ) AS total_reembolsado,

            COALESCE(
                rp.total_pagado, 0
            ) - COALESCE(
                rp.total_reembolsado, 0
            ) AS ingreso_neto

        FROM cliente cl

        JOIN usuario u
            ON u.id_usuario = cl.id_usuario

        JOIN persona per
            ON per.id_persona = u.id_persona

        LEFT JOIN resumen_reservas rr
            ON rr.id_cliente = cl.id_cliente

        LEFT JOIN resumen_pagos rp
            ON rp.id_cliente = cl.id_cliente

        WHERE {' AND '.join(condiciones_cliente)}

        ORDER BY
            total_reservas DESC,
            nombre_cliente ASC

    """)

    filas = db.session.execute(
        sql, params
    ).mappings().all()

    resultado = []

    for fila in filas:

        resultado.append({

            "id_cliente": fila["id_cliente"],

            "nombre_cliente": fila["nombre_cliente"],

            "estado_cliente": fila["estado_cliente"],

            "fecha_afiliacion": (
                fila["fecha_afiliacion"].strftime(
                    "%d/%m/%Y"
                )
                if fila["fecha_afiliacion"]
                else "-"
            ),

            "deporte_preferido": fila["deporte_preferido"],

            "actividad": (
                "Con reservas"
                if fila["total_reservas"] > 0
                else "Sin reservas"
            ),

            "total_reservas": fila["total_reservas"],

            "reservadas": fila["reservadas"],

            "confirmadas": fila["confirmadas"],

            "finalizadas": fila["finalizadas"],

            "canceladas": fila["canceladas"],

            "expiradas": fila["expiradas"],

            "total_pagado": round(
                float(fila["total_pagado"] or 0), 2
            ),

            "total_reembolsado": round(
                float(fila["total_reembolsado"] or 0), 2
            ),

            "ingreso_neto": round(
                float(fila["ingreso_neto"] or 0), 2
            ),

        })

    return resultado

REPORTES = {
    "reservas": reporte_reservas,
    "ocupacion": reporte_ocupacion,
    "ingresos": reporte_ingresos,
    "estado_canchas": reporte_estado_canchas,
    "control_pagos": reporte_control_pagos,
    "actividad_clientes": reporte_actividad_clientes,
}
