"""MCP server exposing code-review tools over stdio or streamable-http."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from .reviewer import DEFAULT_BASE_URL, DEFAULT_MODEL, review_diff as _review_diff, review_file as _review_file

MCP_PORT = 8001

mcp = FastMCP(
    "code-review",
    instructions=(
        "Runs LLM-backed code reviews against a *local* LLM endpoint "
        "(no data leaves the host). Use review_diff for a unified diff, "
        "review_file for a single file's contents, or review_path to "
        "read a file from disk and review it."
    ),
    host="0.0.0.0",
    port=MCP_PORT,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False,
    ),
)


@mcp.tool()
async def review_diff(
    diff: str,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> str:
    """Review a unified diff (e.g. from `git diff`).

    Args:
        diff: Unified diff text. Long diffs are truncated server-side.
        base_url: OpenAI-compatible endpoint. Defaults to the local proxy.
        model: Model name passed to the endpoint.

    Returns:
        Markdown review (Summary / Issues / Tests sections).
    """
    return await _review_diff(diff, base_url=base_url, model=model)


@mcp.tool()
async def review_file(
    path: str,
    code: str,
    language: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> str:
    """Review a single source file given its path and contents.

    Args:
        path: File path (used only for context / display).
        code: Full file contents.
        language: Optional language hint, e.g. "python", "typescript".
    """
    return await _review_file(path, code, language=language, base_url=base_url, model=model)


@mcp.tool()
async def review_path(
    path: str,
    language: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> str:
    """Read a file from disk and review it.

    The path must be absolute or relative to the server's cwd.
    """
    p = Path(path).expanduser()
    if not p.is_file():
        return f"_(no such file: {p})_"
    code = p.read_text(encoding="utf-8", errors="replace")
    return await _review_file(str(p), code, language=language, base_url=base_url, model=model)


Transport = Literal["stdio", "sse", "streamable-http"]


def main(transport: Transport = "stdio") -> None:
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
