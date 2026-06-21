---
id: GOV-006
title: Audit Framework for Agentic Systems
domain: Governance
category: Audit
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A framework for auditing agentic AI systems—what evidence to collect, the trace and log requirements, sampling strategies, and attestations—so an independent reviewer can verify that an agent behaved within its governed bounds.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
related:
  - GOV-001
  - HRN-007
tags:
  - governance
  - audit
  - assurance
  - traceability
  - attestation
---

# Audit Framework for Agentic Systems

## Executive Summary
Auditing an agentic system is harder than auditing a static application: the agent makes non-deterministic decisions, calls tools, and acts over time. This framework defines how to audit such a system—what **evidence** an auditor needs, the **trace and log** requirements that make audit possible at all, how to **sample** from high-volume agent runs, and what **attestations** close the loop. It supports both internal assurance and external/regulatory audit, and it is the consumer of the logging controls in GOV-005 and the evaluation evidence in HRN-007. It is written for auditors, assurance teams, and the system owners who must make their agents auditable by design.

## Key Concepts
- **Auditability by design:** the agent emits enough structured evidence at runtime that its behavior can be reconstructed later.
- **Trace:** an end-to-end record of a single agent run (goal → steps → tool calls → outcome) tied by a correlation ID.
- **Attestation:** a signed statement by an accountable party that a control operated as described.
- **Sampling:** selecting a representative subset of runs for detailed review when full review is infeasible.
- **Evidence sufficiency:** whether collected records actually support the audit conclusions.

## Definition
An agent audit is an independent, evidence-based examination that determines whether an agentic system operated within its authorized scope, controls, and policies over a defined period, and whether the governance claims made about it are supported by reliable evidence.

## Detailed Explanation
**Audit objectives.** A typical engagement tests: (1) authorization—did the agent only use allow-listed tools and scopes; (2) oversight—did consequential actions get the required approvals; (3) safety—did evaluation gates pass and monitoring catch violations; (4) data—was sensitive data handled per policy; (5) accountability—is every action attributable to an identity and ultimately to an owner.

**Evidence requirements.** Auditors rely on: the system register entry and risk tier; the design and impact assessment; the Statement of Applicability / control mapping; pre-deployment eval reports (HRN-007); runtime traces and logs; approval records; incident records; and access-review records. Evidence must be **complete, attributable, time-stamped, and tamper-evident**.

**Trace & log requirements.** For each run, logs must capture: correlation/trace ID; agent identity and version (prompt, tools, model); the goal/input; each step and tool call with parameters; tool results; any human approval or override (who, when); the final outcome; and error/exception detail. Logs must be retained for the audit and regulatory window and protected against alteration.

**Sampling strategy.** Full review of millions of runs is impossible. Use a layered approach:
- *Risk-stratified sampling:* oversample high-impact action classes and high-risk tiers.
- *Statistical sampling:* a random sample sized for the assurance level to estimate control failure rates.
- *Exception/anomaly sampling:* review all runs that triggered alerts, overrides, denials, or incidents.
- *Targeted sampling:* follow specific high-value transactions end to end.

**Attestations.** The system owner attests that controls operated as described; control owners attest for their families; and the auditor issues findings with severity and remediation deadlines. Management attestation plus auditor opinion forms the assurance package.

**Continuous vs point-in-time.** Point-in-time audits verify a snapshot; continuous auditing uses automated checks over the live log stream (e.g., alert on any tool call outside the allow-list). Mature programs do both.

## Controls Checklist
- [ ] Every agent run produces a complete, correlated trace (see GOV-005).
- [ ] Logs are tamper-evident, time-stamped, and retained for the audit window.
- [ ] A control mapping / SoA links each control to evidence.
- [ ] Pre-deployment eval reports are retained and accessible (HRN-007).
- [ ] Approval and override records are captured with actor identity.
- [ ] A documented sampling methodology covers risk-stratified, random, and exception sampling.
- [ ] All alerts, denials, overrides, and incidents are reviewed (100% exception coverage).
- [ ] System owner and control owners provide signed attestations.
- [ ] Findings are tracked to closure with severity and deadlines.
- [ ] Continuous-audit checks run against the live log stream where feasible.

## Mapping to Frameworks
| Framework | Clause / Control | Coverage |
|-----------|------------------|----------|
| EU AI Act | Record-keeping/logging and post-market monitoring for high-risk | Trace & log, continuous audit |
| ISO/IEC 42001 | Internal audit and performance evaluation (Clause 9) | Audit objectives, attestations |
| NIST AI RMF | MEASURE (tracking) and MANAGE (monitoring) | Evidence and sampling |

## Observed Failure Modes
- **Non-auditable agents:** logging added as an afterthought, leaving gaps no audit can fill.
- **Mutable logs:** records that could be altered, destroying evidentiary value.
- **Sampling blind spots:** random-only sampling that misses rare but catastrophic actions.
- **Attestation without evidence:** owners signing off on controls they cannot demonstrate.
- **Findings graveyard:** issues raised but never remediated or re-tested.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Trace completeness | 100% of runs fully traced | Auditability by design |
| Exception review coverage | 100% of alerts/overrides/incidents | Highest-risk runs |
| Finding closure rate | 100% of high-severity closed by deadline | |
| Attestation coverage | 100% of control families attested | Per audit cycle |
| Audit pass rate | >= 95% first-pass | Ties to GOV-001 |

## Related Content
- GOV-001 Enterprise AI Governance Framework
- HRN-007 Evaluation

## References
- ISO/IEC 42001:2023 Clause 9 (performance evaluation / internal audit).
- NIST AI RMF (AI 100-1) MEASURE and MANAGE functions.
- EU AI Act record-keeping and post-market monitoring obligations for high-risk AI.

## FAQs
**Q:** Can you audit a non-deterministic agent at all?
**A:** Yes—you audit the controls and the recorded behavior, not the determinism. Complete traces make any specific run reconstructable even if not reproducible.

**Q:** How big should the sample be?
**A:** Large enough for your target assurance level statistically, plus 100% of exceptions and high-impact actions. Sampling never replaces full exception review.

**Q:** Who can audit—internal or external?
**A:** Both. Internal audit supports continual improvement; independent/external audit is needed for higher assurance and certain regulatory contexts.
