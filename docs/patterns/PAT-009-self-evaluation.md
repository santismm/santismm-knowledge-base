---
id: PAT-009
title: Self Evaluation
domain: Patterns
category: Reliability
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: A reliability pattern in which an agent scores its own output against an explicit rubric or criteria set, emitting a quality signal that gates acceptance, triggers revision, or routes to a human.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-003
  - HRN-007
  - PAT-015
tags:
  - reliability
  - self-evaluation
  - rubric
  - scoring
  - quality-gate
---

# Self Evaluation

## Executive Summary
Self Evaluation has an agent grade its own output against an explicit rubric and emit a structured quality signal — a score, a pass/fail, or a per-criterion breakdown — before that output is accepted. It converts an opaque "the model said so" into a gateable number that other patterns can act on: revise, escalate, or release. Reach for it whenever you need a cheap, in-band quality estimate and the criteria can be stated concretely.

## Key Concepts
- **Rubric:** The explicit, enumerated criteria the output is graded against.
- **Scorer:** The role that applies the rubric and emits a score or verdict.
- **Quality signal:** The structured output of evaluation — score, confidence, per-criterion flags.
- **Acceptance threshold:** The cut-off above which output is released without further action.
- **Grounding:** Anchoring the score to objective evidence (tests, schema, retrieved facts) rather than self-assertion.
- **Calibration:** The degree to which reported scores match true quality.

## Definition
Self Evaluation is a reliability pattern in which an agent applies an explicit rubric to its own output and emits a structured quality signal — typically a numeric score and per-criterion verdicts — that downstream logic uses to accept, revise, or escalate the result.

## Architecture Diagram
```mermaid
flowchart TD
  T[Task] --> G[Produce output]
  G --> E[Self-evaluate against rubric]
  E --> S[Quality signal: score + flags]
  S --> D{Score >= threshold?}
  D -->|yes| O[Release output]
  D -->|no, revisable| R[Revise / regenerate]
  R --> E
  D -->|no, hard fail| H[Escalate to human]
  E -.grounded by.-> RUB[Rubric / tests / retrieved facts]
```

## Detailed Explanation
**Forces.** Agents return answers with uniform confidence regardless of actual quality; there is no native signal that says "this one is shaky." Self Evaluation manufactures that signal in-band, cheaply, without a second model or a human. The risk is that a model grading itself is poorly calibrated — it tends to over-score — so the number is only as trustworthy as its grounding.

**Structure.** A *scorer* role applies a *rubric* to the produced output. The rubric must be enumerated and concrete: "cites a source for every factual claim," "passes the JSON schema," "answers all three sub-questions," not "is good." The scorer emits a *quality signal* — ideally per-criterion booleans plus an aggregate — which downstream logic compares against an *acceptance threshold*.

**Participants.** *Producer* (may be the same model), *scorer*, *rubric*, *threshold policy*, and an optional *grounding oracle* (test runner, validator, retrieval) that makes the score verifiable rather than asserted.

**Trade-offs.** Self Evaluation is far cheaper than a separate critic or a human, and it gives a number you can threshold and log. But self-grading is biased optimistic; without grounding it drifts toward rubber-stamping. The pattern is a *gate*, not a *fixer* — pair it with PAT-003 Reflection Loop to actually improve low-scoring output, or with PAT-008 Human Escalation to route it. Distinguish it from a separate critic model (lower bias, higher cost): Self Evaluation deliberately accepts some bias for low latency and cost.

**When to use:** confidence-gating before a costly action, deciding whether to escalate, ranking candidates, and feeding scores to a reflection loop. **When not to use:** as the sole quality bar for high-stakes irreversible actions — there, use an independent grader or human (PAT-001).

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** Enterprise knowledge assistant answering employee policy questions.
- **Scenario:** Some answers were confidently wrong; the team needed a signal to suppress or escalate low-quality answers rather than ship them all.
- **Technology:** LLM producer + same model as scorer, rubric requiring a cited source per claim and a schema check; answers below threshold routed to human review.
- **Load:** ~2,000 questions/day.
- **Results:** Representative outcomes show that grounding the rubric in citation presence and schema validity produced a usefully calibrated gate, with a meaningful share of low-quality answers caught before release; ungrounded "rate your confidence" scoring was near-useless by comparison.

## Observed Failure Modes
- **Optimism bias:** The model systematically over-scores its own work, so the gate leaks errors.
- **Rubric gaming:** The scorer satisfies the letter of each criterion while missing the intent.
- **Ungrounded scoring:** "How confident are you?" yields a number uncorrelated with truth.
- **Threshold drift:** A static threshold becomes mis-tuned as the task distribution shifts.
- **Single-axis collapse:** Aggregating many criteria into one number hides which one failed.

### Lessons Learned
Ground every criterion in something checkable or the score is theatre. Prefer per-criterion verdicts over a single opaque number — they are debuggable and feed revision precisely. Calibrate the threshold against a labelled holdout, and revisit it as the workload changes. Treat the self-score as a *triage* signal, not a verdict: use it to decide who or what looks closer, not to declare the answer correct.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Score–quality correlation | > 0.6 | Calibration against labelled data |
| False-accept rate | < 5% | Bad output scored above threshold |
| False-escalate rate | < 15% | Good output needlessly escalated |
| Evaluation latency (p95) | < generation latency | Should be cheap |
| Cost overhead | 1.2–1.5x | Vs ungated baseline |

## Cost Metrics
The dominant cost is the extra scoring call (or extra tokens if scoring shares the generation call). Grounding tools — validators, test runners, retrieval — are cheap relative to model calls and sharply improve the score-to-quality correlation, so they pay for themselves by reducing both false accepts and wasted downstream work. Cost is roughly one extra short model invocation per task.

## Scaling Characteristics
Self Evaluation scales per-task and parallelises trivially across independent tasks — each evaluation is local and stateless. Its overhead is a near-constant multiplier on per-task cost, so the fleet footprint grows linearly with traffic. Calibration, however, is a *fleet-level* concern: thresholds drift as the workload distribution shifts, so periodic recalibration against fresh labels is required as scale and use cases grow.

## Related Content
- **PAT-003 Reflection Loop** — consumes the self-evaluation score to drive revision.
- **PAT-015 Knowledge Validation** — verifies facts the rubric scores against.
- **HRN-007 Evaluation** — the harness layer supplying rubrics, graders, and labels.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on LLM-as-judge and self-grading calibration.

## FAQs
**Q:** Why not just use a separate critic model?
**A:** A separate critic is less biased but costs more and adds latency. Self Evaluation trades some calibration for being cheap and in-band; use a separate grader for high-stakes decisions.

**Q:** How do I stop the model from over-scoring itself?
**A:** Ground every rubric criterion in an objective check and grade per-criterion, not as a single vibe. Calibrate the threshold against labelled examples.

**Q:** Is a self-score a guarantee of correctness?
**A:** No. It is a triage signal. Treat it as evidence about where to look, not as a verdict that the answer is right.
