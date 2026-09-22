# pflask/pagos/models.py
"""
Modelos SQLAlchemy del módulo de pagos.
Mapea las 9 tablas del DER y referencia las tablas ya existentes
(cliente, empleado, administrador, reserva, cancha) sin redefinirlas.
"""
from datetime import datetime

from extensions import db


# =========================================================
# CONSTANTES DE ESTADOS (alineadas a los CHECK de la BD)
# =========================================================
ESTADO_PENDIENTE             = "pendiente"
ESTADO_PENDIENTE_VALIDACION  = "pendiente_validacion"
ESTADO_APROBADO              = "aprobado"
ESTADO_RECHAZADO             = "rechazado"
ESTADO_EXPIRADO              = "expirado"
ESTADO_REEMBOLSADO           = "reembolsado"

ESTADOS_PAGO_VALIDOS = (
    ESTADO_PENDIENTE,
    ESTADO_PENDIENTE_VALIDACION,
    ESTADO_APROBADO,
    ESTADO_RECHAZADO,
    ESTADO_EXPIRADO,
    ESTADO_REEMBOLSADO,
)

ESTADO_COMPROBANTE_PENDIENTE = "pendiente"
ESTADO_COMPROBANTE_APROBADO  = "aprobado"
ESTADO_COMPROBANTE_RECHAZADO = "rechazado"

METODOS_DIGITALES = ("qr", "transferencia", "tarjeta")
METODO_EFECTIVO   = "efectivo"


# =========================================================
# RESERVA (modelo mínimo, solo para FK — no tocar la tabla)
# =========================================================
class Reserva(db.Model):
    __tablename__ = "reserva"

    id_reserva     = db.Column(db.Integer, primary_key=True)
    fecha_reserva  = db.Column(db.Date, nullable=False)
    hora_inicio    = db.Column(db.Time, nullable=False)
    hora_fin       = db.Column(db.Time, nullable=False)
    estado_reserva = db.Column(db.String(20), nullable=False, default="pendiente")
    id_cliente     = db.Column(db.Integer, db.ForeignKey("cliente.id_cliente"), nullable=False)
    id_cancha      = db.Column(db.Integer, db.ForeignKey("cancha.id_cancha"), nullable=False)

    def to_dict(self):
        return {
            "id_reserva":     self.id_reserva,
            "fecha_reserva":  self.fecha_reserva.isoformat() if self.fecha_reserva else None,
            "hora_inicio":    self.hora_inicio.isoformat() if self.hora_inicio else None,
            "hora_fin":       self.hora_fin.isoformat() if self.hora_fin else None,
            "estado_reserva": self.estado_reserva,
            "id_cliente":     self.id_cliente,
            "id_cancha":      self.id_cancha,
        }


# =========================================================
# MÉTODO DE PAGO (catálogo)
# =========================================================
class MetodoPago(db.Model):
    __tablename__ = "metodo_pago"

    id_metodo   = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(30), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    estado      = db.Column(db.String(20), nullable=False, default="activo")

    def to_dict(self):
        return {
            "id_metodo":   self.id_metodo,
            "nombre":      self.nombre,
            "descripcion": self.descripcion,
            "estado":      self.estado,
        }


# =========================================================
# CAJA
# =========================================================
class Caja(db.Model):
    __tablename__ = "caja"

    id_caja        = db.Column(db.Integer, primary_key=True)
    nombre         = db.Column(db.String(50), nullable=False)
    descripcion    = db.Column(db.Text)
    estado         = db.Column(db.String(20), nullable=False, default="cerrada")
    fecha_apertura = db.Column(db.DateTime)
    fecha_cierre   = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id_caja":        self.id_caja,
            "nombre":         self.nombre,
            "descripcion":    self.descripcion,
            "estado":         self.estado,
            "fecha_apertura": self.fecha_apertura.isoformat() if self.fecha_apertura else None,
            "fecha_cierre":   self.fecha_cierre.isoformat() if self.fecha_cierre else None,
        }


