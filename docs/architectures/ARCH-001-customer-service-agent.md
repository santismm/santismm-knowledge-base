---
id: ARCH-001
title: Customer Service Agent
domain: Architectures
category: Reference Architecture
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A RAG-grounded support agent that answers customer questions from knowledge bases, executes account tools under approval, and escalates to humans when confidence or policy thresholds are breached.
evidence_level: theoretical
confidence_level: medium
source_type:
  - industry_observation
  - personal_experience
related:
  - ARCH-002
  - PAT-005
  - PAT-011
  - PAT-012
  - PAT-013
  - GOV-005
  - GOV-007
tags:
  - reference-architecture
  - customer-service
  - rag
  - escalation
  - tool-use
---

# Customer Service Agent

## Executive Summary
The Customer Service Agent automates the long tail of customer support — order status, account changes, troubleshooting, returns — by combining retrieval-augmented generation over the company knowledge base with controlled access to operational tools (CRM, order management, billing). It resolves common requests end to end while routing anything ambiguous, risky, or low-confidence to a human agent. The value is faster resolution, 24/7 coverage, lower cost-per-contact, and consistent, policy-compliant answers, with humans reserved for the cases that genuinely need judgment.

## Key Concepts
- **Retrieval-augmented generation (RAG):** grounding every answer in retrieved, citable knowledge-base passages rather than the model's parametric memory.
- **Tool arbitration:** deciding which operational tool (if any) to invoke, with what arguments, and whether the action requires approval.
- **Confidence gating:** using retrieval scores, self-evaluation, and policy rules to decide between answering, asking, acting, or escalating.
- **Escalation:** a clean, context-preserving hand-off to a human agent when the system cannot or should not proceed autonomously.
- **Conversation memory:** durable per-customer context that persists across sessions and channels.

## Definition
A single-tenant-per-customer conversational architecture in which an orchestrator mediates between a customer, a RAG knowledge layer, a set of governed account-action tools, durable memory, and a human escalation path — answering grounded questions directly and performing side-effecting actions only through arbitration and, where required, human approval.

## Architecture Diagram
```mermaid
flowchart TB
  subgraph Channels
    U[Customer]
  end
  U -->|message| GW[Channel Gateway / Auth]
  GW --> O{Orchestrator}

  subgraph Guardrails
    GR1[Input Filter / PII Redaction]
    GR2[Output Policy Check]
  end
  GW --> GR1 --> O
  O --> GR2 --> U

  subgraph Knowledge
    RET[Retriever] --> VDB[(Vector KB)]
    RET --> KGRAPH[(Product / Policy Docs)]
  end
  O -->|query| RET
  RET -->|grounded passages| O

  subgraph Memory
    STM[(Session Memory)]
    LTM[(Long-Term Customer Memory)]
  end
  O <--> STM
  O <--> LTM

  subgraph ToolArbitration[Tool Arbitration Layer]
    ARB{Tool Arbiter}
    ARB --> CRM[(CRM API)]
    ARB --> OMS[(Order Mgmt API)]
    ARB --> BILL[(Billing API)]
  end
  O -->|proposed action| ARB
  ARB -->|side-effecting action| APR[Human Approval Gate]
  APR -->|approved| CRM

  O -->|low confidence / policy trip| ESC[Escalation Router]
  ESC --> HUMAN[Human Support Agent]
  HUMAN -->|resolution + feedback| LTM

  O --> OBS[(Telemetry / Audit Log)]
  ARB --> OBS
  ESC --> OBS
```

## Detailed Explanation
**Components.** A *channel gateway* authenticates the customer and normalizes input across web chat, email, and voice. The *orchestrator* is the control loop: it classifies intent, retrieves grounding, decides whether to answer, ask, act, or escalate, and assembles the response. The *retriever* serves grounded passages from a vector knowledge base plus structured policy/product docs. The *tool arbitration layer* is the only path to side-effecting account operations. *Memory* spans short-term session state and long-term per-customer history. *Guardrails* redact PII on input and enforce policy on output. The *escalation router* hands conversations to humans with full context.

**Data flow.** A message enters through the gateway, is redacted and authenticated, and reaches the orchestrator. For an informational request, the orchestrator queries the retriever, grounds the answer in returned passages, runs an output policy check, and replies with citations. For an account action, the orchestrator emits a *proposed* tool call rather than executing directly.

**Control flow.** The orchestrator gates on confidence: high-confidence, grounded, read-only answers go straight to the customer; any side-effecting action passes through the tool arbiter and — for irreversible or high-value operations (refunds above threshold, cancellations, address changes) — a human approval gate. Low retrieval confidence, repeated failed turns, detected frustration, or policy categories (legal, fraud, complaints) trigger escalation.

