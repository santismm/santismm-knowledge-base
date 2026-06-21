---
id: PAT-012
title: Approval Chain
domain: Patterns
category: Governance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A governance pattern in which an agent action requires sequential or parallel sign-off from multiple parties, each gating the next, before the action is allowed to execute.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-001
  - GOV-001
  - PAT-008
tags:
  - governance
  - approval
  - workflow
  - sign-off
  - segregation-of-duties
---

# Approval Chain

## Executive Summary
An Approval Chain routes a proposed agent action through multiple approvers — in sequence, in parallel, or a mix — before it may execute, enforcing segregation of duties and tiered authority. It generalises single-step human approval into a workflow with stages, quorum rules, and escalation. Reach for it when an action's risk or value exceeds what one approver should be allowed to authorise alone.

## Key Concepts
- **Approval stage:** A node in the chain requiring one or more sign-offs.
- **Approver / approver role:** The party (human or policy agent) authorised to decide a stage.
- **Quorum:** How many approvals a stage needs (e.g. any-one, all-of, M-of-N).
- **Routing policy:** Rules mapping an action's attributes (amount, risk) to the required chain.
- **Segregation of duties:** The principle that no single party can both initiate and fully authorise.
- **Audit trail:** The immutable record of who approved what, when, and why.

## Definition
An Approval Chain is a governance pattern in which a proposed action must obtain sign-off from an ordered or parallel set of approval stages — each with its own approvers and quorum — before execution is permitted, with every decision recorded in an immutable audit trail.

## Architecture Diagram
```mermaid
flowchart TD
  ACT[Agent proposes action] --> ROUTE[Routing policy: which chain?]
  ROUTE --> S1[Stage 1: line manager]
  S1 --> D1{Approved?}
  D1 -->|reject| HALT[Action denied + logged]
  D1 -->|approve| S2[Stage 2: risk/compliance M-of-N]
  S2 --> D2{Quorum met?}
  D2 -->|reject| HALT
  D2 -->|approve| S3[Stage 3: executive sign-off]
  S3 --> D3{Approved?}
  D3 -->|reject| HALT
  D3 -->|approve| EXEC[Execute action]
  D1 -. timeout .-> ESC[Escalate]
  D2 -. timeout .-> ESC
```

## Detailed Explanation
**Forces.** High-consequence actions — large payments, policy changes, data deletions — must not rest on a single judgement, human or machine. Regulation and internal control demand that authority be tiered and that initiator and approver be different parties. A single approval gate (PAT-001) is insufficient; you need a *workflow* of gates with rules.

**Structure.** A *routing policy* maps the proposed action to a *chain* of *approval stages*. Stages may be *sequential* (each gates the next), *parallel* (independent sign-offs gathered concurrently), or mixed. Each stage has a *quorum* — any-one, all-of, or M-of-N approvers. Rejection at any stage halts the action; timeouts trigger escalation (PAT-008). Every decision is appended to an *immutable audit trail*.

**Participants.** *Initiator* (the agent), *routing engine*, *approvers* (humans and/or policy agents), an *escalation handler*, and an *audit log*.

**Trade-offs.** Approval chains add latency and human toil — the cost of control. Over-long chains create approval fatigue and rubber-stamping; mis-tuned routing sends trivial actions through heavyweight chains. The chain must be *fail-closed* (no approval, no action) yet have escalation so it does not deadlock when an approver is absent. It is justified for high-risk actions and mandated controls; it is pure friction on low-risk, reversible ones.

**When to use:** financial transactions over a threshold, irreversible or regulated actions, and anything requiring segregation of duties. **When not to use:** low-risk, reversible, high-volume actions — gate those with a single check or none.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An agent that issues customer refunds and account credits.
- **Scenario:** Small refunds could auto-approve, but large ones legally required tiered sign-off and an auditable record; a routing policy selected the chain by amount and risk.
- **Technology:** Routing engine keyed on amount/risk tier; sequential manager → compliance (2-of-3) → executive stages; timeout-based escalation; append-only audit log.
- **Load:** ~800 refund actions/day, ~12% routed to a multi-stage chain.
- **Results:** Representative outcomes show that thresholded routing kept most actions fast while ensuring high-value ones carried complete, auditable multi-party sign-off, satisfying segregation-of-duties requirements.

## Observed Failure Modes
- **Deadlock:** An absent approver stalls the chain with no escalation path.
- **Approval fatigue:** Long or noisy chains lead approvers to rubber-stamp without scrutiny.
- **Mis-routing:** Routing policy sends trivial actions through heavyweight chains, or vice versa.
- **Fail-open gap:** A bug lets an action execute when an approval was missing or ambiguous.
- **Audit gaps:** A decision executes without a corresponding immutable log entry.

### Lessons Learned
Make the chain fail-closed but never deadlock: every stage needs a timeout and an escalation route. Tune routing so the chain's weight matches the action's risk — over-gating breeds rubber-stamping that defeats the control. Keep stages short and approvers few enough to take each one seriously. Treat the audit trail as the deliverable, not a byproduct: if a decision isn't logged immutably, the control did not happen.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Time-to-decision (p95) | within SLA | Per action class |
| Deadlock / timeout rate | < 2% | Stalled chains needing escalation |
| Routing accuracy | > 98% | Action mapped to correct chain |
| Audit completeness | 100% | Decisions with full immutable record |
| Override / exception rate | < 5% | Out-of-band approvals |

## Cost Metrics
The dominant cost is human approver time, not compute — the routing and logging are cheap. Cost therefore scales with the share of actions routed to multi-stage chains and the number of stages each carries. The key levers are precise routing (don't send cheap actions through expensive chains) and minimal-but-sufficient stages. Escalation and exception handling add tail cost; keep both rare.

## Scaling Characteristics
Throughput is bounded by approver availability, not infrastructure, so the chain scales by *reducing* how much traffic enters it (sharper routing thresholds) and by parallelising independent stages to cut wall-clock time. Sequential stages serialise and dominate latency. As volume grows, the pressure is on human capacity: tier aggressively, auto-approve the low-risk long tail, and reserve chains for the actions that genuinely need them.

## Related Content
- **PAT-001 Human Approval** — the single-gate primitive an approval chain composes.
- **PAT-008 Human Escalation** — the path taken when a stage times out or rejects.
- **GOV-001 Enterprise AI Governance Framework** — the policy source for routing and segregation rules.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on workflow approvals and segregation-of-duties controls.

## FAQs
**Q:** Sequential or parallel stages?
**A:** Sequential when later approvers depend on earlier decisions or authority tiers; parallel when sign-offs are independent and you want to minimise wall-clock latency. Many chains mix both.

**Q:** What stops the chain from deadlocking on an absent approver?
**A:** Every stage carries a timeout that triggers escalation (PAT-008) to an alternate approver or a higher tier, so the chain advances or is explicitly halted rather than hanging.

**Q:** How is this different from a single human approval?
**A:** PAT-001 is one gate. An Approval Chain is a workflow of gates with routing, quorum, segregation of duties, and escalation — for actions one approver should not authorise alone.
