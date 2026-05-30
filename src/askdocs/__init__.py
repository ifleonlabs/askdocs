"""askdocs — a small retrieval-augmented assistant over your own documents,
built on llmkit. (Skeleton: keyword retrieval now, vector store later.)"""

from .assistant import Answer, Assistant, Source
from .config import Settings
from .store import DocumentStore, Hit

__version__ = "0.1.0"

__all__ = [
    "Assistant",
    "Answer",
    "Source",
    "DocumentStore",
    "Hit",
    "Settings",
]
