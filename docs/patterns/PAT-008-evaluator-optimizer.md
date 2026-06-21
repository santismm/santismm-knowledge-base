---
id: PAT-008
title: Evaluator–Optimizer
domain: Patterns
category: Reliability
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A reliability pattern in which a generator produces output and a separate evaluator scores it against criteria, driving iterative optimisation until a quality bar is met.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-010
  - HRN-007
  - GOV-008
tags:
  - reliability
  - evaluator-optimizer
  - generator-critic
  - iterative-refinement
  - quality-gate
---

# Evaluator–Optimizer

## Executive Summary
Evaluator–Optimizer splits generation from judgement: a *generator* produces a candidate, a *separate evaluator* scores it against explicit criteria and returns actionable feedback, and the generator revises — looping until the output clears a defined bar or a budget runs out. The separation is the point. Because the evaluator is a distinct role (often a different model, prompt, or grounded check), it avoids the optimism bias of a model grading its own work. Reach for it when quality matters, criteria can be stated, and a few extra iterations are affordable.

## Key Concepts
- **Generator:** The role that produces and revises candidate outputs.
- **Evaluator:** A *separate* role that scores a candidate against criteria and returns feedback.
- **Criteria:** The explicit, enumerated standard the evaluator applies.
- **Optimisation loop:** Generate → evaluate → revise, repeated until the bar is met or budget exhausted.
- **Stopping rule:** The condition that ends the loop — bar reached, no improvement, or max iterations.

## Definition
Evaluator–Optimizer is a reliability pattern in which a generator produces an output and a separate evaluator scores it against explicit criteria and returns directed feedback; the generator uses that feedback to revise, and the cycle repeats until the output meets a defined quality bar or an iteration/cost budget is exhausted.

## Architecture Diagram
```mermaid
flowchart TD
  T[Task] --> G[Generator: produce candidate]
  G --> E[Evaluator: score vs criteria]
  E --> D{Meets bar?}
  D -->|yes| O[Accept output]
  D -->|no, budget left| F[Feedback: what to fix]
  F --> G
  D -->|no, budget exhausted| B[Return best-so-far / escalate]
  E -.grounded by.-> CR[Criteria / tests / rubric]
```

## Detailed Explanation
**Forces.** A first draft is rarely the best the system can do, but the model has no native sense of *how* its draft falls short. Two roles solve this: one that creates and one that critiques. Keeping them separate matters because a model evaluating its own output tends to over-score (the bias documented in PAT-009 / legacy "self evaluation"); an independent evaluator — a different model, a fresh prompt with no investment in the draft, or a grounded oracle — gives a sharper, less flattering signal. This pattern absorbs the *optimisation half* of the legacy self-evaluation pattern, making the judge external.

**Structure.** The *generator* emits a candidate. The *evaluator* applies enumerated *criteria* and returns not just a score but *directed feedback* — the specific deficiencies to fix. The generator revises against that feedback. A *stopping rule* ends the loop: the bar is met, improvement stalls, or the iteration/cost budget is spent. The evaluator's feedback being actionable is what separates this from a pass/fail gate — the loop *converges* rather than merely *judges*.

**Participants.** *Generator*, *evaluator* (distinct), *criteria/rubric*, *stopping rule*, and ideally a *grounding oracle* (tests, schema, retrieval) so the evaluator's scores are verifiable rather than asserted (see HRN-007 Evaluation, GOV-008 Knowledge Validation).

**Trade-offs.** Separating roles reduces optimism bias and improves convergence, at the cost of extra calls per iteration. The loop can fail to converge — oscillating or plateauing — so a budget and a stopping rule are non-negotiable. The evaluator can be miscalibrated or game-able; grounding it mitigates this. Versus PAT-010 Reflection (a single agent critiquing itself within its own context), Evaluator–Optimizer externalises the critic for less bias and more cost. Versus a plain quality gate, it adds the *revision loop* that drives improvement.

