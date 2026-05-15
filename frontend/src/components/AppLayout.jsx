import { useTranslation } from 'react-i18next'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'
import { normalizeLanguage } from '../i18n/locales'

export const AppLayout = ({ title, children }) => {
  const { user, logout } = useAuth()
  const { t, i18n } = useTranslation(['common', 'layout'])
  const navigate = useNavigate()
  const location = useLocation()
  const isAdmin = user?.roles?.some((role) => role.name === 'admin')
  const isDirector = user?.role === 'director'
  const isDoctor = user?.role === 'doctor'
  const currentLanguage = normalizeLanguage(i18n.resolvedLanguage || i18n.language)
  const languageOptions = [
    { code: 'ru', label: '\u0420\u0443\u0441' },
    { code: 'en', label: 'Eng' },
    { code: 'kk', label: '\u049a\u0430\u0437' },
  ]

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const handleLanguageChange = (language) => {
    void i18n.changeLanguage(language)
  }

  const navItems = isDirector
    ? [
        { path: '/dashboard', label: t('layout:nav.dashboard'), icon: '📊' },
        { path: '/doctors-management', label: t('layout:nav.doctorsManagement'), icon: '👨‍⚕️' },
        ...(isAdmin ? [{ path: '/admin', label: t('layout:nav.admin'), icon: '⚙️' }] : []),
      ]
    : [
        { path: '/dashboard', label: t('layout:nav.dashboard'), icon: '📊' },
        { path: '/model-patients', label: t('layout:nav.patients'), icon: '👥' },
        { path: '/model-predictions', label: t('layout:nav.newPrediction'), icon: '🔮' },
        { path: '/model-predictions/history', label: t('layout:nav.predictionHistory'), icon: '📜' },
        ...(isAdmin ? [{ path: '/admin', label: t('layout:nav.admin'), icon: '⚙️' }] : []),
      ]

  return (
    <div className="layout">
      <nav className="navbar">
        <Link to="/dashboard" style={{ textDecoration: 'none', color: 'inherit', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <div style={{ fontSize: '1.5rem' }}>🏥</div>
          <div className="navbar-brand">{t('appName')}</div>
        </Link>
        <div className="navbar-links">
          <span className="navbar-user" style={{ fontSize: '0.9rem' }}>
            {user?.email}
            {isDirector && <span style={{ marginLeft: '0.5rem', padding: '0.25rem 0.75rem', backgroundColor: 'var(--primary-light)', color: 'var(--primary-dark)', borderRadius: '0.25rem', fontSize: '0.75rem', fontWeight: '600', textTransform: 'uppercase' }}>{t('layout:role.director')}</span>}
            {isDoctor && <span style={{ marginLeft: '0.5rem', padding: '0.25rem 0.75rem', backgroundColor: 'var(--info-light)', color: 'var(--info)', borderRadius: '0.25rem', fontSize: '0.75rem', fontWeight: '600', textTransform: 'uppercase' }}>{t('layout:role.doctor')}</span>}
          </span>
          <div className="language-switcher" role="group" aria-label={t('layout:languageSwitcher')}>
            {languageOptions.map((option) => (
              <button
                key={option.code}
                type="button"
                className={option.code === currentLanguage ? 'active' : ''}
                onClick={() => handleLanguageChange(option.code)}
                aria-pressed={option.code === currentLanguage}
              >
                {option.label}
              </button>
            ))}
          </div>
          <button onClick={handleLogout}>{t('logout')}</button>
        </div>
      </nav>

      <div className="content">
        <aside className="sidebar">
          <ul className="nav-menu">
            {navItems.map((item) => (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={
                    location.pathname === item.path
                    || (item.path === '/model-predictions' && location.pathname === '/model-predictions')
                    || (item.path === '/model-predictions/history' && location.pathname.startsWith('/model-predictions/history'))
                      ? 'active'
                      : ''
                  }
                >
                  <span style={{ fontSize: '1.1rem' }}>{item.icon}</span>
                  <span>{item.label}</span>
                </Link>
              </li>
            ))}
          </ul>
        </aside>

        <main className="main-content">
          {children}
        </main>
      </div>
    </div>
  )
}
