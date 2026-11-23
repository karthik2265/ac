import { Routes, Route } from 'react-router-dom'
import ChallengeList from '@/pages/ChallengeList'
import ChallengeDetail from '@/pages/ChallengeDetail'
import { ThemeToggle } from '@/components/ThemeToggle'
import { Logo } from '@/components/Logo'

export default function App() {
  return (
    <div className="min-h-screen bg-page">
      <header className="flex items-center justify-between px-6 py-3 bg-surface border-b border-divider">
        <Logo />
        <ThemeToggle />
      </header>
      <main>
        <Routes>
          <Route path="/" element={<ChallengeList />} />
          <Route path="/challenges/:id" element={<ChallengeDetail />} />
        </Routes>
      </main>
    </div>
  )
}
