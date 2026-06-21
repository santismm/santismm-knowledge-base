# Santismm Knowledge MCP Server

A dependency-free [Model Context Protocol](https://modelcontextprotocol.io)
server that lets AI agents query the Santismm Knowledge Platform natively.

## Tools (v1)

| Tool | Purpose |
|------|---------|
| `list_documents` | List/filter documents by domain, category, status, or tag. |
| `get_document` | Fetch a document's full Markdown by `id` (e.g. `PAT-001`). |
| `search_documents` | Keyword search across titles, summaries, tags, and full text. |

## Run

```bash
python scripts/generate.py     # build generated/index.json (optional; server falls back to scanning docs/)
python mcp/server.py           # speaks MCP over stdio
```

## Configure in an MCP client

```json
{
  "mcpServers": {
    "santismm-knowledge": {
      "command": "python",
      "args": ["mcp/server.py"]
    }
  }
}
```

## Quick smoke test

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_documents","arguments":{"query":"human approval"}}}' \
  | python mcp/server.py
```

## Roadmap

- **v1 (now):** query patterns, architectures, and governance.
- **v2:** semantic search over the corpus.
- **v3:** knowledge-graph navigation (`generated/graph.json`).
