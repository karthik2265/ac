const BASE = `${import.meta.env.VITE_API_BASE ?? ''}/api`

export interface SolvedChallenge {
  slug: string
  title: string
  difficulty: string
  completed_at: string
  solution_code: string | null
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
  fetch(`${import.meta.env.VITE_API_BASE ?? ''}/auth/logout`, { method: 'POST', credentials: 'include' }).then(() => undefined)

export const listChallenges = (): Promise<{ slug: string; title: string; difficulty: string; solved?: boolean }[]> =>
  fetch(`${BASE}/challenges`, { credentials: 'include' }).then(r => r.json())

export const getChallenge = (slug: string): Promise<Challenge> =>
  fetch(`${BASE}/challenges/${slug}`).then(r => r.json())

export interface Completion {
  points_earned: number
  is_new: boolean
}

export interface RunResult {
  verdicts: Verdict[]
  completion: Completion | null
}

export const runChallenge = (slug: string, code: string): Promise<RunResult> =>
  fetch(`${BASE}/challenges/${slug}/run`, {
    method: 'POST',
    credentials: 'include',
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
