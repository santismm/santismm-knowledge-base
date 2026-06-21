---
id: PAT-003
title: Parallelization
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern that runs independent subtasks concurrently — sectioning splits distinct work, voting runs the same task N times for reliability — then aggregates the results.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - PAT-008
  - HRN-010
tags:
  - orchestration
  - parallelization
  - sectioning
  - voting
  - aggregation
---

# Parallelization

## Executive Summary
Parallelization runs work concurrently rather than in sequence. It comes in two flavours. *Sectioning* splits a task into independent pieces that run at the same time and are combined — cutting latency. *Voting* runs the *same* task multiple times in parallel and aggregates the answers — buying reliability through redundancy. Reach for sectioning when subtasks don't depend on each other; reach for voting when a single pass is unreliable and you can afford to pay for several.

## Key Concepts
- **Sectioning:** Splitting distinct, independent subtasks to run concurrently, then merging their results.
- **Voting:** Running one identical task N times in parallel and aggregating (majority, consensus, best-of-N).
- **Aggregation:** The merge step — concatenation and de-dup for sectioning; consensus or selection for voting.
- **Independence:** The precondition for parallelism — no subtask may depend on another's output.
- **Quorum:** The agreement threshold a voting scheme requires before accepting an answer.

## Definition
Parallelization is an orchestration pattern in which independent units of work execute concurrently and their outputs are aggregated. In *sectioning*, the units are distinct subtasks combined into a whole; in *voting*, the units are repeated runs of the same task combined into a more reliable single answer.

## Architecture Diagram
```mermaid
flowchart TD
  T[Task] --> M{Mode}
  M -->|sectioning| SP[Split into independent subtasks]
  SP --> A1[Subtask A]
  SP --> A2[Subtask B]
  SP --> A3[Subtask C]
  A1 --> AG[Aggregate: merge + de-dup]
  A2 --> AG
  A3 --> AG
  M -->|voting| VP[Fan same task N ways]
  VP --> V1[Run 1]
  VP --> V2[Run 2]
  VP --> V3[Run N]
  V1 --> VC[Aggregate: consensus / best-of-N]
  V2 --> VC
  V3 --> VC
  AG --> R[Result]
  VC --> R
```

## Detailed Explanation
**Forces.** Two different problems share one solution. Latency: a task with independent parts runs needlessly slowly in sequence. Reliability: a single LLM pass is stochastic and sometimes wrong, with no in-band signal of which. Concurrency addresses both — by *dividing* the work (sectioning) or by *repeating* it (voting).

**Structure — sectioning.** Split the task into pieces that share no data dependency, dispatch them concurrently, and aggregate. Aggregation here is mostly mechanical: concatenate sections, de-duplicate, order. The hard constraint is genuine independence; a hidden dependency turns parallel runs into a race.

**Structure — voting.** Run the identical task N times, varying only sampling, and aggregate by majority vote, consensus, or best-of-N selection (often scored — see PAT-008 Evaluator–Optimizer). Voting trades cost for reliability: N× the calls for a sharper answer. It shines on tasks with a checkable or discrete answer and on safety checks where one missed flag is expensive (run several guard prompts, alarm if any fires).

**Participants.** A *splitter/replicator*, the concurrent *workers*, and an *aggregator*. The harness (HRN-010) supplies the concurrency primitive and a width cap.

**Trade-offs.** Sectioning cuts wall-clock latency at roughly constant total token cost; voting multiplies token cost to cut variance. Voting only helps when errors are *independent* across runs — correlated model failures defeat it. Aggregation correctness is the quiet risk in both modes. Versus Orchestrator–Workers (PAT-002), Parallelization assumes the split is already known and the parts are independent; the orchestrator pattern owns the *runtime decomposition and synthesis* that Parallelization takes as given.

**When to use:** independent subtasks (sectioning) or unreliable single passes where redundancy is affordable (voting). **When NOT to use:** subtasks with data dependencies (must be sequential — use PAT-004), or when correlated errors make extra votes useless.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A content-moderation gate screening user submissions against several independent policy categories.
- **Scenario:** Sequential category checks were too slow at peak, and a single classification pass missed edge-case violations.
- **Technology:** Sectioning ran each policy category concurrently; voting ran the highest-risk category three times and flagged on any positive (OR-aggregation).
- **Load:** ~10,000 submissions/day, bursty.
- **Results:** Representative outcomes show sectioning cutting per-submission latency materially at near-constant token cost, while three-way voting on the critical category reduced missed violations at roughly 3× that category's cost — a deliberate reliability-for-cost trade.

## Observed Failure Modes
- **False independence:** Subtasks assumed independent share state, producing races or inconsistent merges.
- **Aggregation bugs:** The merge double-counts, drops, or mis-orders sectioned outputs.
- **Correlated votes:** Voting adds cost without reliability because all runs fail the same way.
- **Quorum mis-set:** A too-low quorum rubber-stamps; too-high needlessly rejects valid answers.
- **Fan-out overload:** Unbounded width saturates rate limits and inflates cost.

### Lessons Learned
Verify independence before parallelising sectioned work — a hidden dependency is the costliest bug here. Choose the aggregation rule deliberately: OR for safety (any flag wins), majority for accuracy, best-of-N with a scorer for quality. Remember voting only pays off when failures are uncorrelated; if the model is *consistently* wrong, more runs won't save you — fix the prompt. Always cap concurrency width to respect rate limits and budgets.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Latency reduction (sectioning) | Near 1/N | Vs sequential, for N independent parts |
| Reliability gain (voting) | Task-dependent | Error rate drop vs single pass |
| Aggregation correctness | > 99% | Merge/consensus accuracy |
| Cost multiplier (voting) | ~N× | N runs of the same task |
| Concurrency width (p95) | Bounded | Within rate-limit budget |

## Cost Metrics
Sectioning is roughly cost-neutral in tokens — the same work, run concurrently — so its payoff is latency, not cost. Voting is the opposite: N× the token cost of one pass, justified only by the reliability it buys. Budget voting explicitly per task class; reserve it for high-stakes or known-flaky steps rather than applying it blanket.

## Scaling Characteristics
Both modes scale horizontally with available concurrency until rate limits or budget bind. Sectioning's speedup approaches the ideal 1/N for N independent parts, minus aggregation overhead. Voting's reliability gain has diminishing returns: each added run helps less, so 3–5 votes usually captures most of the benefit. The shared ceiling is the aggregator — as width grows, merging and consensus logic become the serial bottleneck and the place correctness most often breaks.

## Related Content
- **PAT-002 Orchestrator–Workers** — owns runtime decomposition and synthesis; Parallelization runs the independent parts.
- **PAT-008 Evaluator–Optimizer** — scores best-of-N voting candidates.
- **HRN-010 Orchestration** — supplies concurrency primitives and width caps.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on sectioning, self-consistency, and best-of-N sampling.

## FAQs
**Q:** When should I use voting instead of just a better single prompt?
**A:** When the task is inherently stochastic and errors are independent across runs. If the model is *consistently* wrong, voting won't help — improve the prompt or model first.

**Q:** Does sectioning save money?
**A:** Usually no — it's roughly token-neutral. It saves *time*. Voting costs more money to buy reliability.

**Q:** How many votes are enough?
**A:** Returns diminish fast; 3–5 runs typically capture most of the gain. Pick the aggregation rule (OR/majority/best-of-N) to match whether you're optimising for safety or accuracy.
