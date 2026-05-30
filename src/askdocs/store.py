"""SQLite-backed document/chunk storage with simple keyword retrieval.

The retrieval here is a deliberate *skeleton*: term-overlap scoring, no
embeddings. It defines the seam (``DocumentStore.search``) that a future vector
store engine part will slot into — same interface, smarter ranking.
"""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .chunking import split_text

_WORD = re.compile(r"[a-z0-9]+")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    source     TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    ordinal     INTEGER NOT NULL,
    text        TEXT NOT NULL
);
"""


def _tokens(text: str) -> list[str]:
    return _WORD.findall(text.lower())


@dataclass
class Hit:
    text: str
    source: str
    score: float
    ordinal: int


class DocumentStore:
    def __init__(self, path: str | Path = "askdocs.db", *, chunk_size: int = 800,
                 chunk_overlap: int = 120) -> None:
        self.path = str(path)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    # --- ingest ------------------------------------------------------------
    def add_document(self, source: str, text: str) -> int:
        """Store a document split into chunks. Returns the number of chunks."""
        pieces = split_text(text, size=self.chunk_size, overlap=self.chunk_overlap)
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO documents (source, created_at) VALUES (?, ?)",
                (source, datetime.now(timezone.utc).isoformat()),
            )
            doc_id = cur.lastrowid
            conn.executemany(
                "INSERT INTO chunks (document_id, ordinal, text) VALUES (?, ?, ?)",
                [(doc_id, i, piece) for i, piece in enumerate(pieces)],
            )
        return len(pieces)

    # --- retrieve ----------------------------------------------------------
    def search(self, query: str, k: int = 4) -> list[Hit]:
        """Return the top-``k`` chunks by term-overlap score (skeleton ranking)."""
        terms = set(_tokens(query))
        if not terms:
            return []
        rows = self._all_chunks()
        scored: list[Hit] = []
        for source, ordinal, text in rows:
            score = _overlap_score(terms, text)
            if score > 0:
                scored.append(Hit(text=text, source=source, score=score, ordinal=ordinal))
        scored.sort(key=lambda h: h.score, reverse=True)
        return scored[:k]

    def _all_chunks(self) -> list[tuple[str, int, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT d.source AS source, c.ordinal AS ordinal, c.text AS text
                   FROM chunks c JOIN documents d ON d.id = c.document_id"""
            ).fetchall()
        return [(r["source"], r["ordinal"], r["text"]) for r in rows]

    # --- admin -------------------------------------------------------------
    def documents(self) -> list[tuple[str, int]]:
        """Return (source, chunk_count) for each stored document."""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT d.source AS source, COUNT(c.id) AS n
                   FROM documents d LEFT JOIN chunks c ON c.document_id = d.id
                   GROUP BY d.id ORDER BY d.id"""
            ).fetchall()
        return [(r["source"], r["n"]) for r in rows]

    def chunk_count(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    def reset(self) -> None:
        with self._connect() as conn:
            conn.executescript("DELETE FROM chunks; DELETE FROM documents;")


def _overlap_score(query_terms: set[str], text: str) -> float:
    """Distinct query terms present, plus a small frequency bonus."""
    chunk_terms = _tokens(text)
    if not chunk_terms:
        return 0.0
    present = query_terms.intersection(chunk_terms)
    if not present:
        return 0.0
    freq = sum(chunk_terms.count(t) for t in present) / len(chunk_terms)
    return len(present) + freq
