import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import {
  ArcElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
} from 'chart.js'
import { Line, Pie } from 'react-chartjs-2'
import { analyticsAPI } from '../api/auth'
import { parseApiError } from '../api/client'
import { AppLayout } from '../components/AppLayout'
import { ApiErrorState, Loading } from '../components/States'
import { Card, DataTable, StatCard } from '../components/ui'
import '../styles/Dashboard.css'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
)

export const DoctorDashboard = () => {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const { t, i18n } = useTranslation('dashboard')

  useEffect(() => {
    const loadDashboard = async () => {
      setLoading(true)
      setError(null)
      try {
        const response = await analyticsAPI.getDoctorDashboard()
        setAnalytics(response.data)
      } catch (err) {
        setError(parseApiError(err, t('doctor.errors.loadFailed')))
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [t])

  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(i18n.language === 'kk' ? 'kk-KZ' : i18n.language === 'ru' ? 'ru-RU' : 'en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }),
    [i18n.language],
  )

  const statusLabels = useMemo(
    () => ({
      done: t('status.done'),
      running: t('status.running'),
      failed: t('status.failed'),
    }),
    [t],
  )

  const recentPredictionsData = useMemo(() => {
    if (!analytics?.recent_predictions) return []
    return analytics.recent_predictions.map((pred) => ({
      ...pred,
      response_prob: pred.response_prob ? pred.response_prob.toFixed(2) : '—',
    }))
  }, [analytics])

  const cancerChartData = useMemo(() => {
    if (!analytics?.cancer_type_distribution) return null
    const labels = Object.keys(analytics.cancer_type_distribution)
    const data = Object.values(analytics.cancer_type_distribution)

    return {
      labels,
      datasets: [{
        label: t('doctor.charts.patientsByCancerType'),
        data,
        backgroundColor: [
          'rgba(255, 99, 132, 0.6)',
          'rgba(54, 162, 235, 0.6)',
        ],
        borderColor: [
          'rgba(255, 99, 132, 1)',
          'rgba(54, 162, 235, 1)',
        ],
        borderWidth: 1,
      }],
    }
  }, [analytics, t])

  const timelineChartData = useMemo(() => {
    if (!analytics?.predictions_over_time) return null
    const labels = analytics.predictions_over_time.map((item) => item.date)
    const data = analytics.predictions_over_time.map((item) => item.prediction_count)

    return {
      labels,
      datasets: [{
        label: t('doctor.charts.predictions'),
        data,
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.1)',
        borderWidth: 2,
        fill: true,
        tension: 0.4,
        pointRadius: 3,
        pointBackgroundColor: 'rgb(75, 192, 192)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
      }],
    }
  }, [analytics, t])

  if (loading) return <AppLayout title={t('doctor.title')}><Loading /></AppLayout>
  if (error) return <AppLayout title={t('doctor.title')}><ApiErrorState error={error} /></AppLayout>

  return (
    <AppLayout title={t('doctor.title')}>
      <div style={{ display: 'grid', gap: '2rem' }}>
        <div className="dashboard-welcome">
          <h1>{t('doctor.title')}</h1>
          <p>{t('doctor.subtitle')}</p>
        </div>

        <div className="dashboard-stats-container">
          <StatCard icon="👥" label={t('doctor.stats.myPatients')} value={analytics?.patient_count || 0} />
          <StatCard icon="📊" label={t('doctor.stats.predictionsMade')} value={analytics?.prediction_count || 0} />
          <StatCard icon="🎯" label={t('doctor.stats.thisWeek')} value={analytics?.predictions_this_week || 0} />
        </div>

        <div className="dashboard-charts-container">
          {cancerChartData && (
            <Card>
              <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('doctor.charts.patientDistribution')}</h2>
              <div style={{ position: 'relative', height: '300px', display: 'flex', justifyContent: 'center' }}>
                <div style={{ width: '100%', maxWidth: '400px' }}>
                  <Pie data={cancerChartData} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }} />
                </div>
              </div>
            </Card>
          )}

          {timelineChartData && (
            <Card>
              <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('doctor.charts.predictionsOverTime')}</h2>
              <div style={{ position: 'relative', height: '300px' }}>
                <Line data={timelineChartData} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } }, scales: { y: { beginAtZero: true } } }} />
              </div>
            </Card>
          )}
        </div>

        {recentPredictionsData.length > 0 && (
          <Card>
            <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('doctor.recentPredictions')}</h2>
            <DataTable
              columns={[
                { key: 'patient_name', id: 'patient_name', label: t('table.patient') },
                { key: 'therapy', id: 'therapy', label: t('table.therapy') },
                {
                  key: 'status',
                  id: 'status',
                  label: t('table.status'),
                  render: (val) => (
                    <span style={{
                      padding: '0.25rem 0.75rem',
                      borderRadius: '0.375rem',
                      fontSize: '0.875rem',
                      fontWeight: '500',
                      backgroundColor: val === 'done' ? '#d1fae5' : val === 'running' ? '#dbeafe' : '#fee2e2',
                      color: val === 'done' ? '#065f46' : val === 'running' ? '#0c4a6e' : '#7f1d1d',
                    }}
                    >
                      {statusLabels[val] || t('status.unknown')}
                    </span>
                  ),
                },
                { key: 'response_prob', id: 'response_prob', label: t('table.response'), render: (val) => val },
                { key: 'created_at', id: 'created_at', label: t('table.date'), render: (val) => dateFormatter.format(new Date(val)) },
              ]}
              data={recentPredictionsData}
            />
          </Card>
        )}

        {recentPredictionsData.length === 0 && (
          <Card>
            <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-tertiary)' }}>
              <p>{t('doctor.emptyRecentPredictions')}</p>
            </div>
          </Card>
        )}
      </div>
    </AppLayout>
  )
}
