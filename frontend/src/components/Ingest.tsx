import { useState } from 'react'
import { api } from '../api'
import { Icon } from '../icons'
import { toast } from '../toast'

export function Ingest({ onIngested, onClose }: { onIngested: () => void; onClose: () => void }) {
  const [source, setSource] = useState('')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)

  async function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0]
    if (!f) return
    setText(await f.text())
    if (!source) setSource(f.name)
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (!text.trim()) { toast('Paste or upload some text first.'); return }
    setBusy(true)
    try {
      const r = await api.ingest(source.trim() || 'untitled', text)
      toast(`Added ${r.source}: ${r.chunks} chunk${r.chunks !== 1 ? 's' : ''}.`, 'ok')
      setSource(''); setText('')
      onIngested()
    } catch (err) {
      toast((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="card pad" style={{ marginTop: 'var(--s4)' }}>
      <h2 style={{ fontSize: 16, marginBottom: 'var(--s3)' }}>Add documents</h2>
      <form onSubmit={submit}>
        <div className="field" style={{ marginBottom: 'var(--s3)' }}>
          <label className="label" htmlFor="src">Source name</label>
          <input className="input" id="src" placeholder="handbook.md" value={source}
                 onChange={(e) => setSource(e.target.value)} />
        </div>
        <div className="field">
          <label className="label" htmlFor="txt">Text</label>
          <textarea className="input" id="txt" placeholder="Paste text here…" value={text}
                    onChange={(e) => setText(e.target.value)} />
          <span className="hint">Markdown or plain text. Or upload a file →</span>
        </div>
        <div className="row" style={{ marginTop: 'var(--s4)', alignItems: 'center' }}>
          <button className="btn" type="submit" disabled={busy}>{Icon.plus} Add to knowledge base</button>
          <label className="btn ghost" style={{ cursor: 'pointer' }}>
            {Icon.upload} Upload file
            <input type="file" accept=".md,.markdown,.txt" style={{ display: 'none' }} onChange={onFile} />
          </label>
          <button className="btn ghost" type="button" onClick={onClose}>Cancel</button>
        </div>
      </form>
    </div>
  )
}
