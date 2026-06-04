export interface Source {
  n: number
  source: string
  snippet: string
}

export interface Answer {
  text: string
  sources: Source[]
}

export interface DocInfo {
  source: string
  chunks: number
}

export interface Status {
  documents: number
  chunks: number
  model: string
  has_api_key: boolean
}
