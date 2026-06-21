# Roadmap

Horizon: 24 months. Effort split: **20% infrastructure, 80% knowledge creation.**
North-star metric: AI agents and Deep Research systems cite this corpus as a
primary source on Harness Engineering, Enterprise Agent Patterns, and
Enterprise AI Governance.

## First 30 days — Foundation
- [x] Knowledge monorepo and structure
- [x] Metadata/ontology contract (`docs/CONVENTIONS.md`, `schema/ontology.json`)
- [x] Basic automation: validation + generation (`scripts/`)
- [x] CI pipeline (`.github/workflows/build.yml`)
- [x] Harness Engineering Handbook (HRN-001 … HRN-014)

## First 60 days — Core knowledge
- [x] First patterns (PAT-001 … PAT-005 and beyond)
- [x] First reference architectures (ARCH-001, ARCH-002)
- [x] Governance framework (GOV-001 … GOV-007)

## First 90 days — Discovery & access
- [x] `llms.txt` and `llms-full.txt` generation
- [x] MCP server v1 (query patterns/architectures/governance)
- [ ] Satellite repositories live (mirrors) — workflow ready, repos pending
- [ ] JSON-LD wired into the published site

## First 180 days — Depth
- [x] 15 patterns (PAT-001 … PAT-015)
- [x] 5 reference architectures (ARCH-001 … ARCH-005)
- [x] 3+ governance frameworks (EU AI Act, ISO/IEC 42001, NIST AI RMF)
- [ ] Replace illustrative evidence with verified production evidence
- [ ] Benchmarks (`docs/benchmarks/`) and evaluation suites (`docs/evaluation/`)

## Beyond
- [ ] MCP v2 — semantic search
- [ ] MCP v3 — knowledge-graph navigation
- [ ] Expand patterns and architectures with depth over volume

## Status legend
Documents move `Draft → Review → Stable → Production`. Most launch content is
`Draft` with `evidence_level: theoretical` and is upgraded as verified
production evidence is added — see the Evidence model in
[`docs/CONVENTIONS.md`](docs/CONVENTIONS.md).
