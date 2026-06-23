import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getBusiness, updateBusiness } from '../api/business'
import type { Business } from '../types'

export function SettingsPage() {
  const qc = useQueryClient()
  const { data: biz, isLoading } = useQuery({ queryKey: ['business'], queryFn: getBusiness })
  const [form, setForm] = useState<Partial<Business>>({})
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (biz) setForm(biz)
  }, [biz])

  const save = useMutation({
    mutationFn: () => updateBusiness(form),
    onSuccess: (updated) => {
      qc.setQueryData(['business'], updated)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  if (isLoading) return <p style={{ color: '#64748b' }}>Loading…</p>

  function field(key: keyof Business, label: string, type: string = 'text') {
    return (
      <div style={{ marginBottom: 16 }}>
        <label style={labelS}>{label}</label>
        <input
          style={inputS}
          type={type}
          value={(form[key] as string) ?? ''}
          onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
        />
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 600 }}>
      <h2 style={{ margin: '0 0 24px', fontWeight: 700 }}>Business Settings</h2>
      <div style={{ background: '#fff', borderRadius: 10, padding: 28, boxShadow: '0 1px 4px rgba(0,0,0,.06)' }}>
        {field('name', 'Business Name')}
        {field('niche', 'Niche (e.g. roofing, plumbing)')}
        {field('owner_name', 'Owner Name')}
        {field('owner_phone', 'Owner Phone (E.164 format, e.g. +15555550100)')}
        {field('owner_email', 'Owner Email', 'email')}
        {field('twilio_phone', 'Twilio Phone Number')}
        {field('service_area', 'Service Area')}
        {field('timezone', 'Timezone (e.g. America/Chicago)')}

        <div style={{ marginBottom: 16 }}>
          <label style={labelS}>Missed-Call SMS Template</label>
          <textarea
            style={{ ...inputS, minHeight: 80, resize: 'vertical' }}
            value={form.missed_call_sms_template ?? ''}
            onChange={e => setForm(f => ({ ...f, missed_call_sms_template: e.target.value }))}
          />
        </div>

        <div style={{ marginBottom: 20 }}>
          <label style={labelS}>AI Intake Prompt</label>
          <textarea
            style={{ ...inputS, minHeight: 80, resize: 'vertical' }}
            value={form.intake_prompt ?? ''}
            onChange={e => setForm(f => ({ ...f, intake_prompt: e.target.value }))}
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 20 }}>
          <input
            type="checkbox"
            id="followup"
            checked={form.followup_enabled ?? true}
            onChange={e => setForm(f => ({ ...f, followup_enabled: e.target.checked }))}
          />
          <label htmlFor="followup" style={{ fontSize: 14 }}>Enable AI follow-up questions via SMS</label>
        </div>

        <button
          onClick={() => save.mutate()}
          disabled={save.isPending}
          style={{ padding: '10px 24px', background: '#2563eb', color: '#fff', border: 'none', borderRadius: 6, fontWeight: 600, cursor: 'pointer', fontSize: 14 }}
        >
          {save.isPending ? 'Saving…' : 'Save Settings'}
        </button>
        {saved && <span style={{ marginLeft: 12, color: '#16a34a', fontSize: 13, fontWeight: 500 }}>Saved!</span>}
      </div>
    </div>
  )
}

const labelS: React.CSSProperties = { display: 'block', fontSize: 13, fontWeight: 500, marginBottom: 4, color: '#374151' }
const inputS: React.CSSProperties = { display: 'block', width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #d1d5db', fontSize: 14, outline: 'none' }
