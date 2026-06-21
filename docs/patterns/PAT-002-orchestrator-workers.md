---
id: PAT-002
title: Orchestrator–Workers
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern in which a central orchestrator decomposes a task at runtime, delegates subtasks to worker agents or calls, and synthesises their outputs into one coherent result.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-006
  - PAT-001
  - PAT-003
  - HRN-010
tags:
  - orchestration
  - orchestrator-workers
  - dynamic-decomposition
  - delegation
  - synthesis
---

# Orchestrator–Workers

## Executive Summary
Orchestrator–Workers places one orchestrator agent in charge of a task whose shape is not known in advance. The orchestrator decomposes the task *at runtime*, spawns workers to handle each subtask, and synthesises their outputs into a single answer. Unlike a fixed pipeline, the number and type of subtasks emerge from the input itself. Reach for it when the work is genuinely variable — a coding change that touches an unknown set of files, a research question whose sub-questions you cannot list up front. This pattern absorbs the legacy "multi-agent delegation" pattern.

## Key Concepts
- **Orchestrator:** The agent that reads the task, decides how to split it *this time*, and owns synthesis.
- **Worker:** A short-lived agent or model call that executes one dynamically-created subtask and returns a result.
- **Dynamic decomposition:** Subtasks are generated from the input at runtime, not predefined.
- **Synthesis:** The orchestrator merges worker outputs into a coherent whole — more than concatenation.
- **Fan-out / fan-in:** The spawn of N workers and the collection of their results.

## Definition
Orchestrator–Workers is an orchestration pattern in which a central orchestrator analyses an incoming task, decomposes it into subtasks whose count and content are determined at runtime, delegates each subtask to a worker agent or model call, and synthesises the returned results into a single coherent output for which the orchestrator remains accountable.

## Architecture Diagram
```mermaid
flowchart TD
  U[Task] --> O[Orchestrator]
  O --> D[Analyse + decompose at runtime]
  D --> F{Fan-out N workers}
  F --> W1[Worker 1: subtask A]
  F --> W2[Worker 2: subtask B]
  F --> W3[Worker N: subtask …]
  W1 --> C[Collect results]
  W2 --> C
  W3 --> C
  C --> S[Orchestrator synthesises]
  S --> Q{Coverage + quality ok?}
  Q -->|no| D
  Q -->|yes| R[Final result]
  R --> U
```

## Detailed Explanation
**Forces.** Many tasks resist a fixed plan: you cannot pre-list which files a refactor touches or which sub-questions a research brief requires. A static pipeline (PAT-004 Prompt Chaining) forces you to guess the structure ahead of time; when the guess is wrong, the pipeline either over- or under-decomposes. Orchestrator–Workers defers that decision to runtime, where the actual input is visible.

**Structure.** The orchestrator runs *analyse → decompose → fan-out → fan-in → synthesise*. Decomposition is a model decision, conditioned on the specific input — that is the defining trait. Workers are ephemeral and scoped to a single subtask; they do not persist or coordinate with each other. The orchestrator owns the only durable context and is the sole point of synthesis. Optionally it re-decomposes if synthesis reveals gaps.

**Participants.** The *orchestrator* (decomposition + synthesis), *workers* (execution), and a *step/depth budget* enforced by the harness (HRN-010). For goal-level planning that precedes decomposition, see PAT-001 Goal Decomposition; for running the resulting independent subtasks concurrently, see PAT-003 Parallelization.

**Trade-offs.** Runtime decomposition buys flexibility no static chain can match, but it makes behaviour less predictable and harder to test — the same input class can fan out differently across runs. Synthesis is the hard part and the usual failure point: merging conflicting worker outputs requires real reasoning, not stitching. Cost scales with fan-out width. Compared to PAT-006 Supervisor Agent, the orchestrator emphasises *task* decomposition and synthesis of one goal, whereas a supervisor emphasises *routing to standing specialised roles* and long-lived coordination.

