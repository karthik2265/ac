const BASE = '/api'

export const listChallenges = (): Promise<{ id: string; title: string; difficulty: string }[]> =>
  fetch(`${BASE}/challenges`).then(r => r.json())

export const getChallenge = (id: string): Promise<Challenge> =>
  fetch(`${BASE}/challenges/${id}`).then(r => r.json())

export const runChallenge = (id: string, code: string): Promise<Verdict[]> =>
  fetch(`${BASE}/challenges/${id}/run`, {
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
  id: string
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
