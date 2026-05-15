import { useTranslation } from 'react-i18next'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './AuthContext'
import { ProtectedRoute } from './components/ProtectedRoute'
import { AdminPanel } from './pages/AdminPanel'
import { DirectorDashboard } from './pages/DirectorDashboard'
import { DoctorDashboard } from './pages/DoctorDashboard'
import { DoctorsManagement } from './pages/DoctorsManagement'
import { Login } from './pages/Login'
import { ModelPredictionDetails } from './pages/ModelPredictionDetails'
import { ModelPredictionHistory } from './pages/ModelPredictionHistory'
import { ModelPredictions } from './pages/ModelPredictions'
import { ModelPatients } from './pages/ModelPatients'
import { NotFound } from './pages/NotFound'
import './styles/layout.css'
import './styles/auth.css'

function AppRoutes() {
  const { user, isLoading } = useAuth()
  const { t } = useTranslation('common')

  if (isLoading) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>{t('loading')}</div>
  }

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login />} />
      <Route path="/dashboard" element={<ProtectedRoute>{user?.role === 'director' ? <DirectorDashboard /> : <DoctorDashboard />}</ProtectedRoute>} />
      <Route path="/doctors-management" element={<ProtectedRoute requiredUserRole="director"><DoctorsManagement /></ProtectedRoute>} />

      <Route path="/model-patients" element={<ProtectedRoute><ModelPatients /></ProtectedRoute>} />
      <Route path="/model-predictions" element={<ProtectedRoute><ModelPredictions /></ProtectedRoute>} />
      <Route path="/model-predictions/history" element={<ProtectedRoute><ModelPredictionHistory /></ProtectedRoute>} />
      <Route path="/model-predictions/:id" element={<ProtectedRoute><ModelPredictionDetails /></ProtectedRoute>} />
      <Route path="/patients" element={<Navigate to="/model-patients" replace />} />
      <Route path="/predictions" element={<Navigate to="/model-predictions/history" replace />} />
      <Route path="/predictions/new" element={<Navigate to="/model-predictions" replace />} />
      <Route path="/history" element={<Navigate to="/model-predictions/history" replace />} />
      <Route path="/admin" element={<ProtectedRoute requiredSystemRole="admin"><AdminPanel /></ProtectedRoute>} />

      <Route path="/" element={<Navigate to="/dashboard" />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </Router>
  )
}

export default App