**Patterns composed.** This architecture composes **PAT-005 Routing** (selecting and authorizing the right operational tool), **PAT-011 Human Approval Gate** (approval gate for sensitive actions), **PAT-012 Human Escalation** (context-preserving hand-off to support agents), and **PAT-013 Long-Term Memory** (durable per-customer context across sessions). Retrieval and self-checking behavior align with **PAT-010 Reflection** for knowledge-grounded answering.

**Governance controls.** **GOV-005 Agent Governance Controls Checklist** applies to tool registration, action allow-lists, audit logging, and the PII redaction guardrails. **GOV-007 Human Oversight Policy** defines the approval thresholds, the escalation triggers, and the requirement that high-impact actions remain human-confirmable. Every action and escalation is written to an immutable audit log.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** industry_observation
>
> _Illustrative, representative scenario — not a verified production deployment._

- **Context:** A mid-size e-commerce retailer with ~40k monthly support contacts across chat and email.
- **Scenario:** Deflecting order-status, returns, and account-update contacts while preserving human handling for complaints and fraud.
- **Technology:** Hosted LLM with function calling, a managed vector store over help-center and policy content, CRM/OMS/billing connectors behind an arbitration layer.
- **Load:** Peaks of ~150 concurrent conversations; ~1,300 contacts/day routed to the agent.
- **Results (representative ranges):** ~55–70% autonomous resolution of in-scope contacts, ~30–45% escalation, p95 first-response latency in the low single-digit seconds, and a measurable reduction in cost-per-contact. Figures are illustrative.

## Observed Failure Modes
- **Confident hallucination on thin retrieval:** when the KB lacks coverage, the model answers plausibly but wrongly; mitigated by abstain-and-escalate on low retrieval scores.
- **Unauthorized or over-scoped actions:** the agent attempts a tool call outside its allow-list; contained by the arbitration layer and approval gates.
- **Escalation thrashing:** premature hand-offs erode deflection, while late hand-offs frustrate customers; both stem from poorly tuned confidence thresholds.
- **Stale memory:** outdated customer context (old address, closed account) leads to wrong actions.
- **Prompt injection via customer content:** malicious input embedded in a message attempts to subvert tool use; mitigated by input filtering and tool allow-lists.

### Lessons Learned
- Treat retrieval confidence as a first-class control signal, not a logging artifact — wire it directly into the answer/ask/act/escalate decision.
- Make every side-effecting action reversible or approval-gated by default; expand autonomy only after measured precision.
- Preserve full conversation context on escalation; human agents abandon tools that force them to restart from zero.
- Continuously feed resolved-by-human transcripts back into KB gap analysis.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Autonomous resolution rate | 55–70% | Of in-scope contacts, no human touch |
| Escalation precision | > 85% | Escalations a human agrees were warranted |
| Grounded-answer rate | > 95% | Answers with valid KB citations |
| First-response latency (p95) | < 4 s | Time to first customer-visible token batch |
| CSAT (agent-handled) | within 5 pts of human | Post-contact survey |
| Containment safety incidents | 0 critical | Unauthorized side-effecting actions |
| Cost per contact | 40–70% below human | Blended LLM + infra cost |

## Cost Metrics
Primary cost drivers are LLM tokens (inflated by retrieved context and multi-turn history), retrieval/vector-store queries, and tool-call API costs. Context compression and tight retrieval top-k bound token spend; caching of frequent answers and KB embeddings reduces recompute. Human escalation cost is the dominant variable — every avoided escalation is the main ROI lever, so tuning escalation precision directly governs unit economics.

## Scaling Characteristics
Conversations are largely independent, so throughput scales horizontally across stateless orchestrator workers; session and long-term memory live in shared stores. The vector index and tool APIs are the shared bottlenecks under burst load and benefit from read replicas, caching, and rate-limiting. Statefulness is concentrated in memory stores, which must be partitioned per customer for isolation and cleanly evicted to honor retention policy.

## Related Content
- Patterns: PAT-005 Routing, PAT-011 Human Approval Gate, PAT-012 Human Escalation, PAT-013 Long-Term Memory.
- Governance: GOV-005 Agent Governance Controls Checklist, GOV-007 Human Oversight Policy.
- Related architecture: ARCH-002 Enterprise Knowledge Assistant (shared RAG foundation).

## References
- Internal pattern library: PAT-005, PAT-011, PAT-012, PAT-013.
- Governance: GOV-005, GOV-007.
- Industry practice on RAG-grounded support agents and deflection metrics (industry observation).

## FAQs
**Q:** How does the agent avoid making things up?
**A:** It only answers from retrieved KB passages and abstains or escalates when retrieval confidence is low; answers carry citations and pass an output policy check.

**Q:** Can it change a customer's account autonomously?
**A:** Read actions, yes; side-effecting actions go through tool arbitration, and high-impact ones (refunds over threshold, cancellations) require human approval per GOV-007.

**Q:** What happens when it escalates?
**A:** The full conversation, retrieved context, and any proposed actions are handed to a human agent so they continue rather than restart.
