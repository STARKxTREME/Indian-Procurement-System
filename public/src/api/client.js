const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000/api'

function getToken() {
  return localStorage.getItem('ips_token')
}

async function request(path, { method = 'GET', body, auth = true } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (auth) {
    const token = getToken()
    if (token) headers.Authorization = `Bearer ${token}`
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`)
  }
  return data
}

export const api = {
  signup: (payload) => request('/auth/signup', { method: 'POST', body: payload, auth: false }),
  login: (payload) => request('/auth/login', { method: 'POST', body: payload, auth: false }),
  me: () => request('/auth/me'),

  listConversations: () => request('/conversations'),
  getConversation: (id) => request(`/conversations/${id}`),
  createConversation: (text) => request('/conversations', { method: 'POST', body: { text } }),
  addMessage: (id, text) => request(`/conversations/${id}/messages`, { method: 'POST', body: { text } }),
  deleteConversation: (id) => request(`/conversations/${id}`, { method: 'DELETE' }),
}

export function saveToken(token) {
  localStorage.setItem('ips_token', token)
}

export function clearToken() {
  localStorage.removeItem('ips_token')
}

export function getStoredToken() {
  return getToken()
}
