export const SEVERITIES = ['critical', 'high', 'medium', 'low']
export const STATUSES = ['open', 'investigating', 'resolved', 'closed']
export const CATEGORIES = [
  'infrastructure',
  'network',
  'security',
  'database',
  'application',
  'other',
]

export function Badge({ kind, value }) {
  return <span className={`badge ${kind} ${value}`}>{value}</span>
}
