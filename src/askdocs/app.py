"""FastAPI app for askdocs: ingest documents, ask questions, manage the library.

API-only under /api; the built React frontend (frontend/dist) is served at /,
with a no-build HTML fallback. No auth — askdocs is a personal, local tool.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .assistant import Assistant
from .config import Settings
from .store import DocumentStore

settings = Settings.from_env()
store = DocumentStore(settings.db_path, chunk_size=settings.chunk_size,
                      chunk_overlap=settings.chunk_overlap)
assistant = Assistant(store, model=settings.model, top_k=settings.top_k)

app = FastAPI(title="askdocs", description="Ask questions over your own documents.")

# --- security headers ----------------------------------------------------
_CSP = (
    "default-src 'self'; script-src 'self'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; "
    "connect-src 'self'; base-uri 'self'; frame-ancestors 'none'"
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Content-Security-Policy", _CSP)
    response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


# --- schemas -------------------------------------------------------------
class AskRequest(BaseModel):
    question: str
    k: int | None = None


class SourceOut(BaseModel):
    n: int
    source: str
    snippet: str


class AskResponse(BaseModel):
    text: str
    sources: list[SourceOut]


class IngestRequest(BaseModel):
    source: str = "untitled"
    text: str


class DocOut(BaseModel):
    source: str
    chunks: int


# --- routes --------------------------------------------------------------
@app.get("/api/status")
def status() -> dict:
    return {
        "documents": len(store.documents()),
        "chunks": store.chunk_count(),
        "model": settings.model,
        "has_api_key": bool(os.environ.get("ANTHROPIC_API_KEY")),
    }


@app.post("/api/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    if not req.question.strip():
        raise HTTPException(400, "Question is required.")
    answer = assistant.ask(req.question, k=req.k)
    return AskResponse(
        text=answer.text,
        sources=[SourceOut(n=s.n, source=s.source, snippet=s.snippet) for s in answer.sources],
    )


@app.post("/api/ingest")
def ingest(req: IngestRequest) -> dict:
    if not req.text.strip():
        raise HTTPException(400, "No text to ingest.")
    source = req.source.strip() or "untitled"
    chunks = assistant.ingest_text(source, req.text)
    return {"source": source, "chunks": chunks}


@app.get("/api/documents", response_model=list[DocOut])
def documents() -> list[DocOut]:
    return [DocOut(source=s, chunks=n) for s, n in store.documents()]


@app.post("/api/reset")
def reset() -> dict:
    store.reset()
    return {"ok": True}


# --- UI ------------------------------------------------------------------
_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
else:
    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        return HTMLResponse(
            "<h1>askdocs</h1><p>Build the frontend: "
            "<code>cd frontend &amp;&amp; npm install &amp;&amp; npm run build</code>, "
            "or run <code>python dev.py</code>.</p>"
        )
