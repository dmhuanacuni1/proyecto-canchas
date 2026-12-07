import axios from 'axios';

// En producción las peticiones van al mismo dominio: Vercel enruta /api al
// servicio de Flask. En local se usa el backend de desarrollo.
const axiosClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '' : 'http://localhost:5000'),
  headers: { 'Content-Type': 'application/json' }
});

// Interceptor para inyectar el token de seguridad en cada petición hacia el backend
axiosClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token') || sessionStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

export default axiosClient;