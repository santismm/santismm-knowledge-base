---
id: PAT-015
title: Semantic Caching
domain: Patterns
category: Cost & performance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A cost-and-performance pattern that caches responses keyed by semantic similarity of requests — embedding match above a threshold — to cut latency and spend, with explicit invalidation and correctness controls.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-014
  - PAT-013
  - HRN-006
tags:
  - cost-performance
  - semantic-caching
  - embeddings
  - similarity-threshold
  - invalidation
---

# Semantic Caching

## Executive Summary
Semantic Caching serves a stored response when a new request is *semantically similar* to a past one — matched by embedding distance above a similarity threshold — rather than requiring an exact string match. It turns the long tail of near-duplicate questions ("how do I reset my password?" vs "I forgot my password, what now?") into cache hits, cutting both cost and latency sharply. The power and the danger are the same: a *fuzzy* key. Set the threshold too loose and you serve confidently wrong answers; this pattern is as much about correctness controls as about caching.

## Key Concepts
- **Semantic key:** The request's embedding, used for similarity lookup instead of an exact string.
- **Similarity threshold:** The minimum match score above which a cached entry is served.
- **Hit / near-miss:** A match above threshold (hit) versus a close-but-rejected candidate.
- **Invalidation:** Removing or expiring entries when the underlying truth changes.
- **Staleness window:** How long a cached answer remains valid given how fast its truth changes.

## Definition
Semantic Caching is a cost-and-performance pattern in which incoming requests are embedded and matched against a store of previous request–response pairs; when the nearest stored request exceeds a similarity threshold, its cached response is returned instead of invoking the model, subject to invalidation rules that bound staleness and correctness risk.

## Architecture Diagram
```mermaid
flowchart TD
  Q[Request] --> E[Embed request]
  E --> L[Nearest-neighbour lookup in cache]
  L --> S{Similarity >= threshold?}
  S -->|yes| V{Entry still valid?}
  V -->|yes| H[Return cached response]
  V -->|no, stale| INV[Invalidate entry]
  INV --> M
  S -->|no| M[Invoke model]
  M --> R[Response]
  R --> W[Store request-embedding + response + TTL]
  W --> O[Return response]
  H --> O
```

## Detailed Explanation
**Forces.** Real workloads are full of paraphrases — many users ask the same thing in different words. Exact-match caching misses all of them because the strings differ. Embedding-based matching captures the semantic equivalence and converts that long tail into hits, saving a full model call and its latency each time. But a fuzzy key admits false matches: two requests can be close in embedding space yet require *different* answers, and a loose threshold serves a wrong-but-similar response with full confidence.

**Structure.** Each request is embedded and used for a nearest-neighbour lookup against stored request embeddings. If the best match exceeds the *similarity threshold* and the entry is still *valid*, its response is returned; otherwise the model is invoked and the new pair is stored with a TTL or invalidation tag. The threshold is the central knob — it trades hit rate against correctness. Invalidation is the second pillar: entries must expire or be purged when their underlying truth changes (a price update, a policy change), or the cache serves stale facts.

**Participants.** An *embedder*, a *vector store* with nearest-neighbour search, a *threshold policy*, an *invalidation mechanism* (TTL, event-driven purge, version tags), and *observability* on hit rate and false-hit rate (HRN-006). It composes with PAT-014 Context Compression (cache compressed contexts) and PAT-013 Long-Term Memory (which uses similar retrieval machinery for a different purpose — recall, not response reuse).

**Trade-offs.** Semantic Caching's upside is large for paraphrase-heavy, slow-changing workloads: high hit rates, lower cost, lower latency. Its risk is *correctness* — a false hit is silent and confident. Personalised or context-dependent requests are dangerous to cache by query alone (the same question has different right answers per user). Time-sensitive answers need tight TTLs. The pattern shines on stable, general knowledge and degrades on volatile or personalised data.

