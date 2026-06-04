import type { Answer as AnswerT } from '../types'

export function Answer({ answer }: { answer: AnswerT }) {
  return (
    <div className="card pad answer-card">
      <div className="meta">Answer</div>
      <div className="answer">{answer.text}</div>
      {answer.sources.length > 0 && (
        <div className="chips">
          {answer.sources.map((s) => (
            <span key={s.n} className="chip" title={s.snippet}>[{s.n}] {s.source}</span>
          ))}
        </div>
      )}
    </div>
  )
}
