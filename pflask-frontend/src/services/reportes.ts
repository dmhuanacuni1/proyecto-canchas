
import { api } from "./api";

export interface FiltrosReporte {
  id_cancha?: number | string;
  id_cliente?: number | string;
  estado?: string;
  estado_pago?: string;
  estado_cliente?: string;
}

export interface OpcionEstado {
  valor: string;
  etiqueta: string;
}

export interface CatalogosReporte {
  tipos: string[];
  estados: OpcionEstado[];
  estados_pago: OpcionEstado[];
  estados_cliente: OpcionEstado[];
}

export const reportesService = {

  obtener: async (
    tipo: string,
    fechaInicio: string,
    fechaFin: string,
    filtros: FiltrosReporte = {}
  ) => {
    const { data } = await api.get(
      `/reportes/datos/${tipo}`,
      {
        params: {
          fecha_inicio: fechaInicio,
          fecha_fin: fechaFin,
          ...filtros,
        },
      }
    );

    return data;
  },

  catalogos: async (): Promise<CatalogosReporte> => {
    const { data } = await api.get("/reportes/tipos");
    return data;
  },

  listar: async () => {
    const { data } = await api.get("/reportes");
    return data;
  },

  eliminar: async (id: number) => {
    const { data } = await api.delete(`/reportes/${id}`);
    return data;
  },

  urlExportar: (
    tipo: string,
    fechaInicio: string,
    fechaFin: string,
    formato: "pdf" | "excel",
    filtros: FiltrosReporte = {}
  ) => {

    const params = new URLSearchParams({
      fecha_inicio: fechaInicio,
      fecha_fin: fechaFin,
      formato,
    });

    Object.entries(filtros).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") {
        params.append(k, String(v));
      }
    });

    return `/api/reportes/exportar/${tipo}?${params.toString()}`;
  },

  descargar: async (
    tipo: string,
    fechaInicio: string,
    fechaFin: string,
    formato: "pdf" | "excel",
    filtros: FiltrosReporte = {}
  ) => {

    const { data } = await api.get(
      `/reportes/exportar/${tipo}`,
      {
        params: {
          fecha_inicio: fechaInicio,
          fecha_fin: fechaFin,
          formato,
          ...filtros,
        },
        responseType: "blob",
      }
    );

    const tipoMime =
      formato === "excel"
        ? "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        : "application/pdf";

    const extension =
      formato === "excel" ? "xlsx" : "pdf";

    const blob = new Blob([data], {
      type: tipoMime,
    });

    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");

    a.href = url;

    a.download =
      `reporte-${tipo}-${fechaInicio}-${fechaFin}.${extension}`;

    document.body.appendChild(a);
    a.click();
    a.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  },

};
