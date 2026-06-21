#!/usr/bin/env python3
"""Validate the knowledge corpus against the ontology contract.

Checks, per docs/CONVENTIONS.md:
  - frontmatter present and parseable
  - all required fields present
  - enum fields hold legal values
  - id is unique, well-formed, and matches its domain/prefix and directory
  - dates are valid and updated >= created
  - summary within length limit
  - related references point to existing ids
  - canonical section headings appear in the correct order

Exit code 0 = clean, 1 = errors found. Designed to run in CI on every commit.
"""
from __future__ import annotations

import re
import sys

import kb

CANONICAL_SECTIONS = [
    "Executive Summary",
    "Key Concepts",
    "Definition",
    "Architecture Diagram",
    "Detailed Explanation",
    "Production Evidence",
    "Observed Failure Modes",
    "KPIs",
    "Cost Metrics",
    "Scaling Characteristics",
    "Related Content",
    "References",
    "FAQs",
]

ID_RE = re.compile(r"^([A-Z]+)-(\d{3})$")


def main() -> int:
    schema = kb.load_schema()
    enums = schema["enums"]
    required = schema["required_fields"]
    prefixes = schema["id_prefixes"]
    domain_dirs = schema["domain_directories"]
    summary_max = schema["limits"]["summary_max_chars"]

    docs = kb.load_corpus()
    index = kb.build_index(docs)

    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: dict[str, str] = {}

    def err(doc: kb.Doc, msg: str) -> None:
        errors.append(f"{doc.rel_path}: {msg}")

    def warn(doc: kb.Doc, msg: str) -> None:
        warnings.append(f"{doc.rel_path}: {msg}")

    if not docs:
        print("No knowledge documents found under docs/ — nothing to validate.")
        return 0

    for doc in docs:
        meta = doc.meta

        # Required fields.
        for field in required:
            if field not in meta or meta[field] in (None, "", []):
                err(doc, f"missing required field '{field}'")

        # ID shape and uniqueness.
        doc_id = doc.id
        m = ID_RE.match(doc_id)
        if not m:
            err(doc, f"id '{doc_id}' is malformed (expected e.g. PAT-001)")
        else:
            prefix = m.group(1)
            if prefix not in prefixes:
                err(doc, f"unknown id prefix '{prefix}'")
            else:
                expected_domain = prefixes[prefix]
                if doc.domain and doc.domain != expected_domain:
                    err(doc, f"domain '{doc.domain}' does not match prefix "
                             f"'{prefix}' (expected '{expected_domain}')")
                expected_dir = domain_dirs.get(expected_domain, "")
                if expected_dir and expected_dir not in doc.rel_path:
                    err(doc, f"file should live under '{expected_dir}/' for "
                             f"prefix '{prefix}'")
            if doc_id in seen_ids:
                err(doc, f"duplicate id '{doc_id}' (also in {seen_ids[doc_id]})")
            else:
                seen_ids[doc_id] = doc.rel_path

        # Enum fields.
        for field in ("domain", "status", "evidence_level", "confidence_level"):
            val = meta.get(field)
            if val is not None and val not in enums[field]:
                err(doc, f"{field}='{val}' not in {enums[field]}")

        st = meta.get("source_type")
        if st is not None:
            st_list = st if isinstance(st, list) else [st]
            for item in st_list:
                if item not in enums["source_type"]:
                    err(doc, f"source_type '{item}' not in {enums['source_type']}")

        # Summary length.
        if len(doc.summary) > summary_max:
            err(doc, f"summary is {len(doc.summary)} chars (max {summary_max})")

        # Dates.
        created = kb.parse_date(meta.get("created"))
        updated = kb.parse_date(meta.get("updated"))
        if meta.get("created") is not None and created is None:
            err(doc, f"created '{meta.get('created')}' is not a valid ISO date")
        if meta.get("updated") is not None and updated is None:
            err(doc, f"updated '{meta.get('updated')}' is not a valid ISO date")
        if created and updated and updated < created:
            err(doc, "updated is earlier than created")

        # Related references.
        for ref in doc.related:
            if ref not in index:
                err(doc, f"related id '{ref}' does not exist in the corpus")
            elif ref == doc_id:
                warn(doc, "related references itself")

        # Section ordering (warnings — handbook chapters may legitimately differ).
        headings = re.findall(r"^##\s+(.+?)\s*$", doc.body, re.MULTILINE)
        canonical_present = [h for h in headings if h in CANONICAL_SECTIONS]
        order = [CANONICAL_SECTIONS.index(h) for h in canonical_present]
        if order != sorted(order):
            warn(doc, "canonical sections are out of order")

    # Report.
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    print(
        f"\nValidated {len(docs)} document(s): "
        f"{len(errors)} error(s), {len(warnings)} warning(s)."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