**When to use:** high-volume workloads with many paraphrased, repeatable, slow-changing queries (FAQs, documentation, general knowledge). **When NOT to use:** personalised or context-dependent answers keyed only on the query, rapidly changing facts without robust invalidation, or anything where a confidently wrong cached answer is unacceptable.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A documentation assistant fielding a high volume of how-to questions, most phrased many different ways.
- **Scenario:** A large fraction of traffic was paraphrases of a small set of underlying questions; every paraphrase paid for a full model call.
- **Technology:** Embedding-based semantic cache with a tuned similarity threshold, per-entry TTL, and event-driven invalidation on documentation updates; hit/false-hit metrics dashboarded.
- **Load:** ~50,000 questions/day.
- **Results:** Representative outcomes show a substantial cache hit rate on the paraphrase tail, cutting average cost and p95 latency markedly, while a conservative threshold plus documentation-change invalidation kept false hits low; loosening the threshold raised hit rate but visibly increased wrong-answer reports.

## Observed Failure Modes
- **False semantic hits:** Two requests are close in embedding space but need different answers; the cache serves the wrong one, confidently.
- **Stale entries:** The underlying truth changed but the cached answer didn't, so the cache lies.
- **Threshold mistuning:** Too loose multiplies false hits; too tight collapses hit rate to near exact-match.
- **Personalisation leakage:** Caching by query alone serves one user's contextual answer to another.
- **Embedding drift:** Re-embedding with a new model invalidates the distance geometry of stored keys.

### Lessons Learned
Treat the similarity threshold as a correctness control, not just a performance knob — tune it against a labelled set and monitor false-hit rate continuously (HRN-006). Make invalidation explicit and event-driven for anything that changes; a TTL alone is a blunt instrument. Never cache personalised or context-dependent answers on the query alone — include the relevant context in the key or exclude them entirely. Pin the embedding model version, since re-embedding silently breaks the geometry of stored keys. Start conservative on the threshold and loosen only with false-hit metrics in hand.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Cache hit rate | Workload-dependent | Higher on paraphrase-heavy traffic |
| False-hit rate | < 1% | Wrong answer served from cache |
| Cost reduction | Tracked | Calls avoided × per-call cost |
| Latency (cache hit, p95) | « model latency | Lookup vs full inference |
| Staleness incidents | ~0 | Stale answers served post-change |

## Cost Metrics
Each lookup costs one embedding call plus a vector search — cheap relative to a full model inference, which a hit avoids entirely. Net savings scale with hit rate: at high hit rates the embedding+search overhead is a small fraction of the model cost it displaces. The hidden cost is *false hits* — wrong answers carry a correctness and trust cost that doesn't show up on the inference bill, so the economically right threshold accounts for it, not just for raw hit rate.

## Scaling Characteristics
Semantic Caching scales well horizontally: the vector store handles nearest-neighbour search across large key sets, and lookups are independent and stateless. Hit rate typically *rises* with scale as more traffic populates the long tail. The constraints are vector-store size and query latency as entries grow (mitigated by sharding and pruning low-value entries), and invalidation throughput when underlying data changes frequently. Embedding-model upgrades require a full re-index, which is the main operational scaling event.

## Related Content
- **PAT-014 Context Compression** — reduces what must be processed on a cache miss; composes with caching.
- **PAT-013 Long-Term Memory** — shares retrieval machinery but serves recall, not response reuse.
- **HRN-006 Observability** — supplies hit-rate and false-hit metrics that govern threshold tuning.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on semantic/embedding-based response caching and cache invalidation.

## FAQs
**Q:** How is semantic caching different from ordinary caching?
**A:** Ordinary caches key on exact request strings; semantic caching keys on embedding similarity, so paraphrases hit the same entry. That captures far more of the long tail — but introduces false-hit risk that exact matching never has.

**Q:** What's the biggest risk?
**A:** A false hit: serving a stored answer to a request that's *similar* but needs a *different* answer. It's silent and confident. Control it with a conservative threshold, monitoring, and never caching personalised answers on the query alone.

**Q:** How do I keep cached answers from going stale?
**A:** Pair TTLs with event-driven invalidation that purges entries when their underlying truth changes. For volatile facts, prefer short TTLs or skip caching them entirely.
