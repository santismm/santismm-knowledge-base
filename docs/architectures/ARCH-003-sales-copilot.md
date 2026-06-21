---
id: ARCH-003
title: Sales Copilot
domain: Architectures
category: Reference Architecture
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An agent that augments sales reps by reading CRM context, drafting outreach, and recommending prioritized next-best-actions, with self-evaluation on drafts and human-in-the-loop control over every customer-facing send.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
  - personal_experience
related:
  - ARCH-004
  - PAT-007
  - PAT-009
  - PAT-014
  - GOV-001
tags:
  - reference-architecture
  - sales
  - crm
  - next-best-action
  - copilot
---

# Sales Copilot

## Executive Summary
The Sales Copilot is an assistive agent that sits beside a sales representative inside or alongside the CRM. It reads account and opportunity context, drafts personalized emails and call notes, and recommends a prioritized list of next-best-actions across a rep's book of business. It is deliberately a *copilot*, not an autopilot: the rep approves every customer-facing communication, and the agent's value is in synthesis, drafting speed, and prioritization rather than autonomous sending. The result is more selling time, more consistent follow-up, and data-driven prioritization grounded in real CRM signals.

## Key Concepts
- **Next-best-action (NBA):** a ranked recommendation of what a rep should do next on each account, scored by signals like stage, recency, and intent.
- **CRM tool use:** governed read/write access to opportunities, contacts, and activities via the CRM API.
- **Self-evaluation:** the agent critiques its own drafts (tone, accuracy, compliance) before surfacing them to the rep.
- **Task prioritization:** ordering the rep's queue so the highest-expected-value actions surface first.
- **Human-in-the-loop send:** no outbound message leaves without explicit rep approval.

## Definition
A rep-facing assistive architecture in which an orchestrator pulls CRM context through a governed tool layer, generates drafts and next-best-action recommendations, self-evaluates those outputs for quality and compliance, prioritizes them into the rep's queue, and surfaces everything for human approval — writing back to the CRM only the actions the rep confirms.

## Architecture Diagram
```mermaid
flowchart TB
  REP[Sales Rep] -->|request / accept / edit| O{Orchestrator}

  subgraph ToolLayer[Governed Tool Layer]
    ARB{Tool Arbiter}
    CRM[(CRM API)]
    ENRICH[(Enrichment / Intent Data)]
    CAL[(Calendar / Email)]
  end
  O -->|read context| ARB
  ARB --> CRM
  ARB --> ENRICH
  ARB --> CAL

  subgraph Reasoning
    NBA[Next-Best-Action Engine]
    DRAFT[Draft Generator]
    PRIO[Task Prioritizer]
  end
  O --> NBA
  O --> DRAFT
  NBA --> PRIO

  subgraph Quality
    EVAL{Self-Evaluation}
  end
  DRAFT --> EVAL
  NBA --> EVAL
  EVAL -->|pass| O
  EVAL -->|revise| DRAFT

  O -->|ranked queue + drafts| REP
  REP -->|approve send / write| ARB
  ARB -->|confirmed writes only| CRM
  ARB --> CAL

  O --> AUD[(Audit / Activity Log)]
  EVAL --> AUD
```

## Detailed Explanation
**Components.** The *orchestrator* coordinates context gathering, generation, evaluation, and prioritization. A *governed tool layer* mediates all CRM reads/writes and enrichment/calendar access through a tool arbiter. The *next-best-action engine* scores candidate actions per account; the *draft generator* produces emails, call prep, and summaries; the *task prioritizer* ranks the rep's queue. A *self-evaluation* stage critiques drafts and NBAs before they reach the rep. Everything customer-facing is gated on rep approval before any write or send.

**Data flow.** On request (or on schedule), the orchestrator reads the rep's accounts and recent activity via the arbiter, enriches with intent signals, and computes NBAs. For an action the rep selects, the draft generator produces content, self-evaluation checks it, and the prioritizer places it in the queue. The rep edits/approves; only then does the arbiter write the activity or send via calendar/email.

**Control flow.** Writes are strictly post-approval. The arbiter enforces which CRM objects the agent may touch and validates arguments. Self-evaluation can loop the draft generator until quality and compliance thresholds are met or it flags the draft for mandatory human revision. Prioritization is advisory — it orders, but never auto-executes.

