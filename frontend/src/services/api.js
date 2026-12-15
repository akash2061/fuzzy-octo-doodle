const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'

const TOKEN_KEY = 'chess_access_token'

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

function extractErrorMessage(data, fallback) {
  if (!data) return fallback
  if (typeof data.detail === 'string') return data.detail
  if (typeof data.message === 'string') return data.message
  const firstKey = Object.keys(data)[0]
  if (firstKey) {
    const val = data[firstKey]
    if (Array.isArray(val) && val.length > 0) return `${firstKey}: ${val[0]}`
    if (typeof val === 'string') return `${firstKey}: ${val}`
  }
  return fallback
}

export async function apiRequest(path, { method = 'GET', body, auth = true } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (auth) {
    const token = getStoredToken()
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  const isJson = response.headers.get('content-type')?.includes('application/json')
  const data = isJson ? await response.json() : null

  if (!response.ok) {
    const err = new Error(extractErrorMessage(data, `Request failed (${response.status})`))
    err.status = response.status
    err.data = data
    throw err
  }

  return data
}

export const authApi = {
  register: (payload) => apiRequest('/auth/register', { method: 'POST', body: payload, auth: false }),
  login: (payload) => apiRequest('/auth/login', { method: 'POST', body: payload, auth: false }),
  logout: () => apiRequest('/auth/logout', { method: 'POST' }),
  me: () => apiRequest('/users/me'),
  updateProfile: (payload) => apiRequest('/users/me', { method: 'PATCH', body: payload }),
  changePassword: (payload) => apiRequest('/auth/change-password', { method: 'POST', body: payload }),
}

export const moderationApi = {
  createReport: (payload) => apiRequest('/reports', { method: 'POST', body: payload }),
  myReports: () => apiRequest('/reports/mine'),
  adminReports: (statusFilter) =>
    apiRequest(`/admin/reports${statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : ''}`),
  reviewReport: (reportId, payload) =>
    apiRequest(`/admin/reports/${reportId}`, { method: 'PATCH', body: payload }),
  adminUsers: (query = '') =>
    apiRequest(`/admin/users${query ? `?query=${encodeURIComponent(query)}` : ''}`),
  suspendUser: (userId) => apiRequest(`/admin/users/${userId}/suspend`, { method: 'POST' }),
  restoreUser: (userId) => apiRequest(`/admin/users/${userId}/restore`, { method: 'POST' }),
}
