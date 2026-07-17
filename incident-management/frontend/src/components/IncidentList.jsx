import { Badge } from './constants'

export default function IncidentList({ incidents, selectedId, onSelect }) {
  if (incidents.length === 0) {
    return <p className="muted">No incidents yet. Report one to get started.</p>
  }
  return (
    <ul className="incident-list">
      {incidents.map((i) => (
        <li
          key={i.id}
          className={`incident-item ${i.id === selectedId ? 'active' : ''}`}
          onClick={() => onSelect(i)}
        >
          <div className="incident-top">
            <span className="incident-title">{i.title}</span>
            <Badge kind="severity" value={i.severity} />
          </div>
          <div className="incident-meta">
            <Badge kind="category" value={i.category} />
            <Badge kind="status" value={i.status} />
            <span className="id">#{i.id}</span>
          </div>
        </li>
      ))}
    </ul>
  )
}