**Patterns composed.** The architecture composes **PAT-007 Tool Arbitration** (governed CRM/enrichment/calendar access), **PAT-009 Self Evaluation** (draft and recommendation quality gating), and **PAT-014 Task Prioritization** (ranking the rep's action queue). Read-context grounding and write-back-on-approval are core to its safety posture.

**Governance controls.** **GOV-001 Enterprise AI Governance Framework** applies: data-use boundaries on customer PII and CRM data, model-output review for accuracy and compliant claims, communication-compliance checks (no unverified commitments, regulated-language handling), and full audit logging of recommendations, drafts, and writes. The human-approval requirement for outbound communication is a framework control, not an optional setting.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** industry_observation
>
> _Illustrative, representative scenario — not a verified production deployment._

- **Context:** A B2B SaaS sales org of ~120 reps on a mainstream CRM.
- **Scenario:** Reducing time spent on research and follow-up drafting while improving follow-up consistency and pipeline hygiene.
- **Technology:** LLM with function calling over CRM and enrichment APIs, an NBA scoring service, a self-evaluation/critique stage, in-CRM UI surface.
- **Load:** ~120 reps, thousands of NBA computations and hundreds of drafts per day.
- **Results (representative ranges):** ~20–35% reduction in admin/drafting time per rep, higher follow-up completion rates, and improved CRM data completeness. Win-rate impact is harder to attribute and reported only as directional. Figures are illustrative.

## Observed Failure Modes
- **Plausible-but-wrong drafts:** the agent invents a customer detail or commitment; mitigated by self-evaluation and mandatory rep review before send.
- **NBA over-trust:** reps follow rankings uncritically, deprioritizing accounts the model under-scored.
- **CRM write pollution:** automated activity logging clutters the CRM if write scope is too broad.
- **Compliance drift in regulated language:** drafts use claims or terms that violate communication policy.
- **Stale signals:** enrichment/intent data lags, producing misleading prioritization.

### Lessons Learned
- Keep the human firmly in the send loop; trust in a sales copilot collapses the first time an unreviewed message goes out wrong.
- Self-evaluation should check *compliance*, not just fluency — tone and accuracy are necessary but insufficient.
- Make NBA scores explainable; reps adopt recommendations they understand and ignore opaque ones.
- Constrain CRM write scope tightly and log every write for auditability.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Rep admin-time reduction | 20–35% | Time on research + drafting |
| Draft acceptance rate | > 60% | Drafts sent with minor/no edits |
| Self-eval rejection catch rate | > 90% | Bad drafts caught before rep sees them |
| Follow-up completion rate | +15–30% | Vs. pre-copilot baseline |
| Compliance violations in sent comms | 0 | Post-approval outbound |
| NBA precision@5 | > 70% | Top-5 actions reps judge worthwhile |

## Cost Metrics
Cost drivers are LLM tokens for drafting and self-evaluation (the critique pass adds tokens but prevents costly bad sends), CRM/enrichment API calls, and NBA scoring compute. Drafting is bursty and tied to rep activity, so cost tracks active-selling hours rather than a flat load. Caching account context within a rep's session and batching NBA computation off-peak reduce spend. The dominant ROI lever is rep time reclaimed, which dwarfs per-action inference cost.

## Scaling Characteristics
The system scales per rep and per account; orchestrator workers are stateless and scale horizontally. The shared constraints are CRM API rate limits and enrichment-vendor quotas, which favor batching and caching. NBA scoring can run as a scheduled batch for the whole book plus on-demand recompute, smoothing load. State lives mainly in the CRM (system of record) and short-lived session context, keeping the copilot tier light.

## Related Content
- Patterns: PAT-007 Tool Arbitration, PAT-009 Self Evaluation, PAT-014 Task Prioritization.
- Governance: GOV-001 Enterprise AI Governance Framework.
- Related architecture: ARCH-004 AI Workforce (back-office automation; shares governed tool-use posture).

## References
- Internal pattern library: PAT-007, PAT-009, PAT-014.
- Governance: GOV-001.
- Industry practice on sales copilots and next-best-action systems (industry observation).

## FAQs
**Q:** Does the copilot send emails on its own?
**A:** No. It drafts and recommends; the rep approves every customer-facing send, and only confirmed actions are written back to the CRM.

**Q:** How does it decide what's "next best"?
**A:** The NBA engine scores candidate actions from CRM and intent signals (stage, recency, engagement) and the prioritizer ranks them; scores are surfaced explainably.

**Q:** What stops it from writing bad data into the CRM?
**A:** Tool arbitration constrains writable objects, self-evaluation gates draft quality, and every write is post-approval and audited under GOV-001.
