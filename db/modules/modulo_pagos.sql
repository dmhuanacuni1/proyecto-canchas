BEGIN;

CREATE TABLE IF NOT EXISTS metodo_pago (
    id_metodo   SERIAL PRIMARY KEY,
    nombre      VARCHAR(30)  NOT NULL UNIQUE,
    descripcion TEXT,
    estado      VARCHAR(20)  NOT NULL DEFAULT 'activo',
    CONSTRAINT chk_metodo_pago_estado CHECK (estado IN ('activo', 'inactivo'))
);

INSERT INTO metodo_pago (nombre, descripcion) VALUES
    ('efectivo',      'Pago en efectivo presencial'),
    ('tarjeta',       'Pago con tarjeta de débito o crédito'),
    ('transferencia', 'Transferencia bancaria'),
    ('qr',            'Pago mediante código QR')
ON CONFLICT (nombre) DO NOTHING;


CREATE TABLE IF NOT EXISTS caja (
    id_caja        SERIAL PRIMARY KEY,
    nombre         VARCHAR(50) NOT NULL,
    descripcion    TEXT,
    estado         VARCHAR(20) NOT NULL DEFAULT 'cerrada',
    fecha_apertura TIMESTAMP,
    fecha_cierre   TIMESTAMP,
    CONSTRAINT chk_caja_estado CHECK (estado IN ('abierta', 'cerrada'))
);

ALTER TABLE pago DROP CONSTRAINT IF EXISTS chk_pago_estado;

ALTER TABLE pago DROP CONSTRAINT IF EXISTS chk_pago_metodo;

ALTER TABLE pago DROP COLUMN IF EXISTS comprobante;

ALTER TABLE pago
    ADD COLUMN IF NOT EXISTS id_metodo              INTEGER,
    ADD COLUMN IF NOT EXISTS turno_laboral          VARCHAR(30),
    ADD COLUMN IF NOT EXISTS fecha_expiracion       TIMESTAMP,
    ADD COLUMN IF NOT EXISTS justificacion_rechazo  TEXT;

UPDATE pago p
   SET id_metodo = m.id_metodo
  FROM metodo_pago m
 WHERE m.nombre = p.metodo_pago;

ALTER TABLE pago
    ADD CONSTRAINT fk_pago_metodo
        FOREIGN KEY (id_metodo) REFERENCES metodo_pago(id_metodo)
        ON UPDATE CASCADE ON DELETE RESTRICT;

ALTER TABLE pago DROP COLUMN IF EXISTS metodo_pago;

ALTER TABLE pago ALTER COLUMN id_metodo SET NOT NULL;

ALTER TABLE pago
    ADD CONSTRAINT chk_pago_estado CHECK (
        estado_pago IN (
            'pendiente',
            'pendiente_validacion',
            'aprobado',
            'rechazado',
            'expirado',
            'reembolsado'
        )
    );

CREATE INDEX IF NOT EXISTS idx_pago_estado
    ON pago (estado_pago);
CREATE INDEX IF NOT EXISTS idx_pago_turno
    ON pago (turno_laboral, fecha_pago);
CREATE INDEX IF NOT EXISTS idx_pago_expiracion
    ON pago (fecha_expiracion)
    WHERE estado_pago IN ('pendiente', 'pendiente_validacion');
CREATE INDEX IF NOT EXISTS idx_pago_metodo
    ON pago (id_metodo);


CREATE TABLE IF NOT EXISTS comprobante (
    id_comprobante     SERIAL PRIMARY KEY,
    id_pago            INTEGER NOT NULL
        REFERENCES pago(id_pago) ON DELETE CASCADE ON UPDATE CASCADE,
    numero_comprobante VARCHAR(50),
    archivo            VARCHAR(255) NOT NULL,
    tipo_archivo       VARCHAR(10)  NOT NULL,
    tamano_kb          INTEGER      NOT NULL,
    fecha_emision      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado             VARCHAR(20)  NOT NULL DEFAULT 'pendiente',
    observaciones      TEXT,
    CONSTRAINT chk_comprobante_tipo CHECK (
        tipo_archivo IN ('jpg', 'jpeg', 'png', 'pdf')
    ),
    CONSTRAINT chk_comprobante_tamano CHECK (tamano_kb <= 5120),
    CONSTRAINT chk_comprobante_estado CHECK (
        estado IN ('pendiente', 'aprobado', 'rechazado')
    )
);

CREATE INDEX IF NOT EXISTS idx_comprobante_pago   ON comprobante (id_pago);
CREATE INDEX IF NOT EXISTS idx_comprobante_estado ON comprobante (estado);


CREATE TABLE IF NOT EXISTS verificacion_pago (
    id_verificacion  SERIAL PRIMARY KEY,
    id_pago          INTEGER NOT NULL
        REFERENCES pago(id_pago) ON DELETE CASCADE ON UPDATE CASCADE,
    id_administrador INTEGER NOT NULL
        REFERENCES administrador(id_administrador) ON DELETE RESTRICT ON UPDATE CASCADE,
    fecha_verificacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resultado        VARCHAR(20) NOT NULL,
    observaciones    TEXT,
    CONSTRAINT chk_verificacion_resultado CHECK (
        resultado IN ('aprobado', 'rechazado')
    )
);

