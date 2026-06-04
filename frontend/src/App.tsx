import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import { Ask } from './components/Ask'
import { Answer } from './components/Answer'
import { Ingest } from './components/Ingest'
import { Library } from './components/Library'
import { Icon } from './icons'
import { Toasts, toast } from './toast'
import type { Answer as AnswerT, DocInfo, Status } from './types'

export default function App() {
  const [answer, setAnswer] = useState<AnswerT | null>(null)
  const [asking, setAsking] = useState(false)
  const [docs, setDocs] = useState<DocInfo[] | null>(null) // null = loading
  const [status, setStatus] = useState<Status | null>(null)
  const [showAdd, setShowAdd] = useState(false)

  const refresh = useCallback(async () => {
    try {
      const [d, s] = await Promise.all([api.documents(), api.status()])
      setDocs(d); setStatus(s)
    } catch (e) { toast((e as Error).message) }
  }, [])

  useEffect(() => { refresh() }, [refresh])

  async function ask(q: string) {
    setAsking(true); setAnswer(null)
    try { setAnswer(await api.ask(q)) } catch (e) { toast((e as Error).message) } finally { setAsking(false) }
  }

  async function reset() {
    if (!confirm('Delete all documents?')) return
    try { await api.reset(); setAnswer(null); toast('Knowledge base cleared.', 'ok'); refresh() }
    catch (e) { toast((e as Error).message) }
  }

  return (
    <>
      <nav className="nav">
        <span className="brand"><span className="dot" aria-hidden="true" />askdocs</span>
        {status && (
          <div className="who">{status.has_api_key ? `model: ${status.model}` : 'offline · mock answers'}</div>
        )}
      </nav>
      <main>
        <Ask asking={asking} onSubmit={ask} />
        {asking && <div className="skeleton" style={{ marginTop: 'var(--s4)' }} />}
        {answer && <Answer answer={answer} />}

        <div className="between" style={{ marginTop: 'var(--s6)' }}>
          <div className="section-title" style={{ margin: 0 }}>
            Knowledge base{docs ? ` · ${docs.length} doc${docs.length !== 1 ? 's' : ''}` : ''}
          </div>
          <button className="btn ghost sm" onClick={() => setShowAdd((s) => !s)}>{Icon.plus} Add documents</button>
        </div>

        {showAdd && <Ingest onClose={() => setShowAdd(false)} onIngested={() => { setShowAdd(false); refresh() }} />}

        <div style={{ marginTop: 'var(--s3)' }}>
          {docs === null ? <div className="skeleton" /> : <Library docs={docs} onReset={reset} />}
        </div>
      </main>
      <Toasts />
    </>
  )
}
