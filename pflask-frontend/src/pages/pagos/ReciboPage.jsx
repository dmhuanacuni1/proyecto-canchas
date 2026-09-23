import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { pagosService } from '../../services/pagosService';
import { styles, COLORS } from '../../styles/theme';

export default function ReciboPage() {
  const { id } = useParams();
  const [recibo, setRecibo] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    pagosService.obtenerRecibo(id)
      .then((data) => setRecibo(data.recibo))
      .catch((err) => setError(err.response?.data?.error || 'Error al cargar recibo'));
  }, [id]);

  if (error) return <div style={styles.page}><div style={styles.alertError}>{error}</div></div>;
  if (!recibo) return <div style={styles.page}>Cargando...</div>;

  const row = (label, value) => (
    <tr>
      <td style={{ padding: '8px 0', fontWeight: 600, color: COLORS.textSecondary, width: '40%' }}>{label}</td>
      <td style={{ padding: '8px 0' }}>{value}</td>
    </tr>
  );

  return (
    <div style={styles.page}>
      <div style={{ maxWidth: '600px', margin: '0 auto' }}>
        <Link to="/pagos" style={{ color: COLORS.primary, fontSize: '14px' }}>Volver</Link>
        <h1 style={{ ...styles.title, marginTop: '16px' }}>Recibo de Pago #{recibo.id_pago}</h1>

        <div style={{ ...styles.card, marginTop: '20px' }}>
          <h2 style={{ margin: '0 0 20px 0', color: COLORS.primary, fontSize: '18px' }}>
            COMPROBANTE DE PAGO
          </h2>

          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
            <tbody>
              {row('ID Pago:', `#${recibo.id_pago}`)}
              {row('Reserva:', `#${recibo.id_reserva}`)}
              {row('Monto:', 'Bs. ' + recibo.monto)}
              {row('Metodo:', recibo.metodo_pago)}
              {row('Fecha de pago:', new Date(recibo.fecha_pago).toLocaleString())}
              {row('Turno:', recibo.turno_laboral || '-')}
              {row('Fecha de emision:', new Date(recibo.fecha_emision).toLocaleString())}
            </tbody>
          </table>

          <button onClick={() => window.print()} style={{ ...styles.btnPrimary, marginTop: '20px', width: '100%' }}>
            Imprimir / Guardar PDF
          </button>
        </div>
      </div>
    </div>
  );
}
