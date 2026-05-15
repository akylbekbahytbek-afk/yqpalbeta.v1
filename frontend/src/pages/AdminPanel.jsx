import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { adminAPI, auditAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, EmptyState, ForbiddenState, Loading } from '../components/States'
import { Badge, Button, Card, DataTable, Input, PageHeader, Select } from '../components/ui'

export const AdminPanel = () => {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [users, setUsers] = useState([])
  const [auditLoading, setAuditLoading] = useState(true)
  const [auditError, setAuditError] = useState(null)
  const [auditLogs, setAuditLogs] = useState([])
  const [auditActionFilter, setAuditActionFilter] = useState('')
  const [auditUserIdFilter, setAuditUserIdFilter] = useState('')
  const [roleFilter, setRoleFilter] = useState('')
  const [activeFilter, setActiveFilter] = useState('')

  const [email, setEmail] = useState('')
  const [username, setUsername] = useState('')
  const [fullName, setFullName] = useState('')
  const [password, setPassword] = useState('')
  const [doctorEmail, setDoctorEmail] = useState('')
  const [doctorUsername, setDoctorUsername] = useState('')
  const [doctorFullName, setDoctorFullName] = useState('')
  const [doctorPassword, setDoctorPassword] = useState('')
  const [doctorDirectorId, setDoctorDirectorId] = useState('')
  const [formError, setFormError] = useState(null)
  const [doctorFormError, setDoctorFormError] = useState(null)
  const [saving, setSaving] = useState(false)
  const [doctorSaving, setDoctorSaving] = useState(false)
  const { t } = useTranslation('admin')

  const loadUsers = async (opts = {}) => {
    setLoading(true)
    setError(null)
    try {
      const response = await adminAPI.listUsers(opts)
      setUsers(response.data || [])
    } catch (err) {
      setError(parseApiError(err, t('errors.loadUsers')))
    } finally {
      setLoading(false)
    }
  }

  const loadAuditLogs = async (opts = {}) => {
    setAuditLoading(true)
    setAuditError(null)
    try {
      const response = await auditAPI.list({ limit: 20, ...opts })
      setAuditLogs(response.data || [])
    } catch (err) {
      setAuditError(parseApiError(err, t('audit.errors.load', { defaultValue: 'Failed to load audit logs' })))
    } finally {
      setAuditLoading(false)
    }
  }

  useEffect(() => {
    loadUsers()
    loadAuditLogs()
  }, [t])

  const applyFilters = async () => {
    const params = {}
    if (roleFilter) params.role = roleFilter
    if (activeFilter === 'true') params.is_active = true
    if (activeFilter === 'false') params.is_active = false
    await loadUsers(params)
  }

  const resetFilters = async () => {
    setRoleFilter('')
    setActiveFilter('')
    await loadUsers()
  }

  const applyAuditFilters = async () => {
    const params = {}
    if (auditActionFilter.trim()) params.action = auditActionFilter.trim()
    if (auditUserIdFilter.trim()) params.user_id = Number(auditUserIdFilter)
    await loadAuditLogs(params)
  }

  const resetAuditFilters = async () => {
    setAuditActionFilter('')
    setAuditUserIdFilter('')
    await loadAuditLogs()
  }

  const handleCreateDirector = async (e) => {
    e.preventDefault()
    setFormError(null)
    setSaving(true)
    try {
      await adminAPI.createDirector({
        email,
        username,
        full_name: fullName || null,
        password,
      })
      setEmail('')
      setUsername('')
      setFullName('')
      setPassword('')
      await applyFilters()
    } catch (err) {
      setFormError(parseApiError(err, t('errors.createDirector')))
    } finally {
      setSaving(false)
    }
  }

  const handleToggleActive = async (user) => {
    try {
      await adminAPI.updateUserActive(user.id, !user.is_active)
      await applyFilters()
    } catch (err) {
      setError(parseApiError(err, t('errors.updateStatus')))
    }
  }

  const handleCreateDoctor = async (e) => {
    e.preventDefault()
    setDoctorFormError(null)
    setDoctorSaving(true)
    try {
      await adminAPI.createDoctor({
        email: doctorEmail,
        username: doctorUsername,
        full_name: doctorFullName || null,
        password: doctorPassword,
        director_id: doctorDirectorId ? Number(doctorDirectorId) : null,
      })
      setDoctorEmail('')
      setDoctorUsername('')
      setDoctorFullName('')
      setDoctorPassword('')
      setDoctorDirectorId('')
      await applyFilters()
    } catch (err) {
      setDoctorFormError(parseApiError(err, t('errors.createDoctor')))
    } finally {
      setDoctorSaving(false)
    }
  }

  const directorOptions = useMemo(
    () =>
      users
        .filter((u) => u.role === 'director')
        .map((u) => ({ value: String(u.id), label: `${u.full_name || u.username} (#${u.id})` })),
    [users],
  )

  const roleLabels = useMemo(
    () => ({
      doctor: t('roles.doctor'),
      director: t('roles.director'),
      admin: t('roles.admin'),
    }),
    [t],
  )

  const systemRoleLabels = useMemo(
    () => ({
      admin: t('systemRoles.admin'),
    }),
    [t],
  )

  const tableRows = useMemo(
    () =>
      users.map((u) => ({
        ...u,
        display_role: roleLabels[u.role] || u.role,
        display_system_roles: (u.roles || []).map((r) => systemRoleLabels[r.name] || r.name).join(', ') || t('systemRoles.none'),
      })),
    [roleLabels, systemRoleLabels, t, users],
  )

  const auditRows = useMemo(
    () =>
      auditLogs.map((row) => ({
        ...row,
        display_timestamp: row.timestamp
          ? new Intl.DateTimeFormat(undefined, {
              year: 'numeric',
              month: 'short',
              day: 'numeric',
              hour: '2-digit',
              minute: '2-digit',
            }).format(new Date(row.timestamp))
          : t('audit.notAvailable', { defaultValue: 'Not available' }),
        display_user_id: row.user_id ?? t('audit.systemActor', { defaultValue: 'System' }),
        display_target: row.entity_id ? `${row.entity_type} #${row.entity_id}` : row.entity_type,
      })),
    [auditLogs, t],
  )

  const columns = [
    { key: 'id', id: 'id', label: t('table.id') },
    { key: 'email', id: 'email', label: t('table.email') },
    { key: 'username', id: 'username', label: t('table.username') },
    { key: 'display_role', id: 'role', label: t('table.userRole') },
    { key: 'display_system_roles', id: 'system_roles', label: t('table.systemRoles') },
    {
      key: 'is_active',
      id: 'is_active',
      label: t('table.status'),
      render: (isActive) => (isActive ? <Badge variant="success">{t('status.active')}</Badge> : <Badge variant="danger">{t('status.inactive')}</Badge>),
    },
    {
      key: 'action',
      id: 'action',
      label: t('table.action'),
      render: (_, row) => (
        <Button size="sm" variant={row.is_active ? 'danger' : 'secondary'} onClick={() => handleToggleActive(row)}>
          {row.is_active ? t('actions.deactivate') : t('actions.activate')}
        </Button>
      ),
    },
  ]

  return (
    <AppLayout>
      <PageHeader title={t('pageTitle')} subtitle={t('pageSubtitle')} />

      <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
        <h2 style={{ marginTop: 0, marginBottom: 'var(--spacing-lg)' }}>{t('directorForm.title')}</h2>
        {formError && <ApiErrorState error={formError} fallback={t('errors.createDirector')} />}
        <form onSubmit={handleCreateDirector}>
          <Input label={t('fields.email')} type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          <Input label={t('fields.username')} type="text" required value={username} onChange={(e) => setUsername(e.target.value)} />
          <Input label={t('fields.fullName')} type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          <Input
            label={t('fields.temporaryPassword')}
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            helper={t('fields.passwordHelper')}
          />
          <Button type="submit" disabled={saving}>
            {saving ? t('creating') : t('directorForm.submit')}
          </Button>
        </form>
      </Card>

      <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
        <h2 style={{ marginTop: 0, marginBottom: 'var(--spacing-lg)' }}>{t('doctorForm.title')}</h2>
        {doctorFormError && <ApiErrorState error={doctorFormError} fallback={t('errors.createDoctor')} />}
        <form onSubmit={handleCreateDoctor}>
          <Input label={t('fields.email')} type="email" required value={doctorEmail} onChange={(e) => setDoctorEmail(e.target.value)} />
          <Input label={t('fields.username')} type="text" required value={doctorUsername} onChange={(e) => setDoctorUsername(e.target.value)} />
          <Input label={t('fields.fullName')} type="text" value={doctorFullName} onChange={(e) => setDoctorFullName(e.target.value)} />
          <Input
            label={t('fields.temporaryPassword')}
            type="password"
            required
            value={doctorPassword}
            onChange={(e) => setDoctorPassword(e.target.value)}
            helper={t('fields.passwordHelper')}
          />
          <Select
            label={t('doctorForm.assignDirector')}
            value={doctorDirectorId}
            onChange={(e) => setDoctorDirectorId(e.target.value)}
            options={directorOptions}
            placeholder={t('doctorForm.noDirectorAssignment')}
          />
          <Button type="submit" disabled={doctorSaving}>
            {doctorSaving ? t('creating') : t('doctorForm.submit')}
          </Button>
        </form>
      </Card>

      <Card>
        <h2 style={{ marginTop: 0, marginBottom: 'var(--spacing-lg)' }}>{t('users.title')}</h2>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: 'var(--spacing-md)',
            marginBottom: 'var(--spacing-lg)',
          }}
        >
          <Select
            label={t('users.filterByRole')}
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
            options={[
              { value: 'doctor', label: t('roles.doctor') },
              { value: 'director', label: t('roles.director') },
              { value: 'admin', label: t('roles.admin') },
            ]}
          />
          <Select
            label={t('users.filterByStatus')}
            value={activeFilter}
            onChange={(e) => setActiveFilter(e.target.value)}
            options={[
              { value: 'true', label: t('status.active') },
              { value: 'false', label: t('status.inactive') },
            ]}
          />
        </div>
        <div style={{ display: 'flex', gap: 'var(--spacing-md)', marginBottom: 'var(--spacing-lg)' }}>
          <Button variant="secondary" onClick={applyFilters}>
            {t('users.applyFilters')}
          </Button>
          <Button variant="secondary" onClick={resetFilters}>
            {t('users.reset')}
          </Button>
        </div>

        {loading && <Loading />}
        {!loading && error?.status === 403 && <ForbiddenState />}
        {!loading && error && error?.status !== 403 && <ApiErrorState error={error} fallback={t('errors.loadUsers')} />}
        {!loading && !error && <DataTable columns={columns} data={tableRows} />}
      </Card>

      <Card>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 'var(--spacing-lg)', marginBottom: 'var(--spacing-lg)', flexWrap: 'wrap' }}>
          <div>
            <h2 style={{ marginTop: 0, marginBottom: 'var(--spacing-sm)' }}>
              {t('audit.title', { defaultValue: 'Recent audit activity' })}
            </h2>
            <p style={{ color: 'var(--text-tertiary)', margin: 0 }}>
              {t('audit.subtitle', { defaultValue: 'Latest admin-visible backend actions for troubleshooting and demos.' })}
            </p>
          </div>
          <Button variant="secondary" onClick={() => loadAuditLogs()}>
            {t('audit.refresh', { defaultValue: 'Refresh logs' })}
          </Button>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: 'var(--spacing-md)',
            marginBottom: 'var(--spacing-lg)',
          }}
        >
          <Input
            label={t('audit.filterAction', { defaultValue: 'Filter by action' })}
            value={auditActionFilter}
            onChange={(e) => setAuditActionFilter(e.target.value)}
            placeholder={t('audit.filterActionPlaceholder', { defaultValue: 'Example: user_login' })}
          />
          <Input
            label={t('audit.filterUserId', { defaultValue: 'Filter by user ID' })}
            value={auditUserIdFilter}
            onChange={(e) => setAuditUserIdFilter(e.target.value)}
            inputMode="numeric"
            placeholder={t('audit.filterUserIdPlaceholder', { defaultValue: 'Example: 1' })}
          />
        </div>

        <div style={{ display: 'flex', gap: 'var(--spacing-md)', marginBottom: 'var(--spacing-lg)' }}>
          <Button variant="secondary" onClick={applyAuditFilters}>
            {t('audit.applyFilters', { defaultValue: 'Apply filters' })}
          </Button>
          <Button variant="secondary" onClick={resetAuditFilters}>
            {t('audit.resetFilters', { defaultValue: 'Reset' })}
          </Button>
        </div>

        {auditLoading && <Loading />}
        {!auditLoading && auditError && <ApiErrorState error={auditError} fallback={t('audit.errors.load', { defaultValue: 'Failed to load audit logs' })} />}
        {!auditLoading && !auditError && auditRows.length === 0 && (
          <EmptyState message={t('audit.empty', { defaultValue: 'No audit log entries match the current filters.' })} />
        )}
        {!auditLoading && !auditError && auditRows.length > 0 && (
          <DataTable
            columns={[
              { key: 'display_timestamp', id: 'timestamp', label: t('audit.table.timestamp', { defaultValue: 'When' }) },
              { key: 'display_user_id', id: 'user_id', label: t('audit.table.userId', { defaultValue: 'User' }) },
              { key: 'action', id: 'action', label: t('audit.table.action', { defaultValue: 'Action' }) },
              { key: 'display_target', id: 'target', label: t('audit.table.target', { defaultValue: 'Target' }) },
              { key: 'ip', id: 'ip', label: t('audit.table.ip', { defaultValue: 'IP' }), render: (value) => value || '—' },
            ]}
            data={auditRows}
          />
        )}
      </Card>
    </AppLayout>
  )
}
