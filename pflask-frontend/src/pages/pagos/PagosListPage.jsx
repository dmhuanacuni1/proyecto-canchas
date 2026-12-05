import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { pagosService } from '../../services/pagosService';
import PagoCard from '../../components/pagos/PagoCard';
import { styles, COLORS } from '../../styles/theme';

export default function PagosListPage() {
  const [pagos, setPagos] = useState([]);
  const [metodos, setMetodos] = useState([]);
  const [filtros, setFiltros] = useState({ estado_pago: '', id_metodo: '' });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    pagosService.listarMetodosPago().then(setMetodos).catch(() => {});
    cargarPagos();
    // eslint-disable-next-line
  }, []);

  const cargarPagos = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await pagosService.listarPagos(filtros);
      setPagos(data);
    } catch (err) {
      setError(err.response?.data?.error || 'Error al cargar pagos');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <div>
          <h1 style={styles.title}>Historial de Pagos</h1>
          <p style={{ color: COLORS.textSecondary, marginTop: '4px' }}>
            Consulta y filtra todas las transacciones del sistema.
          </p>
        </div>
        <Link to="/pagos/nuevo" style={styles.btnPrimary}>+ Registrar Pago</Link>
      </div>

      <div style={{ display: 'flex', gap: '12px', marginBottom: '20px', flexWrap: 'wrap' }}>
        <select value={filtros.estado_pago}
          onChange={(e) => setFiltros({ ...filtros, estado_pago: e.target.value })}
          style={{ ...styles.input, width: '220px' }}>
          <option value="">Todos los estados</option>
          <option value="pendiente">Pendiente</option>
          <option value="pendiente_validacion">Pendiente Validacion</option>
          <option value="aprobado">Aprobado</option>
          <option value="rechazado">Rechazado</option>
          <option value="expirado">Expirado</option>
          <option value="reembolsado">Reembolsado</option>
        </select>

        <select value={filtros.id_metodo}
          onChange={(e) => setFiltros({ ...filtros, id_metodo: e.target.value })}
          style={{ ...styles.input, width: '220px' }}>
          <option value="">Todos los metodos</option>
          {metodos.map((m) => <option key={m.id_metodo} value={m.id_metodo}>{m.nombre}</option>)}
        </select>

        <button onClick={cargarPagos} style={styles.btnPrimary}>Buscar</button>
      </div>

      {error && <div style={styles.alertError}>{error}</div>}
      {loading && <p>Cargando...</p>}
      {!loading && pagos.length === 0 && <p>No hay pagos registrados.</p>}

      {pagos.map((p) => <PagoCard key={p.id_pago} pago={p} />)}
    </div>
  );
}
