"""Async client that asks the local LLM for a code review."""

from __future__ import annotations

import os

import httpx

DEFAULT_BASE_URL = os.environ.get("CODE_REVIEW_BASE_URL", "http://172.24.0.1:4000/v1")
DEFAULT_MODEL = os.environ.get("CODE_REVIEW_MODEL", "darwin")

_DIFF_PROMPT = """You are reviewing a code diff. Focus on real issues, not style nits.

[Diff]
{diff}

Output format:
## Summary
One sentence on what the change does.

## Issues
- **<severity>** [file:line] short description and why it matters.
  (severity: bug | risk | smell | nit; use 0-5 bullets, omit section if none)

## Tests
- One sentence on whether tests cover the change adequately.

Be concise. Do not invent issues. If the diff looks fine, say so."""

_FILE_PROMPT = """You are reviewing a single source file ({path}, {lang}).
Focus on correctness, security, error handling, and obvious smells.

[File]
{code}

Output format:
## Summary
One sentence on the file's purpose.

## Issues
- **<severity>** [line] short description.
  (severity: bug | risk | smell | nit; 0-8 bullets)

## Suggestions
- 0-3 bullets on improvements that are *worth the churn*."""


async def _chat(
    prompt: str,
    *,
    base_url: str,
    model: str,
    max_tokens: int,
    temperature: float,
    timeout: float,
) -> str:
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}],
    }
    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(endpoint, json=payload)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()


async def review_diff(
    diff: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 2048,
    temperature: float = 0.2,
    timeout: float = 180.0,
) -> str:
    if not diff.strip():
        return "_(empty diff — nothing to review)_"
    prompt = _DIFF_PROMPT.format(diff=diff[:30000])
    return await _chat(
        prompt,
        base_url=base_url,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        timeout=timeout,
    )


async def review_file(
    path: str,
    code: str,
    *,
    language: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 2048,
    temperature: float = 0.2,
    timeout: float = 180.0,
) -> str:
    if not code.strip():
        return "_(empty file — nothing to review)_"
    prompt = _FILE_PROMPT.format(
        path=path, lang=language or "unknown", code=code[:30000]
    )
    return await _chat(
        prompt,
        base_url=base_url,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        timeout=timeout,
    )
