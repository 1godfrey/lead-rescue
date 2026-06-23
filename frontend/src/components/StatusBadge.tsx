import type { LeadStatus } from '../types'

const colors: Record<string, string> = {
  new: '#2563eb',
  waiting_on_customer: '#7c3aed',
  qualified: '#0891b2',
  booked: '#16a34a',
  lost: '#64748b',
}

const labels: Record<string, string> = {
  new: 'New',
  waiting_on_customer: 'Waiting',
  qualified: 'Qualified',
  booked: 'Booked',
  lost: 'Lost',
}

export function StatusBadge({ status }: { status: LeadStatus }) {
  return (
    <span style={{
      display: 'inline-block',
      padding: '2px 8px',
      borderRadius: 12,
      fontSize: 12,
      fontWeight: 600,
      color: '#fff',
      background: colors[status] ?? '#64748b',
    }}>
      {labels[status] ?? status}
    </span>
  )
}
