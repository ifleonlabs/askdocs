"""The assistant: retrieve relevant chunks, then answer with llmkit.

The LLM is provided by llmkit's ``LLM.from_env`` — so with ``ANTHROPIC_API_KEY``
set it talks to Claude, and without one it transparently uses llmkit's offline
mock provider. That makes the whole assistant runnable (and testable) with no key.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from llmkit import LLM, PromptTemplate

from .store import DocumentStore, Hit

SYSTEM_PROMPT = (
    "You are askdocs, a careful assistant. Answer the user's question using ONLY "
    "the provided context passages. If the context does not contain the answer, "
    "say you don't know. Cite the passages you use with their [n] markers."
)

USER_TEMPLATE = (
    "Context passages:\n{context}\n\n"
    "Question: {question}\n\n"
    "Answer (cite sources as [n]):"
)


@dataclass
class Source:
    n: int
    source: str
    snippet: str


@dataclass
class Answer:
    text: str
    sources: list[Source] = field(default_factory=list)

    def __str__(self) -> str:
        return self.text


class Assistant:
    def __init__(self, store: DocumentStore, *, llm: LLM | None = None,
                 model: str = "opus", top_k: int = 4) -> None:
        self.store = store
        self.top_k = top_k
        self._model = model
        self._llm = llm  # injected (e.g. a mock) or built lazily
        self._template = PromptTemplate(USER_TEMPLATE)

    @property
    def llm(self) -> LLM:
        if self._llm is None:
            self._llm = LLM.from_env(model=self._model, system=SYSTEM_PROMPT)
        return self._llm

    # --- ingest ------------------------------------------------------------
    def ingest_text(self, source: str, text: str) -> int:
        return self.store.add_document(source, text)

    def ingest_file(self, path: str) -> int:
        from pathlib import Path

        p = Path(path)
        return self.ingest_text(p.name, p.read_text(encoding="utf-8"))

    # --- ask ---------------------------------------------------------------
    def ask(self, question: str, *, k: int | None = None) -> Answer:
        hits = self.store.search(question, k or self.top_k)
        context = _format_context(hits) if hits else "(no relevant passages found)"
        prompt = self._template.render(context=context, question=question)
        text = str(self.llm.ask(prompt))
        sources = [
            Source(n=i + 1, source=h.source, snippet=h.text[:140].strip())
            for i, h in enumerate(hits)
        ]
        return Answer(text=text, sources=sources)


def _format_context(hits: list[Hit]) -> str:
    return "\n\n".join(f"[{i + 1}] ({h.source}) {h.text}" for i, h in enumerate(hits))
