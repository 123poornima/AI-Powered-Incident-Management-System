const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}))
    throw new Error(detail.detail || `Request failed: ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export const api = {
  listIncidents: () => request('/incidents'),
  getIncident: (id) => request(`/incidents/${id}`),
  createIncident: (data) =>
    request('/incidents', { method: 'POST', body: JSON.stringify(data) }),
  updateIncident: (id, data) =>
    request(`/incidents/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteIncident: (id) =>
    request(`/incidents/${id}`, { method: 'DELETE' }),
  reanalyze: (id) =>
    request(`/incidents/${id}/reanalyze`, { method: 'POST' }),
  analyze: (title, description) =>
    request('/ai/analyze', {
      method: 'POST',
      body: JSON.stringify({ title, description }),
    }),
}
