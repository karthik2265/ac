import { Routes, Route } from 'react-router-dom'
import ChallengeList from '@/pages/ChallengeList'
import ChallengeDetail from '@/pages/ChallengeDetail'
import { Nav } from '@/components/Nav'
import { GuestBanner } from '@/components/GuestBanner'
import { AuthProvider } from '@/context/AuthContext'

export default function App() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-page">
        <Nav />
        <GuestBanner />
        <main>
          <Routes>
            <Route path="/" element={<ChallengeList />} />
            <Route path="/challenges/:id" element={<ChallengeDetail />} />
          </Routes>
        </main>
      </div>
    </AuthProvider>
  )
}
