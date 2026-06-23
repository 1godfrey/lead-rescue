import { useQuery } from '@tanstack/react-query'
import { getMe } from '../api/auth'
import { getToken } from '../lib/auth'

export function useAuth() {
  const token = getToken()
  const { data: user, isLoading } = useQuery({
    queryKey: ['me'],
    queryFn: getMe,
    enabled: !!token,
    retry: false,
  })
  return { user, isLoading, isAuthenticated: !!user }
}
