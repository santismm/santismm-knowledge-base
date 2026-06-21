# Knowledge Conventions

> This document is the contract every knowledge file in this repository must
> follow. It is the single source of truth for metadata, ontology, page
> structure, and the evidence model. Automated validation (`scripts/validate.py`)
> enforces the machine-checkable parts of this contract on every commit.

This repository is a **machine-native knowledge base**. Every file is written
to be consumed equally well by humans and by AI agents (RAG pipelines, MCP
clients, Deep Research agents). Consistency is therefore not cosmetic — it is
what makes the corpus parseable, linkable, and citable.

---

## 1. File anatomy

Every knowledge document is a single Markdown file with a YAML frontmatter
block delimited by `---`:

```markdown
---
id: PAT-011
title: Human Approval Gate
...
---

# Human Approval Gate

## Executive Summary
...
```

- One concept per file.
- The filename is the lowercased `id` plus a slug, e.g. `PAT-011-human-approval-gate.md`.
- Files live under the directory of their `domain` (see §4).

---

## 2. Identifier scheme

Every document has a globally unique, stable `id`. IDs are never reused or
renumbered. The prefix encodes the domain:

| Prefix | Domain                  | Directory               |
|--------|-------------------------|-------------------------|
| `HRN`  | Harness Engineering     | `docs/harness/`         |
| `PAT`  | Enterprise Agent Patterns | `docs/patterns/`      |
| `GOV`  | Enterprise AI Governance | `docs/governance/`     |
| `ARCH` | Reference Architectures | `docs/architectures/`   |
| `BEN`  | Benchmarks              | `docs/benchmarks/`      |
| `EVAL` | Evaluation              | `docs/evaluation/`      |

IDs are zero-padded to three digits: `PAT-001`, `ARCH-005`, `GOV-012`.

IDs are stable and are never renumbered. The one recorded exception is the
pattern-canon migration in
[`adr/ADR-0001-pattern-canon-migration.md`](adr/ADR-0001-pattern-canon-migration.md),
which renumbered `PAT-*` once to align the repo to the canonical web set. The
15 patterns are grouped into five categories — **Orchestration**, **Reliability**,
**Safety & oversight**, **Retrieval & knowledge**, and **Cost & performance** —
carried in the `category` field.

---

## 3. Frontmatter schema

The following fields are **required** on every knowledge document:

| Field              | Type        | Notes |
|--------------------|-------------|-------|
| `id`               | string      | Matches the ID scheme in §2. Unique across the repo. |
| `title`            | string      | Human title, no trailing punctuation. |
| `domain`           | enum        | `Harness` \| `Patterns` \| `Governance` \| `Architectures` \| `Benchmarks` \| `Evaluation` |
| `category`         | string      | Free-form sub-grouping within a domain (e.g. `Memory`, `Governance`, `Orchestration`). |
| `status`           | enum        | `Draft` \| `Review` \| `Stable` \| `Production` |
| `author`           | string      | Defaults to `Santiago Santa María`. |
| `created`          | date        | `YYYY-MM-DD`. |
| `updated`          | date        | `YYYY-MM-DD`, ≥ `created`. |
| `summary`          | string      | One sentence (≤ 280 chars). Used in indexes, `llms.txt`, and JSON-LD `description`. |
| `evidence_level`   | enum        | `production` \| `simulation` \| `benchmark` \| `theoretical` |
| `confidence_level` | enum        | `high` \| `medium` \| `low` |
| `source_type`      | list[enum]  | One or more of: `personal_experience`, `production_system`, `benchmark`, `paper`, `industry_observation` |

Optional but recommended:

| Field      | Type        | Notes |
|------------|-------------|-------|
| `related`  | list[id]    | IDs of related documents. Validated for existence; back-links are generated automatically. |
| `tags`     | list[string]| Lowercase, hyphenated keywords. |
| `aliases`  | list[string]| Alternative titles the concept is known by. |

