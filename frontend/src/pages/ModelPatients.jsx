import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { modelPatientAPI, modelSchemaAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, EmptyState, ForbiddenState, Loading, SuccessMessage } from '../components/States'
import { Button, Card, DataTable, Input, PageHeader, Select } from '../components/ui'

const toTwoDecimals = (value) => {
  const n = Number(value)
  if (Number.isNaN(n)) return ''
  return n.toFixed(2)
}

export const ModelPatients = () => {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [saving, setSaving] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [patients, setPatients] = useState([])

  const [cancerTypes, setCancerTypes] = useState([])
  const [schemaConfig, setSchemaConfig] = useState(null)
  const [geneSearch, setGeneSearch] = useState('')
  const [immuneSearch, setImmuneSearch] = useState('')
  const { t, i18n } = useTranslation('patients')

  const [form, setForm] = useState({
    cancer_type: '',
    clinical: {},
    immune: {},
    genes: {},
    msi: {},
  })

  const loadPatients = async () => {
    const res = await modelPatientAPI.list()
    setPatients(res.data)
  }

  const loadCancerTypes = async () => {
    const res = await modelSchemaAPI.listCancerTypes()
    const types = res.data?.cancer_types || []
    setCancerTypes(types)
    if (!form.cancer_type && types.length > 0) {
      setForm((prev) => ({ ...prev, cancer_type: types[0] }))
    }
  }

  const loadSchemaByCancerType = async (cancerType) => {
    if (!cancerType) {
      setSchemaConfig(null)
      return
    }
    const res = await modelSchemaAPI.getCancerType(cancerType)
    setSchemaConfig(res.data)
  }

  const refreshAll = async () => {
    setLoading(true)
    setError(null)
    try {
      await Promise.all([loadCancerTypes(), loadPatients()])
    } catch (err) {
      setError(parseApiError(err, t('errors.loadFailed')))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refreshAll()
  }, [])

  useEffect(() => {
    if (form.cancer_type) {
      loadSchemaByCancerType(form.cancer_type).catch((err) => setError(parseApiError(err, t('errors.loadSchemaFailed'))))
    }
  }, [form.cancer_type, t])

  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }),
    [i18n.language],
  )

  const inputFeatures = schemaConfig?.input_features || []
  const clinicalFeatures = schemaConfig?.clinical_features || []
  const clinicalSet = new Set(clinicalFeatures)
  const nonClinical = inputFeatures.filter((k) => !clinicalSet.has(k))
  const immuneFeatures = nonClinical.filter((k) => k.endsWith('quanTIseq_lsei_TIL10')).sort()
  const geneFeatures = nonClinical.filter((k) => !k.endsWith('quanTIseq_lsei_TIL10')).sort()

  const filteredImmune = useMemo(() => {
    const q = immuneSearch.trim().toLowerCase()
    return q ? immuneFeatures.filter((k) => k.toLowerCase().includes(q)) : immuneFeatures
  }, [immuneSearch, immuneFeatures])

  const filteredGenes = useMemo(() => {
    const q = geneSearch.trim().toLowerCase()
    return q ? geneFeatures.filter((k) => k.toLowerCase().includes(q)) : geneFeatures
  }, [geneSearch, geneFeatures])

  const resetForm = () => {
    setEditingId(null)
    setForm({
      cancer_type: cancerTypes[0] || '',
      clinical: {},
      immune: {},
      genes: {},
      msi: {},
    })
  }

  const validate = () => {
    if (!form.cancer_type) return t('validation.cancerTypeRequired')
    for (const key of clinicalFeatures) {
      const value = form.clinical[key]
      if (value === '' || value === undefined || value === null || Number.isNaN(Number(value))) {
        return t('validation.numericField', { field: key })
      }
    }
    return null
  }

  const setImmuneValue = (key, value) => {
    const n = Number(value)
    if (Number.isNaN(n)) {
      setForm((prev) => ({ ...prev, immune: { ...prev.immune, [key]: '' } }))
      return
    }
    const bounded = Math.max(0, Math.min(1, n))
    setForm((prev) => ({ ...prev, immune: { ...prev.immune, [key]: bounded } }))
  }

  const incrementImmune = (key, step) => {
    const current = Number(form.immune?.[key] ?? 0)
    const next = Math.max(0, Math.min(1, current + step))
    setForm((prev) => ({ ...prev, immune: { ...prev.immune, [key]: Number(next.toFixed(2)) } }))
  }

  const fillDemoValues = () => {
    const demoImmune = {}
    for (const [idx, key] of immuneFeatures.entries()) {
      demoImmune[key] = Number((((idx % 8) + 1) * 0.02).toFixed(2))
    }
    setForm((prev) => ({
      ...prev,
      clinical: {
        ...form.clinical,
        age_years: 60,
        gender_male: 1,
        stage_ord: 3,
      },
      immune: demoImmune,
      genes: {},
      msi: {},
    }))
  }

  const buildPayload = () => {
    const immune = {}
    for (const key of immuneFeatures) {
      const raw = form.immune?.[key]
      if (raw !== '' && raw !== null && raw !== undefined) {
        immune[key] = Number(raw)
      }
    }

    const genes = {}
    for (const key of geneFeatures) {
      if (form.genes?.[key]) {
        genes[key] = 1
      }
    }

    return {
      cancer_type: form.cancer_type,
      clinical: Object.fromEntries(clinicalFeatures.map((key) => [key, Number(form.clinical[key])])),
      immune,
      genes,
      msi: {},
    }
  }

  const save = async () => {
    const validationError = validate()
    setError(null)
    setSuccess(null)
    if (validationError) {
      setError({ detail: validationError })
      return
    }
    setSaving(true)
    try {
      const payload = buildPayload()
      if (editingId) {
        await modelPatientAPI.update(editingId, payload)
        setSuccess(t('success.updated'))
      } else {
        await modelPatientAPI.create(payload)
        setSuccess(t('success.created'))
      }
      resetForm()
      await loadPatients()
    } catch (err) {
      setError(parseApiError(err, t('errors.saveFailed')))
    } finally {
      setSaving(false)
    }
  }

  const loadIntoForm = async (patient) => {
    const schemaRes = await modelSchemaAPI.getCancerType(patient.cancer_type)
    const cfg = schemaRes.data || {}
    setSchemaConfig(cfg)
    const cfgInput = cfg.input_features || []
    const cfgClinical = new Set(cfg.clinical_features || [])
    const cfgImmuneSet = new Set(cfgInput.filter((k) => !cfgClinical.has(k) && k.endsWith('quanTIseq_lsei_TIL10')))
    const cfgGeneSet = new Set(cfgInput.filter((k) => !cfgClinical.has(k) && !k.endsWith('quanTIseq_lsei_TIL10')))

    setEditingId(patient.id)
    setForm({
      cancer_type: patient.cancer_type,
      clinical: patient.clinical || {},
      immune: {},
      genes: {},
      msi: {},
    })
    const features = patient.features || {}
    const nextImmune = {}
    const nextGenes = {}
    Object.entries(features).forEach(([k, v]) => {
      if (cfgImmuneSet.has(k)) nextImmune[k] = v
      else if (cfgGeneSet.has(k)) nextGenes[k] = Number(v) >= 1
    })
    setForm((prev) => ({ ...prev, immune: nextImmune, genes: nextGenes, msi: {} }))
  }

  const remove = async (id) => {
    if (!window.confirm(t('confirmDelete'))) return
    setError(null)
    setSuccess(null)
    try {
      await modelPatientAPI.delete(id)
      setSuccess(t('success.deleted'))
      if (editingId === id) resetForm()
      await loadPatients()
    } catch (err) {
      setError(parseApiError(err, t('errors.deleteFailed')))
    }
  }

  const patientColumns = [
    { key: 'id', id: 'id', label: t('table.id') },
    { key: 'cancer_type', id: 'cancer_type', label: t('table.cancerType') },
    {
      key: 'clinical',
      id: 'clinical_age',
      label: t('table.age'),
      render: (_, row) => row.clinical?.age_years ?? '—',
    },
    {
      key: 'clinical',
      id: 'clinical_stage',
      label: t('table.stage'),
      render: (_, row) => row.clinical?.stage_ord ?? '—',
    },
    {
      key: 'created_at',
      id: 'created_at',
      label: t('table.created'),
      render: (date) => (date ? dateFormatter.format(new Date(date)) : '—'),
    },
    {
      key: 'actions',
      id: 'actions',
      label: t('table.actions'),
      render: (_, row) => (
        <div style={{ display: 'flex', gap: 'var(--spacing-sm)' }}>
          <Button size="sm" variant="primary" onClick={() => loadIntoForm(row)}>
            {t('table.edit')}
          </Button>
          <Button size="sm" variant="danger" onClick={() => remove(row.id)}>
            {t('table.delete')}
          </Button>
        </div>
      ),
    },
  ]

  return (
    <AppLayout>
      <PageHeader title={t('pageTitle')} subtitle={t('pageSubtitle')} />

      {loading && <Loading />}
      {!loading && error?.status === 403 && <ForbiddenState />}
      {!loading && error && error?.status !== 403 && <ApiErrorState error={error} />}
      {success && <SuccessMessage message={success} onClose={() => setSuccess(null)} />}

      {!loading && (
        <>
          <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
            <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>
              {editingId ? t('form.editPatient', { id: editingId }) : t('form.createNewPatient')}
            </h2>

            <div style={{ display: 'flex', gap: 'var(--spacing-lg)', alignItems: 'flex-end', marginBottom: 'var(--spacing-xl)' }}>
              <Select
                label={t('form.cancerType')}
                value={form.cancer_type}
                onChange={(e) => setForm((prev) => ({ ...prev, cancer_type: e.target.value }))}
                options={cancerTypes.map((ct) => ({ value: ct, label: ct }))}
                style={{ flex: 1 }}
              />
              <Button variant="secondary" onClick={fillDemoValues}>
                {t('form.fillDemoValues')}
              </Button>
            </div>

            {clinicalFeatures.length > 0 && (
              <div style={{ marginBottom: 'var(--spacing-xl)' }}>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-lg)', fontSize: 'var(--text-lg)' }}>
                  {t('form.clinicalData')}
                </h3>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--spacing-lg)' }}>
                  {clinicalFeatures.map((key) => (
                    <Input
                      key={key}
                      label={key}
                      type="number"
                      min={key === 'stage_ord' ? 0 : undefined}
                      max={key === 'stage_ord' ? 10 : undefined}
                      step={key === 'stage_ord' ? 1 : 'any'}
                      value={form.clinical?.[key] ?? ''}
                      onChange={(e) =>
                        setForm((prev) => ({
                          ...prev,
                          clinical: { ...prev.clinical, [key]: key === 'stage_ord' ? Number(e.target.value) : e.target.value },
                        }))
                      }
                    />
                  ))}
                </div>
              </div>
            )}

            {immuneFeatures.length > 0 && (
              <div style={{ marginBottom: 'var(--spacing-xl)' }}>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-lg)', fontSize: 'var(--text-lg)' }}>
                  {t('form.immuneProfile')}
                </h3>
                <Input
                  placeholder={t('form.searchImmuneFeatures')}
                  value={immuneSearch}
                  onChange={(e) => setImmuneSearch(e.target.value)}
                  style={{ marginBottom: 'var(--spacing-lg)' }}
                />
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--spacing-lg)' }}>
                  {filteredImmune.map((feature) => (
                    <Card key={feature} compact flat>
                      <div style={{ marginBottom: 'var(--spacing-sm)' }}>
                        <label style={{ fontSize: 'var(--text-xs)', fontWeight: 'var(--font-weight-medium)', color: 'var(--text-tertiary)' }}>
                          {feature}
                        </label>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-sm)' }}>
                        <Button size="sm" variant="secondary" onClick={() => incrementImmune(feature, -0.01)}>
                          −
                        </Button>
                        <input
                          type="number"
                          min={0}
                          max={1}
                          step={0.01}
                          value={toTwoDecimals(form.immune?.[feature] ?? 0)}
                          onChange={(e) => setImmuneValue(feature, e.target.value)}
                          style={{
                            flex: 1,
                            padding: 'var(--spacing-sm)',
                            border: '1px solid var(--border-color)',
                            borderRadius: 'var(--radius-md)',
                            textAlign: 'center',
                            fontFamily: 'var(--font-mono)',
                          }}
                        />
                        <Button size="sm" variant="secondary" onClick={() => incrementImmune(feature, 0.01)}>
                          +
                        </Button>
                      </div>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {geneFeatures.length > 0 && (
              <div style={{ marginBottom: 'var(--spacing-xl)' }}>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-lg)', fontSize: 'var(--text-lg)' }}>
                  {t('form.geneMutations')}
                </h3>
                <Input
                  placeholder={t('form.searchGenes')}
                  value={geneSearch}
                  onChange={(e) => setGeneSearch(e.target.value)}
                  style={{ marginBottom: 'var(--spacing-lg)' }}
                />
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: 'var(--spacing-md)' }}>
                  {filteredGenes.map((feature) => (
                    <label key={feature} style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-sm)', cursor: 'pointer' }}>
                      <input
                        type="checkbox"
                        checked={Boolean(form.genes?.[feature])}
                        onChange={(e) => setForm((prev) => ({ ...prev, genes: { ...prev.genes, [feature]: e.target.checked } }))}
                        style={{ width: '1.1rem', height: '1.1rem', cursor: 'pointer' }}
                      />
                      <span style={{ color: 'var(--text-secondary)', fontSize: 'var(--text-sm)' }}>{feature}</span>
                    </label>
                  ))}
                </div>
              </div>
            )}

            <div style={{ display: 'flex', gap: 'var(--spacing-md)', marginTop: 'var(--spacing-xl)' }}>
              <Button variant="primary" onClick={save} disabled={saving}>
                {saving ? t('form.saving') : editingId ? t('form.updatePatient') : t('form.createPatient')}
              </Button>
              {editingId && (
                <Button variant="secondary" onClick={resetForm}>
                  {t('form.cancelEdit')}
                </Button>
              )}
            </div>
          </Card>

          <div>
            <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>
              {t('list.title', { count: patients.length })}
            </h2>
            {patients.length === 0 ? (
              <EmptyState icon="👥" message={t('list.emptyMessage')} />
            ) : (
              <Card>
                <DataTable columns={patientColumns} data={patients} />
              </Card>
            )}
          </div>
        </>
      )}
    </AppLayout>
  )
}
