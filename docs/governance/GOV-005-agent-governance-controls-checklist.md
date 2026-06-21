---
id: GOV-005
title: Agent Governance Controls Checklist
domain: Governance
category: Control
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A concrete, exhaustive controls checklist for deploying enterprise agents—covering identity, least privilege, approvals, logging, evaluation gates, human oversight, data handling, and incident response—with risk-tier guidance.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - PAT-011
  - HRN-011
tags:
  - governance
  - control
  - checklist
  - least-privilege
  - incident-response
---

# Agent Governance Controls Checklist

## Executive Summary
This is the concrete, implementable controls checklist that an enterprise applies before and during the operation of an agentic AI system. It expands the eight control families defined in GOV-001 into actionable items an engineering and governance team can verify line by line. The checklist is **tier-aware**: minimal-risk agents satisfy the baseline items; high-risk agents satisfy everything. It is for system owners, platform/MLOps engineers, security teams, and auditors using GOV-006. Where a control depends on runtime enforcement, it points to harness security (HRN-011) and the human-approval-gate pattern (PAT-011).

## Key Concepts
- **Agent identity:** a distinct, attributable machine identity per agent (not a shared human credential).
- **Least privilege:** the agent holds only the minimum tools, scopes, and data access needed for its task.
- **Tool scoping:** explicit allow-listing and parameter constraints on every callable tool.
- **Eval gate:** a pass/fail evaluation that blocks promotion to production.
- **Kill switch:** a tested mechanism to halt an agent immediately.

## Definition
A control is a specific, verifiable safeguard that reduces an identified risk to within appetite. This document is the canonical control set for enterprise agents, organized by the eight families: identity & access, least privilege & tool scoping, approvals, logging & traceability, evaluation gates, human oversight, data handling, and incident response.

## Detailed Explanation
Each family below states the intent and the controls. Controls marked **(baseline)** apply to every agent; the remainder are required for limited- and high-risk tiers per GOV-001. Apply controls as gates: an item that is not met blocks deployment or triggers a documented, time-bound exception approved by the system owner.

**1. Identity & access.** Every agent runs under its own attributable identity with short-lived credentials; no shared or human-borrowed secrets. Access is reviewed on a cadence and revoked at retirement.

**2. Least privilege & tool scoping.** Tools are explicitly allow-listed; destructive or high-impact tools require additional scoping and approval. Parameters are constrained (e.g., spend caps, row limits). Network and data egress are restricted.

**3. Approvals & human-in-the-loop.** Consequential actions route through PAT-011 human approval gates; approval thresholds are defined per action class and tier. Approval chains escalate for higher-impact actions.

**4. Logging & traceability.** Every prompt, tool call, parameter, result, and decision is logged with the agent identity, timestamp, and correlation/trace ID, in tamper-evident, retained storage sufficient for audit (GOV-006).

**5. Evaluation gates.** No agent reaches production without passing pre-deployment evals (task success, safety, refusal/robustness, adversarial/red-team) at the threshold for its tier; gates re-run on material change.

**6. Human oversight & escalation.** Competent humans can understand, override, and stop the agent; escalation thresholds and a tested kill switch exist (see GOV-007).

**7. Data handling & privacy.** Data the agent reads/writes is classified; PII/sensitive data handling, minimization, retention, and residency rules are enforced; outputs are checked for leakage.

**8. Incident response.** A named on-call owner, severity scale, containment (including kill switch), forensics from logs, notification/reporting paths, and post-incident review are defined and rehearsed.

## Controls Checklist
**Identity & access**
- [ ] Each agent has a unique, attributable machine identity (baseline).
- [ ] Credentials are short-lived and rotated; no shared/human secrets (baseline).
- [ ] Access is least-privilege and reviewed on a defined cadence.
- [ ] Credentials and access are revoked on retirement.

**Least privilege & tool scoping**
- [ ] All tools are explicitly allow-listed; default-deny (baseline).
- [ ] High-impact/destructive tools carry extra scoping and approval.
- [ ] Tool parameters are bounded (spend caps, row/rate limits).
- [ ] Data egress and network access are restricted to what's needed.

**Approvals**
- [ ] Consequential action classes are defined with approval thresholds.
- [ ] Human approval (PAT-011) is enforced before consequential actions.
- [ ] Approval chains escalate by impact and tier.

**Logging & traceability**
- [ ] All prompts, tool calls, and results are logged with identity + trace ID (baseline).
- [ ] Logs are tamper-evident and retained per policy.
- [ ] Logs are sufficient to reconstruct any decision for audit.

**Evaluation gates**
- [ ] Pre-deployment evals (success, safety, robustness, red-team) pass at tier threshold.
- [ ] Eval gates re-run on prompt/tool/model change.
- [ ] Continuous post-deployment monitoring for drift and violations.

**Human oversight**
- [ ] A competent human can override and stop the agent (baseline).
- [ ] Escalation thresholds are defined (see GOV-007).
- [ ] A kill switch exists and has been tested.

**Data handling & privacy**
- [ ] Data accessed by the agent is classified (baseline).
- [ ] PII/sensitive handling, minimization, retention, and residency enforced.
- [ ] Output leakage checks are in place.

**Incident response**
- [ ] Named on-call owner and severity scale exist (baseline).
- [ ] Containment, forensics, and reporting paths are defined.
- [ ] Post-incident reviews are conducted and tracked.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| EU AI Act | Logging, human oversight, robustness, cybersecurity for high-risk | Families 3–8 |
| ISO/IEC 42001 | Annex A lifecycle, data, and operation controls | All families |
| NIST AI RMF | MANAGE (treatment, incident), MEASURE (eval), GOVERN (access) | All families |

## Observed Failure Modes
- **Shared credentials:** an agent using a human's token, breaking attribution.
- **Over-broad tools:** an agent granted a wildcard API scope "to save time."
- **Approval fatigue:** so many approvals that humans rubber-stamp them.
- **Unlogged tool calls:** gaps that make incident reconstruction impossible.
- **Untested kill switch:** a stop button that fails when first used in anger.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Control coverage | 100% of required controls per tier | Gate to deploy |
| Unique-identity rate | 100% of agents | No shared creds |
| Tool allow-list coverage | 100% of callable tools scoped | Default-deny |
| Log completeness | 100% of tool calls logged | Audit-ready |
| Kill-switch test cadence | Tested per release/quarter | Verified working |

## Related Content
- GOV-001 Enterprise AI Governance Framework
- PAT-011 Human Approval Gate
- HRN-011 Security

## References
- NIST AI RMF (AI 100-1); ISO/IEC 42001:2023 Annex A; EU AI Act high-risk obligations.
- OWASP guidance on LLM and agentic application risks.

## FAQs
**Q:** Do minimal-risk agents really need all of this?
**A:** No. They satisfy the baseline-marked items; the full set applies as risk tier rises.

**Q:** How do exceptions work?
**A:** An unmet control requires a documented, time-bound exception approved by the system owner, with a remediation date.

**Q:** Where is runtime enforcement?
**A:** In the harness—see HRN-011 for security enforcement and PAT-011 for approval gating.
