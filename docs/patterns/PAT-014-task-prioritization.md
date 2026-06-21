---
id: PAT-014
title: Task Prioritization
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern that ranks and schedules competing tasks by a scoring policy over value, urgency, cost, and dependencies, so finite agent capacity is spent on the highest-leverage work first.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-005
  - PAT-010
tags:
  - orchestration
  - prioritization
  - scheduling
  - queue
  - resource-allocation
---

# Task Prioritization

## Executive Summary
Task Prioritization decides *which task runs next* when more work is ready than capacity allows, ranking the queue by an explicit scoring policy over value, urgency, cost, and readiness. It ensures finite — and often expensive — agent capacity goes to the highest-leverage work instead of arbitrary FIFO order. Reach for it whenever tasks compete for the same agents, tools, or budget.

## Key Concepts
- **Priority score:** The computed rank of a task, derived from its attributes.
- **Scoring policy:** The function combining value, urgency, cost, and SLA into a score.
- **Readiness:** Whether a task's dependencies are satisfied and it can actually run.
- **Scheduler:** The component that selects ready tasks by score for available capacity.
- **Starvation:** Low-priority tasks never running because higher ones keep arriving.
- **Preemption:** Pausing a running task to admit a higher-priority one.

## Definition
Task Prioritization is an orchestration pattern in which ready tasks are assigned a priority score by an explicit policy and scheduled onto finite agent capacity in score order, with safeguards against starvation, so the most valuable and time-critical work runs first.

## Architecture Diagram
```mermaid
flowchart TD
  IN[Incoming tasks] --> READY{Dependencies met?}
  READY -->|no| WAIT[Hold until ready]
  WAIT --> READY
  READY -->|yes| SCORE[Score: value x urgency / cost]
  SCORE --> Q[(Priority queue)]
  Q --> SCHED[Scheduler]
  CAP[Available agent capacity] --> SCHED
  SCHED -->|highest score, anti-starvation aging| EXEC[Dispatch to agent]
  EXEC --> DONE[Complete / free capacity]
  DONE --> CAP
  Q -. age boost .-> SCORE
```

## Detailed Explanation
**Forces.** Agent capacity is finite and often costly (model tokens, rate limits, human-in-the-loop slots). When ready work exceeds capacity, *order matters*: running a low-value task ahead of an urgent, high-value one wastes the scarcest resource. Naive FIFO ignores value and deadlines; pure greedy-by-value starves everything else.

**Structure.** Tasks become eligible only when *ready* (dependencies satisfied — often emitted by PAT-010 Goal Decomposition). A *scoring policy* combines **value**, **urgency / deadline**, **cost**, and **risk** into a *priority score*. A *scheduler* pulls the top-scored ready tasks onto available capacity. *Aging* boosts long-waiting tasks to prevent **starvation**. *Preemption* — optional and costly — can pause a running task for a sufficiently higher-priority arrival.

**Participants.** *Scorer* (policy), *priority queue*, *scheduler*, *capacity provider* (the agent pool), and an *aging / fairness controller*.

**Trade-offs.** A good policy concentrates capacity on leverage; a bad one entrenches bias or starves the long tail. Scoring is itself an estimation problem — value and urgency are often guessed. Preemption improves responsiveness but wastes the preempted work and adds complexity. Static priorities go stale as conditions change. The pattern is essential under contention; with abundant capacity, everything runs and prioritisation is moot.

**When to use:** capacity-constrained fleets, SLA-bound queues, mixed-value workloads, and ready-task selection downstream of decomposition. **When not to use:** uncontended systems where all ready work runs immediately, or single-task agents.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A support-operations agent pool handling a mixed queue of tickets, batch jobs, and proactive outreach.
- **Scenario:** FIFO let low-value batch work delay SLA-bound customer tickets; a scoring policy weighting urgency and customer tier reordered the queue.
- **Technology:** Priority queue with a value×urgency/cost score, dependency-gated readiness, time-based aging to prevent starvation, no preemption.
- **Load:** ~10,000 tasks/day against a capped pool of agent workers.
- **Results:** Representative outcomes show SLA-critical tasks completing sooner and fewer deadline breaches, with aging keeping low-priority work from being indefinitely starved.

## Observed Failure Modes
- **Starvation:** A steady stream of high-priority tasks meant low-priority ones never ran.
- **Priority inversion:** A low-priority task held a resource a high-priority task needed, stalling it.
- **Score gaming / drift:** A static policy stopped reflecting real value as conditions changed.
- **Thrashing via preemption:** Aggressive preemption wasted work and reduced net throughput.
- **Mis-estimated urgency:** Guessed deadlines mis-ranked the queue, delaying truly urgent work.

### Lessons Learned
Always include an aging or fairness term — a pure greedy-by-value scheduler will starve the long tail. Keep the scoring policy explicit and tunable, and review it as the workload shifts; static weights rot. Use preemption sparingly, only when the priority gap clearly outweighs the wasted work. Watch for priority inversion: a low-priority task holding a shared resource can defeat the whole scheme, so account for resource dependencies in the score.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| SLA attainment | > 95% | Deadline-bound tasks met |
| Weighted throughput | maximise | Value-weighted tasks completed per hour |
| Starvation incidents | ~0 | Tasks aged past a max wait |
| Scheduling latency (p95) | < 100 ms | Time to pick next task |
| Priority-inversion events | < 1% | Resource-induced stalls |

## Cost Metrics
The scheduler itself is cheap — scoring and queue operations are negligible against task execution cost. The economic point of the pattern is *allocative*: it raises the value extracted per unit of scarce capacity (tokens, rate-limit, human slots) by spending it on high-leverage work first. The main runtime cost risk is preemption, which wastes already-spent execution cost; keep it rare. Cost scales with queue size (sorting) and capacity, not with task value.

## Scaling Characteristics
The priority queue scales well — insertion and selection are near-logarithmic — so the bottleneck is capacity, not scheduling. As load grows, prioritisation becomes *more* valuable: under heavier contention the gap between good and arbitrary ordering widens. Distributing the queue (sharding by priority band or domain) preserves low scheduling latency at scale. Fairness and aging must scale too, or the long tail starves harder as volume rises.

## Related Content
- **PAT-010 Goal Decomposition** — emits the ready subtasks that prioritisation orders.
- **PAT-005 Multi-Agent Delegation** — the capacity pool the scheduler dispatches onto.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on priority scheduling, aging, and weighted fair queuing.

## FAQs
**Q:** How do I stop low-priority tasks from starving?
**A:** Add an aging term that boosts a task's score the longer it waits, so it eventually outranks newer arrivals. Cap the maximum wait time explicitly.

**Q:** Should I use preemption?
**A:** Rarely. Preemption improves responsiveness but wastes the preempted work. Use it only when the incoming task's priority clearly dominates the running one.

**Q:** Where do priority scores come from?
**A:** From an explicit scoring policy over value, urgency/deadline, cost, and risk. Make it tunable and review it as the workload changes — static weights drift out of date.
