import { Icon } from '../icons'
import type { DocInfo } from '../types'

export function Library({ docs, onReset }: { docs: DocInfo[]; onReset: () => void }) {
  if (!docs.length) {
    return (
      <div className="card empty">
        <svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></svg>
        <p>No documents yet.</p>
        <p className="subtle">Add some text above, then ask a question.</p>
      </div>
    )
  }
  return (
    <div className="card docs">
      {docs.map((d) => (
        <div className="doc" key={d.source}>
          <span className="src" title={d.source}>{d.source}</span>
          <span className="cnt">{d.chunks} chunk{d.chunks !== 1 ? 's' : ''}</span>
        </div>
      ))}
      <div className="doc">
        <span className="subtle" style={{ fontSize: 13 }}>{docs.length} document{docs.length !== 1 ? 's' : ''}</span>
        <button className="btn danger sm" onClick={onReset}>{Icon.trash} Clear all</button>
      </div>
    </div>
  )
}
