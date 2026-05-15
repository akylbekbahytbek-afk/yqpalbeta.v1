import { useTranslation } from 'react-i18next'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'

export const ProtectedRoute = ({ children, requiredSystemRole = null, requiredUserRole = null }) => {
  const { user, isLoading } = useAuth()
  const { t } = useTranslation('common')

  if (isLoading) {
    return <div style={styles.loading}>{t('loading')}</div>
  }

  if (!user) {
    return <Navigate to="/login" />
  }

  if (requiredSystemRole) {
    const hasSystemRole = (user.roles || []).some((role) => role?.name === requiredSystemRole)
    if (!hasSystemRole) {
      return <Navigate to="/dashboard" replace />
    }
  }

  if (requiredUserRole && user.role !== requiredUserRole) {
    return <Navigate to="/dashboard" replace />
  }

  return children
}

const styles = {
  loading: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    height: '100vh',
  },
}
