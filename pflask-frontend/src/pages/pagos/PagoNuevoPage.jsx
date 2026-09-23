import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { pagosService } from '../../services/pagosService';
import MetodoPagoSelect from '../../components/pagos/MetodoPagoSelect';
import { styles, COLORS } from '../../styles/theme';

export default function PagoNuevoPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    id_reserva: '', id_metodo: '', monto: '', id_empleado: '', turno_laboral: '',
  });
  const [archivo, setArchivo] = useState(null);
  const [numeroComprobante, setNumeroComprobante] = useState('');
  const [error, setError] = useState(null);
  const [exito, setExito] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null); setExito(null); setLoading(true);
    try {
      const payload = {
        id_reserva: Number(form.id_reserva),
        id_metodo: Number(form.id_metodo),
        monto: Number(form.monto),
      };
      if (form.id_empleado)   payload.id_empleado = Number(form.id_empleado);
      if (form.turno_laboral) payload.turno_laboral = form.turno_laboral;

      const res = await pagosService.registrarPago(payload);
      const idPago = res.pago.id_pago;

      if (archivo) {
        await pagosService.subirComprobante(idPago, archivo, numeroComprobante);
      }
      setExito(`Pago #${idPago} registrado correctamente.`);
      setTimeout(() => navigate('/pagos'), 1500);
    } catch (err) {
      setError(err.response?.data?.error || 'Error al registrar el pago');
    } finally {
      setLoading(false);
    }
  };

  const field = { marginBottom: '16px' };

  return (
    <div style={styles.page}>
      <div style={{ maxWidth: '640px', margin: '0 auto' }}>
        <h1 style={styles.title}>Registrar Pago</h1>
        <p style={{ color: COLORS.textSecondary, marginTop: '4px', marginBottom: '24px' }}>
          Registra un pago asociado a una reserva existente.
        </p>

        {error && <div style={styles.alertError}>{error}</div>}
        {exito && <div style={styles.alertSuccess}>{exito}</div>}

        <div style={styles.card}>
          <form onSubmit={handleSubmit}>
            <div style={field}>
              <label style={styles.label}>ID Reserva *</label>
              <input type="number" value={form.id_reserva}
                onChange={(e) => setForm({ ...form, id_reserva: e.target.value })}
                required style={styles.input} />
            </div>

            <div style={field}>
              <label style={styles.label}>Metodo de pago *</label>
              <MetodoPagoSelect value={form.id_metodo}
                onChange={(v) => setForm({ ...form, id_metodo: v })} required />
            </div>

            <div style={field}>
              <label style={styles.label}>Monto (Bs.) *</label>
              <input type="number" step="0.01" value={form.monto}
                onChange={(e) => setForm({ ...form, monto: e.target.value })}
                required style={styles.input} />
            </div>

            <fieldset style={{ border: '1px dashed #ccc', padding: '16px', borderRadius: '8px', marginBottom: '16px' }}>
              <legend style={{ fontWeight: 600, fontSize: '13px' }}>Solo para EFECTIVO</legend>
              <div style={field}>
                <label style={styles.label}>ID Empleado</label>
                <input type="number" value={form.id_empleado}
                  onChange={(e) => setForm({ ...form, id_empleado: e.target.value })}
                  style={styles.input} />
              </div>
              <div>
                <label style={styles.label}>Turno laboral</label>
                <input type="text" value={form.turno_laboral}
                  onChange={(e) => setForm({ ...form, turno_laboral: e.target.value })}
                  placeholder="manana / tarde / noche" style={styles.input} />
              </div>
            </fieldset>

            <fieldset style={{ border: '1px dashed #ccc', padding: '16px', borderRadius: '8px', marginBottom: '24px' }}>
              <legend style={{ fontWeight: 600, fontSize: '13px' }}>Comprobante (QR/Transferencia)</legend>
              <div style={field}>
                <label style={styles.label}>N Comprobante</label>
                <input type="text" value={numeroComprobante}
                  onChange={(e) => setNumeroComprobante(e.target.value)}
                  style={styles.input} />
              </div>
              <div>
                <label style={styles.label}>Archivo (JPG/PNG/PDF, max 5MB)</label>
                <input type="file" accept=".jpg,.jpeg,.png,.pdf"
                  onChange={(e) => setArchivo(e.target.files[0])} />
              </div>
            </fieldset>

            <button type="submit" disabled={loading} style={styles.btnPrimary}>
              {loading ? 'Registrando...' : 'Registrar Pago'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
