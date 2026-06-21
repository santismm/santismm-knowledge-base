---
id: ARCH-002
title: Enterprise Knowledge Assistant
domain: Architectures
category: Reference Architecture
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A permission-aware internal RAG assistant that answers employee questions over enterprise knowledge sources, enforcing per-document access control, compressing context, and validating answers against authoritative material.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
  - personal_experience
related:
  - ARCH-001
  - PAT-013
  - PAT-014
  - GOV-008
  - HRN-005
  - GOV-005
tags:
  - reference-architecture
  - enterprise-rag
  - access-control
  - knowledge-management
  - context-compression
---

# Enterprise Knowledge Assistant

## Executive Summary
The Enterprise Knowledge Assistant lets employees ask natural-language questions across the company's fragmented internal knowledge — wikis, document stores, ticketing systems, HR and policy repositories — and get a single grounded, citable answer. Its defining requirement is **permission fidelity**: every retrieval is filtered by the requesting user's entitlements so the assistant can never surface a document the user could not otherwise open. By compressing large retrieved context and validating answers against authoritative sources, it delivers fast, trustworthy answers while respecting the same access boundaries as the source systems.

## Key Concepts
- **Permission-aware retrieval:** filtering candidate documents by the user's identity and entitlements *before* they reach the model.
- **Context compression:** summarizing or distilling retrieved passages so more relevant evidence fits within the model's context budget.
- **Knowledge validation:** cross-checking generated claims against authoritative, freshness-stamped sources before presenting them.
- **Source-of-truth hierarchy:** ranking sources (official policy > wiki > forum) so conflicting evidence resolves predictably.
- **Knowledge memory:** durable representation of the corpus and prior validated answers (HRN-005).

## Definition
A permission-first internal RAG architecture in which an orchestrator retrieves only documents the requesting user is entitled to see, compresses the retrieved evidence to fit the context budget, generates a grounded answer, validates that answer against the authoritative source hierarchy, and returns it with citations and freshness metadata.

## Architecture Diagram
```mermaid
flowchart TB
  U[Employee] -->|question + identity| O{Orchestrator}
  subgraph Identity
    IDP[Identity Provider / SSO]
    ENT[Entitlement Service / ACLs]
  end
  O -->|resolve identity| IDP
  IDP --> ENT

  subgraph Retrieval[Permission-Aware Retrieval]
    RET[Hybrid Retriever] --> VDB[(Vector Index)]
    RET --> KW[(Keyword / BM25)]
    FILT[ACL Filter]
  end
  O -->|query| RET
  RET --> FILT
  ENT -->|user entitlements| FILT
  FILT -->|authorized passages| CMP

  subgraph Context
    CMP[Context Compressor]
  end
  CMP --> O

  subgraph Validation
    VAL{Knowledge Validator}
    SOT[(Source-of-Truth Hierarchy)]
  end
  O -->|draft answer + claims| VAL
  VAL <--> SOT
  VAL -->|validated answer + citations + freshness| O

  subgraph Memory
    KMEM[(Knowledge Memory / HRN-005)]
  end
  O <--> KMEM

  O --> GR[Output Policy / DLP Check]
  GR --> U
  O --> AUD[(Audit / Access Log)]
  FILT --> AUD
```

## Detailed Explanation
**Components.** The *orchestrator* coordinates identity resolution, retrieval, compression, generation, and validation. An *identity provider* and *entitlement service* supply the user's groups and per-document ACLs. The *permission-aware retriever* runs hybrid (vector + keyword) search and then applies an **ACL filter** so only authorized documents survive. A *context compressor* distills the authorized passages. A *knowledge validator* checks the draft answer against a *source-of-truth hierarchy*. A *knowledge memory* (HRN-005) stores corpus structure, embeddings, and previously validated answers. A DLP/output check runs before the answer is returned.

**Data flow.** The question arrives with the user's authenticated identity. The orchestrator resolves entitlements, retrieves candidates, and — critically — applies the ACL filter *before* any document content reaches the model. Authorized passages are compressed and passed to generation. The draft answer and its extracted claims are validated against the authoritative hierarchy, then returned with citations and a freshness stamp.

**Control flow.** Permission filtering is non-bypassable: a document the user cannot open is never retrieved, never embedded into the prompt, and never cited. If validation finds a claim unsupported or contradicted by a higher-tier source, the orchestrator either revises the answer or returns a hedged "no authoritative answer found." Stale sources are flagged rather than silently trusted.

**Patterns composed.** The architecture composes **PAT-014 Context Compression** (fitting more relevant evidence into the budget) and **PAT-013 Long-Term Memory** (durable knowledge and validated-answer memory). Knowledge validation is no longer a pattern: verifying claims against authoritative sources is the **GOV-008 Knowledge Validation** governance control. It is built on the **HRN-005 Memory** harness substrate, which provides the durable knowledge store and retrieval interfaces.

