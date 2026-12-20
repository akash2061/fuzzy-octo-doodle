import { API_BASE_URL, API_ENDPOINTS } from './endpoints'

const ACCESS_TOKEN_STORAGE_KEY = 'chess_access_token'
const JSON_CONTENT_TYPE = 'application/json'

export function getStoredToken() {
  return localStorage.getItem(ACCESS_TOKEN_STORAGE_KEY)
}

export function setStoredToken(accessToken) {
  if (accessToken) {
    localStorage.setItem(ACCESS_TOKEN_STORAGE_KEY, accessToken)
    return
  }
  localStorage.removeItem(ACCESS_TOKEN_STORAGE_KEY)
}

function extractErrorMessage(responseBody, fallbackMessage) {
  if (!responseBody) {
    return fallbackMessage
  }
  if (typeof responseBody.detail === 'string') {
    return responseBody.detail
  }
  if (typeof responseBody.message === 'string') {
    return responseBody.message
  }
  const firstErrorField = Object.keys(responseBody)[0]
  if (firstErrorField) {
    const fieldValue = responseBody[firstErrorField]
    if (Array.isArray(fieldValue) && fieldValue.length > 0) {
      return `${firstErrorField}: ${fieldValue[0]}`
    }
    if (typeof fieldValue === 'string') {
      return `${firstErrorField}: ${fieldValue}`
    }
  }
  return fallbackMessage
}

function buildRequestHeaders(requiresAuth) {
  const headers = { 'Content-Type': JSON_CONTENT_TYPE }
  if (requiresAuth) {
    const accessToken = getStoredToken()
    if (accessToken) {
      headers.Authorization = `Bearer ${accessToken}`
    }
  }
  return headers
}

function appendQueryParam(path, key, value) {
  if (!value) {
    return path
  }
  return `${path}?${key}=${encodeURIComponent(value)}`
}

export async function apiRequest(path, { method = 'GET', body, auth = true } = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: buildRequestHeaders(auth),
    body: body ? JSON.stringify(body) : undefined,
  })

  const responseIsJson = response.headers.get('content-type')?.includes(JSON_CONTENT_TYPE)
  const responseBody = responseIsJson ? await response.json() : null

  if (!response.ok) {
    const apiError = new Error(
      extractErrorMessage(responseBody, `Request failed (${response.status})`)
    )
    apiError.status = response.status
    apiError.data = responseBody
    throw apiError
  }

  return responseBody
}

export const authApi = {
  register: (payload) =>
    apiRequest(API_ENDPOINTS.AUTH.REGISTER, { method: 'POST', body: payload, auth: false }),
  login: (payload) =>
    apiRequest(API_ENDPOINTS.AUTH.LOGIN, { method: 'POST', body: payload, auth: false }),
  logout: () => apiRequest(API_ENDPOINTS.AUTH.LOGOUT, { method: 'POST' }),
  fetchCurrentUser: () => apiRequest(API_ENDPOINTS.USERS.ME),
  updateProfile: (payload) =>
    apiRequest(API_ENDPOINTS.USERS.ME, { method: 'PATCH', body: payload }),
  changePassword: (payload) =>
    apiRequest(API_ENDPOINTS.AUTH.CHANGE_PASSWORD, { method: 'POST', body: payload }),
}

export const moderationApi = {
  createReport: (payload) =>
    apiRequest(API_ENDPOINTS.REPORTS.CREATE, { method: 'POST', body: payload }),
  fetchMyReports: () => apiRequest(API_ENDPOINTS.REPORTS.MINE),
  fetchAdminReports: (statusFilter) =>
    apiRequest(appendQueryParam(API_ENDPOINTS.ADMIN.REPORTS, 'status', statusFilter)),
  reviewReport: (reportId, payload) =>
    apiRequest(API_ENDPOINTS.ADMIN.REPORT_DETAIL(reportId), { method: 'PATCH', body: payload }),
  fetchAdminUsers: (usernameQuery = '') =>
    apiRequest(appendQueryParam(API_ENDPOINTS.ADMIN.USERS, 'query', usernameQuery)),
  suspendUser: (userId) =>
    apiRequest(API_ENDPOINTS.ADMIN.SUSPEND_USER(userId), { method: 'POST' }),
  restoreUser: (userId) =>
    apiRequest(API_ENDPOINTS.ADMIN.RESTORE_USER(userId), { method: 'POST' }),
}
