import { Link, useLocation } from 'react-router-dom'
import { Logo } from '@/components/Logo'
import { ThemeToggle } from '@/components/ThemeToggle'
import { useAuth } from '@/context/AuthContext'

export function Nav() {
  const { user, loading, logout } = useAuth()
  const location = useLocation()

  const loginUrl = `/auth/github?next=${encodeURIComponent(location.pathname)}`

  return (
    <header className="flex items-center justify-between px-6 py-3 bg-surface border-b border-divider">
      <Logo />
      <div className="flex items-center gap-3">
        {!loading && (
          user ? (
            <div className="flex items-center gap-3">
              {user.avatar_url && (
                <Link to="/profile">
                  <img
                    src={user.avatar_url}
                    alt={user.username}
                    className="w-7 h-7 rounded-full hover:opacity-80 transition-opacity"
                  />
                </Link>
              )}
              <span className="text-sm font-medium text-heading">
                {user.total_points} pts
              </span>
              <button
                onClick={logout}
                className="text-sm text-muted hover:text-heading transition-colors"
              >
                Logout
              </button>
            </div>
          ) : (
            <a
              href={loginUrl}
              className="flex items-center gap-2 px-3 py-1.5 rounded text-sm font-medium bg-accent text-white hover:opacity-90 transition-opacity"
            >
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0 0 24 12c0-6.63-5.37-12-12-12z" />
              </svg>
              Login
            </a>
          )
        )}
        <ThemeToggle />
      </div>
    </header>
  )
}
