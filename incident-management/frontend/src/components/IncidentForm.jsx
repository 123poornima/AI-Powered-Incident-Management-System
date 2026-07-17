import { useState } from 'react'
import { api } from '../api'
import { Badge } from './constants'

export default function IncidentForm({ onCreate }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [preview, setPreview] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [err, setErr] = useState(null)

  async function handlePreview() {
    if (!title.trim()) return
    try {
      setAnalyzing(true)
      setErr(null)
      const result = await api.analyze(title, description)
      setPreview(result)
    } catch (e) {
      setErr(e.message)
    } finally {
      setAnalyzing(false)
    }
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!title.trim()) return
    try {
      setSubmitting(true)
      setErr(null)
      await onCreate({ title, description })
      setTitle('')
      setDescription('')
      setPreview(null)
    } catch (e) {
      setErr(e.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form className="card form" onSubmit={handleSubmit}>
      <h2>Report Incident</h2>
      {err && <div className="banner error">{err}</div>}

      <label>Title</label>
      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="e.g. Production API returning 500 errors"
        required
      />

      <label>Description</label>
      <textarea
        rows={5}
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        placeholder="What's happening? Include symptoms, scope, and timing."
      />

      <div className="form-actions">
        <button
          type="button"
          className="secondary"
          onClick={handlePreview}
          disabled={analyzing || !title.trim()}
        >
          {analyzing ? 'Analyzing…' : '✨ Preview AI Analysis'}
        </button>
        <button type="submit" disabled={submitting || !title.trim()}>
          {submitting ? 'Creating…' : 'Create Incident'}
        </button>
      </div>

      {preview && (
        <div className="ai-preview">
          <div className="ai-header">AI Analysis</div>
          <div className="ai-row">
            <Badge kind="severity" value={preview.severity} />
            <Badge kind="category" value={preview.category} />
          </div>
          <p className="ai-label">Summary</p>
          <p className="ai-text">{preview.summary}</p>
          <p className="ai-label">Suggested resolution</p>
          <p className="ai-text">{preview.suggested_resolution}</p>
        </div>
      )}
    </form>
  )
}
