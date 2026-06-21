#!/usr/bin/env python3
"""Santismm Knowledge Platform — MCP server (v1).

A dependency-free Model Context Protocol server over stdio that lets AI agents
query the knowledge base natively. It implements the subset of the MCP wire
protocol needed for tool use: `initialize`, `tools/list`, and `tools/call`.

Tools (v1 — query):
  - list_documents   : list/filter documents by domain, category, status, tag
  - get_document     : fetch a document's full Markdown by id
  - search_documents : keyword search across titles, summaries, tags, and body

Data source: generated/index.json (run `python scripts/generate.py` first) with
a fallback to scanning docs/ directly so the server works even before a build.

Run:
  python mcp/server.py            # speaks MCP over stdio

This is intentionally dependency-free so it runs anywhere Python 3.10+ exists.
Roadmap: v2 adds semantic search; v3 adds knowledge-graph navigation.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX_PATH = ROOT / "generated" / "index.json"
DOCS_DIR = ROOT / "docs"

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "santismm-knowledge", "version": "1.0.0"}


# --------------------------------------------------------------------------- #
# Corpus loading
# --------------------------------------------------------------------------- #
def load_documents() -> list[dict]:
    """Load the document index, preferring the generated index.json."""
    if INDEX_PATH.exists():
        data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        return data.get("documents", [])
    # Fallback: scan docs/ for frontmatter so the server still works pre-build.
    return _scan_docs()


def _scan_docs() -> list[dict]:
    import re

    fm = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
    docs: list[dict] = []
    for path in sorted(DOCS_DIR.rglob("*.md")):
        if path.name.lower() in {"readme.md", "index.md"}:
            continue
        text = path.read_text(encoding="utf-8")
        m = fm.match(text)
        if not m:
            continue
        meta: dict[str, str] = {}
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith((" ", "-")):
                k, _, v = line.partition(":")
                meta[k.strip()] = v.strip()
        if "id" not in meta:
            continue
        docs.append(
            {
                "id": meta.get("id"),
                "title": meta.get("title"),
                "domain": meta.get("domain"),
                "category": meta.get("category"),
                "status": meta.get("status"),
                "summary": meta.get("summary"),
                "path": path.relative_to(ROOT).as_posix(),
                "tags": [],
            }
        )
    return docs


def read_body(rel_path: str) -> str:
    path = ROOT / rel_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- #
# Tool implementations
# --------------------------------------------------------------------------- #
def tool_list_documents(args: dict) -> str:
    docs = load_documents()
    for key in ("domain", "category", "status"):
        if args.get(key):
            want = str(args[key]).lower()
            docs = [d for d in docs if str(d.get(key, "")).lower() == want]
    if args.get("tag"):
        tag = str(args["tag"]).lower()
        docs = [d for d in docs if tag in [str(t).lower() for t in d.get("tags", [])]]
    lines = [
        f"- {d['id']} [{d.get('domain')}] {d.get('title')}: {d.get('summary', '')}"
        for d in docs
    ]
    header = f"{len(lines)} document(s):"
    return "\n".join([header, *lines]) if lines else "No matching documents."


def tool_get_document(args: dict) -> str:
    doc_id = str(args.get("id", "")).strip().upper()
    if not doc_id:
        return "Error: 'id' is required."
    for d in load_documents():
        if str(d.get("id", "")).upper() == doc_id:
            body = read_body(d.get("path", ""))
            return body or f"Document {doc_id} found but body could not be read."
    return f"No document with id '{doc_id}'."


def tool_search_documents(args: dict) -> str:
    query = str(args.get("query", "")).strip().lower()
    if not query:
        return "Error: 'query' is required."
    terms = query.split()
    results: list[tuple[int, dict]] = []
    for d in load_documents():
        haystack = " ".join(
            str(d.get(k, "")) for k in ("id", "title", "summary", "category", "domain")
        ).lower()
        haystack += " " + " ".join(str(t) for t in d.get("tags", [])).lower()
        body = read_body(d.get("path", "")).lower()
        score = 0
        for term in terms:
            score += 3 * haystack.count(term)
            score += body.count(term)
        if score:
            results.append((score, d))
    results.sort(key=lambda r: r[0], reverse=True)
    if not results:
        return f"No results for '{query}'."
    lines = [
        f"- {d['id']} [{d.get('domain')}] {d.get('title')} (score {s}): {d.get('summary', '')}"
        for s, d in results[:15]
    ]
    return "\n".join([f"Top {len(lines)} result(s) for '{query}':", *lines])


TOOLS = [
    {
        "name": "list_documents",
        "description": "List knowledge-base documents, optionally filtered by domain, category, status, or tag.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string", "description": "Harness | Patterns | Governance | Architectures | Benchmarks | Evaluation"},
                "category": {"type": "string"},
                "status": {"type": "string"},
                "tag": {"type": "string"},
            },
        },
        "_impl": tool_list_documents,
    },
    {
        "name": "get_document",
        "description": "Return the full Markdown of a document by its id (e.g. PAT-001, ARCH-002, GOV-001).",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string"}},
            "required": ["id"],
        },
        "_impl": tool_get_document,
    },
    {
        "name": "search_documents",
        "description": "Keyword search across the corpus (titles, summaries, tags, and full text).",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
        "_impl": tool_search_documents,
    },
]
TOOL_IMPL = {t["name"]: t["_impl"] for t in TOOLS}
PUBLIC_TOOLS = [{k: v for k, v in t.items() if not k.startswith("_")} for t in TOOLS]


# --------------------------------------------------------------------------- #
# JSON-RPC / MCP plumbing (stdio)
# --------------------------------------------------------------------------- #
def handle(request: dict) -> dict | None:
    method = request.get("method")
    req_id = request.get("id")

    if method == "initialize":
        return _result(req_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        })
    if method == "notifications/initialized":
        return None  # notification, no response
    if method == "tools/list":
        return _result(req_id, {"tools": PUBLIC_TOOLS})
    if method == "tools/call":
        params = request.get("params", {})
        name = params.get("name")
        impl = TOOL_IMPL.get(name)
        if impl is None:
            return _error(req_id, -32601, f"Unknown tool: {name}")
        try:
            text = impl(params.get("arguments", {}) or {})
        except Exception as exc:  # noqa: BLE001
            return _error(req_id, -32603, f"Tool error: {exc}")
        return _result(req_id, {"content": [{"type": "text", "text": text}]})
    if method == "ping":
        return _result(req_id, {})
    return _error(req_id, -32601, f"Unknown method: {method}")


def _result(req_id, result) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _error(req_id, code, message) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
