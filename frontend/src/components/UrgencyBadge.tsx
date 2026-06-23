import type { Urgency } from '../types'

const colors: Record<string, string> = {
  high: '#dc2626',
  medium: '#d97706',
  low: '#16a34a',
  unknown: '#64748b',
}

export function UrgencyBadge({ urgency }: { urgency: Urgency | null }) {
  const label = urgency ?? 'unknown'
  return (
    <span style={{
      display: 'inline-block',
      padding: '2px 8px',
      borderRadius: 12,
      fontSize: 12,
      fontWeight: 600,
      color: '#fff',
      background: colors[label] ?? colors.unknown,
      textTransform: 'uppercase',
    }}>
      {label}
    </span>
  )
}
