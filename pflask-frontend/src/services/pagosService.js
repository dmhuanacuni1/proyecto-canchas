import axiosClient from '../api/axiosClient';

export const pagosService = {
  registrarPago: async (datos) => {
    const response = await axiosClient.post('/api/pagos', datos);
    return response.data;
  },

  subirComprobante: async (idPago, archivo, numeroComprobante) => {
    const formData = new FormData();
    formData.append('archivo', archivo);
    if (numeroComprobante) formData.append('numero_comprobante', numeroComprobante);
    const response = await axiosClient.post(
      `/api/pagos/${idPago}/comprobantes`,
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return response.data;
  },

  listarComprobantes: async (idPago) => {
    const response = await axiosClient.get(`/api/pagos/${idPago}/comprobantes`);
    return response.data;
  },

  auditarComprobante: async (idComprobante, { resultado, idAdministrador, observaciones }) => {
    const response = await axiosClient.put(
      `/api/comprobantes/${idComprobante}/auditar`,
      { resultado, id_administrador: idAdministrador, observaciones }
    );
    return response.data;
  },

  obtenerRecibo: async (idPago) => {
    const response = await axiosClient.get(`/api/pagos/${idPago}/recibo`);
    return response.data;
  },

  listarPagos: async (filtros = {}) => {
    const params = new URLSearchParams();
    Object.entries(filtros).forEach(([k, v]) => { if (v) params.append(k, v); });
    const response = await axiosClient.get(`/api/pagos?${params.toString()}`);
    return response.data;
  },

  obtenerPago: async (idPago) => {
    const response = await axiosClient.get(`/api/pagos/${idPago}`);
    return response.data;
  },

  realizarArqueo: async (datos) => {
    const response = await axiosClient.post('/api/arqueos', datos);
    return response.data;
  },

  listarArqueos: async () => {
    const response = await axiosClient.get('/api/arqueos');
    return response.data;
  },

  expirarPagos: async () => {
    const response = await axiosClient.post('/api/pagos/expirar');
    return response.data;
  },

  listarMetodosPago: async () => {
    const response = await axiosClient.get('/api/metodos-pago');
    return response.data;
  },
};
