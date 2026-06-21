# Santismm Knowledge Platform

> The canonical, **evidence-first** knowledge base for **Harness Engineering**,
> **Enterprise Agent Patterns**, and **Enterprise AI Governance** — engineered
> to be consumed natively by humans *and* by AI agents (RAG pipelines, MCP
> clients, Deep Research agents).

**Author:** Santiago Santa María · **Version:** 5.0

---

## Thesis

> **Harness Engineering is the discipline responsible for building reliable
> agentic systems for enterprise environments.**

The *harness* is everything engineered around the model — memory, tools,
planning, orchestration, observability, evaluation, governance, and security —
the scaffolding that turns a probabilistic model into a dependable system.

## Why this exists

The unit of value is no longer a web page; it is **structured, verifiable,
machine-consumable knowledge**. This repository is the **single source of
truth**. Everything else (the website, `llms.txt`, the MCP server, satellite
repos) is generated from it.

## The three pillars

| Pillar | Directory | What's inside |
|--------|-----------|---------------|
| 🛠️ **Harness Engineering** | [`docs/harness/`](docs/harness/) | The canonical handbook: definition, taxonomy, principles, memory, observability, evaluation, planning, orchestration, security, governance, case studies, glossary, bibliography. |
| 🧩 **Enterprise Agent Patterns** | [`docs/patterns/`](docs/patterns/) | 15 reusable, named patterns (PAT-001 … PAT-015). |
| ⚖️ **Enterprise AI Governance** | [`docs/governance/`](docs/governance/) | Frameworks and controls: EU AI Act, ISO/IEC 42001, NIST AI RMF, checklists, audit. |
| 🏗️ Reference Architectures | [`docs/architectures/`](docs/architectures/) | 5 end-to-end enterprise architectures (ARCH-001 … ARCH-005). |

## Repository layout

```
docs/
  harness/        # HRN-*  Harness Engineering handbook
  patterns/       # PAT-*  Enterprise agent patterns
  governance/     # GOV-*  Governance frameworks & controls
  architectures/  # ARCH-* Reference architectures
  benchmarks/     # BEN-*  (planned)
  evaluation/     # EVAL-* (planned)
schema/           # ontology.json — the machine-readable contract
scripts/          # validate.py + generate.py (the automation pipeline)
templates/        # authoring templates
mcp/              # MCP server (v1) — native agent access
generated/        # index.json, graph.json, JSON-LD  (auto-generated)
site/             # llms.txt, llms-full.txt, sitemap.xml, rss.xml (auto-generated)
.github/workflows # CI: validate → generate → (sync satellites)
```

## For AI agents

- **[`site/llms.txt`](site/llms.txt)** — summarised index of the whole corpus.
- **[`site/llms-full.txt`](site/llms-full.txt)** — the full consolidated corpus.
- **[`generated/index.json`](generated/index.json)** — structured metadata index.
- **[`generated/graph.json`](generated/graph.json)** — the knowledge graph.
- **[`mcp/`](mcp/)** — query the corpus over the Model Context Protocol.

## Principles

1. **Knowledge First** — the knowledge is the product.
2. **Evidence First** — every claim of consequence carries evidence and provenance.
3. **Single Source of Truth** — one corpus; everything else is generated.
4. **Machine Native** — optimised for agents as well as humans.
5. **Depth Over Volume.**
6. **Production Reality Over Theory.**
7. **Automation Over Manual Work.**
8. **Category Creation** — define the category; don't compete in old ones.

## Working with this repo

```bash
pip install pyyaml
make validate     # enforce the ontology contract (CI gate)
make generate     # rebuild the AI discovery layer
make all          # both
```

See **[`CONTRIBUTING.md`](CONTRIBUTING.md)** and the conventions contract in
**[`docs/CONVENTIONS.md`](docs/CONVENTIONS.md)** before authoring. The roadmap
is in **[`ROADMAP.md`](ROADMAP.md)**.

## A note on evidence

Launch content is largely `status: Draft` with `evidence_level: theoretical`,
and Production Evidence blocks are explicitly framed as *illustrative,
representative scenarios*. As verified production evidence is added, documents
are upgraded toward `Stable` / `Production`. We never label an illustrative
example as a verified production fact — see the evidence model in
[`docs/CONVENTIONS.md`](docs/CONVENTIONS.md).

## License

See [`LICENSE`](LICENSE).
