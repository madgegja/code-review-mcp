# code-review-mcp

MCP server (and CLI) that runs LLM-backed code reviews against a **local** LLM endpoint. No data leaves the host.

## Install

```bash
cd /home/jooyu/code-review-mcp
uv venv && source .venv/bin/activate
uv pip install -e '.[dev]'
```

## CLI use

```bash
HOST=$(ip route show default | awk '{print $3}')
git diff | code-review-mcp diff --base-url "http://$HOST:4000/v1" --model darwin
code-review-mcp file path/to/script.py --lang python
```

## MCP use

### stdio (Claude Desktop / Claude Code)

```json
{
  "mcpServers": {
    "code-review": {
      "command": "uv",
      "args": ["--directory", "/home/jooyu/code-review-mcp", "run", "code-review-mcp", "serve"]
    }
  }
}
```

### streamable-http

```bash
code-review-mcp serve -t streamable-http   # binds 0.0.0.0:8001/mcp
```

## Tools

- `review_diff(diff: str, base_url?, model?) -> markdown`
- `review_file(path: str, code: str, language?, base_url?, model?) -> markdown`
- `review_path(path: str, language?, base_url?, model?) -> markdown` — server reads the file

All tools return markdown sections: Summary, Issues (severity-tagged), and either Tests (diffs) or Suggestions (files).

## Env overrides

- `CODE_REVIEW_BASE_URL` — OpenAI-compatible endpoint (default `http://172.24.0.1:4000/v1`)
- `CODE_REVIEW_MODEL` — model name (default `darwin`)
