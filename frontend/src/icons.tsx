/** Inline stroke icons (Heroicons-style) — no emoji, themeable via currentColor. */
import type { ReactNode } from 'react'

const svg = (children: ReactNode) => (
  <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">{children}</svg>
)

export const Icon = {
  send: svg(<path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z" />),
  plus: svg(<path d="M12 5v14M5 12h14" />),
  trash: svg(<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6" />),
  file: svg(<><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" /></>),
  upload: svg(<><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M7 9l5-5 5 5M12 4v12" /></>),
  search: svg(<><circle cx="11" cy="11" r="7" /><path d="m21 21-4.3-4.3" /></>),
}
