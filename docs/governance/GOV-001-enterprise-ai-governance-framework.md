---
id: GOV-001
title: Enterprise AI Governance Framework
domain: Governance
category: Framework
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An umbrella operating model for governing agentic AI in the enterprise—principles, RACI roles, lifecycle stages, risk tiers, and control families—aligned to the EU AI Act, ISO/IEC 42001, and the NIST AI RMF.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-002
  - GOV-003
  - GOV-004
  - GOV-005
  - HRN-008
tags:
  - governance
  - framework
  - operating-model
  - raci
  - risk-tiers
---

# Enterprise AI Governance Framework

## Executive Summary
This framework is the umbrella operating model for any enterprise deploying agentic AI systems—autonomous and semi-autonomous agents that plan, call tools, and act on the organization's behalf. It defines the governing principles, the accountability structure (RACI), the AI lifecycle it must cover, the risk-tiering scheme that calibrates control intensity, and the control families that every agent must satisfy before and during production. It is intended for boards, AI governance committees, risk and compliance officers, and the engineering leaders who build the harness around the model. It harmonizes external obligations (EU AI Act, ISO/IEC 42001, NIST AI RMF) into one internal operating model so teams comply once and reuse everywhere.

## Key Concepts
- **Agentic AI:** a system that autonomously plans and executes multi-step actions via tools, as opposed to a single-shot model call.
- **Governance operating model:** the standing structure of principles, roles, processes, and controls that keeps AI use lawful, safe, and aligned with strategy.
- **Risk tier:** a classification that determines how much control and oversight an AI use case requires.
- **Control family:** a grouped set of controls addressing one risk domain (e.g., identity, oversight, logging).
- **RACI:** Responsible, Accountable, Consulted, Informed—an accountability map for each governance activity.

## Definition
Enterprise AI governance is the system of leadership, structures, and processes by which an organization directs and controls its development, procurement, and operation of AI so that AI use stays lawful, ethical, safe, effective, and aligned with the organization's risk appetite—with a named accountable owner for every system in production.

## Architecture Diagram
```mermaid
flowchart TD
    Board[Board / Risk Committee] --> AIGC[AI Governance Committee]
    AIGC --> Policy[Principles & Policies]
    AIGC --> Risk[Risk Tiering]
    Policy --> Lifecycle
    Risk --> Lifecycle
    subgraph Lifecycle[AI Lifecycle]
      P1[Propose] --> P2[Design] --> P3[Build] --> P4[Evaluate] --> P5[Approve] --> P6[Operate] --> P7[Monitor] --> P8[Retire]
    end
    Lifecycle --> Controls[Control Families]
    Controls --> Audit[Audit & Assurance]
    Audit --> AIGC
```

## Detailed Explanation
**Principles.** The framework rests on seven principles: lawfulness, accountability, human oversight, transparency, fairness, safety/robustness, and privacy/security by design. Every downstream policy and control traces to at least one principle.

**Roles and RACI.** Governance is distributed across four layers. The table below shows the RACI for core activities.

| Activity | Board / Risk Committee | AI Governance Committee | Product / System Owner | Engineering & MLOps | Risk / Compliance / Audit |
|----------|------------------------|-------------------------|------------------------|---------------------|----------------------------|
| Set risk appetite & policy | A | R | C | I | C |
| Classify risk tier | I | A | R | C | C |
| Build & document system | I | I | A | R | C |
| Run evaluation gates | I | C | A | R | C |
| Approve for production | A | R | R | I | C |
| Operate & monitor | I | I | A | R | C |
| Incident response | A | R | R | R | C |
| Independent audit | I | C | I | I | A/R |

The **system owner** is the single accountable human for each agent—no system goes to production without one.

**Lifecycle.** Governance attaches to eight lifecycle stages: Propose, Design, Build, Evaluate, Approve, Operate, Monitor, Retire. Each stage has entry/exit gates proportional to the risk tier.

**Risk tiers.** The framework uses a four-tier scheme that mirrors the EU AI Act's structure (unacceptable / high / limited / minimal) while remaining usable internally. Unacceptable uses are prohibited outright. High-risk uses (those affecting safety, rights, access to services, or with broad autonomy over consequential actions) require the full control set, human oversight, and independent audit. Limited-risk uses carry transparency and logging obligations. Minimal-risk uses follow baseline hygiene only. The tier sets the depth of every control family.

**Control families.** Eight families operationalize the principles: (1) identity & access, (2) least privilege & tool scoping, (3) approvals & human-in-the-loop, (4) logging & traceability, (5) evaluation gates, (6) human oversight & escalation, (7) data handling & privacy, (8) incident response. GOV-005 is the concrete checklist; this framework owns the structure.