> **Honesty rule.** `evidence_level` and `confidence_level` must describe the
> *actual* strength of the evidence presented in the file. A `theoretical`
> document must not be tagged `production`. Illustrative or representative
> scenarios must be labelled as such in the prose (see §6).

---

## 4. The three pillars (ontology)

Every document belongs to exactly one of the three pillars. If a topic does not
clearly belong to one of these, it is not published.

1. **Harness Engineering** — the discipline of building reliable agentic
   systems for enterprise environments.
2. **Enterprise Agent Patterns** — reusable, named solutions to recurring
   problems in agent design.
3. **Enterprise AI Governance** — policies, standards, controls, and frameworks
   for governing agentic systems.

Reference Architectures, Benchmarks, and Evaluation are *supporting* domains
that compose and measure the three pillars.

---

## 5. Required page structure

Knowledge documents (patterns, architectures, governance controls, handbook
chapters) use the canonical section order below. Sections that do not apply to
a given document may be omitted, but present sections must keep this order and
these exact headings.

1. `## Executive Summary` — 2–4 sentences. What this is and why it matters.
2. `## Key Concepts` — bulleted glossary of the terms used.
3. `## Definition` — the canonical, citable definition.
4. `## Architecture Diagram` — a Mermaid diagram.
5. `## Detailed Explanation` — the body.
6. `## Production Evidence` — see §6.
7. `## Observed Failure Modes` — what breaks in the real world.
8. `## KPIs` — see §7.
9. `## Cost Metrics`
10. `## Scaling Characteristics`
11. `## Related Content` — curated links (back-links auto-appended).
12. `## References` — citations.
13. `## FAQs`

---

## 6. The evidence model (Evidence First)

Every claim of consequence is backed by evidence and labelled with its
provenance. Pattern and architecture documents include a **Production
Evidence** block with the following sub-structure:

```markdown
## Production Evidence

> **Evidence level:** production · **Confidence:** high · **Source:** production_system

- **Context:** Where this was observed (industry, system class).
- **Scenario:** What problem was being solved.
- **Technology:** The stack involved.
- **Load:** The scale (req/s, tokens, concurrency, data volume).
- **Results:** The measured outcome.

### Observed Failure Modes
What failed, and under what conditions.

### Lessons Learned
What was learned and what changed as a result.
```

When the evidence is not drawn from a verified production deployment, the block
is still present but is explicitly framed as **illustrative / representative**,
and `evidence_level` is set to `simulation`, `benchmark`, or `theoretical`
accordingly. Never present a constructed example as a verified production fact.

---

## 7. KPIs and metrics

Every architecture and pattern declares the metrics it is optimised and
measured against. Use this canonical vocabulary where applicable:

- Cost per task
- Latency (p50 / p95 / p99)
- Throughput
- Accuracy / quality
- Task completion rate
- Scalability
- ROI
- Time to implement

Present KPIs in a table so they are machine-extractable.

---

## 8. Relationships and the knowledge graph

- Declare relationships in `related`.
- Relationships are treated as **undirected**: `scripts/generate.py` computes
  back-links and appends a generated "Related Content" block, so you only need
  to declare a relationship from one side.
- Generated content lives under `generated/` and in clearly marked
  `<!-- GENERATED -->` blocks. **Never hand-edit generated content.**

---

## 9. Generated artifacts (AI Discovery Layer)

`scripts/generate.py` produces, from the corpus:

- `site/llms.txt` — a summarised index for agents.
- `site/llms-full.txt` — the full consolidated corpus.
- `site/sitemap.xml`
- `site/rss.xml`
- `generated/graph.json` — the knowledge graph (nodes + edges).
- `generated/index.json` — the full metadata index.
- Per-document JSON-LD embedded in the build.

These are committed for transparency and reproducibility but are always
regenerated by CI; manual edits are overwritten.

---

## 10. Satellite repositories

Specialised public mirrors (`harness-engineering`,
`agentic-ai-reference-architectures`, `responsible-ai-governance-toolkit`) are
populated **only** by automation. Never edit knowledge content directly in a
satellite repo — this monorepo is the single source of truth.
