import { createContext, useContext, useEffect, useState } from 'react'
import { getMe, logout as apiLogout, type Me } from '@/lib/api'

interface AuthContextValue {
  user: Me | null
  loading: boolean
  logout: () => Promise<void>
  addPoints: (points: number) => void
  markSolved: (slug: string, title: string, difficulty: string, solutionCode: string) => void
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  logout: async () => {},
  addPoints: () => {},
  markSolved: () => {},
})

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<Me | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getMe()
      .then(user => setUser(user))
      .finally(() => setLoading(false))
  }, [])

  const logout = async () => {
    await apiLogout()
    setUser(null)
  }

  const addPoints = (points: number) => {
    setUser(u => u ? { ...u, total_points: u.total_points + points } : u)
  }

  const markSolved = (slug: string, title: string, difficulty: string, solutionCode: string) => {
    setUser(u => {
      if (!u || u.solved_slugs.includes(slug)) return u
      return {
        ...u,
        solved_slugs: [...u.solved_slugs, slug],
        solved_challenges: [
          { slug, title, difficulty, completed_at: new Date().toISOString(), solution_code: solutionCode },
          ...u.solved_challenges,
        ],
      }
    })
  }

  return (
    <AuthContext.Provider value={{ user, loading, logout, addPoints, markSolved }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
