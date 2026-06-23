import { api } from './client'
import type { User } from '../types'

export async function login(email: string, password: string): Promise<string> {
  const { data } = await api.post<{ access_token: string }>('/auth/login', { email, password })
  return data.access_token
}

export async function register(email: string, password: string, fullName: string, businessName: string): Promise<string> {
  const { data } = await api.post<{ access_token: string }>('/auth/register', {
    email,
    password,
    full_name: fullName,
    business_name: businessName,
  })
  return data.access_token
}

export async function getMe(): Promise<User> {
  const { data } = await api.get<User>('/auth/me')
  return data
}
