---
id: GOV-002
title: EU AI Act — Practitioner's Guide
domain: Governance
category: Regulation
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A practitioner's guide to the EU AI Act—risk classification, obligations for high-risk and general-purpose AI, what enterprises must actually do, and the phased application timeline—framed as professional interpretation, not legal advice.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - GOV-005
tags:
  - governance
  - regulation
  - eu-ai-act
  - gpai
  - high-risk
---

# EU AI Act — Practitioner's Guide

## Executive Summary
The EU AI Act (Regulation (EU) 2024/1689) is the first comprehensive, horizontal AI law. It regulates AI by **risk tier** and imposes the heaviest obligations on high-risk systems and on providers of general-purpose AI (GPAI) models. This guide translates the Act into actions enterprises can take—how to classify a system, what high-risk and GPAI obligations require in practice, and the phased timeline. It targets product owners, compliance teams, and engineers shipping agentic AI into or from the EU. It is deliberately practical and complements GOV-001 (operating model) and GOV-005 (controls).

> **Not legal advice.** This document is a professional interpretation of the EU AI Act for planning purposes. It is not legal advice and does not create an attorney–client relationship. Article-level obligations and dates can be amended or clarified by delegated acts, standards, and guidance. Validate any compliance decision with qualified legal counsel.

## Key Concepts
- **Provider:** the entity that develops an AI system/model and places it on the market or puts it into service under its own name.
- **Deployer:** the entity using an AI system under its authority (most enterprises are deployers).
- **GPAI model:** a general-purpose AI model with broad capability, integrated into many downstream systems.
- **Systemic risk:** an elevated GPAI category triggering extra obligations when a model's capability/compute crosses defined thresholds.
- **Conformity assessment:** the process by which a high-risk system is shown to meet requirements before market placement.

## Definition
The EU AI Act is a risk-based regulation that classifies AI uses into **unacceptable** (prohibited), **high-risk** (permitted with strict obligations), **limited-risk** (transparency obligations), and **minimal-risk** (largely unregulated), and adds a parallel regime for **general-purpose AI models**. Obligations differ by actor role (provider vs deployer) and by tier.

## Detailed Explanation
**Risk classification.** Start by asking what the system does and who it affects.
- *Unacceptable risk* (prohibited): practices such as social scoring by public authorities, certain manipulative or exploitative techniques, untargeted scraping of facial images to build recognition databases, and certain biometric categorization and real-time remote biometric identification in public spaces (with narrow law-enforcement exceptions).
- *High risk*: systems used as safety components of regulated products, and systems in listed areas (e.g., biometrics, critical infrastructure, education, employment, access to essential public/private services, law enforcement, migration, justice). High-risk triggers the full obligation set.
- *Limited risk*: systems that interact with people, generate synthetic media, or detect emotion carry **transparency** duties (e.g., users must know they are dealing with AI; AI-generated content must be marked/disclosed).
- *Minimal risk*: everything else—voluntary codes of conduct only.

**High-risk obligations (provider).** Establish a risk-management system across the lifecycle; ensure data governance and representative datasets; produce technical documentation and keep automatic logs; design for transparency and human oversight; ensure appropriate accuracy, robustness, and cybersecurity; run a conformity assessment; register the system; and maintain post-market monitoring. A quality-management system underpins all of this.

**High-risk obligations (deployer).** Use the system per instructions; assign competent human oversight; monitor operation and report serious incidents; keep logs; inform affected persons where required; and, for certain public-sector and essential-service uses, perform a **fundamental rights impact assessment**.

**GPAI obligations.** All GPAI providers must maintain technical documentation, provide information to downstream integrators, put in place a **copyright policy**, and publish a sufficiently detailed **summary of training content**. GPAI models with **systemic risk** additionally must perform model evaluations and adversarial testing, assess and mitigate systemic risks, track and report serious incidents, and ensure adequate cybersecurity. Codes of practice are a primary route to demonstrate compliance.

**Agentic AI note.** An autonomous agent that takes consequential actions (e.g., in hiring, credit, or essential services) is likely to fall into high-risk; its tool autonomy raises both the human-oversight and logging bars. Map agent tools to the affected domain early.

**Timeline (phased application).** The Act entered into force in 2024 and applies in stages:
- **~6 months in (early 2025):** prohibitions on unacceptable-risk practices and AI-literacy duties begin.
- **~12 months in (mid-2025):** GPAI obligations and governance bodies begin to apply.
- **~24 months in (2026):** the bulk of obligations, including most high-risk rules, apply.
- **~36 months in (2027):** high-risk obligations for AI as a safety component of regulated products apply.

(Exact dates derive from the entry-into-force date; confirm against the official text and any amendments.)

## Controls Checklist
- [ ] Determine your role for each system: provider, deployer, or both.
- [ ] Classify each system into a risk tier and record the rationale.
- [ ] Block all prohibited uses at intake; document the screening.
- [ ] For high-risk systems, stand up a lifecycle risk-management and quality-management system.
- [ ] Ensure data governance, technical documentation, and automatic logging are in place.
- [ ] Implement transparency disclosures (AI interaction; marked AI-generated content).
- [ ] Assign trained human oversight to every high-risk deployment.
- [ ] For listed public-interest deployments, complete a fundamental rights impact assessment.
- [ ] If you provide GPAI, maintain documentation, a copyright policy, and a training-data summary; add evaluations/red-teaming if systemic-risk.
- [ ] Define and test serious-incident reporting paths.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| EU AI Act | Risk tiers; high-risk + GPAI obligations; transparency | Entire document |
| ISO/IEC 42001 | AI management system as evidence of organizational controls | An AIMS supports QMS/risk-management expectations; see GOV-003 |
| NIST AI RMF | MAP (context/classification), MEASURE (evaluation), MANAGE (incident/monitoring) | Supports Act's risk-management and post-market duties; see GOV-004 |

## Observed Failure Modes
- **Role confusion:** treating yourself as a mere deployer when fine-tuning makes you a provider.
- **Under-classification:** labeling a consequential agent "limited risk" to avoid obligations.
- **Documentation debt:** building first, with no technical documentation or logs to evidence conformity.
- **Token oversight:** a human nominally "in the loop" who cannot actually understand or override the agent.
- **GPAI blind spot:** integrating a foundation model without obtaining the provider's required downstream information.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Classification coverage | 100% of EU-facing systems classified | Recorded rationale |
| Prohibited-use screening | 100% at intake | Hard block |
| High-risk documentation completeness | 100% before placement | Technical docs + logs |
| Oversight assignment | 100% of high-risk deployments | Competent, trained |
| Incident reporting SLA | Within regulatory deadlines | Track time-to-report |

## Related Content
- GOV-001 Enterprise AI Governance Framework
- GOV-005 Agent Governance Controls Checklist

## References
- Regulation (EU) 2024/1689 — Artificial Intelligence Act (Official Journal of the EU).
- European Commission guidance and codes of practice for GPAI (as published).
- European AI Office materials on implementation and timelines.

## FAQs
**Q:** We only use a vendor's model—does the Act apply to us?
**A:** Likely yes, as a deployer, and possibly as a provider if you fine-tune or place the system under your own name. Classify by use, not just by who trained the model.

**Q:** Does the Act apply outside the EU?
**A:** It can. Providers and deployers placing systems on the EU market or whose output is used in the EU may be in scope regardless of where they are established.

**Q:** Is an internal-only agent exempt?
**A:** Not automatically. Scope depends on the use and the affected persons, not on whether the system is customer-facing.
