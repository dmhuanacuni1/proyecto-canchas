import { useEffect, useState } from 'react';
import { pagosService } from '../../services/pagosService';

export default function MetodoPagoSelect({ value, onChange, required }) {
  const [metodos, setMetodos] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    pagosService.listarMetodosPago()
      .then(setMetodos)
      .catch((err) => console.error('Error cargando metodos:', err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <select disabled><option>Cargando...</option></select>;

  return (
    <select
      value={value ?? ''}
      onChange={(e) => onChange(Number(e.target.value))}
      required={required}
      style={{ padding: '8px', borderRadius: '6px', border: '1px solid #ccc', width: '100%' }}
    >
      <option value="">-- Selecciona --</option>
      {metodos.map((m) => (
        <option key={m.id_metodo} value={m.id_metodo}>
          {m.nombre} - {m.descripcion}
        </option>
      ))}
    </select>
  );
}
