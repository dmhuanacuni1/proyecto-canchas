import { Link } from 'react-router-dom';
import EstadoBadge from './EstadoBadge';

export default function PagoCard({ pago }) {
  return (
    <div
      style={{
        border: '1px solid #e5e7eb',
        borderRadius: '10px',
        padding: '16px',
        marginBottom: '12px',
        background: '#fff',
        boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <strong>Pago #{pago.id_pago}</strong>
          <span style={{ color: '#6b7280', marginLeft: '8px' }}>
            Reserva #{pago.id_reserva}
          </span>
        </div>
        <EstadoBadge estado={pago.estado_pago} />
      </div>

      <div style={{ marginTop: '8px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px', fontSize: '14px' }}>
        <div><strong>Monto:</strong> Bs. {pago.monto}</div>
        <div><strong>Metodo:</strong> {pago.metodo?.nombre || '-'}</div>
        <div><strong>Fecha:</strong> {new Date(pago.fecha_pago).toLocaleString()}</div>
        <div><strong>Turno:</strong> {pago.turno_laboral || '-'}</div>
      </div>

      <div style={{ marginTop: '12px', display: 'flex', gap: '8px' }}>
        <Link to={`/pagos/${pago.id_pago}/recibo`} style={linkBtn}>
          Ver detalle
        </Link>
      </div>
    </div>
  );
}

const linkBtn = {
  padding: '6px 12px',
  background: '#3b82f6',
  color: '#fff',
  borderRadius: '6px',
  textDecoration: 'none',
  fontSize: '13px',
};
