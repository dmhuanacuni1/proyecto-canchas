
import { useEffect, useState } from "react";
import AppLayout from "../components/layout/AppLayout";
import { reportesService } from "../services/reportes";
import { api } from "../services/api";
import { esNumeroValido } from "../utils/validaciones";


// ==========================================================
// TIPOS DE REPORTES
// ==========================================================

const TIPOS = [
  { value: "reservas", label: "Reservas por cancha" },
  { value: "ocupacion", label: "Ocupación por cancha" },
  { value: "ingresos", label: "Ingresos por cancha" },
  { value: "estado_canchas", label: "Estado actual de canchas" },
  { value: "control_pagos", label: "Control de pagos" },
  { value: "actividad_clientes", label: "Actividad de clientes" },
];


const DESCRIPCIONES = {
  reservas:
    "Cantidad de reservas y su clasificación por estado.",

  ocupacion:
    "Horas ocupadas y disponibles por cancha.",

  ingresos:
    "Pagos aprobados menos devoluciones, según la fecha de la reserva.",

  estado_canchas:
    "Identifica las canchas activas, disponibles, en uso, inactivas, bloqueadas y en mantenimiento.",

  control_pagos:
    "Identifica al responsable de aprobar o rechazar los pagos registrados.",

  actividad_clientes:
    "Permite conocer el estado de las cuentas, sus reservas y los movimientos económicos asociados.",
};


// ==========================================================
// ORDEN DE COLUMNAS
// ==========================================================

const ORDEN_COLUMNAS = {

  reservas: [
    "id_cancha",
    "nombre_cancha",
    "tipo_deporte",
    "total",
    "reservadas",
    "confirmadas",
    "finalizadas",
    "canceladas",
    "expiradas",
  ],

  ocupacion: [
    "id_cancha",
    "nombre_cancha",
    "tipo_deporte",
    "total_reservas",
    "horas_ocupadas",
    "horas_disponibles",
    "porcentaje_ocupacion",
  ],

  ingresos: [
    "id_cancha",
    "nombre_cancha",
    "tipo_deporte",
    "cantidad_pagos",
    "total_ingresos",
    "total_pendiente",
    "total_reembolsado",
  ],

  estado_canchas: [
    "id_cancha",
    "nombre_cancha",
    "tipo_deporte",
    "activa",
    "estado_actual",
    "estado_administrativo",
    "hora_consulta",
  ],

  control_pagos: [
    "id_pago",
    "cliente",
    "cancha",
    "estado_pago",
    "decision",
    "responsable",
    "rol_responsable",
    "monto",
    "motivo_rechazo",
    "metodo_pago",
    "fecha_pago",
    "fecha_validacion",
    "monto_devuelto",
    "id_usuario_validador",
    "id_cliente",
    "id_reserva",
  ],

  actividad_clientes: [
    "id_cliente",
    "nombre_cliente",
    "estado_cliente",
    "actividad",
    "total_reservas",
    "reservadas",
    "confirmadas",
    "finalizadas",
    "canceladas",
    "expiradas",
    "total_pagado",
    "total_reembolsado",
    "ingreso_neto",
    "deporte_preferido",
    "fecha_afiliacion",
  ],

};


// ==========================================================
// ENCABEZADOS
// ==========================================================

