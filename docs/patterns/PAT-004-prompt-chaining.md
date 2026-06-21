---
id: PAT-004
title: Prompt Chaining
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern that decomposes a task into a fixed sequence of LLM steps, each step's output feeding the next, with programmatic gates and checks between steps.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-001
  - PAT-005
  - HRN-009
tags:
  - orchestration
  - prompt-chaining
  - pipeline
  - gating
  - decomposition
---

# Prompt Chaining

## Executive Summary
Prompt Chaining breaks a task into a *fixed*, designer-defined sequence of LLM steps, where each step consumes the previous step's output and programmatic gates between steps validate progress before continuing. It trades the flexibility of runtime decomposition for predictability, testability, and tight per-step control. Reach for it when the structure of the task is known and stable, and when you want each cognitive hop to be small, checkable, and individually optimisable.

## Key Concepts
- **Chain:** The fixed, ordered sequence of LLM steps designed ahead of time.
- **Step:** One model call with a narrow, single responsibility.
- **Gate:** A programmatic check between steps that validates the handoff and can halt or branch.
- **Handoff:** The structured output of one step passed as input to the next.
- **Determinism of structure:** The number and order of steps are fixed at design time, even though each step's content is generated.

## Definition
Prompt Chaining is an orchestration pattern in which a task is decomposed at design time into a fixed sequence of LLM steps; each step's output becomes the next step's input, and programmatic gates between steps validate intermediate results, halting or branching the chain when a check fails.

## Architecture Diagram
```mermaid
flowchart LR
  I[Input] --> S1[Step 1: LLM]
  S1 --> G1{Gate 1: valid?}
  G1 -->|no| H[Halt / repair]
  G1 -->|yes| S2[Step 2: LLM]
  S2 --> G2{Gate 2: valid?}
  G2 -->|no| H
  G2 -->|yes| S3[Step 3: LLM]
  S3 --> G3{Gate 3: valid?}
  G3 -->|no| H
  G3 -->|yes| O[Output]
```

## Detailed Explanation
**Forces.** Asking one model call to do everything — understand, plan, draft, format, verify — overloads it; quality on each sub-step degrades as they compete in a single prompt. Decomposing into a *fixed* chain lets each step do one thing well, and lets you insert checks between them so errors are caught early instead of compounding. The cost is rigidity: the chain's shape is baked in.

**Structure.** A designer lays out the steps in advance: e.g. *extract → plan → draft → validate → format*. Each step is a focused prompt with a narrow contract. Between steps sit *gates* — ordinary code, not model calls — that check the handoff (schema valid? required fields present? confidence above bar?) and decide to proceed, halt, or repair. The structure is fixed; only the content generated at each step varies per run.

**Participants.** Ordered *steps*, the *gates* between them, a *handoff schema* per edge, and a planner that may have produced the chain (see PAT-001 Goal Decomposition, HRN-009 Planning). Where a step must *choose* among alternative downstream paths by classifying input, that is Routing (PAT-005), which composes naturally into a chain.

**Trade-offs.** Prompt Chaining is the most predictable and testable orchestration pattern: fixed steps mean fixed test cases, per-step metrics, and easy debugging — you know exactly where a run failed. The price is inflexibility — if a task's real structure varies per input, a fixed chain over- or under-fits, and you should use Orchestrator–Workers (PAT-002) instead. Latency accumulates: steps run in series by definition, so total latency is the sum, not the max. Gates add safety but also friction and false-halts if mis-tuned.

**When to use:** stable, well-understood workflows; tasks that benefit from small checkable steps; anywhere predictability and per-step evaluation matter. **When NOT to use:** variable-shape tasks (use PAT-002), latency-critical paths where serial accumulation is unacceptable, or steps that are truly independent (parallelise them — PAT-003).

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A document-to-structured-record pipeline turning messy contracts into a validated database row.
- **Scenario:** A single "read this contract and output JSON" prompt was unreliable — it hallucinated fields and silently malformed output.
- **Technology:** A fixed chain — extract clauses → normalise entities → map to schema → validate — with a JSON-schema gate after mapping and a business-rule gate before commit.
- **Load:** ~1,200 documents/day.
- **Results:** Representative outcomes show the gated chain catching malformed and incomplete records before they reached the database, with each step independently testable; total latency rose versus a single call but end-to-end correctness improved markedly.

## Observed Failure Modes
- **Error propagation:** A wrong-but-plausible early output corrupts every downstream step; without gates it surfaces only at the end.
- **Rigidity mismatch:** The fixed chain doesn't fit an input whose real structure differs.
- **Latency stacking:** Serial steps sum their latencies; long chains feel slow.
- **Gate brittleness:** Over-strict gates halt valid runs; over-loose gates let bad handoffs through.
- **Schema drift:** Handoff contracts between steps fall out of sync as steps are edited independently.

### Lessons Learned
Put a gate after any step whose output downstream steps trust — catching errors early is the whole point of chaining. Keep each step single-purpose; the moment a step does two things, split it. Version the handoff schema between steps so independent edits don't silently break the contract. If you find yourself adding conditional branches to handle structurally different inputs, the task probably wants Orchestrator–Workers (PAT-002), not an ever-branching chain. Reserve chaining for what is genuinely fixed.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| End-to-end success rate | > 90% | All gates passed, valid output |
| Per-step pass rate | Tracked | Locate the weak step |
| Gate false-halt rate | < 10% | Valid runs wrongly stopped |
| Latency (p95) | Sum of steps | Serial by design |
| Error-catch latency | Early | Failures caught at first failing gate |

## Cost Metrics
Cost is the sum of the per-step model calls plus near-free gate logic (ordinary code). A chain of K steps costs roughly K short calls — more than a single prompt, but each call is smaller and more focused, often offsetting much of the difference. The real saving is downstream: gates abort doomed runs early, so you don't pay for steps after a failure.

## Scaling Characteristics
Prompt Chaining scales horizontally across independent inputs trivially — each run is a stateless pipeline. Within a single run it does *not* scale down in latency, since steps are serial; long chains are inherently slow per item. The lever is to identify independent steps and lift them out into Parallelization (PAT-003), and to keep the chain short. Throughput is bounded by the slowest step's rate limit and by gate strictness, which determines how many runs survive to completion.

## Related Content
- **PAT-001 Goal Decomposition** — produces the plan a chain may implement.
- **PAT-005 Routing** — composes into a chain when a step must choose a downstream path.
- **HRN-009 Planning** — the harness layer that designs and manages chains.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on prompt chaining and gated LLM pipelines.

## FAQs
**Q:** When is Prompt Chaining the wrong choice?
**A:** When the task's structure varies per input. A fixed chain can't adapt; use Orchestrator–Workers (PAT-002) for runtime decomposition.

**Q:** Why put code gates between LLM steps instead of letting the model self-check?
**A:** Code gates are deterministic, cheap, and trustworthy. They catch malformed handoffs reliably and stop error propagation early — something a model self-check can't guarantee.

**Q:** How do I keep a long chain from being slow?
**A:** Keep it short, and pull any genuinely independent steps out into Parallelization (PAT-003). Serial steps sum their latency, so fewer hops is faster.
