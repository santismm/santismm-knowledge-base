---
id: GOV-003
title: ISO/IEC 42001 Implementation Guide
domain: Governance
category: Standard
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A practical guide to implementing an AI management system (AIMS) under ISO/IEC 42001—its PDCA structure, Annex A control themes, and the path to certification—for enterprises operating agentic AI.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - GOV-006
tags:
  - governance
  - standard
  - iso-42001
  - aims
  - certification
---

# ISO/IEC 42001 Implementation Guide

## Executive Summary
ISO/IEC 42001:2023 is the first international management-system standard for artificial intelligence. It specifies how to establish, implement, maintain, and continually improve an **AI management system (AIMS)**—the organizational machinery that keeps AI development and use responsible and controlled. Like ISO 27001 for security, it is built on the **PDCA** (Plan–Do–Check–Act) cycle and is **certifiable** by accredited bodies. This guide explains the standard's structure, its Annex A control themes, and a realistic certification path. It is for governance leads, ISMS/AIMS managers, and engineers who must turn the standard into running controls. It pairs with GOV-001 (operating model) and GOV-006 (audit).

## Key Concepts
- **AIMS:** the set of policies, processes, roles, and controls by which an organization governs its AI activities.
- **PDCA:** the continual-improvement cycle (Plan, Do, Check, Act) common to ISO management-system standards.
- **Annex A:** the standard's reference list of AI-specific controls/objectives an organization selects from.
- **Statement of Applicability (SoA):** the document recording which Annex A controls apply and why.
- **Stage 1 / Stage 2 audit:** the two-stage external certification audit (readiness review, then conformity audit).

## Definition
ISO/IEC 42001 is a requirements standard for an AI management system: a process-based framework that an organization can implement and have certified, demonstrating that it systematically governs the risks and impacts of its AI across the lifecycle.

## Detailed Explanation
**Structure (Harmonized Structure / Clauses 4–10).** Like other ISO management-system standards, 42001 follows the common high-level structure:
- **Clause 4 — Context:** understand internal/external issues, interested parties, and define the AIMS scope.
- **Clause 5 — Leadership:** top-management commitment, an AI policy, and assigned roles and responsibilities.
- **Clause 6 — Planning:** AI risk assessment and risk treatment, **AI system impact assessment**, and objectives.
- **Clause 7 — Support:** resources, competence, awareness, communication, documented information.
- **Clause 8 — Operation:** operational planning and control; execute risk treatment and impact assessments.
- **Clause 9 — Performance evaluation:** monitoring, measurement, internal audit, management review.
- **Clause 10 — Improvement:** nonconformity, corrective action, and continual improvement.

**PDCA mapping.** Plan = Clauses 4–6; Do = Clauses 7–8; Check = Clause 9; Act = Clause 10. The cycle repeats so the AIMS improves over time.

**Annex A control themes.** Annex A provides a catalogue of AI-specific controls grouped by objective. The themes typically include: AI policy and governance; internal organization and roles; resources for AI systems (data, tooling, compute, human); assessing AI system impacts (on individuals, groups, and society); AI system lifecycle management (responsible design and development); data management and data quality; information for interested parties (transparency to users and affected parties); use of AI systems (responsible deployment and operation); and third-party and supplier relationships. Organizations select applicable controls and record the choice in the **Statement of Applicability**. Annex B/C give implementation guidance and risk references.

**Agentic AI fit.** For agentic systems, the most load-bearing themes are lifecycle management (eval gates before release), impact assessment (autonomy over consequential actions), data management (what the agent reads/writes), and third-party relationships (foundation-model and tool vendors).

**Certification path.**
1. *Gap analysis* against Clauses 4–10 and Annex A.
2. *Build the AIMS:* scope, policy, risk and impact assessment methodology, SoA, procedures, records.
3. *Operate it* long enough to generate evidence (typically a few months).
4. *Internal audit* and *management review* (mandatory before external audit).
5. *Stage 1 audit:* documentation/readiness review by the certification body.
6. *Stage 2 audit:* on-site/remote conformity audit against the AIMS in operation.
7. *Certification decision,* then *surveillance audits* annually and recertification on a multi-year cycle.

## Controls Checklist
- [ ] Define and document the AIMS scope and boundaries.
- [ ] Publish an AI policy approved by top management.
- [ ] Assign AIMS roles, responsibilities, and authorities.
- [ ] Establish an AI risk assessment and risk treatment methodology.
- [ ] Conduct AI system impact assessments for in-scope systems.
- [ ] Produce a Statement of Applicability covering all Annex A controls (applicable or justified-excluded).
- [ ] Stand up data management, lifecycle, and transparency controls per selected Annex A themes.
- [ ] Manage third-party/supplier AI relationships under contract and review.
- [ ] Run internal audits and a management review on a defined cadence.
- [ ] Operate corrective-action and continual-improvement processes.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| ISO/IEC 42001 | Clauses 4–10 + Annex A | Entire document |
| EU AI Act | High-risk risk-management and quality-management expectations | An AIMS provides strong evidence of organizational controls; see GOV-002 |
| NIST AI RMF | GOVERN and MANAGE functions | AIMS leadership/planning ≈ GOVERN; performance evaluation ≈ MANAGE; see GOV-004 |

## Observed Failure Modes
- **SoA theater:** every Annex A control marked "applicable" with no real implementation behind it.
- **Scope gaming:** drawing the AIMS scope to exclude the riskiest systems.
- **No evidence:** controls "exist" but produce no records, so audits fail at Stage 2.
- **One-and-done:** PDCA stops after certification; the AIMS stagnates.
- **Impact assessments skipped** for agents whose autonomy is the main risk.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Annex A coverage | 100% of controls addressed in SoA | Applicable or justified exclusion |
| Internal audit completion | 100% of scope per cycle | Pre-certification requirement |
| Nonconformity closure | Major NCs closed before certification; others on plan | |
| Impact assessments | 100% of in-scope systems assessed | Refreshed on material change |
| Surveillance pass rate | Pass with no major NCs | Annual |

## Related Content
- GOV-001 Enterprise AI Governance Framework
- GOV-006 Audit Framework for Agentic Systems

## References
- ISO/IEC 42001:2023 — AI management system requirements.
- ISO/IEC 23894:2023 — AI risk management guidance (supporting).
- ISO/IEC 22989 — AI concepts and terminology (supporting).

## FAQs
**Q:** Do we need ISO 27001 first?
**A:** No, but the standards align well; an existing ISMS gives you most of the management-system machinery to extend into an AIMS.

**Q:** Is certification mandatory under the EU AI Act?
**A:** No. Certification is voluntary, but a certified AIMS is strong evidence toward the Act's organizational expectations.

**Q:** How long to certify?
**A:** Typically several months from gap analysis to Stage 2, driven by how long you must operate the AIMS to accumulate evidence.
