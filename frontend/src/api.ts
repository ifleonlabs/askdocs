import type { Answer, DocInfo, Status } from './types'

export class ApiError extends Error {}

async function request<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...opts,
    headers: { 'Content-Type': 'application/json', ...(opts.headers as Record<string, string>) },
  })
  if (!res.ok) {
    const detail = (await res.json().catch(() => ({}))) as { detail?: string }
    throw new ApiError(detail.detail || `Request failed (${res.status})`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

export const api = {
  status: () => request<Status>('/api/status'),
  ask: (question: string, k?: number) =>
    request<Answer>('/api/ask', { method: 'POST', body: JSON.stringify({ question, k }) }),
  ingest: (source: string, text: string) =>
    request<{ source: string; chunks: number }>('/api/ingest', {
      method: 'POST', body: JSON.stringify({ source, text }),
    }),
  documents: () => request<DocInfo[]>('/api/documents'),
  reset: () => request<{ ok: boolean }>('/api/reset', { method: 'POST' }),
}
