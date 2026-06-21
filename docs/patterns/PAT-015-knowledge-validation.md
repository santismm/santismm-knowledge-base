---
id: PAT-015
title: Knowledge Validation
domain: Patterns
category: Governance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A governance pattern that verifies facts and their sources against trusted ground truth before an agent acts on or emits them, gating unverifiable claims out of the agent's outputs and actions.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-009
  - HRN-007
  - GOV-001
tags:
  - governance
  - validation
  - grounding
  - fact-checking
  - provenance
---

# Knowledge Validation

## Executive Summary
Knowledge Validation checks that the facts an agent is about to use or state are actually true and traceable to a trusted source — before the agent acts on them or emits them. It is the firewall between a model's confident generation and reality, gating out hallucinated, stale, or unsourced claims. Reach for it wherever an agent's outputs are consumed as fact or drive consequential actions.

## Key Concepts
- **Claim:** An atomic factual assertion the agent intends to use or emit.
- **Ground truth / source of record:** The trusted system or corpus a claim is checked against.
- **Provenance:** The traceable link from a claim to the source that supports it.
- **Verification:** The act of confirming a claim against ground truth.
- **Grounding:** Constraining generation to retrieved, citable evidence.
- **Quarantine:** Withholding or flagging claims that fail validation.

## Definition
Knowledge Validation is a governance pattern in which factual claims an agent intends to act on or emit are verified against a trusted source of record — establishing provenance — before release, with unverifiable claims withheld, flagged, or corrected.

## Architecture Diagram
```mermaid
flowchart TD
  GEN[Agent produces claims] --> EXT[Extract atomic claims]
  EXT --> VER[Verify each vs source of record]
  VER --> SRC[(Trusted ground truth / retrieval)]
  SRC --> VER
  VER --> D{Supported by source?}
  D -->|yes| PASS[Attach provenance + release]
  D -->|stale / conflicting| FIX[Refresh or correct]
  FIX --> VER
  D -->|unsupported| QUAR[Quarantine: withhold / flag]
  QUAR --> ESC[Escalate or drop claim]
```

## Detailed Explanation
**Forces.** Language models generate fluent assertions with no inherent tie to truth; they hallucinate, repeat stale facts, and conflate sources. When their output is consumed as fact — or drives an action — an unverified claim is a liability. Validation inserts a checkpoint that demands *provenance*: every consequential claim must trace to a trusted source.

**Structure.** Output is decomposed into *atomic claims*. Each is *verified* against a *source of record* — a database, document store, or authoritative API — typically via retrieval. Supported claims pass with *provenance* attached. Stale or conflicting claims are *refreshed or corrected*. Unsupported claims are *quarantined*: withheld, flagged, or escalated. This differs from self-evaluation (PAT-009), which scores quality; validation specifically checks factual *correctness against an external source*.

**Participants.** *Claim extractor*, *retriever / verifier*, *source of record*, *provenance attacher*, and a *quarantine / escalation handler*.

**Trade-offs.** Validation adds latency and retrieval cost, and is only as good as its source of record — a wrong or stale source validates wrong facts. Atomic claim extraction is imperfect; over-decomposition is expensive, under-decomposition lets compound claims slip through half-true. Strict quarantine improves trust but can over-suppress legitimate output if the source is incomplete. The pattern is essential for fact-bearing outputs and high-stakes actions; it is overhead for creative, non-factual, or low-stakes tasks.

**When to use:** knowledge assistants, RAG outputs, agents that cite figures or policy, and any action gated on a fact being true. **When not to use:** creative generation, brainstorming, or tasks with no objective ground truth.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An enterprise knowledge assistant answering questions about internal policy and pricing.
- **Scenario:** The model occasionally stated plausible but wrong figures; validating each numeric/policy claim against the source of record before release suppressed unsupported answers.
- **Technology:** Atomic claim extraction, retrieval against the authoritative policy/pricing store, provenance citations attached on pass, quarantine-and-escalate on fail.
- **Load:** ~2,000 answers/day, multiple claims each.
- **Results:** Representative outcomes show fewer unsupported factual claims reaching users and every released figure carrying a traceable citation, at the cost of additional retrieval per answer.

## Observed Failure Modes
- **Stale source:** The source of record itself was out of date, so wrong facts validated as correct.
- **Claim extraction miss:** A compound or implicit claim was not isolated, so it bypassed verification.
- **Over-suppression:** An incomplete source caused valid claims to be quarantined, frustrating users.
- **Provenance theatre:** A citation was attached that did not actually support the specific claim.
- **Source spoofing:** An untrusted retrieved document was treated as authoritative ground truth.

### Lessons Learned
Validation inherits the quality of its source of record — keep that source fresh and curate which sources count as authoritative. Extract claims atomically; compound claims hide half-truths past the checker. Verify that each citation actually supports its specific claim, not just the topic, or provenance becomes theatre. Tune quarantine strictness against source coverage: aggressive suppression on an incomplete source frustrates users as much as hallucination misleads them.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Unsupported-claim release rate | < 2% | Hallucinations reaching output |
| Provenance coverage | 100% | Released factual claims with a citation |
| Over-suppression rate | < 10% | Valid claims wrongly quarantined |
| Validation latency (p95) | within answer SLA | Retrieval-bound |
| Source freshness | within policy | Staleness of ground truth |

## Cost Metrics
The dominant cost is retrieval and verification per claim — it scales with the number of atomic claims, not the number of answers, so verbose factual outputs cost more to validate. Claim extraction adds a modest model-call overhead. Caching verification results for repeated claims and curating a tight authoritative source set are the main levers. The value is risk avoided: one confidently-wrong fact reaching a customer can cost far more than the validation.

## Scaling Characteristics
Validation parallelises per claim and per answer, so throughput scales with retrieval capacity. The real scaling concern is the *source of record*: as the knowledge base and query volume grow, source freshness and retrieval latency dominate, making index quality and caching the key levers. Curating which sources are authoritative — rather than validating against everything — keeps both cost and false-validation risk bounded as the corpus scales.

## Related Content
- **PAT-009 Self Evaluation** — scores output quality; validation checks factual correctness against a source.
- **HRN-007 Evaluation** — the harness layer supplying graders and ground-truth sets.
- **GOV-001 Enterprise AI Governance Framework** — the policy defining authoritative sources and provenance requirements.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on retrieval-grounded generation, fact-checking, and provenance.

## FAQs
**Q:** How is this different from Self Evaluation?
**A:** Self Evaluation (PAT-009) scores output quality, often self-referentially. Knowledge Validation specifically verifies factual claims against an *external trusted source* and attaches provenance.

**Q:** What if the source of record is itself wrong?
**A:** Then validation will confirm wrong facts. The pattern is only as trustworthy as its source, so keeping the source fresh and curating authoritative sources is part of the control.

**Q:** Doesn't validating every claim add too much latency?
**A:** Validate only consequential factual claims, cache repeated verifications, and curate a tight authoritative source set. For high-stakes, fact-bearing outputs the latency is the cost of trustworthiness.
