# Changelog

All notable changes to the Santismm Knowledge Platform corpus and tooling.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com).

## [Unreleased]

### Changed — Pattern canon migration (v5.1 · K3 · ADR-0001)
- **Migrated `docs/patterns/` to the canonical 15-pattern set**, grouped into
  five categories (Orchestration, Reliability, Safety & oversight, Retrieval &
  knowledge, Cost & performance), aligning the repo 1:1 with the website canon.
- **Renumbered patterns to a clean `PAT-001…015`** in category order (one-time
  recorded exception to the no-renumber rule; see `docs/adr/ADR-0001`).
- Added 6 new patterns: Orchestrator–Workers, Parallelization, Prompt Chaining,
  Routing, Evaluator–Optimizer, Semantic Caching.
- Reassigned the 6 non-surviving legacy patterns (content preserved):
  Multi-Agent Delegation → Supervisor Agent / Orchestrator–Workers; Tool
  Arbitration → Routing; Self Evaluation → Reflection / Evaluator–Optimizer;
  Agent Registry → `ARCH-004` component; Approval Chain → Human Approval Gate;
  Knowledge Validation → new control **`GOV-008`**.
- Remapped all `related` links and prose pattern references across the Harness
  handbook, governance, and architecture documents to the new IDs.

### Added
- `docs/adr/ADR-0001-pattern-canon-migration.md` — records the migration decision.
- `docs/CONTRACT.md` — frozen producer→consumer contract (K2).
- `GOV-008` — Knowledge Validation governance control.
- `AUDIT-2026-06.md` — platform audit vs. Spec 5.0.

## [5.0] — 2026-06-21
### Added
- Initial platform: monorepo, ontology contract (`schema/ontology.json`),
  validation + generation pipeline, CI, MCP server v1.
- Harness Engineering handbook (`HRN-001…014`).
- 15 enterprise agent patterns, 7 governance documents (`GOV-001…007`),
  5 reference architectures (`ARCH-001…005`).
- AI discovery layer: `llms.txt`, `llms-full.txt`, `sitemap.xml`, `rss.xml`,
  per-document JSON-LD, `index.json`, `graph.json`.