**When to use:** variable-shape tasks where subtasks cannot be predefined and outputs must be merged. **When NOT to use:** fixed, well-understood workflows (use PAT-004), trivially independent work with no synthesis (use PAT-003 alone), or single-step tasks where decomposition is pure overhead.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An automated code-modification assistant applying a cross-cutting change across an unknown set of source files.
- **Scenario:** The set of files needing edits varied per request, so no fixed pipeline could enumerate the subtasks; a static chain either missed files or wasted calls.
- **Technology:** An orchestrator LLM that inspects the repository, emits one edit subtask per affected file to parallel workers, then synthesises a unified diff and changelog.
- **Load:** ~80 change requests/day, fanning out to 2–20 workers each.
- **Results:** Representative outcomes show higher coverage of affected files versus a fixed-pipeline baseline, with token cost scaling roughly linearly in fan-out width and synthesis quality as the dominant determinant of end-to-end success.

## Observed Failure Modes
- **Synthesis collapse:** Workers return correct fragments but the orchestrator merges them incoherently or drops some.
- **Over-decomposition:** The orchestrator shatters a simple task into many trivial workers, multiplying cost for no benefit.
- **Under-decomposition:** It hands an over-broad subtask to one worker, recreating the monolith it meant to avoid.
- **Conflicting outputs:** Two workers produce incompatible results and synthesis silently picks one.
- **Unbounded fan-out:** No width cap lets a pathological input spawn hundreds of workers.

### Lessons Learned
Treat synthesis as the first-class problem, not an afterthought — invest prompt and validation effort there. Cap fan-out width and total steps in the harness. Give workers enough context to avoid hallucinating handoff gaps, but keep them scoped. Validate coverage after synthesis ("did every subtask land in the result?") rather than trusting the merge. When the same input class always decomposes identically, demote it to a fixed chain (PAT-004) — Orchestrator–Workers earns its overhead only when the shape truly varies.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Task completion rate | > 90% | Vs fixed-pipeline baseline |
| Subtask coverage | > 95% | All required subtasks created and merged |
| Synthesis quality | High | Merged result vs sum of parts |
| Fan-out width (p95) | Bounded | Hard cap enforced |
| Cost multiplier | 1.5–4x | Scales with fan-out |

## Cost Metrics
Cost is dominated by fan-out: every worker is a model call, and the orchestrator pays separately for decomposition and synthesis. Expect 1.5–4x single-call cost, driven mostly by width. The lever is decomposition discipline — too-fine splitting is the most common cost leak. Synthesis tokens grow with the volume of worker output, so summarising worker results before merge (see PAT-014) often pays for itself.

## Scaling Characteristics
Within one task, workers parallelise across the fan-out, so wall-clock latency tracks the slowest worker plus synthesis, not the sum. The orchestrator's decomposition and synthesis steps remain serial bottlenecks per task. Across tasks, the pattern scales horizontally — each task is independent. The practical ceiling is synthesis: as fan-out grows, merging many outputs strains the orchestrator's context window, which is where Context Compression (PAT-014) and nesting orchestrators become necessary.

## Related Content
- **PAT-006 Supervisor Agent** — the standing-role coordination cousin; orchestrator focuses on one-shot decomposition.
- **PAT-001 Goal Decomposition** — higher-level goal breakdown that can feed the orchestrator.
- **PAT-003 Parallelization** — runs the independent subtasks concurrently.
- **HRN-010 Orchestration** — the harness that runs orchestrators, workers, and budgets.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on orchestrator–worker and dynamic task decomposition.

## FAQs
**Q:** How is this different from Prompt Chaining (PAT-004)?
**A:** Prompt Chaining uses a *fixed* sequence of steps decided at design time. Orchestrator–Workers decides the number and content of subtasks *at runtime* from the input. If your structure never changes, use a chain.

**Q:** How is this different from Supervisor Agent (PAT-006)?
**A:** The orchestrator decomposes one task and synthesises its parts; a supervisor routes to standing, specialised roles and coordinates over a longer horizon. They overlap and often compose.

**Q:** What stops fan-out from exploding?
**A:** A hard width cap and a global step budget enforced by the harness (HRN-010), plus decomposition prompts that prefer coarser splits.
