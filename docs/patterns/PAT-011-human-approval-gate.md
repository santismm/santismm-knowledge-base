---
id: PAT-011
title: Human Approval Gate
domain: Patterns
category: Safety & oversight
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A safety pattern that gates consequential agent actions behind explicit human sign-off, converting irreversible automation into a reviewable, accountable step before execution.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-012
  - GOV-001
  - HRN-008
tags:
  - human-in-the-loop
  - governance
  - approval
  - safety
  - control-plane
---

# Human Approval Gate

## Executive Summary
The Human Approval Gate inserts a deliberate human decision point between an agent's *proposed* action and its *execution*, so that consequential or irreversible operations cannot happen without explicit sign-off. Reach for it whenever the cost of a wrong autonomous action exceeds the cost of waiting for a person. It is the foundational oversight pattern on which approval chains and escalation paths are built.

## Key Concepts
- **Proposal:** A fully-formed, executable action the agent has decided to take but has not yet committed.
- **Gate:** The checkpoint that suspends execution until a verdict is returned.
- **Approver:** The human (or role) authorised to approve, reject, or amend the proposal.
- **Verdict:** One of approve, reject, or modify — recorded with actor, timestamp, and rationale.
- **Blast radius:** The scope of damage an action could cause; the primary input to *whether* a gate is required.
- **Approval chain:** A sequence (or parallel set) of approvers required for higher-stakes actions.

## Definition
The Human Approval Gate is a control-plane pattern in which an autonomous agent, having computed a concrete action, pauses and emits a structured approval request to a designated human authority; the action executes only upon receipt of an affirmative verdict, and every verdict is durably logged to create an accountable audit trail.

## Architecture Diagram
```mermaid
flowchart LR
  A[User goal] --> B[Agent reasoning]
  B --> C[Proposed action]
  C --> D{Requires approval?}
  D -->|low blast radius| E[Execute directly]
  D -->|consequential| F[Approval gate]
  F --> G[Notify approver]
  G --> H{Human verdict}
  H -->|approve| I[Execute action]
  H -->|modify| B
  H -->|reject| J[Halt + record rationale]
  I --> K[Audit log]
  J --> K
  E --> K
```

## Detailed Explanation
**Forces.** Autonomy buys speed and scale; oversight buys safety and accountability. These pull in opposite directions. The Human Approval Gate resolves the tension *selectively* — it does not gate everything (that would erase the value of automation), it gates the subset of actions whose blast radius justifies a human in the loop.

**Structure.** The agent's executor is split into two phases: *decide* and *commit*. Between them sits a gate that classifies the proposed action by risk. Low-risk actions pass straight through; high-risk actions are serialised into a structured request (intent, parameters, predicted effect, reversibility, confidence) and routed to an approver queue. The agent's state is suspended — ideally durably, so a gate can outlive the process that created it.

This pattern absorbs the multilevel **approval chain** case: where a single sign-off is insufficient, the same gate machinery sequences *multiple* approvers — sequentially (each must approve in order) or in parallel (a quorum or all-of set must approve) — before the action commits. Each link in the chain is itself a gate with its own approver, verdict, and audit record.

**Participants.** The *agent* proposes. The *risk classifier* (rules, policy, or a model) decides whether a gate is needed. The *approver* (or chain of approvers) renders a verdict. The *audit log* records everything. The *executor* commits only fully-approved actions.

**Trade-offs.** The gate adds latency measured in minutes-to-hours, not milliseconds, and introduces a human bottleneck — compounded across a multi-party chain. Over-gating trains approvers to rubber-stamp (alarm fatigue); under-gating defeats the purpose. The art is calibrating the risk threshold so the gate fires rarely but reliably, and reserving multi-link chains for the highest-stakes actions.

**When to use:** irreversible actions (payments, deletions, external communications), regulated decisions, anything with legal or financial exposure, multi-party sign-off requirements, and early-deployment "training wheels" while trust is established. **When not to use:** high-frequency reversible actions, read-only operations, or latency-critical paths — gate those with automated policy instead, and reserve humans for genuine ambiguity.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** Enterprise back-office automation issuing refunds and account credits.
- **Scenario:** An agent resolves customer disputes end-to-end but must not move money autonomously above a threshold.
- **Technology:** LLM agent with a tool layer; a durable approval queue; role-based approver routing; immutable audit store.
- **Load:** ~2,000 proposed actions/day, of which an estimated 6–9% crossed the approval threshold.
- **Results:** Representative outcomes show roughly 90%+ of gated proposals approved within one business hour, with rejected proposals concentrated in a small set of edge cases that later became policy rules — shrinking the gated fraction over time.

## Observed Failure Modes
- **Rubber-stamping:** When the gate fires too often, approvers approve without reading; the control becomes theatre. Symptom: approval latency drops while rejection rate trends to zero.
- **Approver unavailability:** A single named approver creates a single point of failure; work stalls overnight or during leave. Mitigate with role-based routing and timeouts that escalate (see PAT-012).
- **Context starvation:** If the proposal lacks predicted effect and reversibility, the human cannot make an informed decision and defaults to "approve."
- **Lost state on restart:** Non-durable gates evaporate when the agent process dies, silently dropping pending work.
- **Threshold drift:** Static thresholds become stale as transaction profiles change, causing over- or under-gating.

### Lessons Learned
Gates must carry *enough* context to decide and *little enough* to decide fast. Treat every rejection as a candidate policy rule so the gated fraction shrinks over time. Persist gate state durably, and always pair a gate with a timeout-driven escalation path so unavailability never silently blocks the business. For multi-link approval chains, parallelise approvers wherever order is not legally required, to cut end-to-end latency.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Gated-action fraction | 3–10% | Too high signals over-gating |
| Approval latency (p95) | < 1 business hour | Beyond this, business slows |
| Rejection rate | 2–15% | Near 0% suggests rubber-stamping |
| Audit completeness | 100% | Every verdict logged with actor + rationale |
| Post-approval incident rate | → 0 | Approved actions causing harm |

## Cost Metrics
Two cost layers: compute (the risk classification step — cheap, often rules-based) and *human* cost (approver time, the dominant driver). Human cost scales with gated volume and the number of links in any approval chain, so the lever is the risk threshold and chain length, not the model. A well-tuned gate keeps human review under a few minutes per gated action and the gated fraction in single digits.

## Scaling Characteristics
The Human Approval Gate scales sub-linearly in a desirable way: as the agent handles more volume, the *gated* slice should stay roughly constant or shrink (because edge cases convert into policy). The bottleneck is approver throughput, addressed by role-based routing, batching of similar proposals, parallelising chain links, and progressively automating approved-pattern classes. It does not scale to high-frequency reversible actions — those belong to automated policy.

## Related Content
- **PAT-012 Human Escalation** — the dynamic, confidence-triggered sibling of this static gate.
- **GOV-001 Enterprise AI Governance Framework** — where approval gates fit in the broader control set.
- **HRN-008 Governance** — the harness machinery that implements durable gates.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on human-in-the-loop controls for autonomous systems.

## FAQs
**Q:** Doesn't human approval defeat the point of automation?
**A:** Only if you gate everything. Gate the consequential minority; automate the reversible majority.

**Q:** How is this different from Human Escalation (PAT-012)?
**A:** Approval is a *static* gate placed on known-consequential actions. Escalation is *dynamic* — triggered by low confidence or detected risk at runtime.

**Q:** What if no approver responds?
**A:** Never let a gate block silently. Pair it with a timeout that escalates (PAT-012) or applies a safe default (usually: do nothing).
