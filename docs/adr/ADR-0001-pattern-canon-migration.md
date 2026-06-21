# ADR-0001 — Pattern canon migration (repo → web 15-pattern set)

- **Status:** Accepted
- **Date:** 2026-06-21
- **Supersedes:** the original repo pattern set (legacy PAT-001…015)
- **Driver:** Santismm Knowledge Platform v5.1, Decision 1 (closes gap C1)

## Context

Two valid 15-pattern sets existed: the repo's original set and the
santismm.com set (15 patterns grouped in 5 categories). The platform requires a
single canon. The Métrica Norte is *citability*; the web set uses
industry-standard names (orchestrator-workers, routing, evaluator-optimizer,
prompt-chaining, parallelization, semantic-caching), is already live and
navigable, and groups better. Per v5.1 Decision 1, **the web set is canonical
and the repo migrates to it.** The 15-pattern limit is preserved.

## Decision

1. `docs/patterns/` is rewritten to the canonical 15, grouped into 5 categories.
2. **IDs are renumbered cleanly to PAT-001…015 in category order** (per the
   maintainer's explicit instruction for a 1:1, gap-free match with the web).
   This is a one-time, recorded exception to the "IDs are never renumbered"
   convention; from this ADR forward the renumber rule applies to the new set.
3. The 6 legacy patterns that are not canonical patterns are **reassigned, not
   deleted** — their content is preserved at a new home.

## Canonical set (new IDs)

| ID | Pattern | Category |
|----|---------|----------|
| PAT-001 | Goal Decomposition | Orchestration |
| PAT-002 | Orchestrator–Workers | Orchestration |
| PAT-003 | Parallelization | Orchestration |
| PAT-004 | Prompt Chaining | Orchestration |
| PAT-005 | Routing | Orchestration |
| PAT-006 | Supervisor Agent | Orchestration |
| PAT-007 | Task Prioritization | Orchestration |
| PAT-008 | Evaluator–Optimizer | Reliability |
| PAT-009 | Recovery Strategy | Reliability |
| PAT-010 | Reflection | Reliability |
| PAT-011 | Human Approval Gate | Safety & oversight |
| PAT-012 | Human Escalation | Safety & oversight |
| PAT-013 | Long-Term Memory | Retrieval & knowledge |
| PAT-014 | Context Compression | Cost & performance |
| PAT-015 | Semantic Caching | Cost & performance |

## Legacy → new mapping (for reference rewrites)

| Legacy ID | Legacy pattern | New home |
|-----------|----------------|----------|
| PAT-001 | Human Approval | PAT-011 Human Approval Gate |
| PAT-002 | Supervisor Agent | PAT-006 Supervisor Agent |
| PAT-003 | Reflection Loop | PAT-010 Reflection |
| PAT-004 | Long-Term Memory | PAT-013 Long-Term Memory |
| PAT-005 | Multi-Agent Delegation | **Reassigned** → PAT-002 Orchestrator–Workers / PAT-006 Supervisor Agent |
| PAT-006 | Context Compression | PAT-014 Context Compression |
| PAT-007 | Tool Arbitration | **Reassigned** → PAT-005 Routing (+ note in HRN-010) |
| PAT-008 | Human Escalation | PAT-012 Human Escalation |
| PAT-009 | Self Evaluation | **Reassigned** → PAT-008 Evaluator–Optimizer / PAT-010 Reflection |
| PAT-010 | Goal Decomposition | PAT-001 Goal Decomposition |
| PAT-011 | Agent Registry | **Reassigned** → ARCH-004 component |
| PAT-012 | Approval Chain | **Reassigned** → PAT-011 Human Approval Gate (multilevel case) |
| PAT-013 | Recovery Strategy | PAT-009 Recovery Strategy |
| PAT-014 | Task Prioritization | PAT-007 Task Prioritization |
| PAT-015 | Knowledge Validation | **Reassigned** → GOV-008 control |

## Consequences

- One pattern set, repo = web. Unblocks the web to render patterns from the repo.
- All `related` links and prose references in HRN/GOV/ARCH are remapped to the
  new IDs in this migration.
- Two new governance/architecture homes are created: `GOV-008` (knowledge
  validation control) and an Agent Registry component inside `ARCH-004`.
- Any external deep-link to a legacy PAT-* number is invalidated. Acceptable:
  the public surface (web) addresses patterns by slug, and the repo had not yet
  been publicly promoted at migration time.
