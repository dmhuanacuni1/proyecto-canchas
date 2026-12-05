import { useState } from 'react';
import { pagosService } from '../../services/pagosService';
import { styles, COLORS } from '../../styles/theme';

export default function ComprobantesAuditarPage() {
  const [idPago, setIdPago] = useState('');
  const [comprobantes, setComprobantes] = useState([]);
  const [idComprobante, setIdComprobante] = useState('');
  const [resultado, setResultado] = useState('aprobado');
  const [observaciones, setObservaciones] = useState('');
  const [idAdmin, setIdAdmin] = useState('1');
  const [msg, setMsg] = useState(null);

  const buscar = async () => {
    try {
      const data = await pagosService.listarComprobantes(idPago);
      setComprobantes(data);
    } catch {
      alert('Error al cargar comprobantes');
    }
  };

  const auditar = async (e) => {
    e.preventDefault();
    try {
      await pagosService.auditarComprobante(idComprobante, {
        resultado, idAdministrador: Number(idAdmin), observaciones,
      });
      setMsg(`Comprobante ${resultado} correctamente.`);
      setObservaciones('');
      if (idPago) buscar();
    } catch {
      setMsg('Error al auditar.');
    }
  };

  return (
    <div style={styles.page}>
      <div style={{ maxWidth: '760px', margin: '0 auto' }}>
        <h1 style={styles.title}>Auditar Comprobantes</h1>
        <p style={{ color: COLORS.textSecondary, marginTop: '4px', marginBottom: '24px' }}>
          Revisa los comprobantes digitales y aprueba o rechaza la transaccion.
        </p>

        <div style={styles.card}>
          <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
            <input type="number" placeholder="ID del pago" value={idPago}
              onChange={(e) => setIdPago(e.target.value)} style={styles.input} />
            <button onClick={buscar} style={styles.btnPrimary}>Buscar</button>
          </div>

          {comprobantes.length > 0 && (
            <div style={{ marginBottom: '20px' }}>
              <h3 style={{ fontSize: '15px' }}>Comprobantes encontrados</h3>
              {comprobantes.map((c) => (
                <div key={c.id_comprobante} style={{
                  border: `1px solid ${COLORS.border}`,
                  borderRadius: '8px', padding: '12px', marginBottom: '8px',
                }}>
                  <strong>#{c.id_comprobante}</strong> - {c.tipo_archivo} - {c.archivo}
                  <br /><small style={{ color: COLORS.textSecondary }}>
                    Estado: {c.estado} - N {c.numero_comprobante || '-'}
                  </small>
                </div>
              ))}
            </div>
          )}

          {msg && <div style={styles.alertInfo}>{msg}</div>}
        </div>

        <div style={{ ...styles.card, marginTop: '20px' }}>
          <h3 style={{ marginTop: 0, fontSize: '16px' }}>Aplicar auditoria</h3>
          <form onSubmit={auditar}>
            <div style={{ marginBottom: '16px' }}>
              <label style={styles.label}>ID Comprobante *</label>
              <input type="number" value={idComprobante}
                onChange={(e) => setIdComprobante(e.target.value)} required style={styles.input} />
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={styles.label}>Resultado *</label>
              <select value={resultado} onChange={(e) => setResultado(e.target.value)} style={styles.input}>
                <option value="aprobado">Aprobado</option>
                <option value="rechazado">Rechazado</option>
              </select>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={styles.label}>ID Administrador *</label>
              <input type="number" value={idAdmin}
                onChange={(e) => setIdAdmin(e.target.value)} required style={styles.input} />
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={styles.label}>Observaciones</label>
              <textarea value={observaciones}
                onChange={(e) => setObservaciones(e.target.value)}
                style={styles.input} rows={3} />
            </div>

            <button type="submit" style={styles.btnPrimary}>Auditar</button>
          </form>
        </div>
      </div>
    </div>
  );
}
