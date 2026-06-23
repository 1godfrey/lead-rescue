import { api } from './client'
import type { Lead, Message, Call } from '../types'

export async function getLeads(params?: { status?: string; search?: string }): Promise<Lead[]> {
  const { data } = await api.get<Lead[]>('/leads', { params })
  return data
}

export async function getLead(id: string): Promise<Lead> {
  const { data } = await api.get<Lead>(`/leads/${id}`)
  return data
}

export async function getLeadMessages(id: string): Promise<Message[]> {
  const { data } = await api.get<Message[]>(`/leads/${id}/messages`)
  return data
}

export async function getLeadCalls(id: string): Promise<Call[]> {
  const { data } = await api.get<Call[]>(`/leads/${id}/calls`)
  return data
}

export async function patchLead(id: string, payload: Partial<Lead>): Promise<Lead> {
  const { data } = await api.patch<Lead>(`/leads/${id}`, payload)
  return data
}

export async function createManualLead(payload: {
  primary_phone: string
  name?: string
  service_type?: string
  urgency?: string
}): Promise<Lead> {
  const { data } = await api.post<Lead>('/leads/manual', { ...payload, source: 'manual' })
  return data
}
