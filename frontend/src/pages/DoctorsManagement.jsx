import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { AppLayout } from '../components/AppLayout'
import { directorsAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { ApiErrorState, EmptyState, ForbiddenState, Loading } from '../components/States'
import { Card, DataTable, Button, Input, PageHeader } from '../components/ui'
import '../styles/Dashboard.css'

export const DoctorsManagement = () => {
  const { t, i18n } = useTranslation('doctors')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [doctors, setDoctors] = useState([])
  const [showForm, setShowForm] = useState(false)
  const [formLoading, setFormLoading] = useState(false)
  const [formError, setFormError] = useState(null)
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: '',
    fullName: '',
  })

  const loadDoctors = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await directorsAPI.listDoctors()
      setDoctors(response.data || [])
    } catch (err) {
      setError(parseApiError(err, t('errors.loadFailed')))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDoctors()
  }, [t])

  const handleFormChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleFormSubmit = async (e) => {
    e.preventDefault()
    setFormError(null)
    setFormLoading(true)

    try {
      const { email, username, password, fullName } = formData

      if (!email || !username || !password) {
        setFormError({ detail: t('validation.requiredFields') })
        setFormLoading(false)
        return
      }

      await directorsAPI.createDoctor({
        email,
        username,
        password,
        full_name: fullName || username,
      })

      setFormData({ email: '', username: '', password: '', fullName: '' })
      setShowForm(false)

      await loadDoctors()
    } catch (err) {
      setFormError(parseApiError(err, t('errors.createFailed')))
    } finally {
      setFormLoading(false)
    }
  }

  const doctorTableData = doctors.map(doc => ({
    ...doc,
    joined: doc.created_at
      ? new Intl.DateTimeFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      }).format(new Date(doc.created_at))
      : t('table.notAvailable'),
  }))

  if (loading) return <AppLayout title={t('pageTitle')}><Loading /></AppLayout>
  if (error?.status === 403) return <AppLayout title={t('pageTitle')}><ForbiddenState /></AppLayout>
  if (error) return <AppLayout title={t('pageTitle')}><ApiErrorState error={error} /></AppLayout>

  return (
    <AppLayout title={t('pageTitle')}>
      <div style={{ display: 'grid', gap: '2rem' }}>
        <PageHeader title={t('pageTitle')} subtitle={t('pageSubtitle')}>
          <Button
            variant="primary"
            onClick={() => setShowForm(!showForm)}
          >
            {showForm ? t('actions.cancel') : `+ ${t('actions.create')}`}
          </Button>
        </PageHeader>

        {showForm && (
          <Card>
            <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('actions.createNew')}</h2>
            {formError && <ApiErrorState error={formError} fallback={t('errors.createFailed')} />}

            <form onSubmit={handleFormSubmit}>
              <div style={{ display: 'grid', gap: '1.5rem', marginBottom: '1.5rem' }}>
                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.875rem', fontWeight: '500', color: 'var(--text-primary)' }}>
                    {t('fields.email')}
                  </label>
                  <Input
                    type="email"
                    name="email"
                    placeholder={t('fields.emailPlaceholder')}
                    value={formData.email}
                    onChange={handleFormChange}
                    required
                  />
                </div>

                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.875rem', fontWeight: '500', color: 'var(--text-primary)' }}>
                    {t('fields.username')}
                  </label>
                  <Input
                    type="text"
                    name="username"
                    placeholder={t('fields.usernamePlaceholder')}
                    value={formData.username}
                    onChange={handleFormChange}
                    required
                  />
                </div>

                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.875rem', fontWeight: '500', color: 'var(--text-primary)' }}>
                    {t('fields.password')}
                  </label>
                  <Input
                    type="password"
                    name="password"
                    placeholder={t('fields.passwordPlaceholder')}
                    value={formData.password}
                    onChange={handleFormChange}
                    required
                  />
                </div>

                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.875rem', fontWeight: '500', color: 'var(--text-primary)' }}>
                    {t('fields.fullName')}
                  </label>
                  <Input
                    type="text"
                    name="fullName"
                    placeholder={t('fields.fullNamePlaceholder')}
                    value={formData.fullName}
                    onChange={handleFormChange}
                  />
                </div>
              </div>

              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                <Button variant="secondary" onClick={() => { setShowForm(false); setFormError(null); }}>
                  {t('actions.cancel')}
                </Button>
                <Button variant="primary" type="submit" disabled={formLoading}>
                  {formLoading ? t('actions.creating') : t('actions.create')}
                </Button>
              </div>
            </form>
          </Card>
        )}

        <Card>
          <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>
            {t('list.title', { count: doctors.length })}
          </h2>
          {doctorTableData.length > 0 ? (
            <DataTable
              columns={[
                { key: 'full_name', id: 'full_name', label: t('table.name') },
                { key: 'email', id: 'email', label: t('table.email') },
                { key: 'username', id: 'username', label: t('table.username') },
                { key: 'joined', id: 'joined', label: t('table.joined') },
              ]}
              data={doctorTableData}
            />
          ) : (
            <EmptyState message={t('list.emptyMessage')} />
          )}
        </Card>
      </div>
    </AppLayout>
  )
}
