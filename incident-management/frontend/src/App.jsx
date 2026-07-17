import { useEffect, useState } from 'react'
import { api } from './api'
import IncidentForm from './components/IncidentForm'
import IncidentList from './components/IncidentList'
import IncidentDetail from './components/IncidentDetail'

export default function App() {
  const [incidents, setIncidents] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  async function load() {
    try {
      setLoading(true)
      const data = await api.listIncidents()
      setIncidents(data)
      setError(null)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function handleCreate(payload) {
    const created = await api.createIncident(payload)
    setIncidents((prev) => [created, ...prev])
    setSelected(created)
  }

  async function handleUpdate(id, patch) {
    const updated = await api.updateIncident(id, patch)
    setIncidents((prev) => prev.map((i) => (i.id === id ? updated : i)))
    setSelected(updated)
  }

  async function handleReanalyze(id) {
    const updated = await api.reanalyze(id)
    setIncidents((prev) => prev.map((i) => (i.id === id ? updated : i)))
    setSelected(updated)
  }

  async function handleDelete(id) {
    await api.deleteIncident(id)
    setIncidents((prev) => prev.filter((i) => i.id !== id))
    if (selected?.id === id) setSelected(null)
  }

  const stats = incidents.reduce(
    (acc, i) => {
      acc[i.severity] = (acc[i.severity] || 0) + 1
      if (i.status !== 'resolved' && i.status !== 'closed') acc.open += 1
      return acc
    },
    { open: 0 }
  )

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>🛡️ AI Incident Management</h1>
          <p className="subtitle">
            Auto-classification, resolution suggestions & summaries
          </p>
        </div>
        <div className="stats">
          <span className="stat critical">{stats.critical || 0} critical</span>
          <span className="stat high">{stats.high || 0} high</span>
          <span className="stat open">{stats.open} open</span>
        </div>
      </header>

      {error && <div className="banner error">{error}</div>}

      <div className="layout">
        <section className="col">
          <IncidentForm onCreate={handleCreate} />
        </section>
        <section className="col">
          <h2>Incidents</h2>
          {loading ? (
            <p className="muted">Loading…</p>
          ) : (
            <IncidentList
              incidents={incidents}
              selectedId={selected?.id}
              onSelect={setSelected}
            />
          )}
        </section>
        <section className="col">
          {selected ? (
            <IncidentDetail
              incident={selected}
              onUpdate={handleUpdate}
              onReanalyze={handleReanalyze}
              onDelete={handleDelete}
            />
          ) : (
            <div className="placeholder">Select an incident to view details</div>
          )}
        </section>
      </div>
    </div>
  )
}
