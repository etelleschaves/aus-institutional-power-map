#!/usr/bin/env python3
"""Build a deterministic, non-authoritative AGOR agency crosswalk for review."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


ALIASES = {
    "Austrade": "Australian Trade and Investment Commission (Austrade)",
    "Australian Skills Quality Authority": (
        "Australian Skills Quality Authority "
        "(National Vocational Education and Training Regulator)"
    ),
    "Australian Transaction Reports and Analysis Centre": (
        "Australian Transaction Reports and Analysis Centre (AUSTRAC)"
    ),
    "CSIRO": "Commonwealth Scientific and Industrial Research Organisation",
    "Export Finance Australia": "Export Finance Australia (EFA)",
    "Parliamentary Workplace Support Service": (
        "Parliamentary Workplace Support Service (PWSS)"
    ),
    "Seacare": "Seafarers Safety, Rehabilitation and Compensation Authority",
}

RELATED_CONTEXT_CANDIDATES = {
    "Australian Energy Regulator": "Australian Energy Regulator Board",
    "National Environmental Protection Agency": "National Environment Protection Council",
    "Office of the eSafety Commissioner": "eSafety Commissioner",
}


def normalise_name(value: str) -> str:
    value = value.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_agor(path: Path) -> list[dict[str, Any]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    worksheet = workbook["AGOR Register"]
    rows = worksheet.iter_rows(min_row=11, values_only=True)
    headers = next(rows)
    records: list[dict[str, Any]] = []
    for row in rows:
        record = dict(zip(headers, row, strict=False))
        if not record.get("Id") or not record.get("Title"):
            continue
        records.append(record)
    return records


def compact_record(record: dict[str, Any], score: float | None = None) -> dict[str, Any]:
    result = {
        "agor_id": record.get("Id"),
        "official_name": record.get("Title"),
        "portfolio": record.get("Portfolio"),
        "classification": record.get("Classification"),
        "body_type": record.get("Type of Body"),
        "abn": record.get("ABN"),
        "parent_organisation": record.get("Parent Organisation"),
        "website": record.get("Website Address"),
    }
    if score is not None:
        result["name_similarity"] = round(score, 4)
    return result


def build_crosswalk(
    review_path: Path,
    agor_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    review = json.loads(review_path.read_text(encoding="utf-8"))
    records = load_agor(agor_path)
    by_normalised_name = {normalise_name(str(row["Title"])): row for row in records}
    by_title = {str(row["Title"]): row for row in records}

    entries: list[dict[str, Any]] = []
    counts = {
        "exact_normalised_name": 0,
        "curated_alias": 0,
        "unresolved_role_or_date_scope": 0,
    }
    for decision in review["decisions"]:
        if decision["source_role"] != "contracting_entity":
            continue
        source_name = decision["canonical_name"]
        normalised = normalise_name(source_name)
        match = by_normalised_name.get(normalised)
        match_method: str
        caution: str | None = None
        if match is not None:
            match_method = "exact_normalised_name"
        elif source_name in ALIASES:
            match = by_title.get(ALIASES[source_name])
            if match is None:
                raise ValueError(f"Curated alias target missing from AGOR: {source_name}")
            match_method = "curated_alias"
            caution = "Alias changes the displayed name; reviewer must confirm identity."
        else:
            match_method = "unresolved_role_or_date_scope"
            caution = (
                "No safe organisation-level match. Candidate may differ by legal role, "
                "office-holder status, or the 30 June 2026 snapshot date."
            )
        counts[match_method] += 1
        related_context = None
        if source_name in RELATED_CONTEXT_CANDIDATES:
            related_context = by_title.get(RELATED_CONTEXT_CANDIDATES[source_name])
            if related_context is None:
                raise ValueError(
                    f"Related context candidate missing from AGOR: {source_name}"
                )

        ranked = sorted(
            records,
            key=lambda row: SequenceMatcher(
                None, normalised, normalise_name(str(row["Title"]))
            ).ratio(),
            reverse=True,
        )[:3]
        candidates = [
            compact_record(
                row,
                SequenceMatcher(
                    None, normalised, normalise_name(str(row["Title"]))
                ).ratio(),
            )
            for row in ranked
        ]
        entries.append(
            {
                "source_external_key": decision["source_external_key"],
                "austender_name": source_name,
                "contract_notice_count": decision["contract_notice_count"],
                "existing_canonical_name_matches": decision["name_matches"],
                "agor_match_method": match_method,
                "agor_match": compact_record(match) if match is not None else None,
                "related_context_candidate": (
                    compact_record(related_context)
                    if related_context is not None
                    else None
                ),
                "caution": caution,
                "top_name_candidates": candidates,
                "review_status": "draft_human_approval_required",
            }
        )

    agor_sha256 = sha256(agor_path)
    payload = {
        "package_type": "austender_agency_agor_crosswalk",
        "package_version": "0.1.0",
        "status": "draft_human_approval_required",
        "generated_on": "2026-09-21",
        "controls": {
            "canonical_write_authorised": False,
            "exact_or_alias_matches_are_candidates_only": True,
            "fuzzy_candidates_never_authorise_a_match": True,
        },
        "source": {
            "publisher": "Australian Government Department of Finance",
            "title": "Australian Government Organisations Register - Spreadsheet of Bodies",
            "snapshot_date": "2026-06-30",
            "canonical_url": (
                "https://www.finance.gov.au/sites/default/files/2026-07/"
                "agor-spreadsheet-of-bodies-2026-06-30.xlsx"
            ),
            "snapshot_id": f"snap-{agor_sha256[:32]}",
            "sha256": agor_sha256,
            "body_count_reported": 1386,
        },
        "counts": {"total": len(entries), **counts},
        "entries": sorted(entries, key=lambda item: item["austender_name"]),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--agor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = build_crosswalk(args.review, args.agor, args.output)
    print(json.dumps(payload["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
