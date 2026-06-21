---
id: ARCH-005
title: Operations Center
domain: Architectures
category: Reference Architecture
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A human-supervised command center where a supervisor agent monitors telemetry across automated systems, triages and prioritizes incidents, proposes recovery actions, and keeps humans in control of high-stakes response decisions.
evidence_level: simulation
confidence_level: medium
source_type:
  - industry_observation
  - personal_experience
related:
  - ARCH-004
  - PAT-006
  - PAT-007
  - PAT-009
  - HRN-006
  - GOV-007
tags:
  - reference-architecture
  - operations
  - monitoring
  - incident-response
  - human-oversight
---

# Operations Center

## Executive Summary
The Operations Center is an AI-augmented command center for monitoring and operating fleets of automated systems — agent workforces, pipelines, services. A supervisor agent ingests telemetry, correlates signals into incidents, prioritizes them by impact, and proposes recovery actions, while human operators retain authority over high-stakes responses. It is the oversight layer that makes large-scale automation safe to run: humans see what the agents are doing, get the highest-impact issues surfaced first, and approve consequential interventions. The value is faster detection and triage, reduced alert fatigue, and a clear human-in-command posture.

## Key Concepts
- **Telemetry correlation:** turning raw metrics, logs, and traces (HRN-006) into a smaller set of meaningful incidents.
- **Incident prioritization:** ranking incidents by blast radius, urgency, and confidence so attention goes where it matters.
- **Proposed recovery:** the agent recommends a remediation (restart, reroute, roll back, scale) rather than executing high-stakes ones autonomously.
- **Human-in-command:** operators approve consequential actions; automation handles only pre-authorized, low-risk responses.
- **Operational situational awareness:** a live, explainable view of system health and agent activity.

## Definition
A human-supervised operations architecture in which a supervisor agent consumes observability telemetry, correlates and prioritizes incidents, proposes (and for low-risk cases executes) recovery actions, and routes high-stakes interventions to human operators who hold final authority under an explicit oversight policy.

## Architecture Diagram
```mermaid
flowchart TB
  subgraph Sources[Monitored Systems]
    S1[Agent Fleets]
    S2[Pipelines / Jobs]
    S3[Services / APIs]
  end
  S1 --> OBSV[(Observability / HRN-006)]
  S2 --> OBSV
  S3 --> OBSV

  OBSV -->|metrics, logs, traces| SUP{Supervisor Agent}

  subgraph Triage
    CORR[Correlation Engine]
    PRIO[Incident Prioritizer]
  end
  SUP --> CORR --> PRIO
  PRIO -->|ranked incidents| BOARD[Ops Dashboard]

  subgraph Response
    REC{Recovery Planner}
    RUN[(Runbook / Action Library)]
  end
  SUP --> REC
  REC <--> RUN
  REC -->|low-risk, pre-authorized| EXEC[Action Executor]
  REC -->|high-stakes proposal| APR[Human Approval]

  BOARD --> OPER[Human Operator]
  OPER -->|approve / reject / override| APR
  APR -->|approved| EXEC
  EXEC --> Sources

  SUP --> AUD[(Audit / Action Log)]
  EXEC --> AUD
  APR --> AUD
```

## Detailed Explanation
**Components.** An *observability layer* (HRN-006) collects metrics, logs, and traces from monitored systems. The *supervisor agent* drives triage: a *correlation engine* groups related signals into incidents and an *incident prioritizer* ranks them. The *ops dashboard* gives operators live situational awareness. A *recovery planner*, backed by a *runbook/action library*, maps incidents to remediations. An *action executor* performs them — autonomously only for low-risk, pre-authorized actions; otherwise behind a *human approval* gate. An *audit log* records every signal-to-action chain.

**Data flow.** Telemetry streams into observability and onward to the supervisor. The correlation engine collapses noisy signals into incidents; the prioritizer scores them by impact and urgency and pushes a ranked list to the dashboard. For each incident the recovery planner selects a candidate remediation from the runbook. Low-risk fixes execute immediately and are logged; high-stakes ones are proposed to an operator with rationale.

**Control flow.** Authority is explicitly bounded: the executor will only act autonomously within a pre-authorized, low-blast-radius set; everything else waits for human approval, and operators can override or reject any proposal. Prioritization continuously reorders the queue as conditions change, and recovery proposals carry confidence and predicted impact so operators decide quickly.

**Patterns composed.** The architecture composes **PAT-006 Supervisor Agent** (the monitoring/triage coordinator), **PAT-009 Recovery Strategy** (mapping incidents to bounded remediations with escalation), and **PAT-007 Task Prioritization** (ranking incidents and operator attention). It is built on the **HRN-006 Observability** harness substrate, which provides the telemetry, tracing, and audit foundations.

