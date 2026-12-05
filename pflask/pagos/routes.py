# pflask/pagos/routes.py
"""
Endpoints REST del módulo de pagos.
Cubre los RF-GP01 a RF-GP07 + endpoints auxiliares del DER.
"""
from datetime import datetime

from flask import request, jsonify
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from extensions import db
from . import pagos_bp
from .models import (
    Pago, MetodoPago, Comprobante, VerificacionPago,
    AuditoriaComprobante, ArqueoCaja, Caja,
    SolicitudDevolucion, Devolucion,
    ESTADO_PENDIENTE, ESTADO_PENDIENTE_VALIDACION,
    ESTADO_APROBADO, ESTADO_RECHAZADO, ESTADO_EXPIRADO,
    ESTADOS_PAGO_VALIDOS,
    METODO_EFECTIVO, METODOS_DIGITALES,
)
from .services import (
    error_json, convertir_monto, convertir_id_entero,
    parsear_fecha, calcular_fecha_expiracion, guardar_comprobante,
)


# =========================================================
# HEALTH CHECK
# =========================================================
@pagos_bp.get("/pagos/health")
def health():
    return jsonify({"modulo": "pagos", "status": "ok"}), 200


# =========================================================
# CATÁLOGO: MÉTODOS DE PAGO
# =========================================================
@pagos_bp.get("/metodos-pago")
def listar_metodos_pago():
    metodos = MetodoPago.query.order_by(MetodoPago.id_metodo.asc()).all()
    return jsonify([m.to_dict() for m in metodos]), 200


# =========================================================
# RF-GP05: HISTORIAL Y CONSULTA DE TRANSACCIONES
# =========================================================
@pagos_bp.get("/pagos")
def listar_pagos():
    try:
        query = Pago.query

        estado = request.args.get("estado_pago")
        if estado:
            if estado not in ESTADOS_PAGO_VALIDOS:
                return error_json("estado_pago inválido.")
            query = query.filter(Pago.estado_pago == estado)

        id_metodo = request.args.get("id_metodo")
        if id_metodo:
            query = query.filter(Pago.id_metodo == int(id_metodo))

        id_reserva = request.args.get("id_reserva")
        if id_reserva:
            query = query.filter(Pago.id_reserva == int(id_reserva))

        id_empleado = request.args.get("id_empleado")
        if id_empleado:
            query = query.filter(Pago.id_empleado == int(id_empleado))

        turno = request.args.get("turno_laboral")
        if turno:
            query = query.filter(Pago.turno_laboral == turno)

        fecha_desde = request.args.get("fecha_desde")
        if fecha_desde:
            query = query.filter(Pago.fecha_pago >= parsear_fecha(fecha_desde, "fecha_desde"))

        fecha_hasta = request.args.get("fecha_hasta")
        if fecha_hasta:
            query = query.filter(Pago.fecha_pago <= parsear_fecha(fecha_hasta, "fecha_hasta"))

        pagos = query.order_by(Pago.fecha_pago.desc()).all()
        return jsonify([p.to_dict(incluir_relaciones=True) for p in pagos]), 200

    except ValueError as e:
        return error_json("Filtros inválidos.", str(e))
    except Exception as e:
        return error_json("Error al consultar pagos.", str(e), 500)


@pagos_bp.get("/pagos/<int:id_pago>")
def obtener_pago(id_pago):
    pago = db.session.get(Pago, id_pago)
    if not pago:
        return error_json("El pago no existe.", codigo=404)
    return jsonify(pago.to_dict(incluir_relaciones=True)), 200


