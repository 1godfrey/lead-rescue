import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useLeads } from '../hooks/useLeads'
import { UrgencyBadge } from '../components/UrgencyBadge'
import { StatusBadge } from '../components/StatusBadge'

const STATUS_OPTIONS = ['', 'new', 'waiting_on_customer', 'qualified', 'booked', 'lost']

export function LeadsPage() {
  const [status, setStatus] = useState('')
  const [search, setSearch] = useState('')
  const { data: leads = [], isLoading } = useLeads({ status: status || undefined, search: search || undefined })

  return (
    <div>
      <h2 style={{ margin: '0 0 20px', fontWeight: 700 }}>Leads</h2>
      <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
        <input
          style={inputStyle}
          placeholder="Search phone or name…"
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        <select style={inputStyle} value={status} onChange={e => setStatus(e.target.value)}>
          {STATUS_OPTIONS.map(s => (
            <option key={s} value={s}>{s ? s.replace(/_/g, ' ') : 'All statuses'}</option>
          ))}
        </select>
      </div>
      <div style={{ background: '#fff', borderRadius: 10, boxShadow: '0 1px 4px rgba(0,0,0,.06)', overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
          <thead>
            <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
              {['Phone', 'Name', 'Service', 'Urgency', 'Status', 'Score', 'Last Activity'].map(h => (
                <th key={h} style={{ padding: '10px 16px', textAlign: 'left', fontWeight: 600, color: '#374151', fontSize: 13 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading && (
              <tr><td colSpan={7} style={{ padding: 24, textAlign: 'center', color: '#94a3b8' }}>Loading…</td></tr>
            )}
            {!isLoading && leads.map(lead => (
              <tr key={lead.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                <td style={{ padding: '12px 16px' }}>
                  <Link to={`/leads/${lead.id}`} style={{ color: '#2563eb', textDecoration: 'none', fontWeight: 500 }}>
                    {lead.primary_phone}
                  </Link>
                </td>
                <td style={{ padding: '12px 16px' }}>{lead.name ?? '—'}</td>
                <td style={{ padding: '12px 16px' }}>{lead.service_type ?? '—'}</td>
                <td style={{ padding: '12px 16px' }}><UrgencyBadge urgency={lead.urgency} /></td>
                <td style={{ padding: '12px 16px' }}><StatusBadge status={lead.status} /></td>
                <td style={{ padding: '12px 16px' }}>{lead.qualification_score ?? '—'}</td>
                <td style={{ padding: '12px 16px', color: '#64748b' }}>
                  {lead.last_contacted_at ? new Date(lead.last_contacted_at).toLocaleString() : new Date(lead.created_at).toLocaleString()}
                </td>
              </tr>
            ))}
            {!isLoading && leads.length === 0 && (
              <tr><td colSpan={7} style={{ padding: 24, textAlign: 'center', color: '#94a3b8' }}>No leads found</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

const inputStyle: React.CSSProperties = {
  padding: '8px 12px', borderRadius: 6, border: '1px solid #d1d5db', fontSize: 14, outline: 'none', minWidth: 200,
}
