const COLORES = {
  pendiente:            { bg: '#fef3c7', color: '#92400e' },
  pendiente_validacion: { bg: '#dbeafe', color: '#1e40af' },
  aprobado:             { bg: '#d1fae5', color: '#065f46' },
  rechazado:            { bg: '#fee2e2', color: '#991b1b' },
  expirado:             { bg: '#e5e7eb', color: '#374151' },
  reembolsado:          { bg: '#ede9fe', color: '#5b21b6' },
};

export default function EstadoBadge({ estado }) {
  const estilo = COLORES[estado] || { bg: '#f3f4f6', color: '#111827' };
  return (
    <span
      style={{
        padding: '4px 10px',
        borderRadius: '12px',
        fontSize: '12px',
        fontWeight: 600,
        backgroundColor: estilo.bg,
        color: estilo.color,
        textTransform: 'capitalize',
      }}
    >
      {estado?.replace('_', ' ')}
    </span>
  );
}
