---
id: PAT-010
title: Reflection
domain: Patterns
category: Reliability
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A reliability pattern in which an agent critiques its own draft output against explicit criteria and revises it across one or more iterations before returning a result.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-008
  - HRN-007
tags:
  - reliability
  - reflection
  - self-critique
  - revision
  - quality
---

# Reflection

## Executive Summary
Reflection has an agent produce a draft, critique that draft against explicit criteria, and revise — repeating until the critique is satisfied or a budget is exhausted. It trades extra compute for higher quality and fewer errors on tasks where a first pass is unreliable. Reach for it when correctness matters more than latency and the failure modes are detectable by inspection.

## Key Concepts
- **Generator:** The role that produces the draft answer.
- **Critic:** The role that evaluates the draft against criteria and emits actionable feedback.
- **Revision:** The act of rewriting the draft to address the critique.
- **Stopping criterion:** The condition that ends the loop — critique satisfied, score threshold met, or iteration budget spent.
- **Critique grounding:** Anchoring the critic to concrete rubrics, tests, or tool outputs rather than vague self-assessment.

## Definition
Reflection is a reliability pattern in which an agent alternates between a generation step and a critique step — using the critique to drive a revision — over one or more iterations, terminating when the output meets an explicit quality bar or a bounded iteration budget is reached.

## Architecture Diagram
```mermaid
flowchart TD
  T[Task] --> G[Generate draft]
  G --> C[Critique against criteria]
  C --> D{Meets bar?}
  D -->|yes| O[Return output]
  D -->|no, budget left| R[Revise draft]
  R --> C
  D -->|no, budget spent| O
  C -.grounded by.-> RUB[Rubric / tests / tool checks]
```

## Detailed Explanation
**Forces.** A single forward pass is fast but error-prone: the model commits to its first plausible answer with no chance to catch mistakes. Reflection adds a second perspective — the critic — at the cost of more calls. The danger is that an *ungrounded* critic, asked merely to "review your work," produces sycophantic or hallucinated feedback and either rubber-stamps errors or thrashes.

**Structure.** Two logical roles, generator and critic, loop. They may be the same model with different prompts or two distinct models (a separate critic reduces self-confirmation bias). The critic must be *grounded* — given a rubric, executable tests, retrieved facts, or tool output — so its feedback is verifiable, not vibes. Each iteration applies feedback and re-critiques.

This pattern is **single-agent self-critique**: the same agent generates and critiques within one loop, and it absorbs part of the legacy **self evaluation** case (scoring a draft against criteria to drive revision). When the evaluator is a *separate* agent that scores a generator's output and the two are optimised against each other, that is the distinct PAT-008 Evaluator–Optimizer variant.

**Participants.** *Generator*, *critic*, a *rubric or oracle* that grounds the critique, and a *budget controller* that caps iterations.

**Trade-offs.** Quality improves but with diminishing returns — most of the gain comes in the first one or two revisions; further loops mostly burn tokens. Latency and cost multiply by the iteration count. Without grounding, reflection can *degrade* output (the critic invents problems and the generator "fixes" correct text). It works best where errors are detectable: code (run tests), math (check), structured output (validate schema), and writing against a rubric.

**When to use:** code generation with tests, factual writing with retrieval, structured extraction with schema validation, and any high-stakes single-shot answer. **When not to use:** latency-critical paths, tasks with no objective quality signal, or trivially correct tasks where reflection only adds cost.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** Automated generation of SQL queries from natural-language analytics requests.
- **Scenario:** First-pass queries were often syntactically valid but semantically wrong; a critic grounded by a dry-run and schema check caught most.
- **Technology:** LLM generator + LLM critic with access to the database schema and an EXPLAIN/dry-run tool; max 2 revisions.
- **Load:** ~500 query requests/day.
- **Results:** Representative outcomes show a meaningful reduction in incorrect queries reaching users after 1–2 grounded revisions, with most of the benefit captured in the first revision and cost rising roughly with iteration count.

## Observed Failure Modes
- **Sycophantic critique:** An ungrounded critic praises wrong answers; the loop adds cost without quality.
- **Thrashing:** The critic flip-flops between two answers across iterations, never converging.
- **Over-correction:** The critic invents flaws in a correct draft, and revision makes it worse.
- **Budget blowout:** No iteration cap means a hard task loops until cost or context is exhausted.
- **Critic = generator blind spot:** When the same model critiques itself, shared biases hide the same errors in both roles.

### Lessons Learned
Ground the critic in something objective — tests, schemas, retrieved facts — or it becomes theatre. Cap iterations at two to three; the marginal quality after that rarely justifies the cost. Prefer a distinct critic model or at least a sharply different critic prompt to break self-confirmation. Always keep the best-scoring draft, not merely the last one.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Quality uplift vs single-pass | +10–30% | Task-dependent |
| Convergence rate | > 90% | Loops that hit the bar within budget |
| Avg iterations to accept | 1–2 | Higher signals weak generation or grounding |
| Cost multiplier | 2–3x | Vs single-pass baseline |
| Regression rate | < 5% | Revisions that worsened a correct draft |

## Cost Metrics
Cost scales linearly with iterations: each loop is a generate + critique pair, so a 2-revision loop is roughly 3–5x the calls of a single pass. The dominant lever is the iteration cap plus an *early-exit* on a satisfied critique. Grounding tools (test runners, validators) are cheap relative to the model calls and pay for themselves by ending loops sooner.

## Scaling Characteristics
Reflection scales per-task, not per-fleet: it multiplies the cost of *each* task by the iteration count, so its footprint grows linearly with traffic. It parallelises trivially across independent tasks. The serial dependency within a task (generate → critique → revise) means it cannot be sped up by adding machines — only by reducing iterations through better grounding and stopping criteria.

## Related Content
- **PAT-008 Evaluator–Optimizer** — the separate-evaluator variant, where a distinct agent scores the generator's output.
- **HRN-007 Evaluation** — the harness layer providing rubrics and graders.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on self-critique and iterative refinement in LLM agents.

## FAQs
**Q:** How many iterations should I allow?
**A:** Usually two to three. Most quality gain lands in the first revision; beyond three it is mostly wasted tokens.

**Q:** Can the same model be both generator and critic?
**A:** Yes, but it shares blind spots. A distinct critic model or a sharply different critic prompt catches more — and a fully separate evaluator is PAT-008 Evaluator–Optimizer.

**Q:** What stops reflection from making good output worse?
**A:** Grounding the critic in objective signals (tests, schemas, facts) and keeping the best-scoring draft rather than the last one.
