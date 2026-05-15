import { useTranslation } from 'react-i18next'
import { Card } from './ui/Card'
import { Skeleton } from './ui/Skeleton'

export const Loading = () => {
  return (
    <Card>
      <div style={{ display: 'grid', gap: '1rem' }}>
        <Skeleton height="2rem" width="60%" />
        <Skeleton height="1rem" count={3} />
        <div style={{ marginTop: '1rem' }}>
          <Skeleton height="3rem" width="100%" />
        </div>
      </div>
    </Card>
  )
}

export const ErrorState = ({ message }) => {
  const { t } = useTranslation('errors')
  const resolvedMessage = message || t('genericMessage')

  return (
    <Card>
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>⚠️</div>
        <h2 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>{t('genericTitle')}</h2>
        <p style={{ color: 'var(--text-tertiary)', marginBottom: 0 }}>{resolvedMessage}</p>
      </div>
    </Card>
  )
}

export const ApiErrorState = ({ error, fallback }) => {
  const { t } = useTranslation('errors')
  const message = error?.detail || error?.error || fallback || t('requestFailed')
  const requestId = error?.requestId
  const status = error?.status

  return (
    <div className="alert alert-error">
      <h3 style={{ marginBottom: '0.5rem' }}>{t('genericTitle')}</h3>
      <p style={{ marginBottom: '0.5rem' }}>{message}</p>
      {typeof status === 'number' && <p style={{ marginBottom: '0.25rem', fontSize: 'var(--text-xs)' }}>{t('status')}: {status}</p>}
      {requestId && <p style={{ marginBottom: 0, fontSize: 'var(--text-xs)' }}>{t('requestId')}: {requestId}</p>}
    </div>
  )
}

export const ForbiddenState = ({ message }) => {
  const { t } = useTranslation('errors')
  const resolvedMessage = message || t('forbiddenMessage')

  return (
    <Card>
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>🔒</div>
        <h2 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>{t('forbiddenTitle')}</h2>
        <p style={{ color: 'var(--text-tertiary)', marginBottom: 0 }}>{resolvedMessage}</p>
      </div>
    </Card>
  )
}

export const EmptyState = ({ title = '', message, icon = '📭' }) => {
  const { t } = useTranslation(['errors', 'tables'])
  const resolvedTitle = title || ''
  const resolvedMessage = message || t('tables:empty')

  return (
    <Card>
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>{icon}</div>
        {resolvedTitle && <h3 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>{resolvedTitle}</h3>}
        <p style={{ color: 'var(--text-tertiary)', margin: 0 }}>{resolvedMessage}</p>
      </div>
    </Card>
  )
}

export const SuccessMessage = ({ message, onClose }) => {
  const { t } = useTranslation('common')

  return (
    <div className="alert alert-success" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <span>{message}</span>
      {onClose && (
        <button
          onClick={onClose}
          aria-label={t('close')}
          title={t('close')}
          style={{
            background: 'none',
            border: 'none',
            color: 'inherit',
            cursor: 'pointer',
            fontSize: '1.2rem',
            padding: 0,
          }}
        >
          ✕
        </button>
      )}
    </div>
  )
}
