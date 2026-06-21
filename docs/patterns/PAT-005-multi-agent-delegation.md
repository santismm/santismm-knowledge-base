---
id: PAT-005
title: Multi-Agent Delegation
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern for decomposing a goal into scoped sub-tasks and delegating each to the most suitable agent, then composing the results into a unified outcome.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - PAT-010
  - HRN-010
tags:
  - orchestration
  - delegation
  - multi-agent
  - decomposition
  - handoff
---

# Multi-Agent Delegation

## Executive Summary
Multi-Agent Delegation is the mechanics of handing work to other agents: decompose a goal into scoped, self-contained sub-tasks, package each with exactly the context its delegate needs, route it to the best-suited agent, and compose the returns. It is the connective tissue between goal decomposition and supervised orchestration. Reach for it whenever one agent's context or skill set is insufficient for the whole job.

## Key Concepts
- **Delegation contract:** The explicit interface of a handoff — inputs, expected output, success criteria, and budget.
- **Context packaging:** Selecting and compressing exactly the information a delegate needs, no more.
- **Sub-task isolation:** Designing sub-tasks so they can succeed without the full parent context.
- **Composition:** Merging delegate outputs into a coherent result, resolving conflicts and gaps.
- **Delegation depth:** How many levels deep work is re-delegated before it must be done.

## Definition
Multi-Agent Delegation is an orchestration pattern in which a delegating agent partitions a goal into bounded sub-tasks, each accompanied by a delegation contract and a minimal context package, dispatches them to capable delegate agents, and composes the returned results — under explicit limits on delegation depth and total cost.

## Architecture Diagram
```mermaid
flowchart TD
  G[Goal] --> D[Decompose into sub-tasks]
  D --> P1[Package context + contract]
  D --> P2[Package context + contract]
  D --> P3[Package context + contract]
  P1 --> A1[Delegate A]
  P2 --> A2[Delegate B]
  P3 --> A3[Delegate C]
  A1 --> R[Return + validate]
  A2 --> R
  A3 --> R
  R --> Q{Complete + consistent?}
  Q -->|gaps/conflicts| D
  Q -->|yes| COMP[Compose result]
  COMP --> OUT[Unified outcome]
```

## Detailed Explanation
**Forces.** Big goals exceed a single agent's context window, skill set, or tool access. Delegation distributes them — but every handoff risks losing context, duplicating work, or producing pieces that don't compose. The central tension is *autonomy of the delegate* versus *coherence of the whole*: give a delegate too little and it hallucinates the gaps; give it too much and you pay for context you didn't need and reintroduce the bloat you were escaping.

**Structure.** A delegating agent decomposes (often via PAT-010), then for each sub-task builds a *delegation contract* — what to produce, how success is judged, the budget — and a *context package* (minimal, compressed). It dispatches, validates returns against the contract, and composes. Delegation can recurse: a delegate may itself delegate, forming a tree, which must be depth-bounded.

**Participants.** A *delegator*, *delegates* (peers or specialised workers), a *contract* per handoff, and a *composer* that assembles results. A Supervisor Agent (PAT-002) is the common host of this pattern, but delegation also occurs peer-to-peer without a central supervisor.

**Trade-offs.** Parallelism and specialisation buy speed and quality; handoffs buy latency, token overhead, and consistency risk. Independent sub-tasks parallelise cleanly; dependent ones serialise and can deadlock. Composition is the hardest part — conflicting or overlapping outputs need an explicit resolution policy.

**When to use:** goals that exceed one agent's window or expertise, and decomposable workloads with parallelism to exploit. **When not to use:** tightly-coupled sub-tasks that share most context (handoff overhead dominates), or trivial tasks where one agent suffices.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A large-codebase migration broken into per-module sub-tasks.
- **Scenario:** A single agent couldn't hold the whole repo in context; the goal was partitioned per module and delegated.
- **Technology:** A delegator agent issuing per-module contracts to delegate agents, each scoped to one module's files; a composer reconciling cross-module interfaces.
- **Load:** Dozens of modules per migration, delegated in parallel batches.
- **Results:** Representative outcomes show large goals becoming tractable and parallel sub-tasks reducing wall-clock time, offset by composition effort to reconcile cross-module conflicts.

## Observed Failure Modes
### Observed Failure Modes
- **Context starvation:** A delegate gets too little context and fabricates the missing pieces.
- **Composition conflicts:** Two delegates produce overlapping or contradictory outputs with no resolution rule.
- **Delegation explosion:** Unbounded re-delegation creates a runaway tree of agents and cost.
- **Lost sub-task:** A dispatched sub-task fails silently and never returns; the composer waits or proceeds incomplete.
- **Duplicated work:** Poor decomposition gives overlapping sub-tasks, paying twice for the same output.

### Lessons Learned
Decomposition quality determines everything downstream — invest in clean, non-overlapping, independently-satisfiable sub-tasks. Package the *minimum sufficient* context, not the whole parent state. Make every handoff a contract with explicit success criteria so returns can be validated. Bound delegation depth, and define a composition/conflict-resolution policy up front rather than discovering you need one at merge time.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Sub-task success rate | > 90% | Returns meeting their contract |
| Composition conflict rate | < 10% | Outputs needing manual reconciliation |
| Context-package efficiency | High | Tokens shipped vs tokens used |
| Parallelism speedup | > 1.5x | Wall-clock vs serial baseline |
| Delegation depth | ≤ 3 | Deeper signals poor decomposition |

## Cost Metrics
Cost is the sum of delegate calls plus delegation overhead (decomposition, packaging, validation, composition). Independent parallel delegation trades higher *total* token cost for lower *wall-clock* time. The biggest waste is over-packaging context; the second is duplicated work from sloppy decomposition. Both are addressed at the decomposition step, making it the highest-leverage place to optimise.

## Scaling Characteristics
Independent sub-tasks scale horizontally — add delegates, run batches in parallel, bounded only by rate limits and budget. Dependent sub-tasks form a critical path that caps speedup (Amdahl's law applies). Delegation depth must stay shallow (≤3) or coordination and context loss dominate. The composer can become a bottleneck for high fan-out; mitigate with hierarchical composition.

## Related Content
- **PAT-002 Supervisor Agent** — the common coordinator that hosts delegation.
- **PAT-010 Goal Decomposition** — how goals are split into delegable sub-tasks.
- **HRN-010 Orchestration** — the harness layer executing delegated work.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on task decomposition and agent handoffs.

## FAQs
**Q:** When does delegation cost more than it's worth?
**A:** When sub-tasks share most of their context — the handoff and packaging overhead then exceeds any benefit. Keep it in one agent.

**Q:** How deep should delegation recurse?
**A:** Three levels at most. Deeper trees usually mean the decomposition was wrong, not that the task needs more layers.

**Q:** Who resolves conflicting delegate outputs?
**A:** A composer with an explicit conflict-resolution policy defined before you run — never left implicit.