## Controls Checklist
- [ ] An AI Governance Committee exists with a published charter and decision rights.
- [ ] Every production agent has a single named accountable system owner.
- [ ] A risk-tiering procedure is documented and applied before any build begins.
- [ ] Each lifecycle stage has defined entry/exit gates scaled to risk tier.
- [ ] All eight control families are mapped to owners and to GOV-005 controls.
- [ ] A central inventory (register) of all AI systems and their tiers is maintained.
- [ ] Prohibited (unacceptable-risk) use cases are enumerated and blocked at intake.
- [ ] External obligations (EU AI Act, ISO 42001, NIST AI RMF) are mapped to internal controls once and reused.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| EU AI Act | Risk-based approach; risk-management and quality-management system obligations for high-risk AI | Risk tiers and lifecycle gates implement the Act's proportional, risk-based model |
| ISO/IEC 42001 | AI management system; leadership, planning, support, operation (PDCA) | The operating model and committee structure instantiate an AIMS |
| NIST AI RMF | GOVERN function (and links into MAP/MEASURE/MANAGE) | Principles, roles, and policies realize GOVERN; see GOV-004 |

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** industry_observation
>
> _Illustrative, representative scenario — not a verified single deployment. Synthesised from common patterns in enterprise AI governance programs._

- **Context:** A regulated enterprise standing up its first portfolio of production agents across customer service, operations, and internal knowledge.
- **Scenario:** Agents were being built by independent teams with no common intake, no risk tiering, and inconsistent oversight — creating regulatory exposure and duplicated control effort.
- **Technology:** A central AI register, a tier-based intake gate, the eight control families realised as GOV-005 controls, and lifecycle entry/exit gates wired into the delivery pipeline.
- **Load:** A growing portfolio of agentic use cases spanning multiple risk tiers and business units.
- **Results:** Representative outcomes show that a single risk-based operating model — comply once, reuse everywhere — concentrates heavyweight control on the minority of high-risk systems while letting low-risk use cases move fast, and that a named accountable owner per system is the control most strongly associated with incidents being caught and answered. The binding constraint is enforcement: a gate that can actually block a non-compliant deployment matters far more than the elegance of the policy.

## Observed Failure Modes
- **No accountable owner:** systems ship with diffuse ownership; when they fail, no one is answerable.
- **Governance as paperwork:** policies exist but no gate blocks a non-compliant deployment.
- **Uniform controls:** every system gets the same heavyweight process, so teams route around governance.
- **Shadow AI:** agents are built and deployed outside the register, invisible to risk.
- **Static tiering:** a use case's risk is set once and never re-evaluated as autonomy or scope grows.

### Lessons Learned
Make governance a gate, not a document: the single highest-leverage move is an intake and pre-production checkpoint that can actually stop a non-compliant agent, because un-enforced policy is routed around within a quarter. Tier ruthlessly so control intensity is proportional to risk — uniform heavyweight process is what drives teams into shadow AI. Assign one named accountable owner per system and treat re-tiering as a recurring event, since an agent's risk grows silently as its autonomy and tool scope expand. Finally, map external obligations to internal controls exactly once: harmonising the EU AI Act, ISO/IEC 42001, and the NIST AI RMF into one operating model is what makes "comply once, reuse everywhere" real rather than aspirational.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Control coverage | 100% of production agents map to all required control families | Tier-adjusted |
| Audit pass rate | >= 95% of audited systems pass on first review | See GOV-006 |
| Inventory completeness | 100% of production agents in the register | Detects shadow AI |
| Owner assignment | 100% of production agents have a named owner | Hard gate |
| Re-tiering cadence | Every system re-tiered at least annually or on material change | |

## Related Content
- GOV-002 EU AI Act — Practitioner's Guide
- GOV-003 ISO/IEC 42001 Implementation Guide
- GOV-004 NIST AI RMF Mapping
- GOV-005 Agent Governance Controls Checklist
- HRN-008 Governance within the Harness

## References
- Regulation (EU) 2024/1689 — Artificial Intelligence Act.
- ISO/IEC 42001:2023 — Information technology — Artificial intelligence — Management system.
- NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1.

## FAQs
**Q:** Is this framework legal advice?
**A:** No. It is a professional interpretation of good practice that maps to named regulations and standards. Consult qualified counsel for binding compliance decisions; see the disclaimer in GOV-002.

**Q:** How does this relate to harness governance?
**A:** This framework sets enterprise-wide policy; HRN-008 governs how those policies are enforced inside the agent harness at runtime.

**Q:** Who owns a model an agent calls but the enterprise did not train?
**A:** The system owner remains accountable for the use; procurement and third-party controls cover the vendor relationship.
