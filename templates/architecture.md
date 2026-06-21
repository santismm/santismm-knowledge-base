---
id: ARCH-XXX
title: Architecture Title
domain: Architectures
category: Reference Architecture
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: One-sentence description of the reference architecture and the use case it serves (max 280 chars).
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
related:
  - PAT-001
tags:
  - reference-architecture
---

# Architecture Title

## Executive Summary
The use case, the shape of the solution, and the value it delivers.

## Key Concepts
- **Term:** definition.

## Definition
The canonical one-paragraph description of this reference architecture.

## Architecture Diagram
```mermaid
flowchart TB
  U[User] --> O[Orchestrator]
  O --> A1[Agent A]
  O --> A2[Agent B]
  A1 --> T[(Tools / APIs)]
  A2 --> M[(Memory)]
```

## Detailed Explanation
Components, data flow, control flow, and the patterns this architecture composes.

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
- Failure conditions observed for this class of system.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Task completion rate | | |
| Latency (p95) | | |
| Cost per task | | |
| ROI | | |

## Cost Metrics
Cost model and primary cost drivers.

## Scaling Characteristics
Throughput, concurrency, and statefulness behaviour at scale.

## Related Content
- Patterns composed, governance controls applied.

## References
- Citations.

## FAQs
**Q:** ...
**A:** ...
