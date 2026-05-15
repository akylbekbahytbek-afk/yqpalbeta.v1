import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { modelPatientAPI, modelPredictionAPI, modelSchemaAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, EmptyState, ForbiddenState, Loading } from '../components/States'
import { Badge, Button, Card, DataTable, PageHeader, Select } from '../components/ui'

export const ModelPredictions = () => {
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState(null)
  const [validationError, setValidationError] = useState('')
  const [predictionState, setPredictionState] = useState('idle')
  const [patients, setPatients] = useState([])
  const [schemaByCancer, setSchemaByCancer] = useState({})
  const [selectedPatientId, setSelectedPatientId] = useState('')
  const [selectedDrugs, setSelectedDrugs] = useState([])
  const [result, setResult] = useState(null)
  const { t, i18n } = useTranslation('predictions')

  const percentFormatter = useMemo(
    () => new Intl.NumberFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
      style: 'percent',
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    }),
    [i18n.language],
  )

  const loadInitial = async () => {
    setLoading(true)
    setError(null)
    try {
      const [patientsRes, cancerTypesRes] = await Promise.all([
        modelPatientAPI.list(),
        modelSchemaAPI.listCancerTypes(),
      ])
      setPatients(patientsRes.data)
      const cancerTypes = cancerTypesRes.data?.cancer_types || []
      const entries = await Promise.all(
        cancerTypes.map(async (ct) => {
          const res = await modelSchemaAPI.getCancerType(ct)
          return [ct, res.data]
        }),
      )
      setSchemaByCancer(Object.fromEntries(entries))
    } catch (err) {
      setError(parseApiError(err, t('run.errors.loadFailed')))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadInitial()
  }, [t])

  const selectedPatient = patients.find((p) => String(p.id) === selectedPatientId)
  const selectedCancerSchema = selectedPatient ? schemaByCancer[selectedPatient.cancer_type] : null
  const availableDrugs = selectedCancerSchema?.available_drugs || []

  const toggleDrug = (drug) => {
    setSelectedDrugs((prev) => (prev.includes(drug) ? prev.filter((d) => d !== drug) : [...prev, drug]))
  }

  const submitPrediction = async () => {
    setValidationError('')
    setError(null)
    setResult(null)
    if (!selectedPatientId) {
      setValidationError(t('run.validation.selectPatient'))
      return
    }
    setPredictionState('running')
    setRunning(true)
    try {
      const payload = { model_patient_id: Number(selectedPatientId) }
      if (selectedDrugs.length > 0) payload.drugs = selectedDrugs
      const res = await modelPredictionAPI.create(payload)
      setResult(res.data)
      setPredictionState('done')
    } catch (err) {
      setError(parseApiError(err, t('run.errors.predictionFailed')))
      setPredictionState('failed')
    } finally {
      setRunning(false)
    }
  }

  const sortedRows = useMemo(() => {
    const rows = [...(result?.per_drug || [])]
    rows.sort((a, b) => Number(b.response_probability) - Number(a.response_probability))
    return rows
  }, [result])

  const resultColumns = [
    { key: 'drug', id: 'drug', label: t('history.table.therapy') },
    {
      key: 'response_probability',
      id: 'response_probability',
      label: t('history.table.responseProbability'),
      render: (prob) => <Badge variant="success">{percentFormatter.format(Number(prob))}</Badge>,
    },
  ]

  return (
    <AppLayout>
      <PageHeader title={t('run.pageTitle')} subtitle={t('run.pageSubtitle')}>
        <Link to="/model-predictions/history">
          <Button variant="secondary">{t('run.viewHistory')}</Button>
        </Link>
      </PageHeader>

      {loading && <Loading />}
      {!loading && error?.status === 403 && <ForbiddenState />}
      {!loading && error && error?.status !== 403 && <ApiErrorState error={error} />}
      {!loading && !error && patients.length === 0 && (
        <EmptyState icon="👥" message={t('run.emptyPatients')} />
      )}

      {!loading && !error && patients.length > 0 && (
        <>
          <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
            <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>{t('run.setupTitle')}</h2>

            <Select
              label={t('run.selectPatient')}
              value={selectedPatientId}
              onChange={(e) => {
                setSelectedPatientId(e.target.value)
                setSelectedDrugs([])
              }}
              disabled={running}
              options={patients.map((p) => ({
                value: String(p.id),
                label: t('run.patientOption', {
                  id: p.id,
                  cancerType: p.cancer_type,
                  age: p.clinical?.age_years ?? '—',
                  stage: p.clinical?.stage_ord ?? '—',
                }),
              }))}
              style={{ marginBottom: 'var(--spacing-lg)' }}
            />

            {selectedPatient && (
              <div style={{ marginBottom: 'var(--spacing-lg)' }}>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-md)', fontSize: 'var(--text-lg)' }}>
                  {t('run.availableTherapies')}
                </h3>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--spacing-md)' }}>
                  {availableDrugs.map((drug) => (
                    <label
                      key={drug}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 'var(--spacing-sm)',
                        padding: 'var(--spacing-sm) var(--spacing-md)',
                        border: `2px solid ${selectedDrugs.includes(drug) ? 'var(--primary)' : 'var(--border-color)'}`,
                        borderRadius: 'var(--radius-md)',
                        cursor: 'pointer',
                        backgroundColor: selectedDrugs.includes(drug) ? 'var(--primary-light)' : 'var(--bg-primary)',
                        transition: 'all var(--transition-fast)',
                      }}
                    >
                      <input
                        type="checkbox"
                        checked={selectedDrugs.includes(drug)}
                        onChange={() => toggleDrug(drug)}
                        disabled={running}
                        style={{ cursor: 'pointer' }}
                      />
                      <span style={{ color: 'var(--text-secondary)', fontWeight: 'var(--font-weight-medium)' }}>{drug}</span>
                    </label>
                  ))}
                </div>
              </div>
            )}

            {validationError && <div className="alert alert-error" style={{ marginBottom: 'var(--spacing-lg)' }}>{validationError}</div>}
            {predictionState === 'running' && (
              <div className="alert alert-info" style={{ marginBottom: 'var(--spacing-lg)' }}>
                {t('run.runningMessage')}
              </div>
            )}

            <div style={{ display: 'flex', gap: 'var(--spacing-md)' }}>
              <Button variant="primary" onClick={submitPrediction} disabled={running} block>
                {running ? t('run.runningButton') : t('run.submitButton')}
              </Button>
            </div>
          </Card>

          {result && (
            <Card>
              <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>{t('run.resultsTitle')}</h2>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--spacing-lg)', marginBottom: 'var(--spacing-2xl)' }}>
                <div style={{ padding: 'var(--spacing-lg)', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('run.predictionId')}</div>
                  <div style={{ fontSize: 'var(--text-xl)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{result.id}</div>
                </div>
                <div style={{ padding: 'var(--spacing-lg)', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('run.modelVersion')}</div>
                  <div style={{ fontSize: 'var(--text-xl)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{result.model_version || '—'}</div>
                </div>
                <div style={{ padding: 'var(--spacing-lg)', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('run.cancerType')}</div>
                  <div style={{ fontSize: 'var(--text-xl)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{result.cancer_type}</div>
                </div>
              </div>

              <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-lg)', fontSize: 'var(--text-lg)' }}>{t('run.therapyRecommendations')}</h3>
              <DataTable columns={resultColumns} data={sortedRows} />
            </Card>
          )}
        </>
      )}
    </AppLayout>
  )
}
