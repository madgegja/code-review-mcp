"""Tests for the reviewer using httpx MockTransport."""

from __future__ import annotations

import httpx
import pytest

from code_review_mcp import reviewer


def _ok(text: str = "## Summary\nLooks fine.") -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"role": "assistant", "content": text}}]},
        )

    return httpx.MockTransport(handler)


@pytest.mark.asyncio
async def test_review_diff_returns_model_text(monkeypatch) -> None:
    transport = _ok("## Summary\nAdds X.")
    real_client = httpx.AsyncClient

    def patched(*args, **kwargs):
        kwargs["transport"] = transport
        return real_client(*args, **kwargs)

    monkeypatch.setattr(reviewer.httpx, "AsyncClient", patched)
    result = await reviewer.review_diff("diff --git a b\n+x\n")
    assert result.startswith("## Summary")


@pytest.mark.asyncio
async def test_review_diff_short_circuits_on_empty() -> None:
    result = await reviewer.review_diff("   \n  ")
    assert "empty diff" in result


@pytest.mark.asyncio
async def test_review_file_short_circuits_on_empty() -> None:
    result = await reviewer.review_file("a.py", "")
    assert "empty file" in result


@pytest.mark.asyncio
async def test_review_file_passes_language(monkeypatch) -> None:
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        body = request.content.decode()
        captured["body"] = body
        return httpx.Response(
            200,
            json={"choices": [{"message": {"role": "assistant", "content": "ok"}}]},
        )

    transport = httpx.MockTransport(handler)
    real_client = httpx.AsyncClient

    def patched(*args, **kwargs):
        kwargs["transport"] = transport
        return real_client(*args, **kwargs)

    monkeypatch.setattr(reviewer.httpx, "AsyncClient", patched)
    await reviewer.review_file("foo.py", "print('x')", language="python")
    assert "python" in captured["body"]
