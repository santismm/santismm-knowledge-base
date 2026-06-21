---
id: PAT-001
title: Goal Decomposition
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern in which an agent breaks a high-level goal into an ordered, dependency-aware set of executable subtasks before any of them is attempted.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - HRN-009
tags:
  - orchestration
  - planning
  - decomposition
  - subtasks
  - dependencies
---

# Goal Decomposition

## Executive Summary
Goal Decomposition turns an underspecified, high-level goal into a structured plan: a set of concrete subtasks with explicit ordering and dependencies. It separates *deciding what to do* from *doing it*, making the work inspectable, parallelisable, and recoverable. Reach for it whenever a goal is too large for a single forward pass or spans multiple tools, agents, or steps.

## Key Concepts
- **Goal:** The high-level outcome the user or system wants.
- **Subtask:** A concrete, executable unit of work with a verifiable completion condition.
- **Dependency graph:** The partial order over subtasks (what must precede what).
- **Decomposer:** The role that produces the plan from the goal.
- **Plan validity:** Whether the plan, if executed, actually achieves the goal.
- **Replanning:** Revising the decomposition when reality diverges from the plan.

## Definition
Goal Decomposition is an orchestration pattern in which an agent transforms a high-level goal into an ordered, dependency-aware set of executable subtasks — a plan — that is produced and validated before execution and revised when execution reveals the plan to be wrong.

## Architecture Diagram
```mermaid
flowchart TD
  GOAL[High-level goal] --> DEC[Decomposer]
  DEC --> PLAN[Subtask DAG with dependencies]
  PLAN --> V{Plan valid & feasible?}
  V -->|no| DEC
  V -->|yes| SCHED[Schedule ready subtasks]
  SCHED --> EXEC[Execute subtask]
  EXEC --> CHK{Subtask done?}
  CHK -->|yes, more remain| SCHED
  CHK -->|drift / failure| REPLAN[Replan from current state]
  REPLAN --> PLAN
  CHK -->|all done| OUT[Goal achieved]
```

## Detailed Explanation
**Forces.** Large goals exceed what a model can reliably accomplish in one pass: it loses track of constraints, skips steps, and cannot recover from a mid-task error because there is no plan to fall back on. Decomposition front-loads the reasoning into an explicit artifact — a plan — that can be checked before any irreversible action and resumed after any failure.

**Structure.** A *decomposer* produces a *dependency graph* of *subtasks*. Each subtask has a clear completion condition so progress is measurable. The graph is a partial order, not a flat list: independent subtasks can run in parallel; dependent ones are serialised. The plan is validated for feasibility before execution begins.

**Participants.** *Decomposer*, *plan validator*, *scheduler* (which selects ready subtasks), *executors* (often delegated agents — see PAT-002 Orchestrator–Workers), and a *replanner* that revises the graph when execution diverges.

**Trade-offs.** Decomposition adds an up-front planning cost and a risk of over-planning — producing elaborate plans for trivial goals. Plans also go stale: the world changes mid-execution, so a static plan must be paired with replanning. Decomposition shines when subtasks are heterogeneous (different tools/agents), when parallelism is available, or when recoverability matters. It is wasted on small, single-step goals.

**When to use:** multi-step research, build/deploy pipelines, multi-tool workflows, and any goal that fans out to delegated agents. **When not to use:** atomic tasks, latency-critical single calls, or goals whose steps cannot be known until earlier steps run (prefer reactive, step-by-step planning there).

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An operations agent asked to "onboard a new vendor" — a goal spanning data entry, document checks, and approvals.
- **Scenario:** Single-pass attempts skipped required compliance steps; an explicit subtask graph made the required steps and their order visible and enforceable.
- **Technology:** LLM decomposer emitting a typed subtask DAG; scheduler dispatching ready nodes to specialised executors; replanner triggered on step failure.
- **Load:** ~150 onboarding goals/week, 6–12 subtasks each.
- **Results:** Representative outcomes show fewer skipped mandatory steps and cleaner recovery from mid-flow failures, since execution could resume from the failed node rather than restarting the whole goal.

## Observed Failure Modes
- **Over-decomposition:** Trivial goals exploded into many micro-subtasks, adding overhead and coordination cost.
- **Missing dependency:** Two subtasks that actually conflict were marked independent and run in parallel, corrupting state.
- **Stale plan:** The plan was correct at creation but wrong by execution time, with no replanning hook.
- **Hallucinated subtasks:** The decomposer invented steps that do not map to any real capability.
- **Unverifiable completion:** A subtask had no concrete done-condition, so the scheduler could not tell it had finished.

### Lessons Learned
Make every subtask's completion condition concrete and checkable, or the scheduler is flying blind. Model dependencies explicitly and conservatively — a falsely-independent pair is worse than a falsely-serial one. Always pair decomposition with a replanning trigger; a plan with no way to revise itself is brittle. Cap decomposition depth so the planner does not fractally over-split simple goals.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Plan validity rate | > 90% | Plans that, executed, achieve the goal |
| Goal completion rate | > 85% | End-to-end success |
| Replans per goal | < 1.5 | High signals weak initial planning |
| Parallelism captured | task-dependent | Subtasks run concurrently vs serial |
| Planning overhead | < 15% | Of total goal cost |

## Cost Metrics
Cost has two parts: a fixed up-front planning call (often the cheapest part) and the variable execution cost of the subtasks themselves. Replanning adds incremental planning calls. The main lever is right-sizing decomposition depth — over-decomposition multiplies coordination and per-subtask call overhead without adding value. Captured parallelism reduces wall-clock cost but not token cost.

## Scaling Characteristics
The subtask DAG is the scaling unit. Independent subtasks parallelise across executors, so wall-clock time scales with the graph's critical path rather than its node count — adding executors helps until the critical path dominates. Planning itself is per-goal and parallel across goals. As goals grow, the risk is coordination overhead and plan staleness, both mitigated by bounded depth and incremental replanning rather than full re-decomposition.

## Related Content
- **PAT-002 Orchestrator–Workers** — executes the subtasks the plan produces.
- **HRN-009 Planning** — the harness layer that hosts decomposition and replanning.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on hierarchical task planning and plan-and-execute agents.

## FAQs
**Q:** How deep should decomposition go?
**A:** Until each leaf subtask is directly executable by one tool or agent with a checkable done-condition — and no deeper. Cap the depth to prevent fractal over-splitting.

**Q:** What if the plan is wrong once execution starts?
**A:** That is expected. Trigger replanning from the current state rather than discarding the whole goal; resume from the failed node where possible.

**Q:** How is this different from prioritisation?
**A:** Decomposition produces the subtasks and their dependencies; PAT-007 Task Prioritization decides the order among the ones that are ready to run.
