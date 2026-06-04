"""API tests for the askdocs FastAPI app (offline — llmkit mock answers)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from askdocs.app import app, store


@pytest.fixture
def client():
    store.reset()
    return TestClient(app)


def test_status_empty(client):
    r = client.get("/api/status")
    assert r.status_code == 200
    assert r.json()["chunks"] == 0


def test_ingest_then_ask_cites_source(client):
    r = client.post("/api/ingest", json={"source": "py.md",
                                         "text": "Python is great for data science and scripting."})
    assert r.status_code == 200 and r.json()["chunks"] >= 1

    a = client.post("/api/ask", json={"question": "what is python good for"})
    assert a.status_code == 200
    body = a.json()
    assert body["text"]  # mock echoes the prompt -> non-empty
    assert body["sources"] and body["sources"][0]["source"] == "py.md"


def test_documents_and_reset(client):
    client.post("/api/ingest", json={"source": "a.md", "text": "one two three"})
    docs = client.get("/api/documents").json()
    assert docs and docs[0]["source"] == "a.md"
    client.post("/api/reset")
    assert client.get("/api/documents").json() == []


def test_ask_requires_question(client):
    assert client.post("/api/ask", json={"question": "   "}).status_code == 400


def test_ingest_requires_text(client):
    assert client.post("/api/ingest", json={"source": "x", "text": ""}).status_code == 400


def test_index_is_served(client):
    assert client.get("/").status_code == 200


def test_health_and_security_headers(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
