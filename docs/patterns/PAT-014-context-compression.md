---
id: PAT-014
title: Context Compression
domain: Patterns
category: Cost & performance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A cost-and-performance pattern that compacts conversation history and retrieved context into a smaller, information-dense form so an agent stays within its window without losing what matters.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-013
  - HRN-005
tags:
  - memory
  - compression
  - summarization
  - context-window
  - efficiency
---

# Context Compression

## Executive Summary
Context Compression keeps an agent inside its finite context window by compacting older or less-relevant material — conversation history, tool outputs, retrieved memories — into a smaller, denser representation while preserving the information the agent still needs. Reach for it on long-running sessions, large tool outputs, or any workload that would otherwise overflow the window or pay for context it doesn't use.

## Key Concepts
- **Compaction trigger:** The condition that initiates compression — token threshold, turn count, or window pressure.
- **Salience selection:** Deciding what to keep verbatim, what to summarise, and what to drop.
- **Summary artifact:** The compressed representation that replaces the raw material.
- **Lossy vs lossless:** Whether detail is discarded (summary) or merely relocated (offloaded to a store with a pointer).
- **Recovery path:** The ability to fetch dropped detail back if it turns out to be needed.

## Definition
Context Compression is a cost-and-performance pattern in which an agent transforms accumulated context — history, observations, retrieved data — into a more compact form, through summarisation, selection, or offloading, in order to stay within its context window while retaining the information necessary to continue the task faithfully.

## Architecture Diagram
```mermaid
flowchart TD
  C[Growing context] --> T{Window pressure?}
  T -->|under threshold| K[Keep as-is]
  T -->|over threshold| S[Select: keep / summarise / drop]
  S --> KEEP[Verbatim: recent + pinned]
  S --> SUM[Summarise: older spans]
  S --> OFF[Offload to store + pointer]
  KEEP --> NEW[Recomposed context]
  SUM --> NEW
  OFF --> ST[(External store)]
  ST -.recover on demand.-> NEW
  NEW --> A[Agent continues]
```

## Detailed Explanation
**Forces.** Context windows are finite and every token costs money and attention; long sessions, verbose tool outputs, and rich retrieval all push against the ceiling. Naive truncation drops the *oldest* tokens — often including the original goal or a key constraint. Compression resolves this by being *selective*: discard redundancy, not relevance.

**Structure.** A trigger (token threshold or window pressure) fires a compaction pass. The pass classifies context spans: *keep verbatim* (recent turns, pinned facts like the goal and constraints), *summarise* (older or verbose spans, replaced by a dense summary), or *offload* (move bulky detail to an external store, leaving a pointer that can recover it). The recomposed context replaces the original.

**Participants.** A *trigger*, a *selector* (salience scoring), a *summariser* (the model itself, or a cheaper one), an optional *offload store* with a *recovery path*, and *pinned context* that compression must never touch.

**Trade-offs.** Compression is usually *lossy* — and the failure mode is losing the one detail that mattered. Summarisation costs an extra model call and adds latency at compaction time. Over-aggressive compression degrades task fidelity; under-aggressive compression wastes the savings. Pinning protects critical context but, over-used, defeats the purpose. Pairs naturally with Long-Term Memory (PAT-013), which provides the offload store and recovery path.

**When to use:** long agentic sessions, large/verbose tool outputs, multi-hop retrieval, and cost-sensitive high-volume workloads. **When not to use:** short sessions that comfortably fit the window, or tasks where every detail is load-bearing and cannot be safely summarised.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A long-running coding agent accumulating large file reads and tool outputs across many turns.
- **Scenario:** Sessions hit the context ceiling mid-task; naive truncation dropped the original task and constraints.
- **Technology:** Threshold-triggered compaction keeping recent turns verbatim, summarising older spans, and offloading full file contents to a store with pointers.
- **Load:** Sessions spanning dozens of turns with multi-thousand-token tool outputs.
- **Results:** Representative outcomes show sessions running materially longer before overflow and lower per-turn token cost, with occasional fidelity loss that pinning the goal and key constraints largely eliminated.

## Observed Failure Modes
- **Lost critical detail:** Compression drops the one fact that later turned out to be essential.
- **Goal drift:** The original objective gets summarised away, and the agent slowly wanders off-task.
- **Summary hallucination:** The summariser invents or distorts facts not in the source spans.
- **Recovery gap:** Offloaded detail can't be retrieved when needed because the pointer or query fails.
- **Thrash compaction:** The threshold is too low, triggering frequent compaction that costs more than it saves.

### Lessons Learned
Pin the goal, constraints, and recent turns — never let them be compressed. Prefer offload-with-recovery over pure summarisation for anything that might be needed verbatim later. Validate summaries against their sources to catch hallucination. Tune the trigger threshold so compaction is occasional, not constant. Treat compression as a first-class step with its own observability, not an invisible side effect.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Compression ratio | 3–10x | Tokens before vs after compaction |
| Task fidelity retention | > 95% | No degradation vs uncompressed |
| Goal-drift incidents | → 0 | Agent losing the objective |
| Compaction cost | < 10% | Of session token spend |
| Recovery success rate | > 95% | Offloaded detail fetched when needed |

## Cost Metrics
Compression has a *cost-to-save-cost* shape: each compaction is an extra (often cheap-model) summarisation call, but it reduces every subsequent turn's input tokens. It pays off when the saved input tokens across remaining turns exceed the compaction cost — true for long sessions, false for short ones. The levers are the trigger threshold and using a smaller model for summarisation.

## Scaling Characteristics
Per-session, compression bounds context growth from linear to roughly constant, which is what makes long-horizon agents viable at all. Across a fleet, it scales linearly with session count and is fully parallel (each session compresses independently). Offload stores scale like any retrieval system. The serial constraint is that compaction must complete before the next turn — keep it fast with a cheap summariser and a sensible threshold.

## Related Content
- **PAT-013 Long-Term Memory** — provides the offload store and recovery path.
- **HRN-005 Memory** — the harness subsystem implementing compaction and stores.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on context management and summarisation for long-horizon agents.

## FAQs
**Q:** Summarise or offload?
**A:** Summarise redundant or low-detail spans; offload bulky detail you might need verbatim later. Use both, guided by salience.

**Q:** How do I stop the agent forgetting its own goal?
**A:** Pin the goal and constraints so compression can never touch them. Goal drift is almost always un-pinned context.

**Q:** Doesn't compression risk losing important information?
**A:** Yes — it is lossy by nature. Mitigate with pinning, offload-with-recovery, and validating summaries against their sources.
