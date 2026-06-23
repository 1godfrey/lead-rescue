import { Link, useLocation, useNavigate } from 'react-router-dom'
import { clearToken } from '../lib/auth'

const nav = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/leads', label: 'Leads' },
  { to: '/calls', label: 'Calls' },
  { to: '/settings', label: 'Settings' },
]

export function Layout({ children }: { children: React.ReactNode }) {
  const { pathname } = useLocation()
  const navigate = useNavigate()

  function logout() {
    clearToken()
    navigate('/login')
  }

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      <aside style={{
        width: 220, background: '#1e293b', color: '#cbd5e1',
        display: 'flex', flexDirection: 'column', padding: '24px 0',
      }}>
        <div style={{ padding: '0 20px 24px', fontWeight: 700, fontSize: 18, color: '#fff' }}>
          LeadRescue AI
        </div>
        {nav.map(({ to, label }) => (
          <Link
            key={to}
            to={to}
            style={{
              display: 'block',
              padding: '10px 20px',
              color: pathname.startsWith(to) ? '#fff' : '#94a3b8',
              background: pathname.startsWith(to) ? '#334155' : 'transparent',
              textDecoration: 'none',
              fontWeight: pathname.startsWith(to) ? 600 : 400,
              fontSize: 14,
            }}
          >
            {label}
          </Link>
        ))}
        <div style={{ marginTop: 'auto', padding: '0 20px' }}>
          <button
            onClick={logout}
            style={{
              background: 'none', border: 'none', color: '#94a3b8',
              cursor: 'pointer', fontSize: 14, padding: 0,
            }}
          >
            Log out
          </button>
        </div>
      </aside>
      <main style={{ flex: 1, padding: 32, overflowY: 'auto' }}>
        {children}
      </main>
    </div>
  )
}
