# Contributing

This repository is the **single source of truth** for the Santismm Knowledge
Platform. It is engineered to be consumed by humans *and* by AI agents, so
structure and provenance are enforced.

## Before you write

Read [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md). It is the contract. The
machine-readable version is [`schema/ontology.json`](schema/ontology.json).

## Authoring a document

1. Copy the right template from [`templates/`](templates/):
   - `templates/pattern.md` → `docs/patterns/PAT-XXX-slug.md`
   - `templates/architecture.md` → `docs/architectures/ARCH-XXX-slug.md`
   - `templates/governance.md` → `docs/governance/GOV-XXX-slug.md`
2. Allocate the next free `id` in that domain. IDs are never reused.
3. Fill every required frontmatter field honestly — especially
   `evidence_level` and `confidence_level`. Do not label illustrative examples
   as verified production data.
4. Follow the canonical section order.
5. Declare relationships in `related`. Back-links are generated automatically.

## Local checks

```bash
pip install pyyaml
python scripts/validate.py      # must exit 0
python scripts/generate.py      # regenerates generated/ and site/
```

`make all` runs both. A pull request will not be merged while
`scripts/validate.py` reports errors.

## The evidence rule

Every document of consequence carries a Production Evidence block, Observed
Failure Modes, and Lessons Learned. If you have no evidence, say so and set
`evidence_level: theoretical`. Depth over volume; production reality over
theory.

## What not to do

- Do not edit anything under `generated/` or `site/` by hand — CI overwrites it.
- Do not edit satellite repositories directly — they are mirrors.
- Do not publish content that does not clearly belong to one of the three
  pillars.
