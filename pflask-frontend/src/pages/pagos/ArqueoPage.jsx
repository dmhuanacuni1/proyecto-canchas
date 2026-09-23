import { useState } from 'react';
import { pagosService } from '../../services/pagosService';
import { styles, COLORS } from '../../styles/theme';

export default function ArqueoPage() {
  const [form, setForm] = useState({ id_empleado: '', turno_laboral: '', monto_fisico: '' });
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await pagosService.realizarArqueo({
        id_empleado: Number(form.id_empleado),
        turno_laboral: form.turno_laboral,
        monto_fisico: Number(form.monto_fisico),
      });
      setResultado(res);
    } catch (err) {
      setError(err.response?.data?.error || 'Error al registrar arqueo');
    }
  };

  const row = (label, value) => (
    <tr>
      <td style={{ padding: '6px 0', fontWeight: 600, color: COLORS.textSecondary }}>{label}</td>
      <td style={{ padding: '6px 0' }}>{value}</td>
    </tr>
  );

  return (
    <div style={styles.page}>
      <div style={{ maxWidth: '700px', margin: '0 auto' }}>
        <h1 style={styles.title}>Arqueo y Cierre de Caja</h1>
        <p style={{ color: COLORS.textSecondary, marginTop: '4px', marginBottom: '24px' }}>
          Consolida los cobros del turno discriminando efectivo de digital.
        </p>

        {error && <div style={styles.alertError}>{error}</div>}

        <div style={styles.card}>
          <form onSubmit={handleSubmit}>
            <div style={{ marginBottom: '16px' }}>
              <label style={styles.label}>ID Empleado *</label>
              <input type="number" value={form.id_empleado}
                onChange={(e) => setForm({ ...form, id_empleado: e.target.value })}
                required style={styles.input} />
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={styles.label}>Turno laboral *</label>
              <input type="text" value={form.turno_laboral}
                onChange={(e) => setForm({ ...form, turno_laboral: e.target.value })}
                placeholder="manana / tarde / noche" required style={styles.input} />
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={styles.label}>Monto fisico contado (Bs.) *</label>
              <input type="number" step="0.01" value={form.monto_fisico}
                onChange={(e) => setForm({ ...form, monto_fisico: e.target.value })}
                required style={styles.input} />
            </div>

            <button type="submit" style={styles.btnPrimary}>Realizar Arqueo</button>
          </form>
        </div>

        {resultado && (
          <div style={{ ...styles.card, marginTop: '20px', background: '#F0F9FF', borderColor: '#BAE6FD' }}>
            <h2 style={{ marginTop: 0, fontSize: '18px' }}>Resultado del Arqueo</h2>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <tbody>
                {row('Turno:', resultado.desglose.turno_laboral)}
                {row('Pagos en el turno:', resultado.desglose.cantidad_pagos)}
                {row('Total efectivo:', 'Bs. ' + resultado.desglose.total_efectivo)}
                {row('Total digital:', 'Bs. ' + resultado.desglose.total_digital)}
                {row('Monto esperado:', 'Bs. ' + resultado.desglose.monto_esperado)}
                {row('Monto fisico:', 'Bs. ' + resultado.arqueo.monto_fisico)}
                <tr style={{ fontWeight: 'bold', color: resultado.arqueo.diferencia === 0 ? 'green' : 'red' }}>
                  <td style={{ padding: '6px 0' }}>Diferencia:</td>
                  <td style={{ padding: '6px 0' }}>Bs. {resultado.arqueo.diferencia}</td>
                </tr>
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