# =========================================================
# RF-GP01: REGISTRO DE PAGO DE RESERVA
# =========================================================
@pagos_bp.post("/pagos")
def registrar_pago():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_json("El cuerpo debe ser un JSON válido no vacío.")

    try:
        id_reserva = convertir_id_entero(data.get("id_reserva"), "id_reserva")
        id_metodo  = convertir_id_entero(data.get("id_metodo"), "id_metodo")
        monto      = convertir_monto(data.get("monto"), "monto")

        metodo = db.session.get(MetodoPago, id_metodo)
        if not metodo:
            return error_json("El método de pago no existe.", codigo=404)
        if metodo.estado != "activo":
            return error_json("El método de pago está inactivo.")

        # Estado inicial según RF-GP01:
        #  - efectivo (presencial): APROBADO
        #  - digitales (qr, transferencia, tarjeta): PENDIENTE
        es_efectivo = (metodo.nombre == METODO_EFECTIVO)

        if es_efectivo:
            id_empleado   = data.get("id_empleado")
            turno_laboral = data.get("turno_laboral")
            if not id_empleado or not turno_laboral:
                return error_json(
                    "Para pagos en efectivo se requiere 'id_empleado' y 'turno_laboral' (RF-GP01)."
                )
            id_empleado   = convertir_id_entero(id_empleado, "id_empleado")
            turno_laboral = str(turno_laboral).strip()[:30]
            estado_inicial    = ESTADO_APROBADO
            fecha_expiracion  = None
        else:
            id_empleado       = None
            turno_laboral     = None
            estado_inicial    = ESTADO_PENDIENTE
            fecha_expiracion  = calcular_fecha_expiracion()

        nuevo = Pago(
            id_reserva=id_reserva,
            id_metodo=id_metodo,
            monto=monto,
            estado_pago=estado_inicial,
            id_empleado=id_empleado,
            turno_laboral=turno_laboral,
            fecha_expiracion=fecha_expiracion,
        )
        db.session.add(nuevo)
        db.session.commit()

        return jsonify({
            "mensaje": "Pago registrado con éxito.",
            "pago": nuevo.to_dict(incluir_relaciones=True),
        }), 201

    except ValueError as e:
        db.session.rollback()
        return error_json("Datos inválidos.", str(e))
    except IntegrityError as e:
        db.session.rollback()
        return error_json("No se pudo registrar el pago.", str(e.orig), 409)
    except Exception as e:
        db.session.rollback()
        return error_json("Error interno al registrar el pago.", str(e), 500)


# =========================================================
# RF-GP02: CARGA Y RECEPCIÓN DE COMPROBANTES DIGITALES
# =========================================================
@pagos_bp.post("/pagos/<int:id_pago>/comprobantes")
def subir_comprobante(id_pago):
    pago = db.session.get(Pago, id_pago)
    if not pago:
        return error_json("El pago no existe.", codigo=404)

    if pago.estado_pago not in (ESTADO_PENDIENTE, ESTADO_PENDIENTE_VALIDACION):
        return error_json(
            f"No se puede adjuntar comprobante a un pago en estado '{pago.estado_pago}'."
        )

    if pago.metodo and pago.metodo.nombre not in METODOS_DIGITALES:
        return error_json(
            "El comprobante solo aplica a pagos digitales (QR, transferencia, tarjeta)."
        )

    # El archivo viene en multipart/form-data (campo "archivo")
    archivo = request.files.get("archivo")
    numero  = request.form.get("numero_comprobante")

    try:
        ruta_relativa, tipo, tamano_kb = guardar_comprobante(archivo)
    except ValueError as e:
        return error_json("Archivo inválido.", str(e))

    try:
        nuevo = Comprobante(
            id_pago=id_pago,
            numero_comprobante=numero,
            archivo=ruta_relativa,
            tipo_archivo=tipo,
            tamano_kb=tamano_kb,
            estado="pendiente",
        
        )
        # RF-GP02: cambia el estado del pago a Pendiente de Validación
        pago.estado_pago = ESTADO_PENDIENTE_VALIDACION
        if pago.fecha_expiracion is None:
            pago.fecha_expiracion = calcular_fecha_expiracion()

        db.session.add(nuevo)
        db.session.commit()

        return jsonify({
            "mensaje": "Comprobante cargado. Queda pendiente de validación.",
            "comprobante": nuevo.to_dict(),
            "pago": pago.to_dict(),
        }), 201

    except Exception as e:
        db.session.rollback()
        return error_json("Error al guardar el comprobante.", str(e), 500)


@pagos_bp.get("/pagos/<int:id_pago>/comprobantes")
def listar_comprobantes(id_pago):
    pago = db.session.get(Pago, id_pago)
    if not pago:
        return error_json("El pago no existe.", codigo=404)

    comprobantes = Comprobante.query.filter_by(id_pago=id_pago) \
        .order_by(Comprobante.fecha_emision.desc()).all()

    return jsonify([c.to_dict() for c in comprobantes]), 200


