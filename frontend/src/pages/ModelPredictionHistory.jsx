import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { modelPatientAPI, modelPredictionAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, EmptyState, ForbiddenState, Loading } from '../components/States'
import { PageHeader, Card, Select, Badge, Button, DataTable } from '../components/ui'

export const ModelPredictionHistory = () => {
  const { t, i18n } = useTranslation('predictions')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [predictions, setPredictions] = useState([])
  const [patientsById, setPatientsById] = useState({})
  const [drugFilter, setDrugFilter] = useState('')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      setError(null)
      try {
        const [predRes, patientRes] = await Promise.all([
          modelPredictionAPI.list(),
          modelPatientAPI.list(),
        ])
        const patientMap = {}
        for (const patient of patientRes.data) {
          patientMap[patient.id] = patient
        }
        setPatientsById(patientMap)
        setPredictions(predRes.data)
      } catch (err) {
        setError(parseApiError(err, t('history.errors.loadFailed')))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [t])

  const allDrugs = useMemo(() => {
    const names = new Set()
    for (const prediction of predictions) {
      for (const drug of prediction.requested_drugs || []) {
        names.add(drug)
      }
    }
    return Array.from(names).sort()
  }, [predictions])

  const filtered = useMemo(() => {
    if (!drugFilter) return predictions
    return predictions.filter((prediction) => (prediction.requested_drugs || []).includes(drugFilter))
  }, [predictions, drugFilter])

  const locale = i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US'

  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(locale),
    [locale],
  )

  const percentFormatter = useMemo(
    () => new Intl.NumberFormat(locale, {
      style: 'percent',
      maximumFractionDigits: 0,
    }),
    [locale],
  )

  const historyColumns = [
    { key: 'id', id: 'id', label: t('history.table.id') },
    {
      key: 'created_at',
      id: 'created_at',
      label: t('history.table.date'),
      render: (date) => (date ? dateFormatter.format(new Date(date)) : t('history.table.notAvailable')),
    },
    {
      key: 'model_patient_id',
      id: 'model_patient_id',
      label: t('history.table.patient'),
      render: (id) => {
        const patient = patientsById[id]
        return `#${id}${patient ? ` (${patient.cancer_type})` : ''}`
      },
    },
    {
      key: 'requested_drugs',
      id: 'requested_drugs',
      label: t('history.table.therapies'),
      render: (drugs) => (drugs && drugs.length > 0 ? drugs.join(', ') : t('history.table.notAvailable')),
    },
    {
      key: 'per_drug',
      id: 'per_drug',
      label: t('history.table.topResult'),
      render: (results) => {
        if (!results || results.length === 0) return t('history.table.notAvailable')
        const best = results.reduce((a, b) => (Number(b.response_probability) > Number(a.response_probability) ? b : a))
        return (
          <Badge variant="success">
            {best.drug}: {percentFormatter.format(Number(best.response_probability))}
          </Badge>
        )
      },
    },
    {
      key: 'action',
      id: 'action',
      label: t('history.table.action'),
      render: (_, row) => {
        if (!row || !row.id) return t('history.table.notAvailable')
        return (
          <Link to={`/model-predictions/${row.id}`}>
            <Button size="sm" variant="primary">
              {t('history.table.view')}
            </Button>
          </Link>
        )
      },
    },
  ]

  return (
    <AppLayout>
      <PageHeader title={t('history.pageTitle')} subtitle={t('history.pageSubtitle')} />

      {loading && <Loading />}
      {!loading && error?.status === 403 && <ForbiddenState />}
      {!loading && error && error?.status !== 403 && <ApiErrorState error={error} />}

      {!loading && !error && (
        <Card>
          <div style={{ marginBottom: 'var(--spacing-lg)' }}>
            <Select
              label={t('history.filterByTherapy')}
              value={drugFilter}
              onChange={(e) => setDrugFilter(e.target.value)}
              options={[
                { value: '', label: t('history.allTherapies') },
                ...allDrugs.map((drug) => ({ value: drug, label: drug })),
              ]}
            />
          </div>

          {filtered.length === 0 ? (
            <EmptyState icon="📭" title={t('history.emptyTitle')} message={t('history.emptyMessage')} />
          ) : (
            <DataTable columns={historyColumns} data={filtered} />
          )}
        </Card>
      )}
    </AppLayout>
  )
}
