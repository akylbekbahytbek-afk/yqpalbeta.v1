import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
} from 'chart.js'
import { Bar, Line, Pie } from 'react-chartjs-2'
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
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
)

export const DirectorDashboard = () => {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const { t, i18n } = useTranslation('dashboard')

  useEffect(() => {
    const loadDashboard = async () => {
      setLoading(true)
      setError(null)
      try {
        const response = await analyticsAPI.getDirectorDashboard()
        setAnalytics(response.data)
      } catch (err) {
        setError(parseApiError(err, t('director.errors.loadFailed')))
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

  const doctorActivityData = useMemo(() => {
    if (!analytics?.doctors_summary) return []
    return analytics.doctors_summary.map((doc) => ({
      ...doc,
      last_activity: doc.created_at ? dateFormatter.format(new Date(doc.created_at)) : t('table.notAvailable'),
    }))
  }, [analytics, dateFormatter, t])

  const cancerChartData = useMemo(() => {
    if (!analytics?.cancer_type_distribution) return null
    const labels = Object.keys(analytics.cancer_type_distribution)
    const data = Object.values(analytics.cancer_type_distribution)

    return {
      labels,
      datasets: [{
        label: t('director.charts.patientsByCancerType'),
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

  const doctorPerformanceChartData = useMemo(() => {
    if (!analytics?.predictions_by_doctor) return null
    const labels = analytics.predictions_by_doctor.map((d) => d.doctor_name)
    const data = analytics.predictions_by_doctor.map((d) => d.prediction_count)

    return {
      labels,
      datasets: [{
        label: t('director.charts.predictionsMade'),
        data,
        backgroundColor: 'rgba(54, 162, 235, 0.6)',
        borderColor: 'rgba(54, 162, 235, 1)',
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
        label: t('director.charts.predictions'),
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

  if (loading) return <AppLayout title={t('director.title')}><Loading /></AppLayout>
  if (error) return <AppLayout title={t('director.title')}><ApiErrorState error={error} /></AppLayout>

  return (
    <AppLayout title={t('director.title')}>
      <div style={{ display: 'grid', gap: '2rem' }}>
        <div className="dashboard-welcome">
          <h1>{t('director.title')}</h1>
          <p>{t('director.subtitle')}</p>
        </div>

        <div className="dashboard-stats-container">
          <StatCard icon="👨‍⚕️" label={t('director.stats.totalDoctors')} value={analytics?.doctor_count || 0} />
          <StatCard icon="👥" label={t('director.stats.totalPatients')} value={analytics?.patient_count || 0} />
          <StatCard icon="📊" label={t('director.stats.totalPredictions')} value={analytics?.prediction_count || 0} />
        </div>

        <div className="dashboard-charts-container">
          {cancerChartData && (
            <Card>
              <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('director.charts.patientDistribution')}</h2>
              <div style={{ position: 'relative', height: '300px', display: 'flex', justifyContent: 'center' }}>
                <div style={{ width: '100%', maxWidth: '400px' }}>
                  <Pie data={cancerChartData} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }} />
                </div>
              </div>
            </Card>
          )}

          {doctorPerformanceChartData && (
            <Card>
              <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('director.charts.predictionsByDoctor')}</h2>
              <div style={{ position: 'relative', height: '300px' }}>
                <Bar data={doctorPerformanceChartData} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } }, scales: { y: { beginAtZero: true } } }} />
              </div>
            </Card>
          )}

          {timelineChartData && (
            <Card>
              <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('director.charts.predictionsOverTime')}</h2>
              <div style={{ position: 'relative', height: '300px' }}>
                <Line data={timelineChartData} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } }, scales: { y: { beginAtZero: true } } }} />
              </div>
            </Card>
          )}
        </div>

        {doctorActivityData.length > 0 && (
          <Card>
            <h2 style={{ marginTop: 0, marginBottom: '1.5rem' }}>{t('director.activitySummary')}</h2>
            <DataTable
              columns={[
                { key: 'doctor_name', id: 'doctor_name', label: t('table.doctorName') },
                { key: 'patient_count', id: 'patient_count', label: t('table.patients') },
                { key: 'prediction_count', id: 'prediction_count', label: t('table.predictions') },
                { key: 'last_activity', id: 'last_activity', label: t('table.joined') },
              ]}
              data={doctorActivityData}
            />
          </Card>
        )}

        {doctorActivityData.length === 0 && (
          <Card>
            <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-tertiary)' }}>
              <p>{t('director.emptyDoctors')}</p>
            </div>
          </Card>
        )}
      </div>
    </AppLayout>
  )
}
