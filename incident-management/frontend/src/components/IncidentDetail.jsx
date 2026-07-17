import { Badge, SEVERITIES, STATUSES, CATEGORIES } from './constants'

export default function IncidentDetail({
  incident,
  onUpdate,
  onReanalyze,
  onDelete,
}) {
  const i = incident
  return (
    <div className="card detail">
      <div className="detail-head">
        <h2>{i.title}</h2>
        <span className="id">#{i.id}</span>
      </div>

      <div className="badge-row">
        <Badge kind="severity" value={i.severity} />
        <Badge kind="category" value={i.category} />
        <Badge kind="status" value={i.status} />
      </div>

      <p className="ai-label">Description</p>
      <p className="ai-text">{i.description || <em>No description</em>}</p>

      {i.ai_summary && (
        <>
          <p className="ai-label">🤖 AI Summary</p>
          <p className="ai-text">{i.ai_summary}</p>
        </>
      )}

      {i.ai_suggested_resolution && (
        <>
          <p className="ai-label">🛠️ Suggested Resolution</p>
          <p className="ai-text">{i.ai_suggested_resolution}</p>
        </>
      )}

      <div className="controls">
        <div className="control">
          <label>Status</label>
          <select
            value={i.status}
            onChange={(e) => onUpdate(i.id, { status: e.target.value })}
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <div className="control">
          <label>Severity</label>
          <select
            value={i.severity}
            onChange={(e) => onUpdate(i.id, { severity: e.target.value })}
          >
            {SEVERITIES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <div className="control">
          <label>Category</label>
          <select
            value={i.category}
            onChange={(e) => onUpdate(i.id, { category: e.target.value })}
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="detail-actions">
        <button className="secondary" onClick={() => onReanalyze(i.id)}>
          ✨ Re-run AI
        </button>
        <button className="danger" onClick={() => onDelete(i.id)}>
          Delete
        </button>
      </div>
    </div>
  )
}
