import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { reportesService } from '../services/reportes';
import '../App.css';

const ReportesPage = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [tipo, setTipo] = useState('reservas');
  const [fechaInicio, setFechaInicio] = useState('');
  const [fechaFin, setFechaFin] = useState('');
  const [filas, setFilas] = useState([]);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  const [generado, setGenerado] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const nombreUsuario =
    user?.nombre_completo ||
    `${user?.nombre || ''} ${user?.apellido || ''}`.trim() ||
    user?.username ||
    'Usuario';

  const rolUsuario = user?.rol || user?.role || '';

  const generar = async () => {
    setError('');
    setFilas([]);
    setGenerado(false);

    if (!fechaInicio || !fechaFin) {
      setError('Debe indicar fecha inicio y fecha fin.');
      return;
    }

    setCargando(true);
    try {
      const data = await reportesService.obtener(tipo, fechaInicio, fechaFin);
      setFilas(data.filas);
      setGenerado(true);
    } catch (e) {
      setError(
        e.response?.data?.error ||
          'No se pudo generar el reporte. Verifica que el backend esté encendido.'
      );
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-top">
          <h1>📊 Gestión de Reportes</h1>
          <div className="user-info">
            <div className="user-details">
              <span className="user-name">👤 {nombreUsuario}</span>
              <span className={`rol-badge rol-${rolUsuario}`}>{rolUsuario}</span>
            </div>
            <button className="btn-secondary btn-sm" onClick={handleLogout}>
              Cerrar sesión
            </button>
          </div>
        </div>
      </header>

      <h2 className="section-title">Filtros del Reporte</h2>
      <div className="form-card">
        <div className="form-group">
          <label>Tipo de informe</label>
          <select value={tipo} onChange={(e) => setTipo(e.target.value)}>
            <option value="reservas">📋 Reservas por cancha</option>
            <option value="ocupacion">📈 Ocupación por cancha</option>
            <option value="ingresos">💰 Ingresos por cancha</option>
          </select>
        </div>

        <div className="form-group">
          <label>Fecha inicio</label>
          <input
            type="date"
            value={fechaInicio}
            onChange={(e) => setFechaInicio(e.target.value)}
          />
        </div>

        <div className="form-group">
          <label>Fecha fin</label>
          <input
            type="date"
            value={fechaFin}
            onChange={(e) => setFechaFin(e.target.value)}
          />
        </div>

        <button
          className="btn-primary"
          onClick={generar}
          disabled={cargando}
          style={{ width: '100%' }}
        >
          {cargando ? 'Generando...' : '🔍 Generar reporte'}
        </button>

        {error && <div className="mensaje error">{error}</div>}
      </div>

      <hr className="divider" />

      {generado && filas.length === 0 && (
        <div className="estado-vacio">
          📭 No se encontraron datos en el rango seleccionado.
        </div>
      )}

      {filas.length > 0 && (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px', marginBottom: '15px' }}>
            <h2 className="section-title" style={{ marginBottom: 0 }}>
              Resultado ({filas.length} registros)
            </h2>
            <div style={{ display: 'flex', gap: '10px' }}>
              <a
                href={reportesService.urlExportar(tipo, fechaInicio, fechaFin, 'pdf')}
                target="_blank"
                rel="noreferrer"
                className="btn-danger btn-sm"
                style={{ textDecoration: 'none', display: 'inline-block' }}
              >
                📄 Exportar PDF
              </a>
              <a
                href={reportesService.urlExportar(tipo, fechaInicio, fechaFin, 'excel')}
                target="_blank"
                rel="noreferrer"
                className="btn-success btn-sm"
                style={{ textDecoration: 'none', display: 'inline-block' }}
              >
                📊 Exportar Excel
              </a>
            </div>
          </div>

          <div className="tabla-wrapper">
            <table>
              <thead>
                <tr>
                  {Object.keys(filas[0]).map((k) => (
                    <th key={k}>{k.replace(/_/g, ' ')}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filas.map((fila, i) => (
                  <tr key={i}>
                    {Object.values(fila).map((v, j) => (
                      <td key={j}>{String(v)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
};

export default ReportesPage;