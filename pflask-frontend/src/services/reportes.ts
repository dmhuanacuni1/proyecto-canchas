import api from './api';

export type TipoReporte = 'reservas' | 'ocupacion' | 'ingresos';

export interface ReporteResponse {
  tipo: string;
  fecha_inicio: string;
  fecha_fin: string;
  total_registros: number;
  filas: Record<string, string | number>[];
}

export const reportesService = {
  async obtener(
    tipo: TipoReporte,
    fechaInicio: string,
    fechaFin: string
  ): Promise<ReporteResponse> {
    const { data } = await api.get(`/reportes/${tipo}`, {
      params: { fecha_inicio: fechaInicio, fecha_fin: fechaFin },
    });
    return data;
  },

  urlExportar(
    tipo: TipoReporte,
    fechaInicio: string,
    fechaFin: string,
    formato: 'pdf' | 'excel'
  ): string {
    return `http://127.0.0.1:5000/api/reportes/${tipo}/exportar?fecha_inicio=${fechaInicio}&fecha_fin=${fechaFin}&formato=${formato}`;
  },
};