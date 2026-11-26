import { useEffect, useRef, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { Panel, PanelGroup, PanelResizeHandle } from 'react-resizable-panels'
import Editor, { type Monaco } from '@monaco-editor/react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { registerQLanguage } from '@/lib/monaco-q'
import { getChallenge, runChallenge } from '@/lib/api'
import type { Challenge, Verdict } from '@/lib/api'
import { useAuth } from '@/context/AuthContext'
import { Toast } from '@/components/Toast'

const difficultyClass: Record<string, string> = {
  Easy:   'bg-green-100  text-green-800',
  Medium: 'bg-yellow-100 text-yellow-800',
  Hard:   'bg-red-100    text-red-800',
}

function VerdictRow({ verdict, index }: { verdict: Verdict; index: number }) {
  const passed = verdict.passed
  const base = passed
    ? 'rounded px-3 py-2 text-sm bg-green-50 border border-green-200 text-green-900 dark:bg-green-950/40 dark:border-green-800 dark:text-green-300'
    : 'rounded px-3 py-2 text-sm bg-red-50 border border-red-200 text-red-900 dark:bg-red-950/40 dark:border-red-800 dark:text-red-300'

  return (
    <div className={base}>
      <div className="flex items-center gap-2 font-medium">
        <span>{passed ? '✓' : '✗'}</span>
        <span>Test {index + 1}</span>
        {verdict.hidden && <span className="text-xs font-normal opacity-70">hidden</span>}
      </div>

      {verdict.hidden && passed && (
        <p className="mt-1 text-xs opacity-70">Hidden test passed</p>
      )}

      {verdict.hidden && !passed && !verdict.input && (
        <p className="mt-1 text-xs opacity-70">Hidden test failed</p>
      )}

      {!verdict.hidden && (
        <div className="mt-1 text-xs font-mono space-y-1">
          {verdict.input !== undefined && (
            <div className="overflow-x-auto"><code className="opacity-70">input:&nbsp;&nbsp;&nbsp; {verdict.input}</code></div>
          )}
          {verdict.error !== undefined && (
            <div className="overflow-x-auto"><code className="break-all">{verdict.error}</code></div>
          )}
          {verdict.actual !== undefined && (
            <div className="overflow-x-auto"><code>actual:&nbsp;&nbsp; {verdict.actual}</code></div>
          )}
          {verdict.expected !== undefined && (
            <div className="overflow-x-auto"><code>expected: {verdict.expected}</code></div>
          )}
        </div>
      )}
    </div>
  )
}

export default function ChallengeDetail() {
  const { id: slug } = useParams<{ id: string }>()
  const { addPoints, markSolved, user, loading: authLoading } = useAuth()
  const monacoRef = useRef<Monaco | null>(null)
  const codeInitialized = useRef(false)
  const [challenge, setChallenge] = useState<Challenge | null>(null)
  const [notFound, setNotFound] = useState(false)
  const [code, setCode] = useState('')
  const [verdicts, setVerdicts] = useState<Verdict[] | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [toast, setToast] = useState<string | null>(null)

  useEffect(() => {
    const syncTheme = () => {
      const isDark = document.documentElement.classList.contains('dark')
      monacoRef.current?.editor.setTheme(isDark ? 'q-dark' : 'q-light')
    }
    const observer = new MutationObserver(syncTheme)
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] })
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    if (!slug) return
    codeInitialized.current = false
    getChallenge(slug)
      .then(c => setChallenge(c))
      .catch(() => setNotFound(true))
  }, [slug])

  // Set initial editor code once both challenge and auth are ready
  useEffect(() => {
    if (!challenge || authLoading || codeInitialized.current) return
    const past = user?.solved_challenges.find(s => s.slug === slug)
    setCode(past?.solution_code ?? challenge.starter_code)
    codeInitialized.current = true
  }, [challenge, authLoading, user, slug])

  const handleSubmit = async () => {
    if (!slug || submitting || !challenge) return
    setSubmitting(true)
    setVerdicts(null)
    try {
      const { verdicts: verdictList, completion } = await runChallenge(slug, code)
      setVerdicts(verdictList)
      if (completion?.is_new) {
        addPoints(completion.points_earned)
        markSolved(slug, challenge.title, challenge.difficulty, code)
        setToast(`+${completion.points_earned} point${completion.points_earned !== 1 ? 's' : ''} earned!`)
      }
    } finally {
      setSubmitting(false)
    }
  }

  if (notFound) {
    return (
      <div className="p-8 text-muted">
        Challenge not found.{' '}
        <Link to="/" className="underline text-heading">Back to list</Link>
      </div>
    )
  }

  if (!challenge) {
    return <div className="p-8 text-muted">Loading…</div>
  }

  return (
    <div style={{ height: 'calc(100vh - 49px)' }} className="relative">
      {toast && <Toast message={toast} onDone={() => setToast(null)} />}

      {/* Mobile / tablet — description only, no editor */}
      <div className="lg:hidden overflow-y-auto h-full bg-surface">
        <div className="max-w-2xl mx-auto px-5 py-8">
          <h1 className="text-xl font-bold text-heading mb-2">{challenge.title}</h1>
          <span className={`px-2 py-0.5 rounded text-xs font-medium ${difficultyClass[challenge.difficulty] ?? 'bg-section text-muted'}`}>
            {challenge.difficulty}
          </span>
          <div className="mt-5 prose prose-sm max-w-none text-primary [&_code]:font-mono [&_code]:text-sm [&_pre]:bg-code [&_pre]:text-gray-200">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{challenge.description}</ReactMarkdown>
          </div>
          <div className="mt-8 rounded-lg border border-divider bg-section px-4 py-3 flex items-center gap-3 text-sm text-muted">
            <svg className="w-5 h-5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
            Open on desktop to write and submit your solution.
          </div>
        </div>
      </div>

      {/* Desktop — full editor */}
      <PanelGroup direction="horizontal" className="h-full hidden lg:flex">

        {/* ── Description ───────────────────────────────────── */}
        <Panel defaultSize={40} minSize={20}>
          <div className="h-full overflow-y-auto p-6 bg-surface">
            <h1 className="text-xl font-bold text-heading mb-2">{challenge.title}</h1>
            <span className={`px-2 py-0.5 rounded text-xs font-medium ${difficultyClass[challenge.difficulty] ?? 'bg-section text-muted'}`}>
              {challenge.difficulty}
            </span>
            <div className="mt-5 prose prose-sm max-w-none text-primary [&_code]:font-mono [&_code]:text-sm [&_pre]:bg-code [&_pre]:text-gray-200">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {challenge.description}
              </ReactMarkdown>
            </div>
          </div>
        </Panel>

        <PanelResizeHandle className="w-1 bg-divider hover:bg-accent transition-colors cursor-col-resize" />

        {/* ── Editor + Results ──────────────────────────────── */}
        <Panel defaultSize={60} minSize={30}>
          <PanelGroup direction="vertical" className="h-full">

            {/* Editor */}
            <Panel defaultSize={65} minSize={30}>
              <div className="h-full flex flex-col">
                <div className="flex items-center px-4 py-2 bg-surface border-b border-divider shrink-0">
                  <span className="text-xs text-muted font-mono">solution.q</span>
                </div>
                <div className="flex-1 min-h-0">
                  <Editor
                    height="100%"
                    language="q"
                    theme={theme === 'dark' ? 'q-dark' : 'q-light'}
                    value={code}
                    onChange={v => setCode(v ?? '')}
                    beforeMount={registerQLanguage}
                    onMount={(_, monaco) => {
                      monacoRef.current = monaco
                      const isDark = document.documentElement.classList.contains('dark')
                      monaco.editor.setTheme(isDark ? 'q-dark' : 'q-light')
                    }}
                    options={{
                      minimap: { enabled: false },
                      fontSize: 13,
                      fontFamily: '"JetBrains Mono", "Courier New", monospace',
                      lineNumbers: 'on',
                      scrollBeyondLastLine: false,
                      wordWrap: 'on',
                    }}
                  />
                </div>
              </div>
            </Panel>

            <PanelResizeHandle className="h-1 bg-divider hover:bg-accent transition-colors cursor-row-resize" />

            {/* Results */}
            <Panel defaultSize={35} minSize={15}>
              <div className="h-full flex flex-col bg-page">
              <div className="flex items-center justify-between px-4 py-2 border-b border-divider shrink-0">
                  <span className="text-xs text-muted font-mono">output</span>
                  <button
                    onClick={handleSubmit}
                    disabled={submitting}
                    className="px-4 py-1.5 rounded text-sm font-medium bg-accent text-white hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-opacity"
                  >
                    {submitting ? 'Running…' : 'Submit'}
                  </button>
                </div>
              <div className="flex-1 overflow-y-auto p-4">
                {!verdicts && !submitting && (
                  <p className="text-muted text-sm">Results will appear here after submission.</p>
                )}
                {submitting && (
                  <p className="text-muted text-sm animate-pulse">Running test cases…</p>
                )}
                {verdicts && (
                  <div className="space-y-2">
                    {verdicts.map((v, i) => (
                      <VerdictRow key={i} verdict={v} index={i} />
                    ))}
                  </div>
                )}
              </div>
              </div>
            </Panel>

          </PanelGroup>
        </Panel>

      </PanelGroup>
    </div>
  )
}
