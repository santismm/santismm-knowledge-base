# Producer → Consumer Contract (v1)

This repository is the **producer** (single source of truth). The website,
agents, satellite repos, and any other system are **consumers**. This document
freezes the public interface between them so consumers can build against a
stable contract. (Platform v5.1 task K2.)

> **Rule:** the repo produces, consumers consume, one direction only. No
> consumer re-derives or edits knowledge. If content must change, it changes in
> `docs/` and is regenerated here.

## The public API of this repo

Consumers may depend **only** on these generated artifacts. Everything else
(the raw `docs/` layout, script internals) is subject to change without notice.

| Artifact | Purpose | Shape |
|----------|---------|-------|
| `generated/index.json` | Full metadata index of every document | `{ generated_at, count, documents[] }` |
| `generated/graph.json` | Knowledge graph (nodes + undirected edges) | `{ nodes[], edges[] }` |
| `generated/jsonld/{ID}.jsonld` | Per-document Schema.org `TechArticle` | one file per document |
| `site/llms.txt` | Summarised agent index (llmstxt.org) | text |
| `site/llms-full.txt` | Full consolidated corpus | text |
| `site/sitemap.xml` · `site/rss.xml` | Discovery | XML |

### `documents[]` entry (the stable record)

```json
{
  "id": "PAT-011",
  "title": "Human Approval Gate",
  "domain": "Patterns",
  "category": "Safety & oversight",
  "status": "Draft",
  "summary": "…",
  "evidence_level": "theoretical",
  "confidence_level": "medium",
  "source_type": ["personal_experience"],
  "tags": ["…"],
  "path": "docs/patterns/PAT-011-human-approval-gate.md",
  "url": "/patterns/PAT-011-human-approval-gate",
  "related": ["PAT-012", "GOV-001"]
}
```

The `id` and `url` are the **stable addressing keys**. A consumer should key off
`id`; `url` is the canonical site path.

## Versioning

- This contract is **v1**. The version is recorded here and in
  `schema/ontology.json` (`version`).
- **Backwards-compatible changes** (adding a field, adding documents) do not
  bump the major version.
- A **breaking change** (renaming/removing a field, changing `url` semantics,
  changing the meaning of an enum) requires:
  1. a major version bump here,
  2. a `CHANGELOG.md` entry, and
  3. advance notice to the web team (coordinates with web tasks W1/W3).

## Regeneration guarantee

`generated/` and `site/` are produced deterministically from `docs/` by
`python scripts/generate.py`, gated by `python scripts/validate.py`. CI
regenerates them on every push to `main`. Consumers can therefore trust that
these artifacts always reflect the current `docs/` corpus. **Never hand-edit
them.**
