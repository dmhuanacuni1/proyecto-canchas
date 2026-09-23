// Sistema de diseno del proyecto - Canchas

export const COLORS = {
  primary: '#4F46E5',
  primaryHover: '#4338CA',
  primaryLight: '#EEF2FF',

  success: '#10B981',
  successLight: '#D1FAE5',
  warning: '#F59E0B',
  warningLight: '#FEF3C7',
  danger: '#EF4444',
  dangerLight: '#FEE2E2',
  info: '#3B82F6',
  infoLight: '#DBEAFE',
  neutral: '#6B7280',
  neutralLight: '#E5E7EB',

  textPrimary: '#111827',
  textSecondary: '#6B7280',
  textMuted: '#9CA3AF',

  bgPage: '#F9FAFB',
  bgCard: '#FFFFFF',

  border: '#E5E7EB',
  borderStrong: '#D1D5DB',
};

export const RADIUS = { sm: '6px', md: '10px', lg: '16px', full: '9999px' };
export const SHADOW = {
  sm: '0 1px 2px rgba(0,0,0,0.05)',
  md: '0 1px 3px rgba(0,0,0,0.1), 0 1px 2px rgba(0,0,0,0.06)',
  lg: '0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05)',
};
export const FONT = {
  sans: "'Inter', system-ui, 'Segoe UI', Roboto, sans-serif",
};

export const styles = {
  btnPrimary: {
    padding: '10px 18px',
    background: COLORS.primary,
    color: '#fff',
    border: 'none',
    borderRadius: RADIUS.md,
    cursor: 'pointer',
    fontWeight: 600,
    fontSize: '14px',
  },
  btnSecondary: {
    padding: '10px 18px',
    background: '#fff',
    color: COLORS.textPrimary,
    border: `1px solid ${COLORS.borderStrong}`,
    borderRadius: RADIUS.md,
    cursor: 'pointer',
    fontWeight: 600,
    fontSize: '14px',
  },
  input: {
    width: '100%',
    padding: '10px 12px',
    border: `1px solid ${COLORS.border}`,
    borderRadius: RADIUS.md,
    fontSize: '14px',
    background: '#fff',
    color: '#111827',
    colorScheme: 'light',
    boxSizing: 'border-box',
  },
  label: {
    display: 'block',
    marginBottom: '6px',
    fontSize: '13px',
    fontWeight: 600,
    color: COLORS.textPrimary,
  },
  card: {
    background: COLORS.bgCard,
    borderRadius: RADIUS.lg,
    padding: '24px',
    boxShadow: SHADOW.md,
    border: `1px solid ${COLORS.border}`,
  },
  page: {
    padding: '32px',
    background: COLORS.bgPage,
    minHeight: '100vh',
    fontFamily: FONT.sans,
    color: COLORS.textPrimary,
  },
  title: { fontSize: '24px', fontWeight: 700, margin: 0, color: '#111827' },
  alertError: {
    padding: '12px 16px',
    background: COLORS.dangerLight,
    color: '#991B1B',
    borderRadius: RADIUS.md,
    marginBottom: '16px',
    fontSize: '14px',
  },
  alertSuccess: {
    padding: '12px 16px',
    background: COLORS.successLight,
    color: '#065F46',
    borderRadius: RADIUS.md,
    marginBottom: '16px',
    fontSize: '14px',
  },
  alertInfo: {
    padding: '12px 16px',
    background: COLORS.infoLight,
    color: '#1E40AF',
    borderRadius: RADIUS.md,
    marginBottom: '16px',
    fontSize: '14px',
  },
};

export const ESTADO_COLORS = {
  pendiente: { bg: COLORS.warningLight, color: '#92400E' },
  pendiente_validacion: { bg: COLORS.infoLight, color: '#1E40AF' },
  aprobado: { bg: COLORS.successLight, color: '#065F46' },
  rechazado: { bg: COLORS.dangerLight, color: '#991B1B' },
  expirado: { bg: COLORS.neutralLight, color: '#374151' },
  reembolsado: { bg: '#EDE9FE', color: '#5B21B6' },
};
