"""Portable evidence-anchor search for archived source text."""

from __future__ import annotations

from typing import Any

from .db import Database, normalize_json_value


def search_evidence_anchors(
    connection: Database,
    query: str,
    *,
    limit: int = 20,
) -> list[dict[str, Any]]:
    terms = [term.casefold() for term in query.split() if term.strip()]
    if not terms:
        raise ValueError("Evidence search query must contain at least one term")
    if limit < 1 or limit > 200:
        raise ValueError("Evidence search limit must be between 1 and 200")

    where = " AND ".join(
        "lower(coalesce(a.locator, '') || ' ' || coalesce(a.paraphrase, '') || ' ' || coalesce(a.extracted_text, '')) LIKE ?"
        for _ in terms
    )
    parameters = tuple(f"%{term}%" for term in terms) + (limit,)
    rows = connection.execute(
        f"""
        SELECT a.anchor_id, a.anchor_type, a.locator, a.paraphrase,
               a.extracted_text, e.evidence_source_id, e.title,
               e.publisher, e.canonical_url, e.published_at, e.retrieved_at
        FROM evidence_anchors a
        JOIN evidence_sources e ON e.evidence_source_id = a.evidence_source_id
        WHERE {where}
        ORDER BY e.published_at, e.evidence_source_id, a.locator
        LIMIT ?
        """,
        parameters,
    ).fetchall()
    return normalize_json_value([dict(row) for row in rows])