# =========================================================
# PAGO
# =========================================================
class Pago(db.Model):
    __tablename__ = "pago"

    id_pago               = db.Column(db.Integer, primary_key=True)
    estado_pago           = db.Column(db.String(20), nullable=False, default=ESTADO_PENDIENTE)
    monto                 = db.Column(db.Numeric(10, 2), nullable=False)
    fecha_pago            = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    id_reserva            = db.Column(db.Integer, db.ForeignKey("reserva.id_reserva"), nullable=False)
    id_empleado           = db.Column(db.Integer, db.ForeignKey("empleado.id_empleado"))
    id_metodo             = db.Column(db.Integer, db.ForeignKey("metodo_pago.id_metodo"), nullable=False)
    turno_laboral         = db.Column(db.String(30))
    fecha_expiracion      = db.Column(db.DateTime)
    justificacion_rechazo = db.Column(db.Text)

    # Relaciones ORM
    metodo       = db.relationship("MetodoPago", backref="pagos", lazy="joined")
    reserva      = db.relationship("Reserva", backref="pagos", lazy="joined")
    comprobantes = db.relationship(
        "Comprobante",
        backref="pago",
        cascade="all, delete-orphan",
        lazy="select",
    )

    def to_dict(self, incluir_relaciones=False):
        data = {
            "id_pago":               self.id_pago,
            "estado_pago":           self.estado_pago,
            "monto":                 float(self.monto) if self.monto is not None else None,
            "fecha_pago":            self.fecha_pago.isoformat() if self.fecha_pago else None,
            "id_reserva":            self.id_reserva,
            "id_empleado":           self.id_empleado,
            "id_metodo":             self.id_metodo,
            "turno_laboral":         self.turno_laboral,
            "fecha_expiracion":      self.fecha_expiracion.isoformat() if self.fecha_expiracion else None,
            "justificacion_rechazo": self.justificacion_rechazo,
        }
        if incluir_relaciones:
            data["metodo"]  = self.metodo.to_dict()  if self.metodo  else None
            data["reserva"] = self.reserva.to_dict() if self.reserva else None
        return data


# =========================================================
# COMPROBANTE (RF-GP02)
# =========================================================
class Comprobante(db.Model):
    __tablename__ = "comprobante"

    id_comprobante     = db.Column(db.Integer, primary_key=True)
    id_pago            = db.Column(
        db.Integer,
        db.ForeignKey("pago.id_pago", ondelete="CASCADE"),
        nullable=False,
    )
    numero_comprobante = db.Column(db.String(50))
    archivo            = db.Column(db.String(255), nullable=False)
    tipo_archivo       = db.Column(db.String(10), nullable=False)
    tamano_kb          = db.Column(db.Integer, nullable=False)
    fecha_emision      = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    estado             = db.Column(db.String(20), nullable=False, default=ESTADO_COMPROBANTE_PENDIENTE)
    observaciones      = db.Column(db.Text)

    auditorias = db.relationship(
        "AuditoriaComprobante",
        backref="comprobante",
        cascade="all, delete-orphan",
        lazy="select",
    )

    def to_dict(self):
        return {
            "id_comprobante":     self.id_comprobante,
            "id_pago":            self.id_pago,
            "numero_comprobante": self.numero_comprobante,
            "archivo":            self.archivo,
            "tipo_archivo":       self.tipo_archivo,
            "tamano_kb":          self.tamano_kb,
            "fecha_emision":      self.fecha_emision.isoformat() if self.fecha_emision else None,
            "estado":             self.estado,
            "observaciones":      self.observaciones,
        }
# =========================================================
# VERIFICACIÓN DE PAGO (del DER)
# =========================================================
class VerificacionPago(db.Model):
    __tablename__ = "verificacion_pago"

    id_verificacion    = db.Column(db.Integer, primary_key=True)
    id_pago            = db.Column(
        db.Integer,
        db.ForeignKey("pago.id_pago", ondelete="CASCADE"),
        nullable=False,
    )
    id_administrador   = db.Column(
        db.Integer,
        db.ForeignKey("administrador.id_administrador"),
        nullable=False,
    )
    fecha_verificacion = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    resultado          = db.Column(db.String(20), nullable=False)
    observaciones      = db.Column(db.Text)

    def to_dict(self):
        return {
            "id_verificacion":    self.id_verificacion,
            "id_pago":            self.id_pago,
            "id_administrador":   self.id_administrador,
            "fecha_verificacion": self.fecha_verificacion.isoformat() if self.fecha_verificacion else None,
            "resultado":          self.resultado,
            "observaciones":      self.observaciones,
        }


# =========================================================
# AUDITORÍA DE COMPROBANTE (RF-GP03)
# =========================================================
class AuditoriaComprobante(db.Model):
    __tablename__ = "auditoria_comprobante"

    id_auditoria     = db.Column(db.Integer, primary_key=True)
    id_comprobante   = db.Column(
        db.Integer,
        db.ForeignKey("comprobante.id_comprobante", ondelete="CASCADE"),
        nullable=False,
    )
    id_administrador = db.Column(
        db.Integer,
        db.ForeignKey("administrador.id_administrador"),
        nullable=False,
    )
    fecha_auditoria  = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    resultado        = db.Column(db.String(20), nullable=False)
    observaciones    = db.Column(db.Text)

    def to_dict(self):
        return {
            "id_auditoria":     self.id_auditoria,
            "id_comprobante":   self.id_comprobante,
            "id_administrador": self.id_administrador,
            "fecha_auditoria":  self.fecha_auditoria.isoformat() if self.fecha_auditoria else None,
            "resultado":        self.resultado,
            "observaciones":    self.observaciones,
        }


