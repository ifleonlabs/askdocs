"""Offline tests for askdocs — retrieval is exact, the LLM is llmkit's mock."""

from __future__ import annotations

from llmkit import LLM

from askdocs import Assistant, DocumentStore
from askdocs.chunking import split_text


def echo_llm() -> LLM:
    """A mock LLM that returns the exact prompt it was given (so we can assert
    on what context the assistant fed it)."""
    return LLM.mock(responder=lambda messages: messages[-1].content)


# --- chunking ------------------------------------------------------------
def test_split_empty():
    assert split_text("") == []


def test_split_short_is_one_chunk():
    assert split_text("hello world") == ["hello world"]


def test_split_long_makes_multiple_overlapping_chunks():
    text = "\n\n".join(f"paragraph {i} " + "word " * 40 for i in range(5))
    chunks = split_text(text, size=200, overlap=40)
    assert len(chunks) > 1
    assert all(len(c) <= 200 + 40 for c in chunks)


# --- store / retrieval ---------------------------------------------------
def test_add_and_count(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    n = store.add_document("a.md", "one two three four")
    assert n == 1 and store.chunk_count() == 1


def test_search_finds_relevant_skips_irrelevant(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("py.md", "Python is a high-level programming language")
    store.add_document("dog.md", "Dogs are loyal animals")
    hits = store.search("programming language")
    assert len(hits) == 1 and hits[0].source == "py.md"


def test_search_ranks_more_overlap_first(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("a.md", "alpha only here")
    store.add_document("b.md", "alpha beta gamma all present")
    hits = store.search("alpha beta gamma")
    assert hits[0].source == "b.md" and hits[0].score >= hits[-1].score


def test_empty_query_returns_nothing(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("a.md", "some text")
    assert store.search("") == []


def test_documents_and_reset(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("a.md", "one two three")
    assert store.documents()[0][0] == "a.md"
    store.reset()
    assert store.chunk_count() == 0 and store.documents() == []


# --- assistant (RAG wiring, offline via llmkit mock) ---------------------
def test_assistant_feeds_retrieved_context_to_llm(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("python.md", "Python is widely used for data science and automation.")
    store.add_document("bread.md", "To bake bread you need flour, water, yeast and salt.")

    answer = Assistant(store, llm=echo_llm()).ask("What is Python used for?")
    # The echo LLM returns the prompt, so the answer reflects the context built.
    assert "Python" in answer.text
    assert "bread" not in answer.text          # irrelevant doc was not retrieved
    assert answer.sources and answer.sources[0].source == "python.md"


def test_assistant_returns_llm_answer_and_sources(tmp_path):
    store = DocumentStore(tmp_path / "k.db")
    store.add_document("cats.md", "Cats are small carnivorous mammals.")
    answer = Assistant(store, llm=LLM.mock(["Cats are mammals."])).ask("what are cats")
    assert answer.text == "Cats are mammals."
    assert len(answer.sources) == 1 and answer.sources[0].source == "cats.md"


def test_ask_with_empty_store_says_no_passages(tmp_path):
    answer = Assistant(DocumentStore(tmp_path / "k.db"), llm=echo_llm()).ask("anything?")
    assert answer.sources == []
    assert "no relevant passages" in answer.text
