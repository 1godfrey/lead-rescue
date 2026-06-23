import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useLead, useLeadMessages, useLeadCalls, usePatchLead } from '../hooks/useLeads'
import { UrgencyBadge } from '../components/UrgencyBadge'
import { StatusBadge } from '../components/StatusBadge'
import type { LeadStatus } from '../types'

const STATUS_OPTIONS: LeadStatus[] = ['new', 'waiting_on_customer', 'qualified', 'booked', 'lost']

export function LeadDetailPage() {
  const { leadId } = useParams<{ leadId: string }>()
  const { data: lead, isLoading } = useLead(leadId!)
  const { data: messages = [] } = useLeadMessages(leadId!)
  const { data: calls = [] } = useLeadCalls(leadId!)
  const patch = usePatchLead()
  const [notes, setNotes] = useState('')
  const [notesEditing, setNotesEditing] = useState(false)

  if (isLoading) return <p style={{ padding: 32, color: '#64748b' }}>Loading…</p>
  if (!lead) return <p style={{ padding: 32 }}>Lead not found.</p>

  function updateStatus(status: LeadStatus) {
    patch.mutate({ id: lead!.id, payload: { status } })
  }

  function saveNotes() {
    patch.mutate({ id: lead!.id, payload: { owner_notes: notes } })
    setNotesEditing(false)
  }

  return (
    <div style={{ maxWidth: 900 }}>
      <Link to="/leads" style={{ color: '#2563eb', fontSize: 13, textDecoration: 'none' }}>← Leads</Link>
      <h2 style={{ margin: '12px 0 4px', fontWeight: 700 }}>{lead.primary_phone}</h2>
      {lead.name && <p style={{ margin: '0 0 20px', color: '#64748b' }}>{lead.name}</p>}

      {/* Summary card */}
      <div style={cardStyle}>
        <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginBottom: 12 }}>
          <div><span style={labelS}>Status</span>
            <select style={selectS} value={lead.status} onChange={e => updateStatus(e.target.value as LeadStatus)}>
              {STATUS_OPTIONS.map(s => <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>)}
            </select>
          </div>
          <div><span style={labelS}>Urgency</span><br /><UrgencyBadge urgency={lead.urgency} /></div>
          <div><span style={labelS}>Service</span><br /><span>{lead.service_type ?? '—'}</span></div>
          <div><span style={labelS}>Location</span><br /><span>{lead.location_text ?? '—'}</span></div>
          <div><span style={labelS}>Score</span><br /><span>{lead.qualification_score ?? '—'}</span></div>
        </div>
        {lead.ai_summary && (
          <div style={{ background: '#f0f9ff', borderRadius: 8, padding: 12, marginBottom: 10 }}>
            <strong style={{ fontSize: 13, color: '#0369a1' }}>AI Summary</strong>
            <p style={{ margin: '4px 0 0', fontSize: 14 }}>{lead.ai_summary}</p>
          </div>
        )}
        {lead.suggested_reply && (
          <div style={{ background: '#f0fdf4', borderRadius: 8, padding: 12 }}>
            <strong style={{ fontSize: 13, color: '#166534' }}>Suggested Reply</strong>
            <p style={{ margin: '4px 0 0', fontSize: 14 }}>{lead.suggested_reply}</p>
          </div>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginTop: 20 }}>
        {/* SMS Thread */}
        <div style={cardStyle}>
          <h3 style={sectionH}>SMS Conversation</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 340, overflowY: 'auto' }}>
            {messages.length === 0 && <p style={emptyS}>No messages yet</p>}
            {messages.map(m => (
              <div
                key={m.id}
                style={{
                  alignSelf: m.direction === 'outbound' ? 'flex-end' : 'flex-start',
                  background: m.direction === 'outbound' ? '#2563eb' : '#f1f5f9',
                  color: m.direction === 'outbound' ? '#fff' : '#1e293b',
                  borderRadius: 10, padding: '8px 12px', maxWidth: '80%', fontSize: 13,
                }}
              >
                <p style={{ margin: 0 }}>{m.body}</p>
                <p style={{ margin: '4px 0 0', fontSize: 11, opacity: 0.7 }}>
                  {new Date(m.created_at).toLocaleTimeString()}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Call History */}
        <div style={cardStyle}>
          <h3 style={sectionH}>Call History</h3>
          {calls.length === 0 && <p style={emptyS}>No calls recorded</p>}
          {calls.map(c => (
            <div key={c.id} style={{ padding: '8px 0', borderBottom: '1px solid #f1f5f9', fontSize: 13 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ fontWeight: 500, color: c.was_answered ? '#16a34a' : '#dc2626' }}>
                  {c.was_answered ? 'Answered' : 'Missed'}
                </span>
                <span style={{ color: '#64748b' }}>{c.duration_seconds ? `${c.duration_seconds}s` : '—'}</span>
              </div>
              <div style={{ color: '#64748b', marginTop: 2 }}>{new Date(c.created_at).toLocaleString()}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Owner Notes */}
      <div style={{ ...cardStyle, marginTop: 20 }}>
        <h3 style={sectionH}>Owner Notes</h3>
        {notesEditing ? (
          <div>
            <textarea
              style={{ width: '100%', minHeight: 80, padding: 8, borderRadius: 6, border: '1px solid #d1d5db', fontSize: 14, resize: 'vertical' }}
              value={notes}
              onChange={e => setNotes(e.target.value)}
            />
            <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
              <button onClick={saveNotes} style={btnPrimary}>Save</button>
              <button onClick={() => setNotesEditing(false)} style={btnSecondary}>Cancel</button>
            </div>
          </div>
        ) : (
          <div>
            <p style={{ margin: '0 0 8px', fontSize: 14, color: lead.owner_notes ? '#1e293b' : '#94a3b8' }}>
              {lead.owner_notes || 'No notes yet'}
            </p>
            <button onClick={() => { setNotes(lead.owner_notes ?? ''); setNotesEditing(true) }} style={btnSecondary}>
              Edit notes
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

const cardStyle: React.CSSProperties = { background: '#fff', borderRadius: 10, padding: 20, boxShadow: '0 1px 4px rgba(0,0,0,.06)' }
const sectionH: React.CSSProperties = { margin: '0 0 12px', fontSize: 15, fontWeight: 600 }
const labelS: React.CSSProperties = { fontSize: 12, color: '#64748b', fontWeight: 500, textTransform: 'uppercase', letterSpacing: 0.5 }
const selectS: React.CSSProperties = { display: 'block', marginTop: 4, padding: '4px 8px', borderRadius: 6, border: '1px solid #d1d5db', fontSize: 13 }
const emptyS: React.CSSProperties = { margin: 0, color: '#94a3b8', fontSize: 13 }
const btnPrimary: React.CSSProperties = { padding: '6px 16px', background: '#2563eb', color: '#fff', border: 'none', borderRadius: 6, cursor: 'pointer', fontSize: 13, fontWeight: 500 }
const btnSecondary: React.CSSProperties = { padding: '6px 16px', background: '#f1f5f9', color: '#374151', border: '1px solid #e2e8f0', borderRadius: 6, cursor: 'pointer', fontSize: 13 }
