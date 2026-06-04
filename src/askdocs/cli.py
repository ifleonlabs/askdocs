"""Command-line interface for askdocs."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import typer
from rich.console import Console

from .assistant import Assistant
from .config import Settings
from .store import DocumentStore

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        pass

app = typer.Typer(
    help="askdocs — ask questions over your own documents (built on llmkit).",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


def _assistant() -> Assistant:
    settings = Settings.from_env()
    store = DocumentStore(settings.db_path, chunk_size=settings.chunk_size,
                          chunk_overlap=settings.chunk_overlap)
    return Assistant(store, model=settings.model, top_k=settings.top_k)


@app.command()
def ingest(paths: list[Path] = typer.Argument(..., help="Text/markdown files to ingest.")) -> None:
    """Add documents to the knowledge base."""
    assistant = _assistant()
    total = 0
    for path in paths:
        if not path.is_file():
            console.print(f"[yellow]skip[/yellow] {path} (not a file)")
            continue
        n = assistant.ingest_file(str(path))
        total += n
        console.print(f"[green]+[/green] {path.name}: {n} chunk(s)")
    console.print(f"[bold]Ingested {total} chunk(s).[/bold]")


@app.command()
def ask(question: str = typer.Argument(..., help="Your question.")) -> None:
    """Ask a question over the ingested documents."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        console.print("[yellow]No ANTHROPIC_API_KEY — using llmkit's offline mock provider.[/yellow]")
    answer = _assistant().ask(question)
    console.print(f"\n{answer.text}\n")
    if answer.sources:
        console.print("[dim]Sources:[/dim]")
        for s in answer.sources:
            console.print(f"  [cyan][{s.n}][/cyan] {s.source} — {s.snippet}")


@app.command("list")
def list_docs() -> None:
    """List ingested documents."""
    docs = _assistant().store.documents()
    if not docs:
        console.print("[yellow]No documents ingested yet.[/yellow]")
        return
    for source, n in docs:
        console.print(f"  {source} — [cyan]{n}[/cyan] chunk(s)")


@app.command()
def reset() -> None:
    """Delete all ingested documents."""
    _assistant().store.reset()
    console.print("[green]Knowledge base cleared.[/green]")


@app.command()
def serve(host: str = typer.Option("127.0.0.1", "--host"),
          port: int = typer.Option(8000, "--port", "-p")) -> None:
    """Run the web server (API + dashboard)."""
    import uvicorn

    uvicorn.run("askdocs.app:app", host=host, port=port)


if __name__ == "__main__":
    app()
