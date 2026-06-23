import { api } from './client'
import type { Business } from '../types'

export async function getBusiness(): Promise<Business> {
  const { data } = await api.get<Business>('/business')
  return data
}

export async function updateBusiness(payload: Partial<Business>): Promise<Business> {
  const { data } = await api.put<Business>('/business', payload)
  return data
}
