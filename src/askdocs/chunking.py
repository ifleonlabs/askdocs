"""Splitting documents into overlapping chunks for retrieval."""

from __future__ import annotations

import re

_PARA = re.compile(r"\n\s*\n")


def split_text(text: str, *, size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into ~``size``-character chunks that overlap by ``overlap``.

    Paragraph boundaries are preferred: paragraphs are packed into a chunk until
    it would exceed ``size``. An over-long paragraph is hard-split, carrying an
    overlap tail forward so context isn't lost at the seam.
    """
    text = text.strip()
    if not text:
        return []

    chunks: list[str] = []
    current = ""
    for para in (p.strip() for p in _PARA.split(text) if p.strip()):
        if len(para) > size:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_hard_split(para, size, overlap))
            continue
        if current and len(current) + len(para) + 2 > size:
            chunks.append(current)
            current = _tail(current, overlap)
        current = f"{current}\n\n{para}".strip() if current else para

    if current:
        chunks.append(current)
    return chunks


def _hard_split(text: str, size: int, overlap: int) -> list[str]:
    step = max(1, size - overlap)
    return [text[i:i + size] for i in range(0, len(text), step)]


def _tail(text: str, overlap: int) -> str:
    return text[-overlap:] if overlap and len(text) > overlap else ""
