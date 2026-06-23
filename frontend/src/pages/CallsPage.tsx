import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getCalls } from '../api/calls'

export function CallsPage() {
  const { data: calls = [], isLoading } = useQuery({ queryKey: ['calls'], queryFn: getCalls })

  return (
    <div>
      <h2 style={{ margin: '0 0 20px', fontWeight: 700 }}>Call History</h2>
      <div style={{ background: '#fff', borderRadius: 10, boxShadow: '0 1px 4px rgba(0,0,0,.06)', overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
          <thead>
            <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
              {['Caller', 'Result', 'Duration', 'Recovery SMS', 'Lead', 'Date'].map(h => (
                <th key={h} style={{ padding: '10px 16px', textAlign: 'left', fontWeight: 600, color: '#374151', fontSize: 13 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading && (
              <tr><td colSpan={6} style={{ padding: 24, textAlign: 'center', color: '#94a3b8' }}>Loading…</td></tr>
            )}
            {!isLoading && calls.map(c => (
              <tr key={c.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                <td style={{ padding: '12px 16px', fontWeight: 500 }}>{c.from_phone}</td>
                <td style={{ padding: '12px 16px' }}>
                  <span style={{ color: c.was_answered ? '#16a34a' : '#dc2626', fontWeight: 500 }}>
                    {c.was_answered ? 'Answered' : 'Missed'}
                  </span>
                </td>
                <td style={{ padding: '12px 16px', color: '#64748b' }}>{c.duration_seconds ? `${c.duration_seconds}s` : '—'}</td>
                <td style={{ padding: '12px 16px' }}>
                  <span style={{ color: c.missed_call_recovery_triggered ? '#16a34a' : '#94a3b8' }}>
                    {c.missed_call_recovery_triggered ? 'Sent' : '—'}
                  </span>
                </td>
                <td style={{ padding: '12px 16px' }}>
                  {c.lead_id ? (
                    <Link to={`/leads/${c.lead_id}`} style={{ color: '#2563eb', textDecoration: 'none' }}>View lead</Link>
                  ) : '—'}
                </td>
                <td style={{ padding: '12px 16px', color: '#64748b' }}>{new Date(c.created_at).toLocaleString()}</td>
              </tr>
            ))}
            {!isLoading && calls.length === 0 && (
              <tr><td colSpan={6} style={{ padding: 24, textAlign: 'center', color: '#94a3b8' }}>No calls yet</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
