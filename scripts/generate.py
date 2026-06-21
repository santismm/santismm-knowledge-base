#!/usr/bin/env python3
"""Generate the AI Discovery Layer and derived artifacts from the corpus.

Produces (all regenerated deterministically from docs/):
  generated/index.json     - full metadata index
  generated/graph.json     - knowledge graph (nodes + bidirectional edges)
  generated/jsonld/*.jsonld - per-document Schema.org JSON-LD
  site/llms.txt            - summarised index for agents
  site/llms-full.txt       - full consolidated corpus
  site/sitemap.xml
  site/rss.xml

These outputs are committed for transparency but are always overwritten by CI.
Do not hand-edit them.
"""
from __future__ import annotations

import datetime as _dt
import json
import xml.sax.saxutils as sax

import kb


def collect_edges(docs: list[kb.Doc], index: dict[str, kb.Doc]) -> dict[str, set[str]]:
    """Undirected adjacency: a declared relation links both ways."""
    adj: dict[str, set[str]] = {d.id: set() for d in docs}
    for doc in docs:
        for ref in doc.related:
            if ref in index and ref != doc.id:
                adj[doc.id].add(ref)
                adj[ref].add(doc.id)
    return adj


def write_index(docs: list[kb.Doc]) -> None:
    payload = {
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "count": len(docs),
        "documents": [
            {
                "id": d.id,
                "title": d.title,
                "domain": d.domain,
                "category": d.meta.get("category"),
                "status": d.meta.get("status"),
                "summary": d.summary,
                "evidence_level": d.meta.get("evidence_level"),
                "confidence_level": d.meta.get("confidence_level"),
                "source_type": d.meta.get("source_type"),
                "tags": d.tags,
                "path": d.rel_path,
                "url": d.url_path,
                "related": d.related,
            }
            for d in docs
        ],
    }
    out = kb.GENERATED_DIR / "index.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_graph(docs: list[kb.Doc], adj: dict[str, set[str]]) -> None:
    nodes = [
        {"id": d.id, "title": d.title, "domain": d.domain, "url": d.url_path}
        for d in docs
    ]
    edges = []
    seen: set[tuple[str, str]] = set()
    for src, targets in adj.items():
        for dst in targets:
            key = tuple(sorted((src, dst)))
            if key not in seen:
                seen.add(key)
                edges.append({"source": key[0], "target": key[1]})
    payload = {
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "nodes": nodes,
        "edges": sorted(edges, key=lambda e: (e["source"], e["target"])),
    }
    out = kb.GENERATED_DIR / "graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonld(docs: list[kb.Doc], site: dict) -> None:
    out_dir = kb.GENERATED_DIR / "jsonld"
    out_dir.mkdir(parents=True, exist_ok=True)
    base = site["base_url"].rstrip("/")
    for d in docs:
        ld = {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "@id": f"{base}{d.url_path}",
            "headline": d.title,
            "name": d.title,
            "description": d.summary,
            "url": f"{base}{d.url_path}",
            "identifier": d.id,
            "author": {"@type": "Person", "name": d.meta.get("author", site["author"])},
            "publisher": {"@type": "Organization", "name": site["title"]},
            "dateCreated": str(d.meta.get("created", "")),
            "dateModified": str(d.meta.get("updated", "")),
            "keywords": d.tags,
            "about": d.domain,
            "inLanguage": site["language"],
            "isPartOf": {"@type": "Collection", "name": site["title"], "url": base},
        }
        (out_dir / f"{d.id}.jsonld").write_text(
            json.dumps(ld, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )


def write_llms_txt(docs: list[kb.Doc], site: dict) -> None:
    base = site["base_url"].rstrip("/")
    lines = [
        f"# {site['title']}",
        "",
        f"> {site['description']}",
        "",
        "This file follows the llms.txt convention (https://llmstxt.org). It is a",
        "machine-readable index of the corpus. The full text is in llms-full.txt.",
        "",
        f"Author: {site['author']}",
        f"Documents: {len(docs)}",
        "",
    ]
    by_domain: dict[str, list[kb.Doc]] = {}
    for d in docs:
        by_domain.setdefault(d.domain, []).append(d)
    for domain in sorted(by_domain):
        lines.append(f"## {domain}")
        lines.append("")
        for d in sorted(by_domain[domain], key=lambda x: x.id):
            lines.append(f"- [{d.id} — {d.title}]({base}{d.url_path}): {d.summary}")
        lines.append("")
    (kb.SITE_DIR).mkdir(parents=True, exist_ok=True)
    (kb.SITE_DIR / "llms.txt").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_llms_full(docs: list[kb.Doc], adj: dict[str, set[str]], site: dict) -> None:
    base = site["base_url"].rstrip("/")
    parts = [
        f"# {site['title']} — Full Corpus",
        "",
        f"> {site['description']}",
        "",
        f"Author: {site['author']}",
        f"Generated: {_dt.datetime.now(_dt.timezone.utc).date().isoformat()}",
        f"Documents: {len(docs)}",
        "",
        "This file is the complete consolidated knowledge corpus, intended for",
        "ingestion by RAG pipelines and AI agents. Each document is delimited and",
        "carries its full metadata and provenance.",
        "",
        "=" * 80,
        "",
    ]
    for d in docs:
        backlinks = sorted(adj.get(d.id, set()))
        parts.append(f"## {d.id}: {d.title}")
        parts.append("")
        parts.append(f"- URL: {base}{d.url_path}")
        parts.append(f"- Domain: {d.domain} / {d.meta.get('category', '')}")
        parts.append(f"- Status: {d.meta.get('status', '')}")
        parts.append(
            f"- Evidence: {d.meta.get('evidence_level', '')} · "
            f"Confidence: {d.meta.get('confidence_level', '')} · "
            f"Source: {', '.join(d.meta.get('source_type', []) if isinstance(d.meta.get('source_type'), list) else [str(d.meta.get('source_type'))])}"
        )
        if backlinks:
            parts.append(f"- Related: {', '.join(backlinks)}")
        parts.append("")
        parts.append(d.body.strip())
        parts.append("")
        parts.append("=" * 80)
        parts.append("")
    (kb.SITE_DIR).mkdir(parents=True, exist_ok=True)
    (kb.SITE_DIR / "llms-full.txt").write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")


def write_sitemap(docs: list[kb.Doc], site: dict) -> None:
    base = site["base_url"].rstrip("/")
    rows = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{base}/</loc></url>",
    ]
    for d in docs:
        updated = str(d.meta.get("updated", "")) or _dt.date.today().isoformat()
        rows.append(
            f"  <url><loc>{base}{d.url_path}</loc>"
            f"<lastmod>{updated}</lastmod></url>"
        )
    rows.append("</urlset>")
    (kb.SITE_DIR).mkdir(parents=True, exist_ok=True)
    (kb.SITE_DIR / "sitemap.xml").write_text("\n".join(rows) + "\n", encoding="utf-8")


