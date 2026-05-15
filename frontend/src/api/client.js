import axios from 'axios'
import i18n from '../i18n'

const RAW_API_URL = import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || ''
const API_PREFIX = '/api/v1'
const TOKEN_KEY = 'token'

const normalizeApiOrigin = (value) =>
  (value || '')
    .replace(/\/+$/, '')
    .replace(/\/api(?:\/v1)?$/, '')

const API_URL = `${normalizeApiOrigin(RAW_API_URL)}${API_PREFIX}`

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token)
export const clearToken = () => localStorage.removeItem(TOKEN_KEY)

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error?.response?.status
    const url = error?.config?.url || ''
    const isAuthEndpoint = url.includes('/auth/login')
    if (status === 401 && !isAuthEndpoint) {
      clearToken()
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)

export const parseApiError = (error, fallback = 'Request failed') => {
  const status = error?.response?.status
  const data = error?.response?.data
  const detail = typeof data?.detail === 'string' ? data.detail : fallback
  const requestId = data?.request_id || null
  const errorCode = data?.error_code || null
  return {
    status,
    detail,
    requestId,
    errorCode,
    raw: data,
  }
}

const getTranslator = (translator = i18n) => translator?.t?.bind(translator) || ((key) => key)

export const parseLoginError = (error, translator = i18n) => {
  const t = getTranslator(translator)
  const parsed = parseApiError(error, t('auth:errors.loginFailed'))
  const normalizedDetail = typeof parsed.detail === 'string' ? parsed.detail.toLowerCase() : ''

  if (!error?.response) {
    return {
      ...parsed,
      detail: t('auth:errors.serverUnavailable'),
    }
  }

  if (parsed.errorCode === 'user_not_found' || normalizedDetail === 'user_not_found') {
    return {
      ...parsed,
      detail: t('auth:errors.userNotFound'),
    }
  }

  if (parsed.errorCode === 'invalid_password' || normalizedDetail === 'invalid_password') {
    return {
      ...parsed,
      detail: t('auth:errors.incorrectPassword'),
    }
  }

  if (parsed.status === 429 || parsed.errorCode === 'rate_limited') {
    return {
      ...parsed,
      detail: t('auth:errors.tooManyAttempts'),
    }
  }

  if (parsed.status === 401) {
    return {
      ...parsed,
      detail: t('auth:errors.invalidCredentials'),
    }
  }

  return parsed
}

export const getApiBaseUrl = () => API_URL

export default api
