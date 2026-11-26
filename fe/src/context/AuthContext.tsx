import { createContext, useContext, useEffect, useState } from 'react'
import { getMe, logout as apiLogout, type Me } from '@/lib/api'

interface AuthContextValue {
  user: Me | null
  loading: boolean
  logout: () => Promise<void>
  addPoints: (points: number) => void
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  logout: async () => {},
  addPoints: () => {},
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

  return (
    <AuthContext.Provider value={{ user, loading, logout, addPoints }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
