import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate, useParams } from 'react-router-dom'
import { modelPredictionAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, ForbiddenState, Loading } from '../components/States'
import { Badge, Button, Card, DataTable, PageHeader, Skeleton } from '../components/ui'

export const ModelPredictionDetails = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [prediction, setPrediction] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [recommendationsLoading, setRecommendationsLoading] = useState(false)
  const [recommendationsError, setRecommendationsError] = useState(null)
  const { t, i18n } = useTranslation('predictions')

  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }),
    [i18n.language],
  )

  const percentFormatter = useMemo(
    () => new Intl.NumberFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
      style: 'percent',
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    }),
    [i18n.language],
  )

  useEffect(() => {
    const load = async () => {
      if (!id || isNaN(parseInt(id, 10))) {
        setError({ detail: t('details.errors.invalidId') })
        setLoading(false)
        return
      }
      setLoading(true)
      setError(null)
      setRecommendations(null)
      setRecommendationsError(null)
      try {
        const res = await modelPredictionAPI.get(id)
        setPrediction(res.data)
        try {
          const recommendationsRes = await modelPredictionAPI.getRecommendations(id)
          setRecommendations(recommendationsRes.data)
        } catch (recErr) {
          const parsed = parseApiError(recErr, t('details.errors.generateFailed'))
          if (parsed.status !== 404) {
            setRecommendationsError(parsed)
          }
        }
      } catch (err) {
        setError(parseApiError(err, t('details.errors.loadFailed')))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [id, t])

  const handleGenerateRecommendations = async () => {
    if (!id || isNaN(parseInt(id, 10))) {
      setRecommendationsError({ detail: t('details.errors.invalidId') })
      return
    }
    setRecommendationsLoading(true)
    setRecommendationsError(null)
    try {
      const res = await modelPredictionAPI.generateRecommendations(id)
      setRecommendations(res.data)
      setRecommendationsError(null)
    } catch (err) {
      setRecommendationsError(parseApiError(err, t('details.errors.generateFailed')))
    } finally {
      setRecommendationsLoading(false)
    }
  }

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
      <PageHeader title={t('details.pageTitle')} subtitle={t('details.pageSubtitle')}>
        <Button variant="secondary" onClick={() => navigate('/model-predictions/history')}>
          {t('details.backToHistory')}
        </Button>
      </PageHeader>

      {loading && <Loading />}
      {!loading && error?.status === 403 && <ForbiddenState />}
      {!loading && error && error?.status !== 403 && <ApiErrorState error={error} />}

      {!loading && !error && prediction && (
        <>
          <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
            <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>{t('details.metadataTitle')}</h2>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--spacing-lg)' }}>
              <div>
                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('details.predictionId')}</div>
                <div style={{ fontSize: 'var(--text-lg)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{prediction.id}</div>
              </div>
              <div>
                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('details.patient')}</div>
                <div style={{ fontSize: 'var(--text-lg)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>#{prediction.model_patient_id}</div>
              </div>
              <div>
                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('details.cancerType')}</div>
                <div style={{ fontSize: 'var(--text-lg)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{prediction.cancer_type}</div>
              </div>
              <div>
                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('details.modelVersion')}</div>
                <div style={{ fontSize: 'var(--text-lg)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>{prediction.model_version || '—'}</div>
              </div>
              <div>
                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: 'var(--spacing-sm)' }}>{t('details.created')}</div>
                <div style={{ fontSize: 'var(--text-lg)', fontWeight: 'var(--font-weight-semibold)', color: 'var(--text-primary)' }}>
                  {prediction.created_at ? dateFormatter.format(new Date(prediction.created_at)) : '—'}
                </div>
              </div>
            </div>
          </Card>

          <Card style={{ marginBottom: 'var(--spacing-2xl)' }}>
            <h2 style={{ marginBottom: 'var(--spacing-lg)', color: 'var(--text-primary)' }}>{t('details.therapyResults')}</h2>
            <DataTable columns={resultColumns} data={prediction.per_drug || []} />
          </Card>

          <Card>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--spacing-lg)' }}>
              <h2 style={{ color: 'var(--text-primary)', margin: 0 }}>🤖 {t('details.recommendationsTitle')}</h2>
              {!recommendations && !recommendationsLoading && (
                <Button variant="primary" size="sm" onClick={handleGenerateRecommendations} disabled={recommendationsLoading}>
                  {recommendationsLoading ? t('details.generating') : t('details.generateButton')}
                </Button>
              )}
            </div>

            {recommendationsLoading && (
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--spacing-lg)' }}>
                <Skeleton height="2rem" />
                <Skeleton height="2rem" />
                <Skeleton height="2rem" />
              </div>
            )}

            {recommendationsError && (
              <div
                style={{
                  padding: 'var(--spacing-md)',
                  backgroundColor: 'rgba(220, 38, 38, 0.1)',
                  borderLeft: '4px solid #dc2626',
                  borderRadius: 'var(--radius-md)',
                }}
              >
                <div style={{ color: '#b91c1c', fontWeight: 'var(--font-weight-semibold)' }}>{t('details.errors.generateTitle')}</div>
                <div style={{ color: '#991b1b', fontSize: 'var(--text-sm)', marginTop: 'var(--spacing-sm)' }}>
                  {recommendationsError.detail || t('details.errors.generateFailed')}
                </div>
              </div>
            )}

            {!recommendationsLoading && !recommendationsError && !recommendations && (
              <div
                style={{
                  padding: 'var(--spacing-lg)',
                  textAlign: 'center',
                  backgroundColor: 'var(--bg-secondary)',
                  borderRadius: 'var(--radius-md)',
                  color: 'var(--text-tertiary)',
                }}
              >
                <div style={{ marginBottom: 'var(--spacing-md)' }}>{t('details.emptyRecommendationsTitle')}</div>
                <div style={{ fontSize: 'var(--text-sm)' }}>{t('details.emptyRecommendationsMessage')}</div>
              </div>
            )}

            {!recommendationsLoading && !recommendationsError && recommendations && (
              <div>
                <div style={{ marginBottom: 'var(--spacing-2xl)' }}>
                  <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-md)', fontSize: 'var(--text-lg)' }}>🥗 {t('details.sections.nutrition')}</h3>
                  <ul style={{ paddingLeft: 'var(--spacing-lg)', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
                    {(recommendations.nutrition || []).map((item, idx) => (
                      <li key={idx} style={{ marginBottom: 'var(--spacing-sm)' }}>{item}</li>
                    ))}
                  </ul>
                </div>

                <div style={{ marginBottom: 'var(--spacing-2xl)' }}>
                  <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-md)', fontSize: 'var(--text-lg)' }}>🏃 {t('details.sections.lifestyle')}</h3>
                  <ul style={{ paddingLeft: 'var(--spacing-lg)', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
                    {(recommendations.lifestyle || []).map((item, idx) => (
                      <li key={idx} style={{ marginBottom: 'var(--spacing-sm)' }}>{item}</li>
                    ))}
                  </ul>
                </div>

                <div style={{ marginBottom: 'var(--spacing-2xl)' }}>
                  <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-md)', fontSize: 'var(--text-lg)' }}>📊 {t('details.sections.monitoring')}</h3>
                  <ul style={{ paddingLeft: 'var(--spacing-lg)', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
                    {(recommendations.monitoring || []).map((item, idx) => (
                      <li key={idx} style={{ marginBottom: 'var(--spacing-sm)' }}>{item}</li>
                    ))}
                  </ul>
                </div>

                <div
                  style={{
                    padding: 'var(--spacing-md)',
                    backgroundColor: 'var(--bg-secondary)',
                    borderRadius: 'var(--radius-md)',
                    borderLeft: '4px solid var(--primary)',
                    fontSize: 'var(--text-sm)',
                    color: 'var(--text-tertiary)',
                    fontStyle: 'italic',
                  }}
                >
                  ⚠️ {recommendations.disclaimer || t('details.disclaimerFallback')}
                </div>
              </div>
            )}
          </Card>
        </>
      )}
    </AppLayout>
  )
}