# =========================================================
# RF-GP03: AUDITORÍA Y VALIDACIÓN DE COMPROBANTES
# =========================================================
@pagos_bp.put("/comprobantes/<int:id_comprobante>/auditar")
def auditar_comprobante(id_comprobante):
    comprobante = db.session.get(Comprobante, id_comprobante)
    if not comprobante:
        return error_json("El comprobante no existe.", codigo=404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_json("El cuerpo debe ser un JSON válido no vacío.")

    try:
        resultado         = str(data.get("resultado", "")).lower()
        id_administrador  = convertir_id_entero(data.get("id_administrador"), "id_administrador")
        observaciones     = data.get("observaciones")

        if resultado not in (ESTADO_APROBADO, ESTADO_RECHAZADO):
            return error_json("'resultado' debe ser 'aprobado' o 'rechazado'.")

        # 1) Registrar auditoría
        auditoria = AuditoriaComprobante(
            id_comprobante=id_comprobante,
            id_administrador=id_administrador,
            resultado=resultado,
            observaciones=observaciones,
        )
        db.session.add(auditoria)

        # 2) Actualizar comprobante
        comprobante.estado = resultado

        # 3) Actualizar pago asociado (RF-GP03)
        pago = db.session.get(Pago, comprobante.id_pago)
        if pago:
            if resultado == ESTADO_APROBADO:
                pago.estado_pago = ESTADO_APROBADO
                pago.justificacion_rechazo = None
            else:
                pago.estado_pago = ESTADO_RECHAZADO
                pago.justificacion_rechazo = observaciones

            # 4) Registrar verificación (para trazabilidad del DER)
            verificacion = VerificacionPago(
                id_pago=pago.id_pago,
                id_administrador=id_administrador,
                resultado=resultado,
                observaciones=observaciones,
            )
            db.session.add(verificacion)

        db.session.commit()

        return jsonify({
            "mensaje": f"Comprobante {resultado}.",
            "comprobante": comprobante.to_dict(),
            "pago": pago.to_dict() if pago else None,
            "auditoria": auditoria.to_dict(),
        }), 200

    except ValueError as e:
        db.session.rollback()
        return error_json("Datos inválidos.", str(e))
    except Exception as e:
        db.session.rollback()
        return error_json("Error al auditar el comprobante.", str(e), 500)


# =========================================================
# RF-GP04: EMISIÓN DE RECIBO DIGITAL DE PAGO
# =========================================================
@pagos_bp.get("/pagos/<int:id_pago>/recibo")
def emitir_recibo(id_pago):
    pago = db.session.get(Pago, id_pago)
    if not pago:
        return error_json("El pago no existe.", codigo=404)

    if pago.estado_pago != ESTADO_APROBADO:
        return error_json(
            "Solo se puede emitir recibo para pagos en estado 'aprobado' (RF-GP04)."
        )

    recibo = {
        "id_pago":      pago.id_pago,
        "monto":        float(pago.monto),
        "fecha_pago":   pago.fecha_pago.isoformat() if pago.fecha_pago else None,
        "metodo_pago":  pago.metodo.nombre if pago.metodo else None,
        "id_reserva":   pago.id_reserva,
        "turno_laboral": pago.turno_laboral,
        "fecha_emision": datetime.utcnow().isoformat(),
    }

    return jsonify({
        "mensaje": "Recibo generado.",
        "recibo": recibo,
    }), 200


# =========================================================
# RF-GP06: ARQUEO Y CIERRE DE CAJA POR TURNO
# =========================================================
@pagos_bp.post("/arqueos")
def realizar_arqueo():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_json("El cuerpo debe ser un JSON válido no vacío.")

    try:
        id_empleado   = convertir_id_entero(data.get("id_empleado"), "id_empleado")
        turno_laboral = data.get("turno_laboral")
        monto_fisico  = convertir_monto(data.get("monto_fisico", 0), "monto_fisico")
        id_caja       = data.get("id_caja")
        observaciones = data.get("observaciones")

        if not turno_laboral:
            return error_json("'turno_laboral' es obligatorio.")
        turno_laboral = str(turno_laboral).strip()[:30]

        if id_caja:
            id_caja = convertir_id_entero(id_caja, "id_caja")

        # Pagos aprobados del turno
        pagos_turno = Pago.query.filter(
            Pago.turno_laboral == turno_laboral,
            Pago.estado_pago == ESTADO_APROBADO,
        ).all()

        # Desglose efectivo vs digital (RF-GP06)
        total_efectivo = sum(
            (p.monto for p in pagos_turno
             if p.metodo and p.metodo.nombre == METODO_EFECTIVO),
            start=0,
        )
        total_digital = sum(
            (p.monto for p in pagos_turno
             if p.metodo and p.metodo.nombre in METODOS_DIGITALES),
            start=0,
        )
        monto_esperado = total_efectivo + total_digital

        arqueo = ArqueoCaja(
            id_caja=id_caja,
            id_empleado=id_empleado,
            turno_laboral=turno_laboral,
            monto_efectivo=total_efectivo,
            monto_digital=total_digital,
            monto_esperado=monto_esperado,
            monto_fisico=monto_fisico,
            estado="cerrado",
            observaciones=observaciones,
        )

        db.session.add(arqueo)
        db.session.commit()
        db.session.refresh(arqueo)

        return jsonify({
            "mensaje": "Arqueo registrado.",
            "arqueo": arqueo.to_dict(),
            "desglose": {
                "turno_laboral":  turno_laboral,
                "total_efectivo": float(total_efectivo),
                "total_digital":  float(total_digital),
                "monto_esperado": float(monto_esperado),
                "cantidad_pagos": len(pagos_turno),
            },
        }), 201

    except ValueError as e:
        db.session.rollback()
        return error_json("Datos inválidos.", str(e))
    except Exception as e:
        db.session.rollback()
        return error_json("Error al registrar arqueo.", str(e), 500)
# =========================================================
# RF-GP07: EXPIRACIÓN DE TRANSACCIONES POR TIEMPO LÍMITE
# =========================================================
@pagos_bp.post("/pagos/expirar")
def expirar_pagos():
    """
    Marca como 'expirado' los pagos pendientes cuya fecha_expiracion ya pasó.
    Puede invocarse manualmente o programarse como cron job.
    """
    try:
        ahora = datetime.utcnow()
        vencidos = Pago.query.filter(
            Pago.estado_pago.in_([ESTADO_PENDIENTE, ESTADO_PENDIENTE_VALIDACION]),
            Pago.fecha_expiracion.isnot(None),
            Pago.fecha_expiracion < ahora,
        ).all()

        for p in vencidos:
            p.estado_pago = ESTADO_EXPIRADO

        db.session.commit()

        return jsonify({
            "mensaje": f"{len(vencidos)} pago(s) expirado(s).",
            "pagos": [p.to_dict() for p in vencidos],
        }), 200
    except Exception as e:
        db.session.rollback()
        return error_json("Error al expirar pagos.", str(e), 500)


# =========================================================
# SOLICITUDES DE DEVOLUCIÓN (CU extras del DER)
# =========================================================
@pagos_bp.post("/solicitudes-devolucion")
def crear_solicitud_devolucion():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_json("El cuerpo debe ser un JSON válido no vacío.")

    try:
        id_pago    = convertir_id_entero(data.get("id_pago"), "id_pago")
        id_cliente = convertir_id_entero(data.get("id_cliente"), "id_cliente")
        motivo     = data.get("motivo")

        if not motivo or not str(motivo).strip():
            return error_json("El 'motivo' es obligatorio.")

        solicitud = SolicitudDevolucion(
            id_pago=id_pago,
            id_cliente=id_cliente,
            motivo=str(motivo).strip(),
            estado="pendiente",
        )
        db.session.add(solicitud)
        db.session.commit()

        return jsonify({
            "mensaje": "Solicitud de devolución creada.",
            "solicitud": solicitud.to_dict(),
        }), 201

    except ValueError as e:
        db.session.rollback()
        return error_json("Datos inválidos.", str(e))
    except Exception as e:
        db.session.rollback()
        return error_json("Error al crear la solicitud.", str(e), 500)


@pagos_bp.get("/solicitudes-devolucion")
def listar_solicitudes_devolucion():
    q = SolicitudDevolucion.query.order_by(
        SolicitudDevolucion.fecha_solicitud.desc()
    ).all()
    return jsonify([s.to_dict() for s in q]), 200


@pagos_bp.post("/devoluciones")
def registrar_devolucion():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_json("El cuerpo debe ser un JSON válido no vacío.")

    try:
        id_pago        = convertir_id_entero(data.get("id_pago"), "id_pago")
        id_empleado    = convertir_id_entero(data.get("id_empleado"), "id_empleado")
        monto_devuelto = convertir_monto(data.get("monto_devuelto"), "monto_devuelto")
        id_solicitud   = data.get("id_solicitud")
        motivo         = data.get("motivo")

        if id_solicitud:
            id_solicitud = convertir_id_entero(id_solicitud, "id_solicitud")

        dev = Devolucion(
            id_solicitud=id_solicitud,
            id_pago=id_pago,
            id_empleado=id_empleado,
            monto_devuelto=monto_devuelto,
            motivo=motivo,
            estado="procesada",
        )
        db.session.add(dev)
        db.session.commit()

        return jsonify({
            "mensaje": "Devolución registrada.",
            "devolucion": dev.to_dict(),
        }), 201

    except ValueError as e:
        db.session.rollback()
        return error_json("Datos inválidos.", str(e))
    except Exception as e:
        db.session.rollback()
        return error_json("Error al registrar devolución.", str(e), 500)


@pagos_bp.get("/devoluciones")
def listar_devoluciones():
    q = Devolucion.query.order_by(Devolucion.fecha_devolucion.desc()).all()
    return jsonify([d.to_dict() for d in q]), 200