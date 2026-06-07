"""Document storage + retrieval — now backed by the ragstore engine part.

This was the deliberate *seam*: retrieval started as term-overlap keyword
matching, with the note that "a future vector store engine part will slot in
behind the same interface". That part is now [ragstore](https://github.com/ifleonlabs/ragstore),
which gives BM25 ranking (and stemming, so "refund" matches "Refunds") — a real
upgrade with no change to the assistant. ``DocumentStore`` is a thin adapter
keeping the original API; ``Hit`` is re-exported from ragstore.
"""

from __future__ import annotations

from pathlib import Path

from ragstore import Hit, RagStore

__all__ = ["DocumentStore", "Hit"]


class DocumentStore:
    """A document store over ragstore. Same surface as before; BM25 underneath."""

    def __init__(self, path: str | Path = "askdocs.db", *, chunk_size: int = 800,
                 chunk_overlap: int = 120, method: str = "bm25") -> None:
        self.method = method
        self._rag = RagStore(path, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def add_document(self, source: str, text: str) -> int:
        return self._rag.add_document(source, text)

    def search(self, query: str, k: int = 4) -> list[Hit]:
        return self._rag.search(query, k, method=self.method)

    def documents(self) -> list[tuple[str, int]]:
        return self._rag.documents()

    def chunk_count(self) -> int:
        return self._rag.chunk_count()

    def reset(self) -> None:
        self._rag.reset()
