import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { listChallenges } from '@/lib/api'

type Challenge = { slug: string; title: string; difficulty: string; solved?: boolean }

const difficultyClass: Record<string, string> = {
  Easy:   'bg-green-100  text-green-800',
  Medium: 'bg-yellow-100 text-yellow-800',
  Hard:   'bg-red-100    text-red-800',
}

export default function ChallengeList() {
  const [challenges, setChallenges] = useState<Challenge[]>([])
  const [error, setError] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listChallenges()
      .then(setChallenges)
      .catch(() => setError(true))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="max-w-3xl mx-auto px-6 py-10">
      <h1 className="text-2xl font-bold text-heading mb-6">Challenges</h1>

      {loading && (
        <p className="text-muted">Loading…</p>
      )}

      {error && (
        <p className="text-muted">Could not reach the API. Make sure the backend is running.</p>
      )}

      {!loading && !error && challenges.length === 0 && (
        <p className="text-muted">No challenges yet.</p>
      )}

      {challenges.length > 0 && (
        <div className="rounded-lg border border-divider overflow-x-auto">
          <table className="w-full text-sm min-w-[400px]">
            <thead>
              <tr className="bg-section text-heading text-left">
                <th className="px-4 py-3 font-semibold">#</th>
                <th className="px-4 py-3 font-semibold">Title</th>
                <th className="px-4 py-3 font-semibold">Difficulty</th>
              </tr>
            </thead>
            <tbody>
              {challenges.map((c, i) => (
                <tr
                  key={c.slug}
                  className="border-t border-divider bg-surface hover:bg-section transition-colors"
                >
                  <td className="px-4 py-3 text-muted">{i + 1}</td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      {c.solved && (
                        <svg className="w-4 h-4 text-green-500 shrink-0" viewBox="0 0 20 20" fill="currentColor">
                          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.857-9.809a.75.75 0 00-1.214-.882l-3.483 4.79-1.88-1.88a.75.75 0 10-1.06 1.061l2.5 2.5a.75.75 0 001.137-.089l4-5.5z" clipRule="evenodd" />
                        </svg>
                      )}
                      <Link
                        to={`/challenges/${c.slug}`}
                        className="text-heading hover:underline font-medium"
                      >
                        {c.title}
                      </Link>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${difficultyClass[c.difficulty] ?? 'bg-section text-muted'}`}>
                      {c.difficulty}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
