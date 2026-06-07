# askdocs

Ask questions over your own documents. Ingest text/markdown, and askdocs retrieves the most relevant passages and answers with an LLM — citing its sources.

This is **project #14** in a progressive Python series, and a **skeleton top app**: the working machinery is in place (ingest → retrieve → answer), and the UI comes in a later pass. It's built on the **[llmkit](https://github.com/ifleonlabs/llmkit)** engine part, so — thanks to llmkit's mock provider — it **runs and is fully tested with no API key**.

```toml
[tool.uv.sources]
llmkit = { git = "https://github.com/ifleonlabs/llmkit" }
```

## What's wired

| Piece | Backed by |
|---|---|
| Ingest + chunking | [ragstore](https://github.com/ifleonlabs/ragstore) |
| Retrieval | **[ragstore](https://github.com/ifleonlabs/ragstore) — BM25** (lexical ranking + stemming; `vector`/`hybrid` available too) |
| Answering | [llmkit](https://github.com/ifleonlabs/llmkit) (Claude, or offline mock) |
| Interface | CLI + React web app |

The retrieval *seam* paid off exactly as planned: it started as placeholder keyword-overlap matching, and when `ragstore` was built it slotted in behind `DocumentStore.search` with **no change to the assistant**. Concretely, a query for "refund" now finds a doc that says "Refunds" (stemming) — which the old keyword match missed.

## Install

```bash
git clone https://github.com/ifleonlabs/askdocs.git
cd askdocs
uv sync
```

## Web app — one command

askdocs has a **React frontend** (Vite + TypeScript) over a FastAPI API. Run both together:

```bash
uv sync
python dev.py                 # API on :8000 + Vite dev server on :5173
# open http://127.0.0.1:5173  (first run installs the frontend deps)
```

Paste or upload documents, then ask — answers come back with **cited source chips**. `dev.py` proxies `/api` to the backend (no CORS); Ctrl+C stops both.

For production: `cd frontend && npm install && npm run build`, then `uv run askdocs serve` (FastAPI serves the built app at http://127.0.0.1:8000). Without a build, `serve` shows a hint page; the CLI works regardless.

## CLI

```bash
uv run askdocs ingest notes.md handbook.md     # add documents
uv run askdocs list                            # show what's ingested
uv run askdocs ask "what does the handbook say about refunds?"
uv run askdocs reset                           # clear the knowledge base
uv run askdocs serve                           # just the web server
```

Without `ANTHROPIC_API_KEY` set, askdocs answers via llmkit's offline mock provider (so you can try the full flow with no key — the UI shows "offline · mock answers"). Set the key for real Claude answers; choose a model with `ASKDOCS_MODEL=sonnet`.

## As a library

```python
from askdocs import Assistant, DocumentStore

store = DocumentStore("askdocs.db")
store.add_document("handbook.md", text)

assistant = Assistant(store)          # uses llmkit's LLM.from_env
answer = assistant.ask("How do refunds work?")
print(answer.text)
for s in answer.sources:
    print(f"[{s.n}] {s.source} — {s.snippet}")
```

Inject a mock LLM to test offline:

```python
from llmkit import LLM
Assistant(store, llm=LLM.mock(["a canned answer"]))
```

## How it works

1. **Ingest** — documents are split into overlapping ~800-char chunks (`chunking.py`) and stored in SQLite (`store.py`).
2. **Retrieve** — a question is scored against every chunk by term overlap; the top-k are selected (`DocumentStore.search`).
3. **Answer** — the chunks become a context block in a prompt; llmkit sends it to Claude (or the mock) with a system prompt that says *answer only from the context and cite sources* (`assistant.py`).

## Development

```bash
uv sync
uv run pytest        # offline — no API key needed (llmkit mock)
```

## Project layout

```
askdocs/
├── pyproject.toml          # depends on llmkit (from GitHub)
├── main.py
├── src/askdocs/
│   ├── config.py
│   ├── chunking.py         # split documents into overlapping chunks
│   ├── store.py            # SQLite store + keyword retrieval (the seam)
│   ├── assistant.py        # retrieve -> prompt -> llmkit answer + sources
│   └── cli.py              # ingest / ask / list / reset
└── tests/
```

## License

MIT
