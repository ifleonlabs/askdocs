"""Settings for askdocs."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    db_path: str = "askdocs.db"
    model: str = "opus"          # llmkit alias (opus/sonnet/haiku) or full ID
    chunk_size: int = 800        # target characters per chunk
    chunk_overlap: int = 120     # characters shared between adjacent chunks
    top_k: int = 4               # chunks retrieved per question

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            db_path=os.environ.get("ASKDOCS_DB", cls.db_path),
            model=os.environ.get("ASKDOCS_MODEL", cls.model),
        )
