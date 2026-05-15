import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { Button } from '../components/ui'

export const NotFound = () => {
  const { t } = useTranslation('errors')

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '100vh',
        backgroundColor: 'var(--bg-secondary)',
        padding: 'var(--spacing-xl)',
      }}
    >
      <div style={{ textAlign: 'center' }}>
        <div style={{ fontSize: '4rem', marginBottom: 'var(--spacing-lg)' }}>🔍</div>
        <h1 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-sm)' }}>{t('notFoundTitle')}</h1>
        <p style={{ color: 'var(--text-tertiary)', marginBottom: 'var(--spacing-2xl)' }}>
          {t('notFoundMessage')}
        </p>
        <Link to="/dashboard">
          <Button variant="primary">{t('returnToDashboard')}</Button>
        </Link>
      </div>
    </div>
  )
}
