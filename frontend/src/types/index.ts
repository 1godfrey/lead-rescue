export interface User {
  id: string
  email: string
  full_name: string | null
  role: string
  business_id: string | null
}

export interface Business {
  id: string
  name: string
  slug: string
  niche: string | null
  owner_name: string | null
  owner_phone: string
  owner_email: string | null
  twilio_phone: string | null
  timezone: string
  service_area: string | null
  business_hours: Record<string, unknown> | null
  intake_prompt: string | null
  missed_call_sms_template: string | null
  followup_enabled: boolean
  created_at: string
  updated_at: string
}

export interface Lead {
  id: string
  business_id: string
  primary_phone: string
  name: string | null
  source: string
  status: LeadStatus
  service_type: string | null
  urgency: Urgency | null
  location_text: string | null
  zip_code: string | null
  budget_signal: string | null
  qualified: boolean | null
  qualification_score: number | null
  ai_summary: string | null
  suggested_reply: string | null
  owner_notes: string | null
  last_contacted_at: string | null
  created_at: string
  updated_at: string
}

export type LeadStatus = 'new' | 'waiting_on_customer' | 'qualified' | 'booked' | 'lost'
export type Urgency = 'low' | 'medium' | 'high' | 'unknown'

export interface Message {
  id: string
  lead_id: string
  direction: 'inbound' | 'outbound'
  channel: string
  from_phone: string
  to_phone: string
  body: string
  delivery_status: string | null
  created_at: string
}

export interface Call {
  id: string
  business_id: string
  lead_id: string | null
  twilio_call_sid: string
  from_phone: string
  to_phone: string
  direction: string
  status: string
  dial_call_status: string | null
  started_at: string | null
  ended_at: string | null
  duration_seconds: number | null
  was_answered: boolean | null
  missed_call_recovery_triggered: boolean
  created_at: string
}
