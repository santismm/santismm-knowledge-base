"""Shared library for the Santismm Knowledge Platform tooling.

Loads the ontology contract, parses knowledge documents (YAML frontmatter +
Markdown body), and exposes the corpus to the validation and generation
scripts. No third-party dependencies beyond PyYAML.
"""
from __future__ import annotations

import dataclasses
import datetime as _dt
import json
import pathlib
import re
from typing import Any, Iterable

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "PyYAML is required. Install it with `pip install pyyaml`."
    ) from exc

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "ontology.json"
DOCS_DIR = ROOT / "docs"
GENERATED_DIR = ROOT / "generated"
SITE_DIR = ROOT / "site"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)


def load_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


@dataclasses.dataclass
class Doc:
    """A single knowledge document."""

    path: pathlib.Path
    meta: dict[str, Any]
    body: str

    @property
    def id(self) -> str:
        return str(self.meta.get("id", "")).strip()

    @property
    def title(self) -> str:
        return str(self.meta.get("title", "")).strip()

    @property
    def domain(self) -> str:
        return str(self.meta.get("domain", "")).strip()

    @property
    def summary(self) -> str:
        return str(self.meta.get("summary", "")).strip()

    @property
    def rel_path(self) -> str:
        return self.path.relative_to(ROOT).as_posix()

    @property
    def slug(self) -> str:
        return self.path.stem

    @property
    def url_path(self) -> str:
        """Site-relative URL for this document."""
        rel = self.path.relative_to(DOCS_DIR).with_suffix("")
        return "/" + rel.as_posix()

    @property
    def related(self) -> list[str]:
        rel = self.meta.get("related") or []
        return [str(r).strip() for r in rel if str(r).strip()]

    @property
    def tags(self) -> list[str]:
        return [str(t).strip() for t in (self.meta.get("tags") or [])]


def parse_doc(path: pathlib.Path) -> Doc | None:
    """Parse a Markdown file with YAML frontmatter into a Doc.

    Returns None for files without frontmatter (e.g. README, index pages that
    are not knowledge documents).
    """
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    raw_meta, body = match.group(1), match.group(2)
    meta = yaml.safe_load(raw_meta) or {}
    if not isinstance(meta, dict) or "id" not in meta:
        return None
    return Doc(path=path, meta=meta, body=body)


def iter_doc_paths() -> Iterable[pathlib.Path]:
    for path in sorted(DOCS_DIR.rglob("*.md")):
        # Skip index/readme files that are not knowledge documents.
        if path.name.lower() in {"readme.md", "index.md"}:
            continue
        yield path


def load_corpus() -> list[Doc]:
    docs: list[Doc] = []
    for path in iter_doc_paths():
        doc = parse_doc(path)
        if doc is not None:
            docs.append(doc)
    docs.sort(key=lambda d: d.id)
    return docs


def parse_date(value: Any) -> _dt.date | None:
    if isinstance(value, _dt.date):
        return value
    if isinstance(value, str):
        try:
            return _dt.date.fromisoformat(value.strip())
        except ValueError:
            return None
    return None


def build_index(docs: Iterable[Doc]) -> dict[str, Doc]:
    return {d.id: d for d in docs}
