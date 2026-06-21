---
id: PAT-007
title: Tool Arbitration
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern for safely selecting, ordering, and guarding tool calls when an agent has many tools, balancing capability against risk, cost, and correctness.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - HRN-011
  - PAT-002
tags:
  - orchestration
  - tools
  - arbitration
  - security
  - routing
---

# Tool Arbitration

## Executive Summary
Tool Arbitration governs *which* tool an agent calls, *in what order*, and *under what guardrails*, when the agent has access to many tools with overlapping capabilities and differing risk and cost. It prevents the failure modes that emerge as tool count grows: wrong-tool selection, unsafe invocation, and runaway sequences. Reach for it whenever an agent's tool set is large, heterogeneous, or includes consequential actions.

## Key Concepts
- **Tool catalogue:** The set of available tools with their schemas, costs, and risk classes.
- **Selection:** Choosing the right tool for the current intent from overlapping candidates.
- **Sequencing:** Ordering dependent tool calls so prerequisites precede dependents.
- **Guardrail:** A pre-execution check — permissions, argument validation, rate limit, risk gate.
- **Arbiter:** The component that decides and enforces, sitting between the agent's intent and the tool runtime.

## Definition
Tool Arbitration is an orchestration pattern in which a dedicated arbitration layer mediates an agent's tool use — selecting the appropriate tool, sequencing dependent calls, and enforcing guardrails (permissions, validation, cost and risk limits) — before any tool actually executes.

## Architecture Diagram
```mermaid
flowchart TD
  A[Agent intent] --> ARB[Arbiter]
  ARB --> SEL[Select tool from catalogue]
  SEL --> CAT[(Tool catalogue: schema, cost, risk)]
  SEL --> VAL[Validate arguments]
  VAL --> G{Guardrails: perms / risk / rate}
  G -->|deny| BLK[Block + explain]
  G -->|needs approval| HG[Human gate]
  G -->|allow| SEQ[Sequence dependencies]
  SEQ --> EX[Execute tool]
  EX --> OBS[Observe result]
  OBS --> A
  HG -->|approved| SEQ
```

## Detailed Explanation
**Forces.** More tools make an agent more capable but harder to steer: selection accuracy drops as the catalogue grows, overlapping tools confuse the model, and a single mis-selected consequential tool can cause real damage. Letting the model freely call any tool maximises flexibility but minimises safety and predictability. Arbitration reasserts control without hard-coding every path.

**Structure.** An arbiter sits between the agent's *intended* tool call and the *actual* execution. It performs: (1) *selection* — narrowing or correcting the chosen tool against the catalogue and intent; (2) *validation* — checking arguments against the schema; (3) *guardrails* — permissions, risk classification, rate and cost limits, optionally routing consequential calls to a human gate (PAT-001); and (4) *sequencing* — ensuring prerequisite calls precede dependents. Only after passing does the tool run.

**Participants.** The *agent* (proposes calls), the *arbiter* (decides and enforces), the *catalogue* (tool metadata), *guardrail policies* (security, cost), and the *tool runtime* (executes). Arbitration is often embedded in a Supervisor Agent (PAT-002) or the security harness (HRN-011).

**Trade-offs.** Arbitration adds a hop and some latency, and a too-strict policy blocks legitimate work (false denials). A too-loose policy lets unsafe calls through. Maintaining the catalogue and policies is ongoing work. The payoff is bounded, auditable, safe tool use that stays correct as the tool set scales — which a bare model cannot guarantee.

**When to use:** large or risky tool sets, multi-tenant or regulated environments, and any agent with access to consequential actions. **When not to use:** a tiny set of read-only tools where the model selects reliably and nothing can cause harm — arbitration is then pure overhead.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An operations agent with dozens of tools spanning read-only queries and consequential infrastructure actions.
- **Scenario:** As the tool set grew, the agent occasionally picked a destructive tool when a read-only one was intended.
- **Technology:** An arbiter enforcing risk-classified guardrails, argument validation, and a human gate on destructive actions; catalogue with per-tool cost/risk metadata.
- **Load:** Hundreds of tool invocations/day across a wide catalogue.
- **Results:** Representative outcomes show unsafe or wrong-tool invocations dropping sharply once arbitration was inserted, at the cost of a small latency hop and a low rate of false denials that tuning reduced.

## Observed Failure Modes
### Observed Failure Modes
- **Wrong-tool selection:** With overlapping tools, the agent picks a plausible-but-wrong one; arbitration must catch it.
- **Over-blocking:** Strict guardrails deny legitimate calls, frustrating users and stalling work.
- **Sequencing violations:** A dependent tool runs before its prerequisite, producing garbage or errors.
- **Argument injection:** Unvalidated arguments carry unsafe payloads into a tool.
- **Catalogue drift:** Stale tool metadata (cost, risk, schema) causes wrong arbitration decisions.

### Lessons Learned
Classify every tool by risk and cost up front — arbitration is only as good as its catalogue. Validate arguments before, not after, execution. Route consequential actions to a human gate rather than trying to fully automate the risk decision. Track false-denial rate as carefully as unsafe-call rate; an arbiter that blocks legitimate work will be ripped out. Keep tool metadata fresh as the catalogue evolves.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Tool-selection accuracy | > 95% | Correct tool chosen/corrected |
| Unsafe-invocation rate | → 0 | Consequential calls slipping guardrails |
| False-denial rate | < 5% | Legitimate calls wrongly blocked |
| Sequencing-error rate | < 2% | Dependents before prerequisites |
| Arbitration latency (p95) | < 100 ms | Overhead per tool call |

## Cost Metrics
Arbitration cost is mostly cheap, deterministic checks (catalogue lookup, schema validation, policy evaluation) — low latency and negligible token cost when rule-based. If selection uses a model, that adds a small call per arbitrated decision. The savings dwarf the cost: a single prevented destructive action or a blocked runaway tool loop pays for the layer many times over.

## Scaling Characteristics
Arbitration scales well with *tool count* — its whole purpose is to keep selection accuracy and safety flat as the catalogue grows, where a bare model degrades. It scales with *call volume* linearly and parallelises per call. The maintenance burden (catalogue and policy upkeep) scales with tool churn, not traffic. The arbiter must stay low-latency to avoid becoming a per-call bottleneck.

## Related Content
- **HRN-011 Security** — the harness layer providing permission and guardrail enforcement.
- **PAT-002 Supervisor Agent** — a common host for the arbitration layer.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on safe tool use and function-call guardrails for agents.

## FAQs
**Q:** Can't the model just pick the right tool itself?
**A:** With a few tools, yes. As the catalogue grows and overlaps, selection accuracy drops and a single wrong consequential call can cause harm — that's the gap arbitration fills.

**Q:** Where do guardrails like permissions live?
**A:** In the arbiter, evaluated before execution, backed by the security harness (HRN-011). Never trust the model to self-enforce.

**Q:** How do I avoid blocking legitimate work?
**A:** Track false-denial rate as a first-class KPI and tune policies toward it. An over-strict arbiter gets disabled in practice.
