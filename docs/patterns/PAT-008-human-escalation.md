---
id: PAT-008
title: Human Escalation
domain: Patterns
category: Governance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A governance pattern that dynamically hands a task to a human when the agent's confidence is low, risk is high, or it detects it is out of its depth — preserving safe outcomes.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-001
  - GOV-007
  - ARCH-001
tags:
  - governance
  - escalation
  - human-in-the-loop
  - confidence
  - fallback
---

# Human Escalation

## Executive Summary
Human Escalation is the dynamic counterpart to a static approval gate: instead of gating a fixed set of actions, the agent monitors its own confidence and the situation's risk at runtime and hands off to a human when either crosses a threshold. Reach for it whenever an agent operates autonomously most of the time but must recognise — and gracefully cede — the cases it shouldn't handle alone.

## Key Concepts
- **Escalation trigger:** The runtime signal that prompts handoff — low confidence, high risk, repeated failure, or explicit user demand.
- **Confidence estimate:** The agent's (calibrated) belief that its answer/action is correct.
- **Handoff package:** The context, attempts, and rationale passed to the human so they can take over quickly.
- **Fallback default:** The safe action taken if no human is available (usually: do nothing harmful).
- **Re-entry:** How control returns to the agent (or not) after the human acts.

## Definition
Human Escalation is a governance pattern in which an autonomous agent continuously evaluates confidence and risk signals during execution and, when a configured threshold is crossed, transfers the task to a human — supplying enough context for a fast takeover and applying a safe default if escalation cannot be served.

## Architecture Diagram
```mermaid
flowchart TD
  T[Task] --> A[Agent attempts]
  A --> E{Escalation triggers}
  E -->|confidence ok + low risk| D[Proceed autonomously]
  E -->|low confidence| H[Escalate]
  E -->|high risk| H
  E -->|repeated failure| H
  H --> PKG[Build handoff package]
  PKG --> ROUTE[Route to human / queue]
  ROUTE --> AV{Human available?}
  AV -->|yes| HUM[Human resolves]
  AV -->|timeout| FB[Safe fallback default]
  HUM --> RE[Re-entry or close]
  D --> O[Outcome]
  HUM --> O
  FB --> O
```

## Detailed Explanation
**Forces.** Full autonomy fails silently on the cases an agent can't handle — it answers confidently when it should defer. Full human review wastes people on the easy majority. Escalation resolves this by making deferral *conditional and dynamic*: the agent does the routine work and recognises when to step back. The hard part is *calibration* — an overconfident agent never escalates the cases it should; an underconfident one escalates everything and floods humans.

**Structure.** During execution the agent evaluates triggers: a confidence estimate (ideally calibrated, not raw model probabilities), a risk classification of the situation, failure counters (repeated tool errors, loops), and explicit user requests for a human. Crossing any threshold builds a *handoff package* — the goal, what was attempted, why escalation fired — and routes it to a human or queue. If no human is available within a timeout, a *safe fallback* applies. Optionally, control re-enters the agent after the human acts.

**Participants.** The *agent*, a *trigger/confidence estimator*, a *router* (to person, role, or queue), the *human*, a *fallback policy*, and an *audit log*.

**Trade-offs.** Good escalation dramatically improves safety and trust with modest human cost — but only if confidence is calibrated. Miscalibration is the central risk. Escalation also adds latency on escalated cases and requires a staffed human queue. Distinct from Human Approval (PAT-001): approval gates *known-consequential* actions statically; escalation defers *uncertain or risky* situations dynamically. They compose — escalation can route into an approval chain.

**When to use:** customer-facing agents (ARCH-001), high-variance domains, regulated decisions, and any system where a wrong autonomous answer is costly. **When not to use:** low-stakes tasks where a wrong answer is cheap and human time is the scarce resource.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A customer-service agent (cf. ARCH-001) handling tier-1 support autonomously.
- **Scenario:** The agent resolved routine tickets but needed to recognise complex or sensitive cases and hand them to a human.
- **Technology:** Calibrated confidence estimation, risk classification, failure-loop detection, and routing to a staffed agent queue with a safe-fallback hold.
- **Load:** Thousands of conversations/day, with an estimated 10–20% escalated.
- **Results:** Representative outcomes show most tickets handled autonomously while genuinely hard cases reached humans, with customer-satisfaction protected by escalating *before* the agent gave a wrong confident answer.

## Observed Failure Modes
### Observed Failure Modes
- **Overconfidence:** The agent doesn't escalate cases it should, giving confident wrong answers — the most dangerous mode.
- **Escalation flood:** Miscalibration low-balls confidence; everything escalates and humans are overwhelmed.
- **Thin handoff:** The human receives no context and must restart from scratch, erasing the agent's value.
- **No-human deadlock:** Escalation fires but no one is available and there's no fallback; the task hangs.
- **Lost re-entry:** After the human acts, control doesn't cleanly return and the conversation stalls.

### Lessons Learned
Calibration is everything — invest in confidence estimates that track real correctness, not raw token probabilities. Always pair escalation with a safe fallback so unavailability never deadlocks. Make the handoff package rich enough for a human to take over in seconds. Tune the escalation rate as a managed KPI: too low hides danger, too high burns out humans. Log every escalation to learn which cases to either automate or always-escalate.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Escalation rate | 5–20% | Domain-dependent; watch both extremes |
| Confidence calibration error | < 10% | Predicted vs actual correctness |
| Missed-escalation rate | → 0 | Wrong confident answers not escalated |
| Handoff time-to-resolve | Low | Human takeover speed |
| Fallback-deadlock incidents | → 0 | Escalations with no human and no default |

## Cost Metrics
Two cost layers: cheap runtime signal evaluation (confidence, risk, counters) and the dominant *human* cost of resolving escalated cases, which scales directly with escalation rate. The lever is calibration: a well-calibrated agent escalates only the cases that truly need a human, minimising human cost while protecting outcomes. Better confidence estimation is the highest-ROI investment.

## Scaling Characteristics
Escalation scales with traffic, but the *human* load scales with the escalation rate — so the staffed queue, not the agent, is the capacity constraint. As the agent improves and edge cases convert into automation or rules, the escalation rate should trend down, improving the human-leverage ratio over time. Routing and queueing scale horizontally; calibration quality is the per-decision quality lever.

## Related Content
- **PAT-001 Human Approval** — the static-gate sibling; escalation can route into an approval flow.
- **GOV-007 Human Oversight Policy** — the policy defining when human oversight is mandatory.
- **ARCH-001 Customer Service Agent** — a reference architecture built around escalation.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on confidence-based deferral and human handoff in agentic systems.

## FAQs
**Q:** How is escalation different from approval (PAT-001)?
**A:** Approval statically gates known-consequential actions; escalation dynamically defers uncertain or risky situations based on runtime signals. They compose.

**Q:** What if confidence scores are unreliable?
**A:** Then escalation is unreliable. Invest in calibration — raw model probabilities are usually overconfident and must be calibrated against real outcomes.

**Q:** What happens when no human is available?
**A:** A safe fallback must apply — typically holding the task or taking the least-harmful default. Never let escalation deadlock silently.