**Governance controls.** **GOV-007 Human Oversight Policy** is central: it defines which actions may execute autonomously, which require human approval, the operator override authority, and the audit requirements. Every proposed and executed action — and every human decision — is logged with its triggering telemetry for post-incident review.

## Production Evidence
> **Evidence level:** simulation · **Confidence:** medium · **Source:** industry_observation
>
> _Illustrative, representative scenario — not a verified production deployment._

- **Context:** An operations team overseeing several AI agent fleets and data pipelines across environments.
- **Scenario:** Reducing mean-time-to-detect and triage while keeping humans in command of consequential remediations.
- **Technology:** Observability stack (HRN-006) feeding a supervisor agent with correlation and prioritization, a runbook-backed recovery planner, and an operator dashboard with approval workflow; behavior exercised in a simulated incident harness.
- **Load:** Simulated thousands of signals/minute collapsing to tens of active incidents.
- **Results (representative ranges):** ~70–90% noise reduction from correlation, materially lower mean-time-to-triage, and autonomous handling of routine low-risk incidents with humans focused on high-stakes ones. Figures are illustrative and simulation-derived.

## Observed Failure Modes
- **Alert storms / correlation gaps:** poor correlation floods operators or, worse, merges unrelated incidents and hides a real one.
- **Automation overreach:** an action mis-scoped as low-risk executes and worsens an incident; bounded by conservative autonomous allow-lists.
- **Priority inversion:** a high-impact incident is under-ranked and starved of attention.
- **Operator alert fatigue:** too many low-value proposals erode trust and slow approvals.
- **Telemetry blind spots:** unmonitored failure paths leave incidents undetected until they cascade.

### Lessons Learned
- Correlation quality is the whole game; without it the center amplifies noise instead of reducing it.
- Keep the autonomous-action set deliberately small and conservative — earn autonomy from a measured track record.
- Make every proposal explainable with predicted impact and confidence; operators approve fast only when they trust the reasoning.
- Continuously expand telemetry coverage; the incidents you can't see are the ones that cascade.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Signal-to-incident reduction | 70–90% | Correlation noise reduction |
| Mean time to detect (MTTD) | minimized | Telemetry to incident raised |
| Mean time to triage | minimized | Incident to actionable decision |
| Autonomous low-risk resolution | 40–60% | Of routine incidents, no human touch |
| High-stakes human-approval coverage | 100% | Consequential actions human-approved |
| False-incident rate | < 5% | Correlated incidents that were noise |
| Operator load | within capacity | Active high-priority items per operator |

## Cost Metrics
Cost drivers are telemetry ingestion and storage (often the largest line item), supervisor inference for correlation/prioritization over high-volume streams, and recovery execution. Correlation is a cost lever in both directions — it costs compute but slashes downstream operator and alerting cost. Sampling, tiered retention, and event-driven (rather than continuous) supervisor analysis bound spend. The ROI driver is avoided downtime and reduced operator headcount per system under management.

## Scaling Characteristics
Ingestion and correlation scale with telemetry volume, not user count, so the observability tier (HRN-006) and the correlation/prioritization stage are the primary scaling axes — both benefit from streaming, sharding by system domain, and sampling. The supervisor can be partitioned per environment to avoid a global bottleneck. State concentrates in the observability store and the incident/action log; the planner and executor are comparatively light. Operator capacity, not compute, is usually the binding constraint, which is exactly why prioritization matters.

## Related Content
- Patterns: PAT-006 Supervisor Agent, PAT-009 Recovery Strategy, PAT-007 Task Prioritization.
- Harness: HRN-006 Observability.
- Governance: GOV-007 Human Oversight Policy.
- Related architecture: ARCH-004 AI Workforce (the fleets this center oversees).

## References
- Internal pattern library: PAT-006, PAT-007, PAT-009.
- Harness: HRN-006 Observability.
- Governance: GOV-007.
- Industry practice on AIOps and human-in-command operations centers (industry observation).

## FAQs
**Q:** Does the center fix problems on its own?
**A:** Only pre-authorized, low-risk remediations run autonomously; high-stakes actions are proposed to a human operator who approves, rejects, or overrides per GOV-007.

**Q:** How does it avoid drowning operators in alerts?
**A:** The correlation engine collapses raw signals into a small set of incidents and the prioritizer ranks them by impact, so operators see the most important issues first.

**Q:** What is it actually monitoring?
**A:** Telemetry from automated systems — including AI agent fleets (e.g., ARCH-004), pipelines, and services — through the HRN-006 observability substrate.
