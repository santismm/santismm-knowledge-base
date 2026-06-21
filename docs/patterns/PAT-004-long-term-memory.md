---
id: PAT-004
title: Long-Term Memory
domain: Patterns
category: Memory
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A memory pattern that gives agents durable, cross-session recall by writing salient facts to external storage and retrieving relevant ones back into context on demand.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-006
  - HRN-005
tags:
  - memory
  - retrieval
  - persistence
  - personalization
  - rag
---

# Long-Term Memory

## Executive Summary
Long-Term Memory lets an agent remember across sessions by persisting salient facts, preferences, and outcomes to external storage and retrieving the relevant subset back into context when needed. It turns a stateless model into a system that accumulates knowledge about a user, a task, or a domain over time. Reach for it whenever continuity across conversations is part of the value.

## Key Concepts
- **Write policy:** What gets remembered, when, and in what form (raw, summarised, or structured).
- **Memory store:** The durable backend — vector index, key-value store, graph, or relational table.
- **Retrieval:** Selecting the most relevant memories for the current turn, usually by semantic similarity plus filters.
- **Salience:** The judgement of what is worth keeping; not everything said deserves to be remembered.
- **Forgetting / decay:** Pruning or down-weighting stale or superseded memories.

## Definition
Long-Term Memory is a pattern in which an agent persists selected information beyond a single session into an external store and, on subsequent turns, retrieves the contextually relevant subset back into its working context — giving the otherwise-stateless model durable, queryable recall.

## Architecture Diagram
```mermaid
flowchart LR
  subgraph Session N
    I[User input] --> A[Agent]
    A --> Q[Retrieve relevant memories]
  end
  Q --> MS[(Memory store)]
  MS --> CTX[Inject into context]
  CTX --> A
  A --> W{Salient?}
  W -->|yes| EX[Extract + summarise]
  EX --> MS
  W -->|no| O[Respond]
  A --> O
  MS -.decay/prune.-> MS
```

## Detailed Explanation
**Forces.** A model's context window is finite and resets every session, but useful agents need to remember. Stuffing all history into the prompt is impossible and expensive; remembering nothing makes the agent feel amnesiac. Long-Term Memory resolves this by *externalising* memory and *retrieving selectively* — only what's relevant now enters the limited context.

**Structure.** Two paths: a *write* path that decides what to persist (salience filter), transforms it (extract facts, summarise, or structure), and stores it; and a *read* path that, given the current turn, queries the store and injects the top results into context. The store is commonly a vector index for semantic recall, often combined with structured fields for filtering (user, recency, type).

**Participants.** A *salience filter*, an *extractor/summariser*, the *memory store*, a *retriever*, and a *decay/pruning* process that keeps the store from growing unbounded and stale.

**Trade-offs.** Memory adds retrieval latency and the risk of injecting *wrong* or *stale* memories — which is worse than no memory, because the agent confidently acts on bad recall. Write-everything strategies bloat the store and degrade retrieval precision; write-nothing strategies lose value. Privacy and compliance enter the moment you persist user data. Pair with Context Compression (PAT-006) so retrieved memories don't blow the window.

**When to use:** personal assistants, multi-session projects, customer accounts with history, and any agent whose value compounds with what it has learned. **When not to use:** one-shot stateless tasks, or contexts where persisting data raises privacy risk that outweighs the benefit.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A long-running coding/operations assistant used by the same engineers daily.
- **Scenario:** Without memory, the agent re-asked the same project conventions every session; users found it tedious and slow.
- **Technology:** Vector store for semantic memories + structured table for stable facts (stack, conventions, preferences); recency- and type-filtered retrieval.
- **Load:** Thousands of memories per active user; top-k retrieval per turn.
- **Results:** Representative outcomes show fewer repeated clarifying questions and faster task starts, offset by occasional stale-memory errors that motivated explicit decay and supersession handling.

## Observed Failure Modes
### Observed Failure Modes
- **Stale memory:** A superseded fact (old address, changed preference) is retrieved and acted upon as current.
- **Memory pollution:** Low-value or noisy writes dilute the store and crowd out relevant recall.
- **Retrieval miss:** The right memory exists but isn't retrieved because the query embedding doesn't match.
- **Context overflow:** Too many retrieved memories blow the window or push out the actual task.
- **Privacy leakage:** Persisted personal data is retrieved into the wrong session or surfaced inappropriately.

### Lessons Learned
Be miserly about what you write — salience filtering matters more than store size. Stamp every memory with provenance and recency, and implement explicit supersession so new facts retire old ones. Cap retrieved memories and compress them (PAT-006) before injection. Treat the memory store as regulated data from day one.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Retrieval precision@k | > 80% | Relevant memories in top-k |
| Stale-memory error rate | < 2% | Acting on superseded facts |
| Repeated-question rate | → 0 | Re-asking known facts |
| Retrieval latency (p95) | < 200 ms | Added per turn |
| Store growth | Bounded | Decay/pruning keeps it stable |

## Cost Metrics
Costs split across storage (cheap, but grows with write rate), retrieval (embedding + vector search per turn — low latency, modest cost), and the *write* path (extraction/summarisation calls). The dominant lever is write discipline: a salience filter that rejects 70–90% of candidate writes keeps both storage and retrieval-precision costs in check.

## Scaling Characteristics
Storage scales linearly with retained memories per user times user count; vector search stays sub-linear with proper indexing (ANN). The real scaling risk is *precision decay* — as a user's store grows, retrieval quality drops unless decay, supersession, and tighter filtering keep the effective candidate set small. Per-user isolation makes the pattern horizontally scalable across users with no cross-user contention.

## Related Content
- **PAT-006 Context Compression** — compress retrieved memories to fit the window.
- **HRN-005 Memory** — the harness subsystem implementing stores and retrieval.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on agent memory and retrieval-augmented context.

## FAQs
**Q:** Should I store raw transcripts or extracted facts?
**A:** Extracted, structured facts retrieve more precisely and age better. Keep raw text only when provenance demands it.

**Q:** How do I stop the agent acting on outdated memories?
**A:** Stamp every memory with recency and provenance, and implement supersession so a new fact retires the old one.

**Q:** How is this different from RAG over documents?
**A:** RAG retrieves from a static corpus; long-term memory retrieves from data the *agent itself wrote* about its own interactions, and must manage writes, salience, and decay.
