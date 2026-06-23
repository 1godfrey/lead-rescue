import { api } from './client'
import type { Call } from '../types'

export async function getCalls(): Promise<Call[]> {
  const { data } = await api.get<Call[]>('/calls')
  return data
}