# =========================================================
# ARQUEO DE CAJA (RF-GP06)
# =========================================================
class ArqueoCaja(db.Model):
    __tablename__ = "arqueo_caja"

    id_arqueo      = db.Column(db.Integer, primary_key=True)
    id_caja        = db.Column(db.Integer, db.ForeignKey("caja.id_caja", ondelete="SET NULL"))
    id_empleado    = db.Column(
        db.Integer,
        db.ForeignKey("empleado.id_empleado"),
        nullable=False,
    )
    turno_laboral  = db.Column(db.String(30), nullable=False)
    fecha_arqueo   = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    monto_efectivo = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    monto_digital  = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    monto_esperado = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    monto_fisico   = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    diferencia     = db.Column(db.Numeric(10, 2), db.Computed("monto_fisico - monto_esperado"))
    estado         = db.Column(db.String(20), nullable=False, default="abierto")
    observaciones  = db.Column(db.Text)

    def to_dict(self):
        return {
            "id_arqueo":      self.id_arqueo,
            "id_caja":        self.id_caja,
            "id_empleado":    self.id_empleado,
            "turno_laboral":  self.turno_laboral,
            "fecha_arqueo":   self.fecha_arqueo.isoformat() if self.fecha_arqueo else None,
            "monto_efectivo": float(self.monto_efectivo) if self.monto_efectivo is not None else None,
            "monto_digital":  float(self.monto_digital) if self.monto_digital is not None else None,
            "monto_esperado": float(self.monto_esperado) if self.monto_esperado is not None else None,
            "monto_fisico":   float(self.monto_fisico) if self.monto_fisico is not None else None,
            "diferencia":     float(self.diferencia) if self.diferencia is not None else None,
            "estado":         self.estado,
            "observaciones":  self.observaciones,
        }

# =========================================================
# SOLICITUD DE DEVOLUCIÓN
# =========================================================
class SolicitudDevolucion(db.Model):
    __tablename__ = "solicitud_devolucion"

    id_solicitud    = db.Column(db.Integer, primary_key=True)
    id_pago         = db.Column(db.Integer, db.ForeignKey("pago.id_pago"), nullable=False)
    id_cliente      = db.Column(db.Integer, db.ForeignKey("cliente.id_cliente"), nullable=False)
    fecha_solicitud = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    motivo          = db.Column(db.Text, nullable=False)
    estado          = db.Column(db.String(20), nullable=False, default="pendiente")
    observaciones   = db.Column(db.Text)
    fecha_respuesta = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id_solicitud":    self.id_solicitud,
            "id_pago":         self.id_pago,
            "id_cliente":      self.id_cliente,
            "fecha_solicitud": self.fecha_solicitud.isoformat() if self.fecha_solicitud else None,
            "motivo":          self.motivo,
            "estado":          self.estado,
            "observaciones":   self.observaciones,
            "fecha_respuesta": self.fecha_respuesta.isoformat() if self.fecha_respuesta else None,
        }


# =========================================================
# DEVOLUCIÓN
# =========================================================
class Devolucion(db.Model):
    __tablename__ = "devolucion"

    id_devolucion    = db.Column(db.Integer, primary_key=True)
    id_solicitud     = db.Column(
        db.Integer,
        db.ForeignKey("solicitud_devolucion.id_solicitud", ondelete="SET NULL"),
    )
    id_pago          = db.Column(db.Integer, db.ForeignKey("pago.id_pago"), nullable=False)
    id_empleado      = db.Column(
        db.Integer,
        db.ForeignKey("empleado.id_empleado"),
        nullable=False,
    )
    monto_devuelto   = db.Column(db.Numeric(10, 2), nullable=False)
    fecha_devolucion = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    motivo           = db.Column(db.Text)
    estado           = db.Column(db.String(20), nullable=False, default="procesada")
    observaciones    = db.Column(db.Text)

    def to_dict(self):
        return {
            "id_devolucion":    self.id_devolucion,
            "id_solicitud":     self.id_solicitud,
            "id_pago":          self.id_pago,
            "id_empleado":      self.id_empleado,
            "monto_devuelto":   float(self.monto_devuelto) if self.monto_devuelto is not None else None,
            "fecha_devolucion": self.fecha_devolucion.isoformat() if self.fecha_devolucion else None,
            "motivo":           self.motivo,
            "estado":           self.estado,
            "observaciones":    self.observaciones,
        }