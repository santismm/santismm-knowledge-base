---
id: PAT-013
title: Recovery Strategy
domain: Patterns
category: Reliability
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A reliability pattern that detects when an agent step has failed and applies a graded response — retry, fallback, or compensation — to return the system to a consistent state instead of crashing or corrupting it.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - HRN-010
tags:
  - reliability
  - recovery
  - retry
  - fallback
  - compensation
---

# Recovery Strategy

## Executive Summary
A Recovery Strategy gives an agent a principled answer to "what do I do when a step fails?" — detect the failure, classify it, and apply a graded response: retry the transient, fall back for the degraded, or compensate to undo partial work. It turns failures from crashes or silent corruption into bounded, observable events. Reach for it in any agent that performs real, multi-step, side-effecting work.

## Key Concepts
- **Failure detection:** Recognising that a step did not succeed (error, timeout, invalid output, failed check).
- **Failure classification:** Deciding whether a failure is transient, persistent, or partial.
- **Retry:** Re-attempting a transient failure, ideally with backoff and idempotency.
- **Fallback:** Switching to an alternative path or degraded result when retry won't help.
- **Compensation:** Undoing or reversing partially completed side effects to restore consistency.
- **Idempotency:** The property that lets a step be safely re-run without duplicating effects.

## Definition
A Recovery Strategy is a reliability pattern that detects and classifies a failed agent step and applies a graded, bounded response — retry, fallback, or compensation — to return the system to a consistent state rather than leaving it crashed or corrupted.

## Architecture Diagram
```mermaid
flowchart TD
  STEP[Execute step] --> CHK{Succeeded?}
  CHK -->|yes| OK[Continue]
  CHK -->|no| CLS[Classify failure]
  CLS -->|transient| RT{Retry budget left?}
  RT -->|yes| BACK[Backoff] --> STEP
  RT -->|no| FB
  CLS -->|persistent| FB[Fallback path / degraded result]
  CLS -->|partial side effects| COMP[Compensate: undo partial work]
  FB --> CHK2{Recovered?}
  COMP --> CHK2
  CHK2 -->|yes| OK
  CHK2 -->|no| ESC[Escalate / abort safely]
```

## Detailed Explanation
**Forces.** Agents act on the world through tools, and tools fail — networks blip, APIs rate-limit, outputs come back malformed, a multi-step transaction dies halfway. Without a recovery strategy the agent either crashes (losing all progress) or, worse, blunders on over corrupted state. The challenge is that not all failures are alike: the right response depends on *why* it failed.

**Structure.** *Detection* flags the failure. *Classification* sorts it: **transient** (retry with backoff and idempotency), **persistent** (retry won't help — take a **fallback** path or return a degraded result), or **partial** (side effects already happened — **compensate** by reversing them, Saga-style). Each response is *bounded*: retries have a budget, fallbacks have a floor, compensation has a defined undo. If recovery itself fails, the system aborts *safely* or escalates.

**Participants.** *Executor*, *failure detector*, *classifier*, *retry/backoff controller*, *fallback provider*, *compensator* (undo logic), and an *escalation handler* (often a supervisor, PAT-002).

**Trade-offs.** Recovery adds complexity and demands idempotency and compensation logic that is real engineering, not prompt text. Naive retries amplify load and can duplicate side effects; unbounded retries cause storms. Fallbacks trade quality for availability. Compensation requires that every side-effecting step have a defined inverse, which not all do. The pattern is essential where actions have side effects; it is overkill for pure, read-only, repeatable calls where a simple retry suffices.

**When to use:** transactional workflows, multi-tool pipelines, anything with external side effects, and long-running goals. **When not to use:** trivial idempotent reads, where a single bare retry is enough.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An operations agent executing multi-step provisioning across several external systems.
- **Scenario:** A mid-flow API failure used to leave half-provisioned, inconsistent state; classified recovery let transient errors retry, degraded ones fall back, and partial successes roll back cleanly.
- **Technology:** Idempotent step keys, exponential backoff with jitter and a retry cap, fallback providers, Saga-style compensation handlers, supervisor escalation on exhausted recovery.
- **Load:** ~3,000 provisioning steps/day across 5 downstream systems.
- **Results:** Representative outcomes show fewer inconsistent end-states and bounded blast radius from downstream outages, with compensation restoring consistency where a step had partially applied.

## Observed Failure Modes
- **Retry storm:** Unbounded or un-jittered retries amplified a downstream outage into a self-inflicted overload.
- **Non-idempotent retry:** Re-running a side-effecting step duplicated the effect (double charge, double email).
- **Missing compensation:** A partially completed transaction had no defined undo, leaving corrupt state.
- **Silent fallback:** A degraded result was returned without flagging it, masking a real outage.
- **Recovery loop:** The recovery path itself failed and re-entered recovery, never terminating.

### Lessons Learned
Make every retryable step idempotent first — retries without idempotency cause duplicate side effects. Always bound retries with a cap, exponential backoff, and jitter to avoid storms. Give every side-effecting step a defined compensation, or accept that it cannot be safely partially executed. Surface fallbacks and exhausted recovery loudly: a silent degraded result hides outages, and unbounded recovery loops must terminate in a safe abort or escalation.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Recovery success rate | > 95% | Failures resolved without human intervention |
| State consistency after failure | 100% | No corrupt or half-applied state |
| Mean retries per recovered step | < 2 | Higher signals flaky dependencies |
| Compensation success rate | > 99% | Undos that fully reverse side effects |
| Safe-abort rate | 100% | Unrecoverable cases that fail cleanly |

## Cost Metrics
Recovery cost is the extra work of retries, fallbacks, and compensations — incurred only on the failing fraction of steps, so it scales with failure rate, not total traffic. Retries with backoff are cheap per attempt but multiply under outages, which is why caps and jitter matter. Compensation is engineering cost up front (writing undo logic) and runtime cost only on partial failures. The pattern's value is avoided cost: corrupted state and manual cleanup are far more expensive.

## Scaling Characteristics
Recovery overhead tracks the dependency failure rate, so the strategy must degrade gracefully under correlated outages — backoff, jitter, and circuit-breaking prevent a fleet-wide retry storm from converting a partial outage into a total one. It parallelises per-step, but the global concern is *aggregate* retry load: as traffic grows, uncoordinated recovery can self-amplify, making rate limiting and circuit breakers fleet-level necessities rather than per-task niceties.

## Related Content
- **PAT-002 Supervisor Agent** — receives escalations when recovery is exhausted.
- **HRN-010 Orchestration** — the harness layer that coordinates retries, fallbacks, and compensation.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on retry/backoff, the Saga pattern, and circuit breakers.

## FAQs
**Q:** When do I retry versus fall back?
**A:** Retry transient failures (timeouts, rate limits) with backoff; fall back when the failure is persistent and retrying cannot help. Classification, not a blanket policy, decides.

**Q:** What makes retries safe?
**A:** Idempotency. If a step can run twice without duplicating its effect — via idempotency keys or natural idempotence — retries are safe. Otherwise they cause double side effects.

**Q:** What if recovery itself fails?
**A:** Bound it. Exhausted retries and failed compensation must terminate in a safe abort or escalation to a supervisor or human — never an infinite recovery loop.
