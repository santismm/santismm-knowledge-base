---
id: GOV-008
title: Knowledge Validation
domain: Governance
category: Control
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A governance control that verifies factual claims and their sources against trusted ground truth before an agent acts on or emits them, gating unverifiable claims out of the agent's outputs and actions.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - HRN-007
  - PAT-008
  - ARCH-002
tags:
  - governance
  - knowledge-validation
  - grounding
  - verification
---

# Knowledge Validation

## Executive Summary
Knowledge Validation is the control that checks the facts an agent is about to use or state are actually true and traceable to a trusted source — before the agent acts on them or emits them. It is the firewall between a model's confident generation and reality, gating out hallucinated, stale, or unsourced claims. This control applies wherever an agent's outputs are consumed as fact or drive consequential actions. It is operationalized in evaluation (HRN-007) and through the Evaluator–Optimizer pattern (PAT-008), and its policy basis sits under the enterprise governance framework (GOV-001).

## Key Concepts
- **Claim:** An atomic factual assertion the agent intends to use or emit.
- **Ground truth / source of record:** The trusted system or corpus a claim is checked against.
- **Provenance:** The traceable link from a claim to the source that supports it.
- **Verification:** The act of confirming a claim against ground truth.
- **Grounding:** Constraining generation to retrieved, citable evidence.
- **Quarantine:** Withholding or flagging claims that fail validation.

## Definition
Knowledge Validation is a governance control under which factual claims an agent intends to act on or emit are verified against a trusted source of record — establishing provenance — before release, with unverifiable claims withheld, flagged, or corrected.

## Detailed Explanation
**Why the control exists.** Language models generate fluent assertions with no inherent tie to truth; they hallucinate, repeat stale facts, and conflate sources. When their output is consumed as fact — or drives an action — an unverified claim is a liability. This control inserts a checkpoint that demands *provenance*: every consequential claim must trace to a trusted source.

**How it operates.** Output is decomposed into *atomic claims*. Each is *verified* against a *source of record* — a database, document store, or authoritative API — typically via retrieval. Supported claims pass with *provenance* attached. Stale or conflicting claims are *refreshed or corrected*. Unsupported claims are *quarantined*: withheld, flagged, or escalated. This is distinct from quality scoring: the Evaluator–Optimizer pattern (PAT-008) scores and improves output quality, whereas this control specifically checks factual *correctness against an external source*. In practice the control is wired into the evaluation layer (HRN-007), which supplies the graders and ground-truth sets, and the PAT-008 loop, which gates and revises until claims are supported.

**Scope and applicability.** The control is mandatory for fact-bearing outputs and high-stakes actions — knowledge assistants, RAG outputs, agents that cite figures or policy, and any action gated on a fact being true. It is overhead for creative, non-factual, or low-stakes tasks and should not be imposed there.

**Trade-offs.** Validation adds latency and retrieval cost, and is only as good as its source of record — a wrong or stale source validates wrong facts. Atomic claim extraction is imperfect; over-decomposition is expensive, under-decomposition lets compound claims slip through half-true. Strict quarantine improves trust but can over-suppress legitimate output if the source is incomplete. The control owner must keep the source of record fresh and curate which sources count as authoritative.

## Controls Checklist
- [ ] **Source verification:** every consequential factual claim is checked against a curated, authoritative source of record before release.
- [ ] **Citation / grounding checks:** each released claim carries a citation that actually supports that specific claim, not merely the topic.
- [ ] **Confidence thresholds:** validation confidence thresholds are defined per use case, and claims below threshold are not released as fact.
- [ ] **Human review on low confidence:** claims that fail validation or fall below the confidence threshold are routed to human review rather than silently emitted.
- [ ] **Provenance logging:** the claim, the source consulted, the validation outcome, and the attached citation are logged for every fact-bearing output for audit.
- [ ] **Source freshness:** the authoritative source set is freshness-stamped and curated so stale or untrusted sources do not validate wrong facts.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| EU AI Act | Art. 15 Accuracy, robustness and cybersecurity | Verifying factual correctness and grounding before output supports the accuracy and robustness obligations for high-risk systems. |
| ISO/IEC 42001 | AIMS operational controls (Annex A) — data quality, performance and information for interested parties | Provenance and source-of-record curation provide auditable controls over information accuracy and traceability. |
| NIST AI RMF | MEASURE 2.x — validity, reliability and grounding of AI outputs | Grounding, hallucination and citation-coverage metrics give the MEASURE function quantifiable evidence of output validity. |

## Observed Failure Modes
- **Stale source:** The source of record itself was out of date, so wrong facts validated as correct.
- **Claim extraction miss:** A compound or implicit claim was not isolated, so it bypassed verification.
- **Over-suppression:** An incomplete source caused valid claims to be quarantined, frustrating users.
- **Provenance theatre:** A citation was attached that did not actually support the specific claim.
- **Source spoofing:** An untrusted retrieved document was treated as authoritative ground truth.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Grounding rate | > 95% | Share of factual claims released with a verified source backing them. |
| Hallucination rate | < 2% | Share of unsupported claims that reach output despite the control. |
| Citation coverage | 100% | Released factual claims that carry a traceable citation. |

## Related Content
- **GOV-001 Enterprise AI Governance Framework** — the policy defining authoritative sources and provenance requirements.
- **HRN-007 Evaluation** — the harness layer supplying graders and ground-truth sets that operationalize this control.
- **PAT-008 Evaluator–Optimizer** — the pattern that gates and revises output quality; this control supplies the factual-correctness check it enforces.
- **ARCH-002 Enterprise Knowledge Assistant** — the reference architecture where this control validates answers against the source-of-truth hierarchy.

## References
- Internal governance catalogue, Santismm Knowledge Platform.
- Industry practice on retrieval-grounded generation, fact-checking, and provenance (industry observation).
- EU AI Act (Regulation (EU) 2024/1689), ISO/IEC 42001, and NIST AI Risk Management Framework.

## FAQs
**Q:** How is this different from the Evaluator–Optimizer pattern?
**A:** PAT-008 Evaluator–Optimizer scores and iteratively improves output quality. Knowledge Validation is the governance control that specifically verifies factual claims against an *external trusted source* and attaches provenance; it is enforced through the PAT-008 loop and the HRN-007 evaluation layer.

**Q:** What if the source of record is itself wrong?
**A:** Then validation will confirm wrong facts. The control is only as trustworthy as its source, so keeping the source fresh and curating authoritative sources is part of the control itself.

**Q:** Doesn't validating every claim add too much latency?
**A:** Validate only consequential factual claims, cache repeated verifications, and curate a tight authoritative source set. For high-stakes, fact-bearing outputs the latency is the cost of trustworthiness.
