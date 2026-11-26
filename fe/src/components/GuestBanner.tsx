import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'

export function GuestBanner() {
  const { user, loading } = useAuth()
  const [dismissed, setDismissed] = useState(false)
  const location = useLocation()

  if (loading || user || dismissed) return null

  const loginUrl = `/auth/github?next=${encodeURIComponent(location.pathname)}`

  return (
    <div className="flex items-center justify-between px-6 py-2.5 bg-[var(--note-bg)] border-b border-[var(--note-border)] text-[var(--note-text)] text-sm">
      <span>
        <a href={loginUrl} className="font-medium underline underline-offset-2 hover:opacity-80">
          Log in with GitHub
        </a>
        {' '}to save your progress and earn points.
      </span>
      <button
        onClick={() => setDismissed(true)}
        className="ml-4 opacity-60 hover:opacity-100 transition-opacity text-lg leading-none"
        aria-label="Dismiss"
      >
        ×
      </button>
    </div>
  )
}