**Governance controls.** **GOV-008 Knowledge Validation** is the control that verifies generated claims against the authoritative source hierarchy before an answer is presented. **GOV-005 Agent Governance Controls Checklist** governs access-control enforcement, audit logging of every retrieval, DLP on outputs, and source-freshness tracking. Access decisions and citations are logged so any answer can be audited back to authorized sources and to the entitlements in force at query time.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** industry_observation
>
> _Illustrative, representative scenario — not a verified production deployment._

- **Context:** A 6,000-employee enterprise with knowledge spread across a wiki, a document management system, and an HR portal, each with its own ACLs.
- **Scenario:** Self-service answers for IT, HR, and policy questions without exposing restricted documents.
- **Technology:** Hybrid retriever over a managed vector index, SSO/entitlement integration, an LLM with a compression and validation stage, DLP filter on egress.
- **Load:** ~8,000 queries/day, peaks of ~120 concurrent.
- **Results (representative ranges):** ~60–75% of questions answered with cited, validated sources; zero authorized-leak incidents in the modeled design; median answer latency in the low single-digit seconds. Figures are illustrative.

## Observed Failure Modes
- **Permission leakage via summarization:** a restricted document influences an answer through cached embeddings or shared summaries; prevented by filtering before embedding into context and per-user cache scoping.
- **Stale-source confidence:** the assistant cites an outdated policy as current; mitigated by freshness stamps and source-of-truth ranking.
- **Over-compression:** aggressive context compression drops the very passage that contained the answer.
- **Conflicting-source ambiguity:** wiki and official policy disagree and the assistant picks the wrong one without the hierarchy.
- **Entitlement drift:** cached entitlements lag behind access revocations.

### Lessons Learned
- Enforce permissions at retrieval, never at generation — filtering after the model has seen content is already a breach.
- Validation must consult a *ranked* source hierarchy; "grounded in something" is not the same as "grounded in the authority."
- Stamp every source with freshness and surface it; users trust answers more when staleness is explicit.
- Re-resolve entitlements at query time and scope all caches per principal.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Cited-answer rate | > 90% | Answers with valid, authorized citations |
| Permission-leak incidents | 0 | Restricted content surfaced to unentitled user |
| Validation pass rate | > 92% | Claims confirmed against source hierarchy |
| Answer latency (p95) | < 5 s | End-to-end including validation |
| Source freshness coverage | > 95% | Cited sources carry freshness metadata |
| Self-service deflection | 40–60% | Tickets avoided vs. baseline |

## Cost Metrics
Cost drivers are embedding and re-embedding of the corpus, per-query hybrid retrieval, LLM tokens for generation and validation (validation roughly doubles generation tokens), and compression compute. Context compression is itself a cost-control lever, trading a small summarization cost for large savings on the main generation prompt. Incremental re-indexing and per-user cache reuse keep steady-state cost bounded; the corpus indexing cost is mostly one-time plus delta updates.

## Scaling Characteristics
Queries are independent and the orchestrator scales horizontally. The shared bottlenecks are the vector index, the entitlement service (queried on every request), and the validation stage. Entitlement lookups must be fast and consistent, favoring a cached-with-short-TTL design backstopped by query-time re-checks for sensitive corpora. Knowledge memory (HRN-005) is the principal stateful component and is partitioned by source system and security domain.

## Related Content
- Patterns: PAT-014 Context Compression, PAT-013 Long-Term Memory.
- Harness: HRN-005 Memory.
- Governance: GOV-008 Knowledge Validation, GOV-005 Agent Governance Controls Checklist.
- Related architecture: ARCH-001 Customer Service Agent (shares the RAG foundation, external vs. internal audience).

## References
- Internal pattern library: PAT-013, PAT-014.
- Harness: HRN-005 Memory.
- Governance: GOV-005, GOV-008.
- Industry practice on permission-aware enterprise RAG (industry observation).

## FAQs
**Q:** Can the assistant reveal a document I'm not allowed to see?
**A:** No. Retrieval is filtered by your entitlements before any content reaches the model, so unauthorized documents are never retrieved or cited.

**Q:** How does it handle conflicting sources?
**A:** A source-of-truth hierarchy ranks authorities (official policy over wiki over forum); validation resolves conflicts toward the highest-ranked, freshest source.

**Q:** Why compress context — doesn't that lose information?
**A:** Compression fits more relevant evidence into the budget; it is tuned to preserve answer-bearing passages, and over-compression is a tracked failure mode.
