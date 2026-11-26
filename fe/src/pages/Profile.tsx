import { useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'

const difficultyClass: Record<string, string> = {
  Easy:   'bg-green-100  text-green-800',
  Medium: 'bg-yellow-100 text-yellow-800',
  Hard:   'bg-red-100    text-red-800',
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString('en-GB', {
    day: 'numeric', month: 'short', year: 'numeric',
  })
}

export default function Profile() {
  const { user, loading } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    if (!loading && !user) navigate('/', { replace: true })
  }, [loading, user, navigate])

  if (loading || !user) return <div className="p-8 text-muted">Loading…</div>

  return (
    <div className="max-w-2xl mx-auto px-6 py-10">

      {/* Avatar + username + points */}
      <div className="flex items-center gap-5 mb-10">
        {user.avatar_url && (
          <img
            src={user.avatar_url}
            alt={user.username}
            className="w-20 h-20 rounded-full border border-divider"
          />
        )}
        <div>
          <h1 className="text-2xl font-bold text-heading">{user.username}</h1>
          <p className="text-muted mt-1">
            <span className="text-heading font-semibold">{user.total_points}</span> points earned
          </p>
        </div>
      </div>

      {/* Solved challenges */}
      <h2 className="text-lg font-semibold text-heading mb-4">Solved Challenges</h2>

      {user.solved_challenges.length === 0 ? (
        <p className="text-muted text-sm">No challenges solved yet.</p>
      ) : (
        <div className="rounded-lg border border-divider overflow-x-auto">
          <table className="w-full text-sm min-w-[400px]">
            <thead>
              <tr className="bg-section text-heading text-left">
                <th className="px-4 py-3 font-semibold">Title</th>
                <th className="px-4 py-3 font-semibold">Difficulty</th>
                <th className="px-4 py-3 font-semibold">Solved</th>
              </tr>
            </thead>
            <tbody>
              {user.solved_challenges.map(c => (
                <tr key={c.slug} className="border-t border-divider bg-surface hover:bg-section transition-colors">
                  <td className="px-4 py-3 font-medium">
                    <Link to={`/challenges/${c.slug}`} className="text-heading hover:underline">{c.title}</Link>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${difficultyClass[c.difficulty] ?? 'bg-section text-muted'}`}>
                      {c.difficulty}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-muted">{formatDate(c.completed_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
