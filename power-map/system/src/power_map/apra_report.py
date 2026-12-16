"""Generate the APRA pilot identity-resolution review report."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .db import Database, decode_json, normalize_json_value
from .ids import normalize_external_id, normalize_name


def _external_id(payload: dict[str, Any], system: str) -> str | None:
    for value in payload.get("external_ids", []):
        if value.get("system") == system:
            return str(value.get("value") or "") or None
    return None


def _duplicate_values(records: list[dict[str, Any]], key) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = defaultdict(list)
    display: dict[str, str] = {}
    for record in records:
        value, shown = key(record)
        if value:
            groups[value].append(record["source_external_key"])
            display[value] = shown
    return [
        {"value": display[value], "source_records": sorted(source_records)}
        for value, source_records in sorted(groups.items())
        if len(source_records) > 1
    ]


def _find_scoped_run(connection: Database, scope_id: str) -> dict[str, Any]:
    rows = connection.execute(
        """
        SELECT ir.*, ss.metadata AS snapshot_metadata, ss.sha256 AS snapshot_sha256,
               ss.storage_path AS snapshot_storage_path
        FROM ingest_runs ir
        JOIN source_snapshots ss ON ss.snapshot_id = ir.snapshot_id
        WHERE ir.adapter_name = ? AND ir.status = 'completed'
        ORDER BY ir.completed_at DESC, ir.ingest_run_id DESC
        """,
        ("apra_rse_register",),
    ).fetchall()
    for row in rows:
        candidate = dict(row)
        metadata = decode_json(candidate["snapshot_metadata"])
        if metadata.get("selection_scope_id") == scope_id:
            candidate["snapshot_metadata"] = metadata
            candidate["counts"] = decode_json(candidate["counts"])
            return candidate
    raise ValueError(f"No completed APRA ingest run found for scope {scope_id!r}")


def build_apra_review_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
) -> dict[str, Any]:
    run = _find_scoped_run(connection, scope["scope_id"])
    rows = connection.execute(
        """
        SELECT source_record_id, source_external_key, payload, resolution_status,
               canonical_record_id
        FROM source_records
        WHERE ingest_run_id = ?
        ORDER BY source_external_key, source_record_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    records = []
    for row in rows:
        record = dict(row)
        record["payload"] = decode_json(record["payload"])
        records.append(record)

    queue_rows = connection.execute(
        """
        SELECT q.queue_item_id, q.source_record_id, q.reason_code, q.priority
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open'
        ORDER BY q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    queue_by_source = {row["source_record_id"]: dict(row) for row in queue_rows}

    known_names: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in connection.execute(
        "SELECT entity_id, canonical_name FROM entities ORDER BY entity_id"
    ).fetchall():
        known_names[normalize_name(row["canonical_name"])].append(
            {"entity_id": row["entity_id"], "matched_name": row["canonical_name"], "name_type": "canonical"}
        )
    for row in connection.execute(
        "SELECT entity_id, name FROM entity_aliases ORDER BY entity_id, alias_id"
    ).fetchall():
        known_names[normalize_name(row["name"])].append(
            {"entity_id": row["entity_id"], "matched_name": row["name"], "name_type": "alias"}
        )

    alias_candidates: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    for record in records:
        payload = record["payload"]
        if record["resolution_status"] == "unmatched":
            queue = queue_by_source.get(record["source_record_id"], {})
            item = {
                "source_record_id": record["source_record_id"],
                "source_external_key": record["source_external_key"],
                "registration": _external_id(payload, "apra_rse_registration"),
                "abn": _external_id(payload, "abn"),
                "name": payload["canonical_name"],
                "sector_code": payload.get("attributes", {}).get("sector_code"),
                "queue_item_id": queue.get("queue_item_id"),
                "reason_code": queue.get("reason_code"),
            }
            unmatched.append(item)
            for match in known_names.get(normalize_name(payload["canonical_name"]), []):
                alias_candidates.append(
                    {
                        "source_record_id": record["source_record_id"],
                        "source_name": payload["canonical_name"],
                        "registration": item["registration"],
                        **match,
                        "basis": "exact_normalized_name_only",
                        "action": "human_review_required",
                    }
                )

    resolution_counts = dict(sorted(Counter(record["resolution_status"] for record in records).items()))
    duplicates = {
        "apra_rse_registration": _duplicate_values(
            records,
            lambda record: (
                normalize_external_id(
                    "apra_rse_registration",
                    _external_id(record["payload"], "apra_rse_registration") or "",
                ),
                _external_id(record["payload"], "apra_rse_registration") or "",
            ),
        ),
        "abn": _duplicate_values(
            records,
            lambda record: (
                normalize_external_id("abn", _external_id(record["payload"], "abn") or ""),
                _external_id(record["payload"], "abn") or "",
            ),
        ),
        "normalized_name": _duplicate_values(
            records,
            lambda record: (
                normalize_name(record["payload"]["canonical_name"]),
                record["payload"]["canonical_name"],
            ),
        ),
    }

    return normalize_json_value(
        {
            "report_version": "0.1.0",
            "report_id": f"apra-pilot-identity-review-{scope['source']['extract_date']}",
            "generated_at": generated_at,
            "scope_id": scope["scope_id"],
            "scope_rule": scope["scope_rule"],
            "coverage": scope["coverage"],
            "source_evidence": {
                "register_page_url": scope["source"]["register_page_url"],
                "workbook_url": scope["source"]["workbook_url"],
                "workbook_sha256": scope["source"]["workbook_sha256"],
                "workbook_snapshot_id": scope["source"].get("snapshot_id"),
                "workbook_storage_path": scope["source"].get("storage_path"),
                "rse_snapshot_id": run["snapshot_id"],
                "rse_snapshot_sha256": run["snapshot_sha256"],
                "rse_snapshot_storage_path": run["snapshot_storage_path"],
            },
            "ingest": {
                "ingest_run_id": run["ingest_run_id"],
                "adapter_name": run["adapter_name"],
                "adapter_version": run["adapter_version"],
                "status": run["status"],
                "declared_counts": run["counts"],
                "current_resolution_counts": resolution_counts,
                "open_review_items": len(queue_rows),
                "canonical_entities_created_from_run": resolution_counts.get("created", 0),
            },
            "identity_checks": {
                "duplicate_groups": duplicates,
                "duplicate_group_count": sum(len(groups) for groups in duplicates.values()),
                "alias_candidates": alias_candidates,
                "alias_candidate_count": len(alias_candidates),
                "alias_rule": "Only exact normalized-name collisions with existing canonical names or aliases are surfaced; names never auto-resolve identity.",
            },
            "unmatched_records": unmatched,
            "interpretation": {
                "status": "review_required" if unmatched else "resolved",
                "note": "Ingest stages source candidates and never creates canonical entities without a recorded review decision.",
            },
        }
    )


def _markdown_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def report_markdown(report: dict[str, Any]) -> str:
    coverage = report["coverage"]
    ingest = report["ingest"]
    identity = report["identity_checks"]
    lines = [
        "# APRA MySuper RSE pilot ingest review",
        "",
        f"**Scope:** `{report['scope_id']}`  ",
        f"**Generated:** `{report['generated_at']}`  ",
        f"**Ingest run:** `{ingest['ingest_run_id']}`",
        "",
        "## Scope and coverage",
        "",
        report["scope_rule"],
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| APRA RSE register universe | {coverage['all_rses']} |",
        f"| MySuper products | {coverage['all_mysuper_products']} |",
        f"| Selected RSEs | {coverage['selected_rses']} |",
        f"| Selected trustees | {coverage['selected_trustees']} |",
        f"| RSEs outside this pilot | {coverage['excluded_rses']} |",
        "",
        "This is a performance-test pilot boundary, not a claim that out-of-scope RSEs are unimportant. Contact, address and employer fields were deliberately excluded.",
        "",
        "## Ingest disposition",
        "",
        "| Disposition | Count |",
        "|---|---:|",
    ]
    for disposition, count in ingest["current_resolution_counts"].items():
        lines.append(f"| {_markdown_cell(disposition)} | {count} |")
    unresolved = report["unmatched_records"]
    disposition_note = (
        "Every unmatched record remains reviewable."
        if unresolved
        else "No unmatched identity records remain for this ingest run."
    )
    lines.extend(
        [
            f"| Open identity-review items | {ingest['open_review_items']} |",
            "",
            f"Recorded reviews created **{ingest['canonical_entities_created_from_run']}** canonical entities from this ingest run. {disposition_note}",
            "",
            "## Duplicate and alias checks",
            "",
            f"- Duplicate identifier/name groups: **{identity['duplicate_group_count']}**",
            f"- Exact normalized-name alias candidates against the canonical store: **{identity['alias_candidate_count']}**",
            "- Name similarity is diagnostic only and cannot auto-resolve identity.",
            "",
            "## Unmatched identity queue",
            "",
        ]
    )
    if unresolved:
        lines.extend(
            [
                "| Registration | Fund | ABN | Sector | Review item |",
                "|---|---|---|---|---|",
            ]
        )
        for item in unresolved:
            lines.append(
                "| "
                + " | ".join(
                    _markdown_cell(item[key])
                    for key in ("registration", "name", "abn", "sector_code", "queue_item_id")
                )
                + " |"
            )
        reading = (
            "A record being unmatched means the canonical store did not yet contain its APRA "
            "registration or ABN. It does not imply the institution is dubious, duplicated or "
            "outside APRA regulation. The next operation is human-reviewed creation or matching, "
            "with the APRA snapshot retained as evidence."
        )
    else:
        lines.append("None. All scoped source records have a recorded identity decision.")
        reading = (
            "All scoped APRA candidates are now canonical entities backed by the retained register "
            "snapshot, recorded human-create resolutions and accepted review decisions."
        )
    lines.extend(
        [
            "",
            "## Reading the result",
            "",
            reading,
            "",
        ]
    )
    return "\n".join(lines)


def write_apra_review_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    output_dir: Path,
    generated_at: str,
    filename_prefix: str = "apra-pilot-ingest-report",
) -> dict[str, Any]:
    report = build_apra_review_report(connection, scope=scope, generated_at=generated_at)
    output_dir.mkdir(parents=True, exist_ok=True)
    date = scope["source"]["extract_date"]
    json_path = output_dir / f"{filename_prefix}.{date}.json"
    markdown_path = output_dir / f"{filename_prefix}.{date}.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    markdown_path.write_text(report_markdown(report), encoding="utf-8")
    return {
        "report": report,
        "json_path": json_path,
        "markdown_path": markdown_path,
    }
