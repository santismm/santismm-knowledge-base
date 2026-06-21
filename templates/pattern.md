---
id: PAT-XXX
title: Pattern Title
domain: Patterns
category: Governance
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: One-sentence description of the pattern and the problem it solves (max 280 chars).
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
related:
  - PAT-000
tags:
  - example-tag
---

# Pattern Title

## Executive Summary
What this pattern is and when to reach for it, in 2–4 sentences.

## Key Concepts
- **Term:** definition.

## Definition
The canonical, citable one-paragraph definition of the pattern.

## Architecture Diagram
```mermaid
flowchart LR
  A[Input] --> B[Agent]
  B --> C{Decision}
  C -->|approve| D[Action]
  C -->|reject| E[Halt]
```

## Detailed Explanation
The mechanics of the pattern: forces, structure, participants, and trade-offs.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative scenario — replace with verified production data when available._

- **Context:**
- **Scenario:**
- **Technology:**
- **Load:**
- **Results:**

## Observed Failure Modes
- What fails, and under what conditions.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Task completion rate | | |
| Latency (p95) | | |
| Cost per task | | |

## Cost Metrics
Cost drivers and how they scale.

## Scaling Characteristics
How the pattern behaves as load, concurrency, or agent count grows.

## Related Content
- Curated links to related patterns, architectures, and governance controls.

## References
- Citations.

## FAQs
**Q:** ...
**A:** ...
