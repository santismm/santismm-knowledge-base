---
id: GOV-004
title: NIST AI RMF Mapping
domain: Governance
category: Standard
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: Maps the four NIST AI RMF functions—GOVERN, MAP, MEASURE, MANAGE—to concrete agent controls, showing how a voluntary risk-management framework operationalizes trustworthy agentic AI in the enterprise.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - GOV-005
tags:
  - governance
  - standard
  - nist-ai-rmf
  - trustworthy-ai
  - risk-management
---

# NIST AI RMF Mapping

## Executive Summary
The NIST AI Risk Management Framework (AI RMF 1.0) is a voluntary, non-regulatory framework for managing the risks of AI and improving its trustworthiness. It is organized around four **functions**—**GOVERN, MAP, MEASURE, MANAGE**—each broken into categories and subcategories. This document maps those functions to the concrete controls an enterprise needs to run **agentic** AI safely, so teams can use the RMF as the connective tissue between principles (GOV-001) and the deployment checklist (GOV-005). It is for risk managers, ML engineers, and governance leads who want a structured, outcome-oriented way to reason about agent risk.

## Key Concepts
- **Trustworthy AI characteristics:** valid & reliable, safe, secure & resilient, accountable & transparent, explainable & interpretable, privacy-enhanced, and fair (with harmful bias managed).
- **Function:** one of the four top-level activities (GOVERN, MAP, MEASURE, MANAGE).
- **Profile:** a selection/prioritization of RMF outcomes tailored to a use case or sector.
- **AI RMF Playbook:** companion guidance suggesting actions for each subcategory.
- **GOVERN as cross-cutting:** GOVERN underpins the other three functions rather than running in sequence.

## Definition
The NIST AI RMF is a flexible, rights-preserving, outcome-based framework that helps organizations identify, measure, and manage AI risks throughout the lifecycle by cultivating a governance culture (GOVERN) and iterating through context-setting (MAP), assessment (MEASURE), and treatment (MANAGE).

## Detailed Explanation
**GOVERN.** Cultivates a culture of risk management: policies and accountability structures, legal/regulatory mapping, workforce diversity and competence, and management of third-party and supply-chain AI risk. For agents, GOVERN is where you set the operating model, name accountable owners, and define risk appetite.

**MAP.** Establishes context: who the actors are, intended purpose and setting, benefits and potential harms, and the AI system's capabilities and limits. For agents, MAP is where you enumerate the tools the agent can call, the actions it can take, the data it can touch, and the populations it can affect—the foundation for tiering.

**MEASURE.** Uses quantitative and qualitative methods to analyze, assess, and track risk: selecting metrics, evaluating for the trustworthiness characteristics, testing (including red-teaming), and tracking over time. For agents, MEASURE is the evaluation harness—pre-deployment eval gates and continuous monitoring of task success, safety violations, and drift.

**MANAGE.** Prioritizes and acts on risks: allocating resources to treatment, planning responses, monitoring, and managing third-party and residual risk. For agents, MANAGE is approvals/human-in-the-loop, incident response, kill switches, and post-deployment monitoring.

**Mapping to agent controls.**

| RMF Function | Representative outcome | Agent control (this corpus) |
|--------------|------------------------|------------------------------|
| GOVERN | Accountability and policies in place | Named system owner; AI Governance Committee (GOV-001) |
| GOVERN | Third-party/supply-chain risk managed | Foundation-model & tool-vendor due diligence (GOV-005) |
| MAP | Intended purpose and context documented | Risk tiering; tool & data inventory (GOV-001, GOV-005) |
| MAP | Capabilities, limitations, and impacts mapped | Least-privilege tool scoping; impact assessment |
| MEASURE | Trustworthiness evaluated and tracked | Eval gates; red-team; drift monitoring (HRN-007, GOV-005) |
| MEASURE | Mechanisms for tracking identified risks | Logging & traceability; KPI dashboards |
| MANAGE | Risks prioritized and treated | Human approval; escalation thresholds (PAT-001, GOV-007) |
| MANAGE | Incidents and residual risk handled | Incident response; kill switch (GOV-005, GOV-006) |

**How to use it.** Build a **profile** for each agent class (e.g., customer-service agent, internal AI workforce) that selects the RMF subcategories that matter most and prioritizes them by risk tier from GOV-001. The RMF is non-certifiable; pair it with ISO/IEC 42001 (GOV-003) when you need certifiable evidence.

## Controls Checklist
- [ ] GOVERN: accountable owner, policy, and risk appetite defined for each agent class.
- [ ] GOVERN: third-party/foundation-model and tool-vendor risk assessed.
- [ ] MAP: intended purpose, context, and affected populations documented.
- [ ] MAP: complete inventory of agent tools, actions, and data access.
- [ ] MEASURE: trustworthiness metrics selected and baselined.
- [ ] MEASURE: pre-deployment evaluation and adversarial testing performed.
- [ ] MEASURE: continuous monitoring for drift and safety violations.
- [ ] MANAGE: response, escalation, and incident plans defined and tested.
- [ ] MANAGE: residual and third-party risk tracked and reviewed.
- [ ] A per-agent-class RMF profile is documented and prioritized by risk tier.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| NIST AI RMF | GOVERN, MAP, MEASURE, MANAGE | Entire document |
| EU AI Act | Risk management and post-market monitoring | MEASURE/MANAGE support Act duties; see GOV-002 |
| ISO/IEC 42001 | Planning, operation, performance evaluation | RMF functions align with AIMS clauses; see GOV-003 |

## Observed Failure Modes
- **GOVERN skipped:** teams jump to MEASURE (eval) without owners or policy, so findings have no home.
- **MAP gaps:** an agent gains a new tool that was never mapped, expanding risk silently.
- **MEASURE without action:** metrics tracked but never feed MANAGE decisions.
- **Sequential thinking:** treating the functions as a one-way waterfall instead of an iterative, GOVERN-anchored loop.
- **No profile:** applying every subcategory uniformly, overwhelming low-risk use cases.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Function coverage | All four functions addressed per agent class | Profile-based |
| Tool-inventory accuracy | 100% of live tools mapped (MAP) | Detects scope creep |
| Eval-gate pass rate | Defined threshold before release (MEASURE) | See HRN-007 |
| Measure-to-manage linkage | 100% of flagged risks have a treatment (MANAGE) | |
| Profile completeness | 1 documented profile per agent class | |

## Related Content
- GOV-001 Enterprise AI Governance Framework
- GOV-005 Agent Governance Controls Checklist

## References
- NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1.
- NIST AI RMF Playbook and Generative AI Profile (NIST AI 600-1).
- NIST Trustworthy & Responsible AI resources.

## FAQs
**Q:** Is the NIST AI RMF mandatory?
**A:** No—it is voluntary and non-regulatory. It is widely used as a structuring framework and complements binding regimes like the EU AI Act.

**Q:** Can it replace ISO/IEC 42001?
**A:** No. The RMF is not certifiable; use it to structure risk thinking and pair it with an ISO 42001 AIMS when you need certifiable assurance.

**Q:** Where do agent eval gates fit?
**A:** Under MEASURE, with monitoring spanning MEASURE and MANAGE; see HRN-007 and GOV-005.
