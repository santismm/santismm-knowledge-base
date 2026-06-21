---
id: PAT-006
title: Supervisor Agent
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern in which a single supervising agent plans, routes, and monitors the work of specialised worker agents, owning the goal while delegating the doing.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - HRN-010
  - PAT-009
tags:
  - orchestration
  - supervisor
  - multi-agent
  - routing
  - coordination
---

# Supervisor Agent

## Executive Summary
The Supervisor Agent is a coordinator that holds the overall goal, breaks it into sub-tasks, dispatches them to specialised worker agents, and integrates their results — while monitoring for failure and deciding when to retry, reroute, or stop. Reach for it when a task spans multiple capabilities that no single agent should own, and when you need one accountable locus of control over a fleet of workers.

## Key Concepts
- **Supervisor:** The agent that owns the goal and the control loop; it reasons about *what* to do and *who* should do it.
- **Worker:** A specialised agent or tool-bound role that executes a scoped sub-task and returns a result.
- **Routing:** The supervisor's decision of which worker handles which sub-task.
- **Aggregation:** Combining worker outputs into a coherent answer or action.
- **Span of control:** How many workers a single supervisor can effectively coordinate before it loses coherence.

## Definition
A Supervisor Agent is an orchestration pattern in which one privileged agent decomposes a goal, assigns sub-tasks to a pool of specialised worker agents, supervises their execution (including retries and recovery), and aggregates their outputs into a single result for which the supervisor remains accountable.

## Architecture Diagram
```mermaid
flowchart TD
  U[User goal] --> S[Supervisor agent]
  S --> P[Plan + decompose]
  P --> R{Route sub-task}
  R -->|research| W1[Worker: Researcher]
  R -->|code| W2[Worker: Coder]
  R -->|review| W3[Worker: Reviewer]
  W1 --> M[Monitor + collect]
  W2 --> M
  W3 --> M
  M --> C{All sub-tasks done?}
  C -->|no, failure| RC[Recovery: retry / reroute]
  RC --> R
  C -->|yes| AG[Aggregate result]
  AG --> U
```

## Detailed Explanation
**Forces.** A single monolithic agent given many tools and roles degrades: its context bloats, its prompt becomes a tangle of conflicting instructions, and its tool-selection accuracy drops. Splitting roles into focused workers restores per-agent quality but creates a new problem — coordination. The Supervisor pattern centralises that coordination.

**Structure.** The supervisor runs a loop: *plan → route → monitor → aggregate*. It never does domain work itself; it reasons about the work. Workers are deliberately narrow — a researcher, a coder, a reviewer — each with a tight tool set and system prompt. The supervisor passes each worker only the context it needs, collects results, and decides the next step.

This pattern absorbs the legacy **multi-agent delegation** case: delegation across a persistent, supervised *team* of standing worker roles. Where the team itself is dynamic — workers spun up per-task from a fresh decomposition rather than a fixed roster — that variant lives in PAT-002 Orchestrator–Workers.

**Participants.** The *supervisor* (control). *Workers* (execution). A *recovery strategy* (PAT-009) that the supervisor invokes when a worker fails or returns low-quality output. Optionally an *agent registry* (ARCH-004) the supervisor consults to discover available workers.

**Trade-offs.** Centralising control makes behaviour legible and debuggable — there is one place to inspect. But the supervisor is a bottleneck and a single point of failure, and every hop adds latency and tokens. It also caps parallelism by the supervisor's reasoning throughput. Span of control matters: beyond roughly 5–9 active workers, a single supervisor's routing accuracy degrades; nest supervisors hierarchically instead.

**When to use:** multi-capability tasks, workflows needing one accountable owner, and systems where you want centralised observability and policy. **When not to use:** simple single-capability tasks (the supervisor is pure overhead), or fully independent parallel work where peer agents need no coordinator.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An internal "build-a-report" workflow combining web research, data analysis, and writing.
- **Scenario:** No single agent could reliably research, compute, and write; quality collapsed when one agent held all three roles.
- **Technology:** A supervisor LLM agent over three specialised worker agents, each with a scoped tool set; shared blackboard for intermediate state.
- **Load:** ~150 report jobs/day, each fanning out to 3–6 worker invocations.
- **Results:** Representative outcomes show end-to-end task completion rising materially versus a single-agent baseline, at the cost of roughly 1.5–2x tokens and added latency from coordination hops.

## Observed Failure Modes
- **Supervisor as bottleneck:** All traffic funnels through one reasoning loop; throughput caps at the supervisor's rate.
- **Routing errors:** The supervisor sends a sub-task to the wrong worker; quality drops silently if outputs aren't validated.
- **Context loss at handoff:** Workers receive too little context and hallucinate the missing pieces.
- **Infinite delegation:** Without a depth or step budget, supervisor and workers ping-pong indefinitely.
- **Span-of-control overload:** Too many concurrent workers degrade routing accuracy and aggregation coherence.

### Lessons Learned
Keep workers narrow and supervisors thin — the supervisor should reason about coordination, never do domain work. Always cap delegation depth and total steps. Validate worker outputs before aggregation rather than trusting them. When the fleet grows past a handful of active workers, nest supervisors rather than widening one.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Task completion rate | > 90% | Vs single-agent baseline |
| Routing accuracy | > 95% | Correct worker selected |
| Coordination overhead | < 30% | Tokens spent on routing vs work |
| Latency (p95) | Task-dependent | Each hop adds round-trip cost |
| Recovery success rate | > 80% | Failed sub-tasks recovered |

## Cost Metrics
Cost is dominated by the *fan-out*: every worker invocation is a full model call, and the supervisor pays for planning, routing, and aggregation on top. Expect 1.5–3x the tokens of a single-agent attempt. The offset is quality and completion rate — the pattern earns its cost when a single agent would simply fail.

## Scaling Characteristics
Vertically, a supervisor scales until span of control is exceeded (~5–9 active workers), after which routing degrades. Horizontally, scale by *nesting*: a top supervisor coordinates sub-supervisors, each owning a worker pool — a tree. Worker pools themselves scale independently and can be load-balanced. The supervisor's reasoning loop remains the serial bottleneck on any single goal.

## Related Content
- **PAT-002 Orchestrator–Workers** — the dynamic decomposition-and-delegation variant a supervisor builds on.
- **PAT-009 Recovery Strategy** — how the supervisor handles worker failure.
- **HRN-010 Orchestration** — the harness layer that runs supervisors and workers.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on hierarchical multi-agent orchestration.

## FAQs
**Q:** How many workers can one supervisor manage?
**A:** Practically 5–9 active workers before routing accuracy degrades. Beyond that, nest supervisors.

**Q:** Should the supervisor ever do real work itself?
**A:** No. Keep it thin — coordination only. The moment it does domain work, it inherits the context bloat the pattern exists to avoid.

**Q:** What prevents infinite delegation loops?
**A:** A hard delegation-depth limit and a global step budget, enforced by the orchestration harness (HRN-010).
