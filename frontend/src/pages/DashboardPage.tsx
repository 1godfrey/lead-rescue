import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getLeads } from '../api/leads'
import { getCalls } from '../api/calls'
import { UrgencyBadge } from '../components/UrgencyBadge'
import { StatusBadge } from '../components/StatusBadge'

function MetricCard({ label, value }: { label: string; value: number }) {
  return (
    <div style={{ background: '#fff', borderRadius: 10, padding: '20px 24px', boxShadow: '0 1px 4px rgba(0,0,0,.06)', minWidth: 140 }}>
      <div style={{ fontSize: 28, fontWeight: 700, color: '#1e293b' }}>{value}</div>
      <div style={{ fontSize: 13, color: '#64748b', marginTop: 4 }}>{label}</div>
    </div>
  )
}

export function DashboardPage() {
  const { data: leads = [] } = useQuery({ queryKey: ['leads'], queryFn: () => getLeads() })
  const { data: calls = [] } = useQuery({ queryKey: ['calls'], queryFn: getCalls })

  const today = new Date().toDateString()
  const newLeads = leads.filter(l => l.status === 'new').length
  const qualified = leads.filter(l => l.status === 'qualified' || l.qualified).length
  const missedToday = calls.filter(c => !c.was_answered && new Date(c.created_at).toDateString() === today).length
  const recent = [...leads].sort((a, b) => b.created_at.localeCompare(a.created_at)).slice(0, 8)

  return (
    <div>
      <h2 style={{ margin: '0 0 24px', fontWeight: 700 }}>Dashboard</h2>
      <div style={{ display: 'flex', gap: 16, marginBottom: 32, flexWrap: 'wrap' }}>
        <MetricCard label="Total Leads" value={leads.length} />
        <MetricCard label="New Leads" value={newLeads} />
        <MetricCard label="Qualified" value={qualified} />
        <MetricCard label="Missed Calls Today" value={missedToday} />
      </div>
      <h3 style={{ margin: '0 0 12px', fontWeight: 600, fontSize: 16 }}>Recent Leads</h3>
      <div style={{ background: '#fff', borderRadius: 10, boxShadow: '0 1px 4px rgba(0,0,0,.06)', overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
          <thead>
            <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
              {['Phone', 'Service', 'Urgency', 'Status', 'Score', 'Created'].map(h => (
                <th key={h} style={{ padding: '10px 16px', textAlign: 'left', fontWeight: 600, color: '#374151', fontSize: 13 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {recent.map(lead => (
              <tr key={lead.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                <td style={{ padding: '12px 16px' }}>
                  <Link to={`/leads/${lead.id}`} style={{ color: '#2563eb', textDecoration: 'none', fontWeight: 500 }}>
                    {lead.primary_phone}
                  </Link>
                </td>
                <td style={{ padding: '12px 16px' }}>{lead.service_type ?? '—'}</td>
                <td style={{ padding: '12px 16px' }}><UrgencyBadge urgency={lead.urgency} /></td>
                <td style={{ padding: '12px 16px' }}><StatusBadge status={lead.status} /></td>
                <td style={{ padding: '12px 16px' }}>{lead.qualification_score ?? '—'}</td>
                <td style={{ padding: '12px 16px', color: '#64748b' }}>{new Date(lead.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
            {recent.length === 0 && (
              <tr><td colSpan={6} style={{ padding: 24, textAlign: 'center', color: '#94a3b8' }}>No leads yet</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