const ENCABEZADOS = {
  id_cancha: "ID cancha",
  nombre_cancha: "Cancha",
  tipo_deporte: "Deporte",

  total: "Total reservas",
  reservadas: "Reservadas",
  confirmadas: "Confirmadas",
  finalizadas: "Finalizadas",
  canceladas: "Canceladas",
  expiradas: "Expiradas",

  horas_ocupadas: "Horas ocupadas",
  horas_disponibles: "Horas disponibles",
  porcentaje_ocupacion: "Ocupación (%)",

  estado_administrativo: "Estado administrativo",
  activa: "Activa",
  estado_actual: "Estado actual",
  hora_consulta: "Fecha y hora de consulta",

  id_pago: "ID pago",
  id_reserva: "ID reserva",
  id_cliente: "ID cliente",

  cliente: "Cliente",
  cancha: "Cancha",
  metodo_pago: "Método de pago",

  monto: "Monto (Bs)",
  estado_pago: "Estado del pago",
  decision: "Decisión",

  id_usuario_validador: "ID validador",
  responsable: "Responsable",
  rol_responsable: "Rol responsable",

  fecha_pago: "Fecha de pago",
  fecha_validacion: "Fecha de validación",

  motivo_rechazo: "Motivo de rechazo",
  monto_devuelto: "Devuelto (Bs)",

  nombre_cliente: "Cliente",
  estado_cliente: "Estado de cuenta",
  fecha_afiliacion: "Fecha de afiliación",
  deporte_preferido: "Deporte preferido",
  actividad: "Actividad",

  total_reservas: "Total reservas",
  total_pagado: "Pagado (Bs)",
  total_reembolsado: "Reembolsado (Bs)",
  ingreso_neto: "Ingreso neto (Bs)",

  total_ingresos: "Ingresos netos (Bs)",
  total_pendiente: "Pendiente (Bs)",
  cantidad_pagos: "Cantidad de pagos",
};


const CAMPOS_MONETARIOS = new Set([
  "monto",
  "monto_devuelto",
  "total_pagado",
  "total_reembolsado",
  "ingreso_neto",
  "total_ingresos",
  "total_pendiente",
]);


const CAMPOS_ESTADO = new Set([
  "activa",
  "estado_actual",
  "estado_administrativo",
  "estado_pago",
  "estado_cliente",
  "actividad",
  "decision",
]);


// ==========================================================
// COLORES
// ==========================================================

const COLORES = {
  verde: {
    fondo: "#DCFCE7",
    texto: "#166534",
    borde: "#16A34A",
  },

  azul: {
    fondo: "#DBEAFE",
    texto: "#1E40AF",
    borde: "#2563EB",
  },

  rojo: {
    fondo: "#FEE2E2",
    texto: "#991B1B",
    borde: "#DC2626",
  },

  amarillo: {
    fondo: "#FEF3C7",
    texto: "#92400E",
    borde: "#D97706",
  },

  gris: {
    fondo: "#F1F5F9",
    texto: "#475569",
    borde: "#64748B",
  },

  morado: {
    fondo: "#EDE9FE",
    texto: "#5B21B6",
    borde: "#7C3AED",
  },
};


// ==========================================================
// FUNCIONES AUXILIARES
// ==========================================================

