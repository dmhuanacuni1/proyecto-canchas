import ForgotPasswordPage from './pages/ForgotPasswordPage';
import { Routes, Route, Navigate } from 'react-router-dom';
import ResetPasswordPage from './pages/ResetPasswordPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ReservasPage from './pages/ReservasPage';
import { ProtectedRoute } from './components/ProtectedRoute';
import PagosListPage from './pages/pagos/PagosListPage';
import PagoNuevoPage from './pages/pagos/PagoNuevoPage';
import ComprobantesAuditarPage from './pages/pagos/ComprobantesAuditarPage';
import ReciboPage from './pages/pagos/ReciboPage';
import ArqueoPage from './pages/pagos/ArqueoPage';

function App() {
  return (
    <Routes>
      {/* Redirección raíz */}
      <Route path="/" element={<Navigate to="/login" replace />} />

      {/* Ruta pública */}
      <Route path="/login" element={<LoginPage />} />

      {/* Rutas públicas */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password/:token" element={<ResetPasswordPage />} />


      {/* Ruta protegida: Solo accesible si hay sesión iniciada */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <DashboardPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin-dashboard"
        element={
          <ProtectedRoute allowedRoles={['admin', 'administrador']}>
            <DashboardPage />
          </ProtectedRoute>
        }
      />

      {/* Rutas del modulo de pagos */}
      <Route
        path="/pagos"
        element={
          <ProtectedRoute>
            <PagosListPage />
          </ProtectedRoute>
        }
      />


      <Route
        path="/pagos/nuevo"
        element={
          <ProtectedRoute>
            <PagoNuevoPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/pagos/comprobantes"
        element={
          <ProtectedRoute allowedRoles={['admin']}>
            <ComprobantesAuditarPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/pagos/:id/recibo"
        element={
          <ProtectedRoute>
            <ReciboPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/pagos/arqueo"
        element={
          <ProtectedRoute allowedRoles={['admin', 'empleado']}>
            <ArqueoPage />
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default App;
