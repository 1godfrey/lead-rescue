import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getLeads, getLead, getLeadMessages, getLeadCalls, patchLead } from '../api/leads'
import type { Lead } from '../types'

export function useLeads(params?: { status?: string; search?: string }) {
  return useQuery({ queryKey: ['leads', params], queryFn: () => getLeads(params) })
}

export function useLead(id: string) {
  return useQuery({ queryKey: ['lead', id], queryFn: () => getLead(id), enabled: !!id })
}

export function useLeadMessages(id: string) {
  return useQuery({ queryKey: ['lead-messages', id], queryFn: () => getLeadMessages(id), enabled: !!id })
}

export function useLeadCalls(id: string) {
  return useQuery({ queryKey: ['lead-calls', id], queryFn: () => getLeadCalls(id), enabled: !!id })
}

export function usePatchLead() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: Partial<Lead> }) => patchLead(id, payload),
    onSuccess: (updated) => {
      qc.invalidateQueries({ queryKey: ['leads'] })
      qc.setQueryData(['lead', updated.id], updated)
    },
  })
}
