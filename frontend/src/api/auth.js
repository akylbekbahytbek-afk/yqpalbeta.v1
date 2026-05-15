import api from './client'

export const authAPI = {
  login: (email, password) =>
    api.post('/auth/login', { email, password }),
  
  logout: () =>
    api.post('/auth/logout'),
  
  getCurrentUser: () =>
    api.get('/auth/me')
}

export const modelSchemaAPI = {
  get: () => api.get('/model-schema'),
  listCancerTypes: () => api.get('/model-schema/cancer-types'),
  getCancerType: (cancerType) => api.get(`/model-schema/${encodeURIComponent(cancerType)}`),
}

export const modelPatientAPI = {
  create: (data) => api.post('/model-patients', data),
  list: () => api.get('/model-patients'),
  update: (id, data) => api.patch(`/model-patients/${id}`, data),
  delete: (id) => api.delete(`/model-patients/${id}`),
}

export const modelPredictionAPI = {
  create: (data) => api.post('/model-predictions', data),
  list: (modelPatientId) =>
    modelPatientId
      ? api.get(`/model-predictions?model_patient_id=${modelPatientId}`)
      : api.get('/model-predictions'),
  get: (id) => api.get(`/model-predictions/${id}`),
  getRecommendations: (predictionId) =>
    api.get(`/model-predictions/${predictionId}/recommendations`),
  generateRecommendations: (predictionId) =>
    api.post(`/model-predictions/${predictionId}/recommendations`),
}

export const analyticsAPI = {
  getDirectorDashboard: () =>
    api.get('/analytics/director/dashboard'),
  
  getDoctorDashboard: () =>
    api.get('/analytics/doctor/dashboard'),
}

export const directorsAPI = {
  listDoctors: () =>
    api.get('/directors/doctors'),
  
  createDoctor: (data) =>
    api.post('/directors/doctors', data),
}

export const adminAPI = {
  createDirector: (data) =>
    api.post('/admin/directors', data),

  createDoctor: (data) =>
    api.post('/admin/doctors', data),

  listUsers: (filters = {}) =>
    api.get('/admin/users', { params: filters }),

  updateUserActive: (userId, isActive) =>
    api.patch(`/admin/users/${userId}/active`, { is_active: isActive }),
}

export const auditAPI = {
  list: (filters = {}) =>
    api.get('/audit', { params: filters }),
}
