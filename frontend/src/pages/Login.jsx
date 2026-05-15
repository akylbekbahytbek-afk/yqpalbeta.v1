import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { parseLoginError } from '../api/client'
import { useAuth } from '../AuthContext'
import { Button, Input } from '../components/ui'
import '../styles/auth.css'

export const Login = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const { t, i18n } = useTranslation(['auth', 'common'])
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setIsLoading(true)

    try {
      await login(email, password)
      navigate('/dashboard')
    } catch (err) {
      setError(parseLoginError(err, i18n))
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>🏥 {t('common:appName')}</h1>
        <h2>{t('auth:signInTitle')}</h2>

        {error && (
          <div className="error-message">
            <div>{error.detail}</div>
            {error.requestId && <div style={{ fontSize: 'var(--text-xs)', marginTop: '0.25rem' }}>{t('auth:requestId')}: {error.requestId}</div>}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <Input
            label={t('auth:email')}
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="name@example.com"
            required
          />
          <Input
            label={t('auth:password')}
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            required
            helper={t('auth:passwordHelper')}
          />

          <Button type="submit" disabled={isLoading} block>
            {isLoading ? t('auth:signingIn') : t('auth:signIn')}
          </Button>
        </form>

        <p>{t('auth:accountManaged')}</p>
      </div>
    </div>
  )
}
