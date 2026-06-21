---
id: PAT-005
title: Routing
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern that classifies an input and dispatches it to the best-fit specialist prompt, model, or tool — including safe arbitration when many tools could apply.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - HRN-011
  - HRN-010
tags:
  - orchestration
  - routing
  - classification
  - tool-selection
  - arbitration
---

# Routing

## Executive Summary
Routing classifies an incoming request and dispatches it to the handler best suited to it — a specialist prompt, a cheaper or stronger model, or a particular tool. By separating the *decide-where* step from the *do-the-work* step, each specialist stays focused and the system avoids forcing one generalist to cover every case. Routing also governs *tool arbitration*: choosing safely among many candidate tools and preventing wrong or dangerous selections. This pattern absorbs the legacy "tool arbitration" pattern.

## Key Concepts
- **Router:** The classifier that inspects the input and selects a destination.
- **Specialist:** A prompt, model, or tool tuned for one class of input.
- **Tool arbitration:** Choosing safely among multiple applicable tools, with guardrails.
- **Confidence + fallback:** The router's certainty and the default path when it is unsure.
- **Routing taxonomy:** The defined set of classes a router can emit — closed, not open-ended.

## Definition
Routing is an orchestration pattern in which a router classifies an input against a defined taxonomy and dispatches it to the most appropriate specialist prompt, model, or tool — including arbitrating safely among multiple candidate tools — while applying confidence thresholds and a fallback path for inputs it cannot confidently classify.

## Architecture Diagram
```mermaid
flowchart TD
  I[Input] --> R[Router: classify]
  R --> C{Confidence >= threshold?}
  C -->|no| FB[Fallback handler / human]
  C -->|yes| K{Class}
  K -->|billing| S1[Specialist: billing prompt]
  K -->|technical| S2[Specialist: strong model]
  K -->|action| TA[Tool arbiter]
  TA --> G{Tool allowed + args valid?}
  G -->|no| FB
  G -->|yes| T[Invoke selected tool]
  S1 --> O[Response]
  S2 --> O
  T --> O
```

## Detailed Explanation
**Forces.** One generalist prompt or model handling every input is a compromise: it over-pays (a strong model on trivial requests), under-serves (a weak prompt on hard ones), and dilutes its instructions across unrelated cases. Routing lets you keep many sharp specialists and pick the right one per input. The same problem appears at tool level — an agent with many tools must choose one, and a wrong or unsafe choice (destructive action, wrong API) is costly.

**Structure.** A *router* — a classifier, which may be a small model, embeddings, or rules — maps the input to a class in a *closed taxonomy*, then dispatches to the matching specialist. Two design choices matter most: a *confidence threshold* below which the router defers to a *fallback* (a safe default or a human), and, for tool dispatch, an *arbiter* that validates the selected tool is permitted for this context and that its arguments are well-formed before invocation (see HRN-011 Security).

**Participants.** The *router/classifier*, the *taxonomy*, the *specialists* (prompts/models/tools), a *tool arbiter* with an allow-list and arg validation, and a *fallback path*. Routing frequently sits as a step inside other patterns — a node in a chain (PAT-004) or the first move of an orchestrator (PAT-002).

**Trade-offs.** Routing improves quality and cost by matching work to the right handler, and makes behaviour legible — you can log which class each input took. But it adds a classification step that can be wrong, and a misroute sends the input to a handler that confidently mishandles it. Closed taxonomies must be maintained as new input types appear, or unseen inputs get force-fit. For tools, arbitration trades a little latency for a large safety gain. Distinguish Routing (pick *one* of N at the front) from Parallelization-voting (run *several* and aggregate).

**When to use:** heterogeneous inputs that benefit from specialised handling; cost optimisation (cheap model for easy cases); and safe selection among many tools. **When NOT to use:** homogeneous inputs one handler serves fine (router is overhead), or when misclassification risk on a critical path outweighs the benefit — there, prefer running specialists in parallel and selecting.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** A customer-support assistant fronting billing, technical, and account-action workflows, each with its own tools.
- **Scenario:** A single mega-prompt handled all intents poorly and occasionally invoked a destructive account tool on the wrong request.
- **Technology:** A lightweight classifier routed by intent; an arbiter gated account-action tools behind an allow-list and argument validation, deferring low-confidence inputs to a human.
- **Load:** ~6,000 conversations/day.
- **Results:** Representative outcomes show specialised handling improving per-intent answer quality and routing easy cases to a cheaper model for cost savings, while tool arbitration eliminated the class of wrong-tool invocations by blocking unvalidated or disallowed calls.

## Observed Failure Modes
- **Misclassification:** The router picks the wrong class; the input is confidently mishandled downstream.
- **Taxonomy gaps:** An input type not in the taxonomy is force-fit to the nearest class.
- **Overconfident routing:** No confidence threshold means low-certainty inputs still get committed to a path.
- **Unsafe tool selection:** The arbiter lets a destructive or wrong tool fire without validation.
- **Fallback neglect:** No defined default path, so unclassifiable inputs error out or silently drop.

### Lessons Learned
Always define a fallback and a confidence threshold — the router's job includes knowing when it doesn't know. Keep the taxonomy closed and curated; review misroute logs to find missing classes. For tools, never let the model's selection be the last word: gate every tool behind an allow-list and validate arguments before invocation (HRN-011). Log the chosen class on every request so misrouting is observable, and route easy cases to cheaper handlers to capture the cost win that justifies the pattern.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Routing accuracy | > 95% | Correct class selected |
| Tool-arbitration safety | 100% | No disallowed/invalid tool fires |
| Fallback rate | < 10% | Inputs deferred for low confidence |
| Cost saving | Tracked | Easy cases on cheaper handlers |
| Router latency (p95) | Low | Classification is cheap |

## Cost Metrics
The router adds one cheap classification step — a small model, embeddings, or rules — typically a fraction of the cost of the specialist it dispatches to. The pattern usually *saves* money net: routing easy inputs to cheaper models and reserving strong models for hard cases more than offsets the router's overhead. Tool arbitration adds negligible cost (validation is code) for a large reduction in the expected cost of unsafe actions.

## Scaling Characteristics
Routing scales horizontally — each request is classified and dispatched independently, statelessly. Adding specialists or tools widens the taxonomy without changing the router's per-request cost much, though classification accuracy can erode as the number of classes grows, eventually warranting hierarchical routing (route to a sub-router). The arbiter's allow-list scales with the tool inventory and is the natural place to enforce least-privilege as the fleet's tool surface expands.

## Related Content
- **PAT-002 Orchestrator–Workers** — often uses routing as its first dispatch step.
- **HRN-011 Security** — supplies tool allow-lists and argument validation for arbitration.
- **HRN-010 Orchestration** — the harness running routers, specialists, and arbiters.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on intent routing, model routing, and safe tool selection.

## FAQs
**Q:** What's the difference between Routing and Orchestrator–Workers?
**A:** Routing picks *one* handler for the whole input up front. Orchestrator–Workers *decomposes* the task into many subtasks and synthesises them. Routing is a single dispatch decision; it often becomes the orchestrator's first step.

**Q:** How does Routing make tool use safe?
**A:** The arbiter validates that the selected tool is on an allow-list for this context and that its arguments are well-formed *before* invocation, deferring anything uncertain to a fallback or human (HRN-011).

**Q:** What happens to inputs the router can't classify?
**A:** They go to the fallback path — a safe default handler or a human — triggered whenever router confidence falls below threshold. A router without a fallback is incomplete.