const normalizar = (valor) =>
  String(valor ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLowerCase();


const numero = (valor) => {
  const resultado = Number(valor);

  return Number.isFinite(resultado)
    ? resultado
    : 0;
};


const moneda = (valor) =>
  `Bs ${numero(valor).toLocaleString("es-BO", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;


const sumar = (filas, campo) =>
  filas.reduce(
    (total, fila) => total + numero(fila[campo]),
    0
  );


const contar = (filas, campo, valor) =>
  filas.filter(
    (fila) =>
      normalizar(fila[campo]) === normalizar(valor)
  ).length;


const fechaBolivia = () => {

  const partes = new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/La_Paz",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date());

  const obtener = (tipo) =>
    partes.find((p) => p.type === tipo)?.value;

  return `${obtener("year")}-${obtener("month")}-${obtener("day")}`;
};


const etiquetaColumna = (clave) =>
  ENCABEZADOS[clave] ||
  clave.replaceAll("_", " ").replace(
    /^./,
    (letra) => letra.toUpperCase()
  );


const obtenerColumnas = (tipo, filas) => {

  if (!filas.length) return [];

  const disponibles = [
    ...new Set(
      filas.flatMap((fila) => Object.keys(fila))
    ),
  ];

  const orden = ORDEN_COLUMNAS[tipo] || [];

  return [
    ...orden.filter(
      (clave) => disponibles.includes(clave)
    ),

    ...disponibles.filter(
      (clave) => !orden.includes(clave)
    ),
  ];

};


const textoEstado = (valor) => {

  const etiquetas = {
    fuera_servicio: "Fuera de servicio",
    pendiente_validacion: "Pendiente de validación",
    aprobacion: "Aprobación",
    rechazo: "Rechazo",
    si: "Sí",
    no: "No",
    activo: "Activo",
    inactivo: "Inactivo",
    disponible: "Disponible",
    mantenimiento: "Mantenimiento",
    confirmada: "Confirmada",
    completada: "Finalizada",
    sin_decision_registrada: "Sin decisión registrada",
    "sin decision registrada": "Sin decisión registrada",
  };

  return etiquetas[normalizar(valor)] ||
    String(valor).replaceAll("_", " ");

};


const colorEstado = (valor) => {

  const estado = normalizar(valor);

  if ([
    "si",
    "activo",
    "activa",
    "disponible",
    "aprobado",
    "aprobacion",
    "confirmada",
    "completada",
    "finalizada",
    "con reservas",
  ].includes(estado)) {

    return COLORES.verde;

  }

  if ([
    "en uso",
    "ocupada",
    "en evento",
    "evento",
  ].includes(estado)) {

    return COLORES.azul;

  }

  if ([
    "no",
    "inactivo",
    "inactiva",
    "rechazado",
    "rechazo",
    "cancelada",
    "fuera_servicio",
    "fuera de servicio",
  ].includes(estado)) {

    return COLORES.rojo;

  }

  if ([
    "pendiente",
    "pendiente_validacion",
    "pendiente de validacion",
    "mantenimiento",
    "reservada",
    "bloqueada",
  ].includes(estado)) {

    return COLORES.amarillo;

  }

  if (estado === "devuelto") {
    return COLORES.morado;
  }

  return COLORES.gris;

};


// ==========================================================
// COMPONENTES VISUALES
// ==========================================================

const EtiquetaEstado = ({ valor }) => {

  const color = colorEstado(valor);

  return (

    <span
      style={{
        display: "inline-block",
        padding: "5px 10px",
        borderRadius: "20px",
        fontSize: "12px",
        fontWeight: 600,
        backgroundColor: color.fondo,
        color: color.texto,
        whiteSpace: "nowrap",
      }}
    >
      {textoEstado(valor)}
    </span>

  );

};


const TarjetaIndicador = ({
  titulo,
  valor,
  color = "azul",
}) => {

  const estilo = COLORES[color] || COLORES.azul;

  return (

    <div
      style={{
        padding: "18px",
        border: "1px solid #E2E8F0",
        borderLeft: `4px solid ${estilo.borde}`,
        borderRadius: "12px",
        background: estilo.fondo,
        minWidth: 0,
      }}
    >

      <div
        style={{
          color: estilo.texto,
          fontSize: "12px",
          fontWeight: 600,
          marginBottom: "8px",
        }}
      >
        {titulo}
      </div>

      <div
        style={{
          color: estilo.texto,
          fontSize: "25px",
          fontWeight: 750,
          overflowWrap: "anywhere",
        }}
      >
        {valor}
      </div>

    </div>

  );

};


// ==========================================================
// INDICADORES DE CADA REPORTE
// ==========================================================

const obtenerIndicadores = (tipo, filas) => {

  switch (tipo) {

    case "reservas":

      return [

        {
          titulo: "Total de reservas",
          valor: sumar(filas, "total"),
          color: "azul",
        },

        {
          titulo: "Reservadas",
          valor: sumar(filas, "reservadas"),
          color: "amarillo",
        },

        {
          titulo: "Confirmadas",
          valor: sumar(filas, "confirmadas"),
          color: "verde",
        },

        {
          titulo: "Finalizadas",
          valor: sumar(filas, "finalizadas"),
          color: "morado",
        },

        {
          titulo: "Canceladas",
          valor: sumar(filas, "canceladas"),
          color: "rojo",
        },

        {
          titulo: "Expiradas",
          valor: sumar(filas, "expiradas"),
          color: "gris",
        },

      ];


    case "ocupacion": {

      const horasOcupadas =
        sumar(filas, "horas_ocupadas");

      const horasDisponibles =
        sumar(filas, "horas_disponibles");

      const porcentaje =
        horasDisponibles > 0
          ? (horasOcupadas / horasDisponibles) * 100
          : 0;

      return [

        {
          titulo: "Canchas consultadas",
          valor: filas.length,
          color: "azul",
        },

        {
          titulo: "Horas ocupadas",
          valor: horasOcupadas.toFixed(2),
          color: "verde",
        },

        {
          titulo: "Horas disponibles",
          valor: horasDisponibles.toFixed(2),
          color: "morado",
        },

        {
          titulo: "Ocupación general",
          valor: `${porcentaje.toFixed(2)}%`,
          color: "azul",
        },

      ];

    }


    case "ingresos":

      return [

        {
          titulo: "Ingresos netos",
          valor: moneda(
            sumar(filas, "total_ingresos")
          ),
          color: "verde",
        },

        {
          titulo: "Total pendiente",
          valor: moneda(
            sumar(filas, "total_pendiente")
          ),
          color: "amarillo",
        },

        {
          titulo: "Total reembolsado",
          valor: moneda(
            sumar(filas, "total_reembolsado")
          ),
          color: "rojo",
        },

        {
          titulo: "Cantidad de pagos",
          valor: sumar(filas, "cantidad_pagos"),
          color: "azul",
        },

      ];


    case "estado_canchas":

      return [

        {
          titulo: "Total de canchas",
          valor: filas.length,
          color: "azul",
        },

        {
          titulo: "Canchas activas",
          valor: contar(filas, "activa", "si"),
          color: "verde",
        },

        {
          titulo: "Disponibles",
          valor: contar(
            filas, "estado_actual", "disponible"
          ),
          color: "verde",
        },

        {
          titulo: "En uso",
          valor: contar(
            filas, "estado_actual", "en uso"
          ),
          color: "azul",
        },

        {
          titulo: "En mantenimiento",
          valor: contar(
            filas, "estado_actual", "mantenimiento"
          ),
          color: "amarillo",
        },

        {
          titulo: "No activas",
          valor: contar(filas, "activa", "no"),
          color: "rojo",
        },

      ];


    case "control_pagos": {

      const aprobados = filas.filter(
        (f) => normalizar(f.estado_pago) === "aprobado"
      );

      const responsables = filas.filter(
        (f) =>
          ["aprobacion", "rechazo"].includes(
            normalizar(f.decision)
          ) &&
          f.responsable &&
          !["sin registro", "no aplica", "-"].includes(
            normalizar(f.responsable)
          )
      );

      return [

        {
          titulo: "Total de pagos",
          valor: filas.length,
          color: "azul",
        },

        {
          titulo: "Aprobados",
          valor: aprobados.length,
          color: "verde",
        },

        {
          titulo: "Importe aprobado",
          valor: moneda(
            sumar(aprobados, "monto")
          ),
          color: "verde",
        },

        {
          titulo: "Rechazados",
          valor: contar(
            filas, "estado_pago", "rechazado"
          ),
          color: "rojo",
        },

        {
          titulo: "Expirados",
          valor: contar(
            filas, "estado_pago", "expirado"
          ),
          color: "gris",
        },

        {
          titulo: "Pendientes",
          valor: filas.filter(
            (f) => [
              "pendiente",
              "pendiente_validacion",
              "pendiente de validacion",
            ].includes(normalizar(f.estado_pago))
          ).length,
          color: "amarillo",
        },

        {
          titulo: "Devueltos",
          valor: contar(
            filas, "estado_pago", "devuelto"
          ),
          color: "morado",
        },

        {
          titulo: "Pagos con responsable",
          valor: responsables.length,
          color: "azul",
        },

      ];

    }


    case "actividad_clientes":

      return [

        {
          titulo: "Total de clientes",
          valor: filas.length,
          color: "azul",
        },

        {
          titulo: "Cuentas activas",
          valor: contar(
            filas, "estado_cliente", "activo"
          ),
          color: "verde",
        },

        {
          titulo: "Clientes con reservas",
          valor: contar(
            filas, "actividad", "con reservas"
          ),
          color: "verde",
        },

        {
          titulo: "Clientes sin reservas",
          valor: contar(
            filas, "actividad", "sin reservas"
          ),
          color: "gris",
        },

        {
          titulo: "Total de reservas",
          valor: sumar(filas, "total_reservas"),
          color: "morado",
        },

        {
          titulo: "Ingreso neto",
          valor: moneda(
            sumar(filas, "ingreso_neto")
          ),
          color: "verde",
        },

      ];


    default:

      return [];

  }

};


const mostrarValor = (clave, valor) => {

  if (valor === null || valor === undefined) {
    return "-";
  }

  if (CAMPOS_MONETARIOS.has(clave)) {

    return (
      <strong style={{ whiteSpace: "nowrap" }}>
        {moneda(valor)}
      </strong>
    );

  }

  if (CAMPOS_ESTADO.has(clave)) {
    return <EtiquetaEstado valor={valor} />;
  }

  if (clave === "responsable") {

    return (

      <span
        style={{
          fontWeight: 600,
          color:
            normalizar(valor) === "sin registro"
              ? "#B45309"
              : "inherit",
        }}
      >
        {valor}
      </span>

    );

  }

  if (clave === "porcentaje_ocupacion") {
    return `${numero(valor).toFixed(2)}%`;
  }

  if (clave === "metodo_pago") {
    return normalizar(valor) === "qr"
      ? "QR"
      : textoEstado(valor);
  }

  return String(valor);

};


// ==========================================================
// PAGINA PRINCIPAL
// ==========================================================

const ReportesPage = () => {

  const [tipo, setTipo] = useState("reservas");

  const [fechaInicio, setFechaInicio] = useState("");
  const [fechaFin, setFechaFin] = useState("");

  const [cancha, setCancha] = useState("");
  const [cliente, setCliente] = useState("");

  const [estado, setEstado] = useState("");
  const [estadoPago, setEstadoPago] = useState("");
  const [estadoCliente, setEstadoCliente] = useState("");

  const [canchas, setCanchas] = useState([]);
  const [estados, setEstados] = useState([]);
  const [estadosPago, setEstadosPago] = useState([]);
  const [estadosCliente, setEstadosCliente] = useState([]);

  const [filas, setFilas] = useState([]);
  const [mensaje, setMensaje] = useState("");
  const [error, setError] = useState("");

  const [errorCatalogos, setErrorCatalogos] =
    useState("");

  const [cargando, setCargando] = useState(false);
  const [exportando, setExportando] = useState(false);

  const [generado, setGenerado] = useState(false);

  const [consultaGenerada, setConsultaGenerada] =
    useState(null);


  const esEstadoCanchas =
    tipo === "estado_canchas";

  const esControlPagos =
    tipo === "control_pagos";

  const esActividadClientes =
    tipo === "actividad_clientes";

  const permiteCliente =
    !esEstadoCanchas;

  const permiteEstadoReserva =
    !esEstadoCanchas && !esControlPagos;

  const ocupado =
    cargando || exportando;


  // ========================================================
  // CARGAR CATALOGOS
  // ========================================================

  useEffect(() => {

    reportesService.catalogos()

      .then((data) => {

        setEstados(data.estados || []);

        setEstadosPago(
          data.estados_pago || []
        );

        setEstadosCliente(
          data.estados_cliente || []
        );

      })

      .catch(() => {

        setErrorCatalogos(
          "No se pudieron cargar los catálogos."
        );

      });


    api.get("/canchas")

      .then((respuesta) => {

        const datos = respuesta.data;

        const lista = Array.isArray(datos)
          ? datos
          : datos?.canchas || [];

        setCanchas(
          Array.isArray(lista) ? lista : []
        );

      })

      .catch(() => {

        setErrorCatalogos(
          "No se pudo cargar la lista de canchas."
        );

      });

  }, []);


  // ========================================================
  // FILTROS
  // ========================================================

  const limpiar = () => {

    setCancha("");
    setCliente("");
    setEstado("");
    setEstadoPago("");
    setEstadoCliente("");
    setError("");

  };


  const cambiarTipo = (nuevoTipo) => {

    setTipo(nuevoTipo);

    limpiar();

    setFilas([]);
    setMensaje("");
    setError("");
    setGenerado(false);
    setConsultaGenerada(null);

    if (nuevoTipo === "estado_canchas") {

      const hoy = fechaBolivia();

      setFechaInicio(hoy);
      setFechaFin(hoy);

    }

  };


  const filtros = () => {

    const f = {};

    if (cancha) {
      f.id_cancha = Number(cancha);
    }

    if (permiteCliente && cliente) {
      f.id_cliente = Number(cliente);
    }

    if (permiteEstadoReserva && estado) {
      f.estado = estado;
    }

    if (esControlPagos && estadoPago) {
      f.estado_pago = estadoPago;
    }

    if (esActividadClientes && estadoCliente) {
      f.estado_cliente = estadoCliente;
    }

    return f;

  };


  const consultaActual = () => {

    const hoy = fechaBolivia();

    return {

      tipo,

      fechaInicio:
        esEstadoCanchas ? hoy : fechaInicio,

      fechaFin:
        esEstadoCanchas ? hoy : fechaFin,

      filtros: filtros(),

    };

  };


  // ========================================================
  // GENERAR REPORTE
  // ========================================================

  const generar = async () => {

    if (ocupado) return;

    setError("");
    setFilas([]);
    setMensaje("");
    setGenerado(false);
    setConsultaGenerada(null);

    const consulta = consultaActual();


    if (
      !consulta.fechaInicio ||
      !consulta.fechaFin
    ) {

      setError(
        "Debe indicar fecha inicio y fecha fin."
      );

      return;

    }


    if (
      consulta.fechaInicio >
      consulta.fechaFin
    ) {

      setError(
        "La fecha de inicio no puede ser mayor que la fecha fin."
      );

      return;

    }


    if (
      permiteCliente &&
      cliente &&
      !esNumeroValido(cliente, {
        entero: true,
        min: 1,
      })
    ) {

      setError(
        "El ID del cliente debe ser un número entero válido."
      );

      return;

    }


    setCargando(true);

    try {

      const data = await reportesService.obtener(

        consulta.tipo,
        consulta.fechaInicio,
        consulta.fechaFin,
        consulta.filtros

      );

      setFilas(
        Array.isArray(data.filas)
          ? data.filas
          : []
      );

      setMensaje(data.mensaje || "");

      setConsultaGenerada(consulta);

      setGenerado(true);

    } catch (e) {

      setError(

        e.response?.data?.error ||
        e.response?.data?.mensaje ||
        "No se pudo generar el reporte."

      );

    } finally {

      setCargando(false);

    }

  };


  const consultaVigente =

    consultaGenerada !== null &&

    JSON.stringify(consultaGenerada) ===
      JSON.stringify(consultaActual());


  // ========================================================
  // EXPORTACIONES
  // ========================================================

  const exportar = async (formato) => {

    if (
      !consultaVigente ||
      ocupado ||
      !filas.length
    ) return;

    setError("");
    setExportando(true);

    try {

      const c = consultaGenerada;

      await reportesService.descargar(

        c.tipo,
        c.fechaInicio,
        c.fechaFin,
        formato,
        c.filtros

      );

    } catch (e) {

      let detalle = e.response?.data;

      if (detalle instanceof Blob) {

        try {

          detalle = JSON.parse(
            await detalle.text()
          );

        } catch {

          detalle = null;

        }

      }

      setError(

        detalle?.error ||
        detalle?.mensaje ||
        "No se pudo exportar el reporte."

      );

    } finally {

      setExportando(false);

    }

  };


  const encabezados =
    obtenerColumnas(tipo, filas);

  const indicadores =
    obtenerIndicadores(tipo, filas);

  const hayFiltros =
    Object.keys(filtros()).length > 0;


  const selectEstado = (
    titulo,
    valor,
    cambiar,
    opciones
  ) => (

    <div className="form-group">

      <label>{titulo}</label>

      <select
        value={valor}
        disabled={ocupado}
        onChange={(e) =>
          cambiar(e.target.value)
        }
      >

        <option value="">Todos</option>

        {opciones.map((s) => (

          <option
            key={s.valor}
            value={s.valor}
          >
            {s.etiqueta}
          </option>

        ))}

      </select>

    </div>

  );


  // ========================================================
  // INTERFAZ
  // ========================================================

  return (

    <AppLayout

      title="Gestión de Reportes"

      subtitle="Análisis de reservas, ocupación, ingresos, canchas, pagos y clientes"

    >

      <div className="grid mid">

        {/* FILTROS */}

        <div className="panel">

          <div className="panel-head">

            <h3>Filtros del reporte</h3>

            {hayFiltros && (

              <button

                className="btn-secondary btn-sm"

                onClick={limpiar}

                disabled={ocupado}

              >
                Limpiar filtros
              </button>

            )}

          </div>


          <div className="form-group">

            <label>Tipo de informe</label>

            <select

              value={tipo}

              disabled={ocupado}

              onChange={(e) =>
                cambiarTipo(e.target.value)
              }

            >

              {TIPOS.map((t) => (

                <option
                  key={t.value}
                  value={t.value}
                >
                  {t.label}
                </option>

              ))}

            </select>

          </div>


          {esEstadoCanchas ? (

            <div className="form-group">

              <label>
                Fecha de consulta actual
              </label>

              <input
                type="date"
                value={fechaBolivia()}
                disabled
              />

              <span className="hint">
                Hora actual de Bolivia.
              </span>

            </div>

          ) : (

            <div className="form-row">

              <div className="form-group">

                <label>Fecha inicio</label>

                <input
                  type="date"
                  value={fechaInicio}
                  max={fechaFin || undefined}
                  disabled={ocupado}
                  onChange={(e) =>
                    setFechaInicio(e.target.value)
                  }
                />

              </div>


              <div className="form-group">

                <label>Fecha fin</label>

                <input
                  type="date"
                  value={fechaFin}
                  min={fechaInicio || undefined}
                  disabled={ocupado}
                  onChange={(e) =>
                    setFechaFin(e.target.value)
                  }
                />

              </div>

            </div>

          )}


          <div className="form-row">

            <div className="form-group">

              <label>Cancha</label>

              <select
                value={cancha}
                disabled={ocupado}
                onChange={(e) =>
                  setCancha(e.target.value)
                }
              >

                <option value="">
                  Todas
                </option>

                {canchas.map((c) => (

                  <option
                    key={c.id_cancha}
                    value={c.id_cancha}
                  >
                    {c.nombre_cancha}
                  </option>

                ))}

              </select>

            </div>


            {permiteCliente && (

              <div className="form-group">

                <label>ID de cliente</label>

                <input
                  type="number"
                  min="1"
                  step="1"
                  value={cliente}
                  disabled={ocupado}
                  placeholder="Todos"
                  onChange={(e) =>
                    setCliente(e.target.value)
                  }
                />

              </div>

            )}

          </div>


          {permiteEstadoReserva &&

            selectEstado(
              "Estado de la reserva",
              estado,
              setEstado,
              estados
            )

          }


          {esControlPagos &&

            selectEstado(
              "Estado del pago",
              estadoPago,
              setEstadoPago,
              estadosPago
            )

          }


          {esActividadClientes &&

            selectEstado(
              "Estado de la cuenta",
              estadoCliente,
              setEstadoCliente,
              estadosCliente
            )

          }


          <button

            className="btn-primary"

            onClick={generar}

            disabled={ocupado}

            style={{ width: "100%" }}

          >

            {cargando
              ? "Generando..."
              : "Generar reporte"}

          </button>


          {errorCatalogos && (

            <div className="mensaje error">
              {errorCatalogos}
            </div>

          )}


          {error && (

            <div className="mensaje error">
              {error}
            </div>

          )}

        </div>


        {/* INFORMACION */}

        <div className="panel">

          <div className="panel-head">
            <h3>Información del reporte</h3>
          </div>


          <div
            style={{
              borderLeft: "4px solid #0F766E",
              background: "#F0FDFA",
              color: "#134E4A",
              padding: "16px",
              borderRadius: "8px",
              marginBottom: "16px",
              lineHeight: 1.7,
            }}
          >

            <h4 style={{ marginTop: 0 }}>

              {TIPOS.find(
                (t) => t.value === tipo
              )?.label}

            </h4>

            <p>{DESCRIPCIONES[tipo]}</p>


            {esEstadoCanchas && (

              <p>

                El estado en uso se calcula según
                las reservas confirmadas dentro del
                horario de consulta. No representa
                una verificación física.

              </p>

            )}


            {esControlPagos && (

              <>

                <p>
                  Los pagos sin validador identificado
                  aparecen como "Sin registro".
                </p>

                <p>
                  En pagos devueltos, el responsable
                  corresponde a la aprobación original.
                </p>

              </>

            )}


            {esActividadClientes && (

              <p>

                Incluye clientes sin reservas
                en el periodo seleccionado o sin
                coincidencias con los filtros aplicados.

              </p>

            )}

          </div>


          <p>

            Exportaciones disponibles en
            PDF y Excel. Las generaciones con
            resultados quedan registradas.

          </p>


          <span className="hint">

            Disponible para administradores.

          </span>

        </div>

      </div>


      {/* CONSULTA DESACTUALIZADA */}

      {generado && !consultaVigente && (

        <div className="estado-vacio">

          Los filtros cambiaron.
          Genera nuevamente el reporte.

        </div>

      )}


      {/* SIN DATOS */}

      {generado &&
        consultaVigente &&
        filas.length === 0 && (

          <div className="estado-vacio">

            Sin datos para los filtros seleccionados.

          </div>

        )}


      {/* RESULTADOS */}

      {consultaVigente && filas.length > 0 && (

        <>

          {/* TARJETAS DE INDICADORES */}

          <div
            className="panel"
            style={{ marginTop: "20px" }}
          >

            <div className="panel-head">

              <h3>
                Resumen de indicadores
              </h3>

            </div>


            <div
              style={{
                display: "grid",
                gridTemplateColumns:
                  "repeat(auto-fit, minmax(175px, 1fr))",
                gap: "12px",
              }}
            >

              {indicadores.map((indicador) => (

                <TarjetaIndicador

                  key={indicador.titulo}

                  titulo={indicador.titulo}

                  valor={indicador.valor}

                  color={indicador.color}

                />

              ))}

            </div>

          </div>


          {/* TABLA */}

          <div

            className="panel"

            style={{ marginTop: "20px" }}

          >

            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
                gap: "12px",
                marginBottom: "15px",
              }}
            >

              <div>

                <h3 style={{ margin: 0 }}>

                  Resultado ({filas.length} registros)

                </h3>

                <span className="hint">

                  {consultaGenerada.fechaInicio}

                  {" a "}

                  {consultaGenerada.fechaFin}

                  {" · "}

                  {mensaje}

                </span>

              </div>


              <div className="acciones">

                <button

                  className="btn-danger btn-sm"

                  onClick={() => exportar("pdf")}

                  disabled={ocupado}

                >
                  Exportar PDF
                </button>


                <button

                  className="btn-success btn-sm"

                  onClick={() => exportar("excel")}

                  disabled={ocupado}

                >
                  Exportar Excel
                </button>

              </div>

            </div>


            {exportando && (

              <p className="hint">
                Preparando documento...
              </p>

            )}


            <p className="hint">

              La exportación vuelve a consultar los datos
              disponibles con los mismos filtros.

            </p>


            <div
              style={{
                overflow: "auto",
                maxHeight: "620px",
                border: "1px solid #E2E8F0",
                borderRadius: "10px",
              }}
            >

              <table
                style={{
                  width: "100%",
                  borderCollapse: "separate",
                  borderSpacing: 0,
                  whiteSpace: "nowrap",
                }}
              >

                <thead>

                  <tr>

                    {encabezados.map((clave) => (

                      <th

                        key={clave}

                        style={{
                          position: "sticky",
                          top: 0,
                          zIndex: 2,
                          background: "#E7EFEB",
                          color: "#334155",
                          padding: "14px 12px",
                          textAlign: "left",
                        }}

                      >

                        {etiquetaColumna(clave)}

                      </th>

                    ))}

                  </tr>

                </thead>


                <tbody>

                  {filas.map((fila, indice) => (

                    <tr key={indice}>

                      {encabezados.map((clave) => (

                        <td

                          key={clave}

                          style={{
                            padding: "13px 12px",

                            whiteSpace:
                              clave === "motivo_rechazo"
                                ? "normal"
                                : "nowrap",

                            minWidth:
                              clave === "motivo_rechazo"
                                ? "220px"
                                : undefined,

                            maxWidth:
                              clave === "motivo_rechazo"
                                ? "300px"
                                : undefined,

                            overflowWrap:
                              clave === "motivo_rechazo"
                                ? "anywhere"
                                : undefined,
                          }}

                        >

                          {mostrarValor(
                            clave,
                            fila[clave]
                          )}

                        </td>

                      ))}

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

          </div>

        </>

      )}

    </AppLayout>

  );

};


export default ReportesPage;