CREATE INDEX IF NOT EXISTS idx_verificacion_pago
    ON verificacion_pago (id_pago);


CREATE TABLE IF NOT EXISTS auditoria_comprobante (
    id_auditoria     SERIAL PRIMARY KEY,
    id_comprobante   INTEGER NOT NULL
        REFERENCES comprobante(id_comprobante) ON DELETE CASCADE ON UPDATE CASCADE,
    id_administrador INTEGER NOT NULL
        REFERENCES administrador(id_administrador) ON DELETE RESTRICT ON UPDATE CASCADE,
    fecha_auditoria  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resultado        VARCHAR(20) NOT NULL,
    observaciones    TEXT,
    CONSTRAINT chk_auditoria_resultado CHECK (
        resultado IN ('aprobado', 'rechazado')
    )
);

CREATE INDEX IF NOT EXISTS idx_auditoria_comprobante
    ON auditoria_comprobante (id_comprobante);


CREATE TABLE IF NOT EXISTS arqueo_caja (
    id_arqueo      SERIAL PRIMARY KEY,
    id_caja        INTEGER
        REFERENCES caja(id_caja) ON DELETE SET NULL ON UPDATE CASCADE,
    id_empleado    INTEGER NOT NULL
        REFERENCES empleado(id_empleado) ON DELETE RESTRICT ON UPDATE CASCADE,
    turno_laboral  VARCHAR(30)   NOT NULL,
    fecha_arqueo   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    monto_efectivo NUMERIC(10,2) NOT NULL DEFAULT 0,
    monto_digital  NUMERIC(10,2) NOT NULL DEFAULT 0,
    monto_esperado NUMERIC(10,2) NOT NULL DEFAULT 0,
    monto_fisico   NUMERIC(10,2) NOT NULL DEFAULT 0,
    diferencia     NUMERIC(10,2) GENERATED ALWAYS AS (monto_fisico - monto_esperado) STORED,
    estado         VARCHAR(20)   NOT NULL DEFAULT 'abierto',
    observaciones  TEXT,
    CONSTRAINT chk_arqueo_estado CHECK (estado IN ('abierto', 'cerrado')),
    CONSTRAINT chk_arqueo_montos CHECK (
        monto_efectivo >= 0 AND monto_digital >= 0
        AND monto_esperado >= 0 AND monto_fisico >= 0
    )
);

CREATE INDEX IF NOT EXISTS idx_arqueo_empleado_turno
    ON arqueo_caja (id_empleado, turno_laboral, fecha_arqueo);
CREATE INDEX IF NOT EXISTS idx_arqueo_caja
    ON arqueo_caja (id_caja);


CREATE TABLE IF NOT EXISTS solicitud_devolucion (
    id_solicitud    SERIAL PRIMARY KEY,
    id_pago         INTEGER NOT NULL
        REFERENCES pago(id_pago) ON DELETE RESTRICT ON UPDATE CASCADE,
    id_cliente      INTEGER NOT NULL
        REFERENCES cliente(id_cliente) ON DELETE RESTRICT ON UPDATE CASCADE,
    fecha_solicitud TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    motivo          TEXT NOT NULL,
    estado          VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    observaciones   TEXT,
    fecha_respuesta TIMESTAMP,
    CONSTRAINT chk_solicitud_estado CHECK (
        estado IN ('pendiente', 'aprobada', 'rechazada')
    )
);

CREATE INDEX IF NOT EXISTS idx_solicitud_pago
    ON solicitud_devolucion (id_pago);
CREATE INDEX IF NOT EXISTS idx_solicitud_cliente
    ON solicitud_devolucion (id_cliente);


CREATE TABLE IF NOT EXISTS devolucion (
    id_devolucion    SERIAL PRIMARY KEY,
    id_solicitud     INTEGER
        REFERENCES solicitud_devolucion(id_solicitud) ON DELETE SET NULL ON UPDATE CASCADE,
    id_pago          INTEGER NOT NULL
        REFERENCES pago(id_pago) ON DELETE RESTRICT ON UPDATE CASCADE,
    id_empleado      INTEGER NOT NULL
        REFERENCES empleado(id_empleado) ON DELETE RESTRICT ON UPDATE CASCADE,
    monto_devuelto   NUMERIC(10,2) NOT NULL CHECK (monto_devuelto > 0),
    fecha_devolucion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    motivo           TEXT,
    estado           VARCHAR(20) NOT NULL DEFAULT 'procesada',
    observaciones    TEXT,
    CONSTRAINT chk_devolucion_estado CHECK (
        estado IN ('pendiente', 'procesada', 'rechazada')
    )
);

CREATE INDEX IF NOT EXISTS idx_devolucion_pago
    ON devolucion (id_pago);
CREATE INDEX IF NOT EXISTS idx_devolucion_empleado
    ON devolucion (id_empleado);


COMMIT;