def write_rss(docs: list[kb.Doc], site: dict) -> None:
    base = site["base_url"].rstrip("/")

    def rfc822(value) -> str:
        d = kb.parse_date(value) or _dt.date.today()
        return _dt.datetime(d.year, d.month, d.day, tzinfo=_dt.timezone.utc).strftime(
            "%a, %d %b %Y %H:%M:%S +0000"
        )

    recent = sorted(
        docs, key=lambda d: str(d.meta.get("updated", "")), reverse=True
    )[:50]
    rows = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "  <channel>",
        f"    <title>{sax.escape(site['title'])}</title>",
        f"    <link>{base}/</link>",
        f"    <description>{sax.escape(site['description'])}</description>",
        f"    <language>{site['language']}</language>",
    ]
    for d in recent:
        rows += [
            "    <item>",
            f"      <title>{sax.escape(d.title)}</title>",
            f"      <link>{base}{d.url_path}</link>",
            f"      <guid isPermaLink=\"false\">{d.id}</guid>",
            f"      <pubDate>{rfc822(d.meta.get('updated'))}</pubDate>",
            f"      <description>{sax.escape(d.summary)}</description>",
            "    </item>",
        ]
    rows += ["  </channel>", "</rss>"]
    (kb.SITE_DIR).mkdir(parents=True, exist_ok=True)
    (kb.SITE_DIR / "rss.xml").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> int:
    schema = kb.load_schema()
    site = schema["site"]
    docs = kb.load_corpus()
    index = kb.build_index(docs)
    adj = collect_edges(docs, index)

    write_index(docs)
    write_graph(docs, adj)
    write_jsonld(docs, site)
    write_llms_txt(docs, site)
    write_llms_full(docs, adj, site)
    write_sitemap(docs, site)
    write_rss(docs, site)

    print(
        f"Generated artifacts for {len(docs)} document(s):\n"
        f"  generated/index.json, generated/graph.json, generated/jsonld/*\n"
        f"  site/llms.txt, site/llms-full.txt, site/sitemap.xml, site/rss.xml"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