**When to use:** quality-sensitive generation with statable criteria — code that must pass tests, content meeting a style/factuality bar, structured output validated against a schema. **When NOT to use:** latency-critical single-shot paths, tasks with no expressible criteria (the evaluator has nothing to grade), or where the cost of iterations exceeds the value of marginal quality.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An automated code-generation service producing functions that must satisfy a provided test suite.
- **Scenario:** Single-shot generation often produced near-misses; a self-grading model rubber-stamped its own buggy code.
- **Technology:** A generator LLM plus a separate evaluator that ran the test suite and a static-analysis rubric, feeding failing tests back as directed feedback; capped at a few iterations.
- **Load:** ~3,000 generation requests/day.
- **Results:** Representative outcomes show test pass-rate climbing across iterations and converging within a small number of rounds, with the grounded external evaluator far outperforming model self-grading at catching real defects; cost scaled with average iteration count.

## Observed Failure Modes
- **Non-convergence:** The loop oscillates or plateaus, burning budget without crossing the bar.
- **Evaluator miscalibration:** Lenient criteria accept poor output; harsh criteria reject good output.
- **Feedback that isn't actionable:** Scores without specific deficiencies give the generator nothing to fix.
- **Collusion / shared blind spots:** Generator and evaluator share a weakness (e.g. same base model), so both miss the same error.
- **Budget blow-out:** No iteration cap lets a hard task consume unbounded calls.

### Lessons Learned
Keep the evaluator genuinely separate and, wherever possible, grounded in something executable — tests, schema, retrieval — so its verdict is verifiable, not asserted. Demand *directed* feedback, not a bare score; the loop only converges if each round knows what to fix. Always set an iteration and cost budget with a "return best-so-far or escalate" exit. Watch for shared blind spots: when generator and evaluator share a base model, vary the evaluator's prompt, model, or grounding to break correlated failure.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Final pass rate | > 95% | Output meeting the bar at loop exit |
| Iterations to converge (median) | ≤ 3 | Fewer is cheaper |
| Evaluator calibration | > 0.7 | Score vs ground truth correlation |
| Non-convergence rate | < 10% | Runs hitting budget without passing |
| Cost multiplier | ~iterations × 2 | Generate + evaluate per round |

## Cost Metrics
Each iteration costs a generation call plus an evaluation call, so total cost scales with the iteration count — roughly 2× per round. The lever is convergence speed: actionable feedback and a well-calibrated grounded evaluator cut the number of rounds, which is where most of the cost lives. Grounding tools (test runners, validators) are cheap relative to model calls and sharply reduce wasted iterations, so they pay for themselves.

## Scaling Characteristics
The pattern parallelises across independent tasks — each loop is self-contained — so fleet cost grows linearly with traffic times the average iteration count. Within a task the loop is serial by nature. The key scaling concern is *evaluator quality at scale*: as the task distribution widens, criteria drift and the evaluator needs periodic recalibration against fresh labelled data (HRN-007). For high throughput, cap iterations tightly and route persistent non-convergers to human escalation rather than letting them churn.

## Related Content
- **PAT-010 Reflection** — single-agent self-critique; Evaluator–Optimizer externalises the critic.
- **HRN-007 Evaluation** — supplies rubrics, graders, and calibration labels.
- **GOV-008 Knowledge Validation** — grounds the evaluator's criteria in verifiable facts.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on generator–critic loops and LLM-as-judge with grounding.

## FAQs
**Q:** How is this different from Reflection (PAT-010)?
**A:** Reflection has a single agent critique and revise within its own context. Evaluator–Optimizer uses a *separate* evaluator, which reduces optimism bias and gives a sharper signal — at the cost of extra calls.

**Q:** What stops the loop from running forever?
**A:** A stopping rule plus an iteration and cost budget. When the bar isn't met within budget, return the best candidate so far or escalate — never loop unbounded.

**Q:** Why ground the evaluator in tests or schema?
**A:** Ungrounded scoring drifts toward flattery and is game-able. Grounding makes the verdict verifiable, so the loop converges on real quality rather than on satisfying a vibe.
