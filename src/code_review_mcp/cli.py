"""Typer CLI entry: launch the MCP server, or run reviews directly."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.markdown import Markdown

from .reviewer import DEFAULT_BASE_URL, DEFAULT_MODEL, review_diff, review_file

app = typer.Typer(help="Local LLM code review (CLI + MCP server).")
console = Console()


@app.command()
def serve(
    transport: str = typer.Option(
        "stdio", "--transport", "-t", help="stdio | streamable-http"
    ),
) -> None:
    """Launch the MCP server."""
    from .server import main

    main(transport=transport)  # type: ignore[arg-type]


@app.command()
def diff(
    path: Path = typer.Option(
        None, "--file", "-f", help="Read diff from a file. Otherwise reads stdin."
    ),
    base_url: str = typer.Option(DEFAULT_BASE_URL, "--base-url", "-u"),
    model: str = typer.Option(DEFAULT_MODEL, "--model", "-m"),
) -> None:
    """Review a unified diff (from --file or stdin)."""
    text = path.read_text(encoding="utf-8") if path else sys.stdin.read()
    review = asyncio.run(review_diff(text, base_url=base_url, model=model))
    console.print(Markdown(review))


@app.command()
def file(
    path: Path = typer.Argument(..., help="Source file to review."),
    language: str = typer.Option(None, "--lang", "-l", help="Optional language hint."),
    base_url: str = typer.Option(DEFAULT_BASE_URL, "--base-url", "-u"),
    model: str = typer.Option(DEFAULT_MODEL, "--model", "-m"),
) -> None:
    """Review a single source file from disk."""
    code = path.read_text(encoding="utf-8")
    review = asyncio.run(
        review_file(str(path), code, language=language, base_url=base_url, model=model)
    )
    console.print(Markdown(review))


@app.command()
def version() -> None:
    from . import __version__
    console.print(f"code-review-mcp {__version__}")


if __name__ == "__main__":
    app()
