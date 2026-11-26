const BASE = '/api'

export interface SolvedChallenge {
  slug: string
  title: string
  difficulty: string
  completed_at: string
}

export interface Me {
  id: string
  username: string
  avatar_url: string | null
  total_points: number
  solved_slugs: string[]
  solved_challenges: SolvedChallenge[]
}

export const getMe = (): Promise<Me | null> =>
  fetch(`${BASE}/me`, { credentials: 'include' }).then(r => r.ok ? r.json() : null)

export const logout = (): Promise<void> =>
  fetch('/auth/logout', { method: 'POST', credentials: 'include' }).then(() => undefined)

export const listChallenges = (): Promise<{ slug: string; title: string; difficulty: string }[]> =>
  fetch(`${BASE}/challenges`).then(r => r.json())

export const getChallenge = (slug: string): Promise<Challenge> =>
  fetch(`${BASE}/challenges/${slug}`).then(r => r.json())

export const runChallenge = (slug: string, code: string): Promise<Verdict[]> =>
  fetch(`${BASE}/challenges/${slug}/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code }),
  }).then(r => r.json())

export interface TestCase {
  input: string
  expected: string
  hidden: false
}

export interface Challenge {
  slug: string
  title: string
  difficulty: 'Easy' | 'Medium' | 'Hard'
  description: string
  starter_code: string
  test_cases: TestCase[]
}

export interface Verdict {
  passed: boolean
  hidden?: true
  input?: string
  actual?: string
  expected?: string
  error?: string
}
