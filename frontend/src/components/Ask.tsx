import { useState } from 'react'
import { Icon } from '../icons'

export function Ask({ asking, onSubmit }: { asking: boolean; onSubmit: (q: string) => void }) {
  const [q, setQ] = useState('')

  function submit(e: React.FormEvent) {
    e.preventDefault()
    if (q.trim()) onSubmit(q.trim())
  }

  return (
    <form className="card pad ask" onSubmit={submit}>
      <h1>Ask your documents</h1>
      <textarea
        className="input"
        placeholder="e.g. What does the handbook say about refunds?"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) submit(e) }}
      />
      <div className="actions">
        <button className="btn" type="submit" disabled={asking || !q.trim()}>
          {Icon.send} {asking ? 'Asking…' : 'Ask'}
        </button>
      </div>
    </form>
  )
}
