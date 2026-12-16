"""Coverage and integrity report for APRA licensee-to-RSE governance records."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .db import Database, decode_json, normalize_json_value


def _governance_run(connection: Database, scope_id: str) -> dict[str, Any]:
    rows = connection.execute(
        """
        SELECT ir.*, ss.metadata AS snapshot_metadata, ss.sha256 AS snapshot_sha256,
               ss.storage_path AS snapshot_storage_path
        FROM ingest_runs ir
        JOIN source_snapshots ss ON ss.snapshot_id = ir.snapshot_id
        WHERE ir.adapter_name = ? AND ir.status = 'completed'
        ORDER BY ir.completed_at DESC, ir.ingest_run_id DESC
        """,
        ("apra_rse_governance",),
    ).fetchall()
    for row in rows:
        run = dict(row)
        metadata = decode_json(run["snapshot_metadata"])
        if metadata.get("scope_id") == scope_id or metadata.get("selection_scope_id") == scope_id:
            run["snapshot_metadata"] = metadata
            run["counts"] = decode_json(run["counts"])
            return run
    raise ValueError(f"No completed APRA governance ingest found for scope {scope_id!r}")


def _external_id(connection: Database, entity_id: str, system: str) -> str | None:
    row = connection.execute(
        """
        SELECT value FROM external_identifiers
        WHERE entity_id = ? AND system = ?
        ORDER BY external_identifier_id
        """,
        (entity_id, system),
    ).fetchone()
    return row["value"] if row else None


def build_apra_governance_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
) -> dict[str, Any]:
    run = _governance_run(connection, scope["scope_id"])
    source_rows = connection.execute(
        """
        SELECT source_record_id, source_external_key, proposed_record_type, payload,
               resolution_status, canonical_record_id
        FROM source_records
        WHERE ingest_run_id = ?
        ORDER BY proposed_record_type, source_external_key
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    source_records = []
    for row in source_rows:
        item = dict(row)
        item["payload"] = decode_json(item["payload"])
        source_records.append(item)

    entity_records = [row for row in source_records if row["proposed_record_type"] == "entity"]
    relationship_records = [
        row for row in source_records if row["proposed_record_type"] == "relationship"
    ]
    licence_class_counts = Counter(
        row["payload"].get("attributes", {}).get("licence_class", "unknown")
        for row in entity_records
    )

    mappings: list[dict[str, Any]] = []
    by_trustee: dict[str, list[str]] = defaultdict(list)
    for source in relationship_records:
        relationship_id = source["canonical_record_id"]
        if not relationship_id:
            continue
        row = connection.execute(
            """
            SELECT r.*, subject.canonical_name AS trustee_name,
                   object.canonical_name AS rse_name
            FROM relationships r
            JOIN entities subject ON subject.entity_id = r.subject_id
            JOIN entities object ON object.entity_id = r.object_id
            WHERE r.relationship_id = ?
            """,
            (relationship_id,),
        ).fetchone()
        if not row:
            continue
        qualifiers = decode_json(row["qualifiers"])
        mapping = {
            "relationship_id": relationship_id,
            "trustee_entity_id": row["subject_id"],
            "trustee_name": row["trustee_name"],
            "trustee_abn": _external_id(connection, row["subject_id"], "abn"),
            "licence_number": _external_id(
                connection, row["subject_id"], "apra_rse_licensee"
            ),
            "predicate": row["predicate"],
            "rse_entity_id": row["object_id"],
            "rse_name": row["rse_name"],
            "rse_abn": _external_id(connection, row["object_id"], "abn"),
            "rse_registration": _external_id(
                connection, row["object_id"], "apra_rse_registration"
            ),
            "role": qualifiers.get("role"),
            "review_status": row["review_status"],
            "confidence": row["confidence"],
        }
        mappings.append(mapping)
        by_trustee[row["subject_id"]].append(row["object_id"])

    mappings.sort(key=lambda row: (row["rse_registration"] or "", row["relationship_id"]))
    multi_rse_trustees = [
        {
            "trustee_entity_id": trustee_id,
            "trustee_name": next(
                row["trustee_name"] for row in mappings if row["trustee_entity_id"] == trustee_id
            ),
            "rse_count": len(rse_ids),
            "rse_entity_ids": sorted(rse_ids),
        }
        for trustee_id, rse_ids in sorted(by_trustee.items())
        if len(rse_ids) > 1
    ]
    open_reviews = connection.execute(
        """
        SELECT COUNT(*) AS count
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open'
        """,
        (run["ingest_run_id"],),
    ).fetchone()["count"]
    relationship_evidence = connection.execute(
        """
        SELECT COUNT(*) AS count
        FROM record_evidence re
        JOIN source_records sr ON sr.canonical_record_id = re.record_id
        WHERE sr.ingest_run_id = ? AND re.record_kind = 'relationship'
        """,
        (run["ingest_run_id"],),
    ).fetchone()["count"]

    checks = {
        "licensee_count_matches_scope": len(entity_records)
        == scope["coverage"]["selected_trustees"],
        "relationship_count_matches_scope": len(relationship_records)
        == scope["coverage"]["selected_rses"],
        "all_source_records_resolved": all(
            row["resolution_status"] in {"created", "matched"} for row in source_records
        ),
        "all_relationships_materialised": len(mappings) == len(relationship_records),
        "all_relationships_verified": all(
            row["review_status"] == "verified" for row in mappings
        ),
        "all_relationships_use_responsible_for": all(
            row["predicate"] == "RESPONSIBLE_FOR" for row in mappings
        ),
        "all_relationships_have_evidence": relationship_evidence == len(mappings),
        "open_review_items": open_reviews,
    }
    return normalize_json_value(
        {
            "report_version": "0.1.0",
            "report_id": f"apra-rse-governance-{scope['source']['extract_date']}",
            "generated_at": generated_at,
            "scope_id": scope["scope_id"],
            "source": {
                "snapshot_id": run["snapshot_id"],
                "sha256": run["snapshot_sha256"],
                "storage_path": run["snapshot_storage_path"],
            },
            "ingest": {
                "ingest_run_id": run["ingest_run_id"],
                "adapter_name": run["adapter_name"],
                "adapter_version": run["adapter_version"],
                "declared_counts": run["counts"],
                "current_resolution_counts": dict(
                    sorted(Counter(row["resolution_status"] for row in source_records).items())
                ),
            },
            "coverage": {
                "canonical_licensees": len(entity_records),
                "canonical_responsibility_relationships": len(mappings),
                "selected_rses": scope["coverage"]["selected_rses"],
                "selected_trustees": scope["coverage"]["selected_trustees"],
                "licence_class_counts": dict(sorted(licence_class_counts.items())),
                "multi_rse_trustees": multi_rse_trustees,
            },
            "semantic_boundary": {
                "predicate": "RESPONSIBLE_FOR",
                "qualifier_role": "RSE trustee/licensee",
                "reason": (
                    "The APRA register establishes formal trusteeship and licence responsibility. "
                    "It does not establish who performs outsourced day-to-day administration."
                ),
            },
            "checks": checks,
            "mappings": mappings,
        }
    )


def _cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def report_markdown(report: dict[str, Any]) -> str:
    coverage = report["coverage"]
    lines = [
        "# APRA RSE licensee governance report",
        "",
        f"**Scope:** `{report['scope_id']}`  ",
        f"**Generated:** `{report['generated_at']}`  ",
        f"**Ingest run:** `{report['ingest']['ingest_run_id']}`",
        "",
        "## Result",
        "",
        f"- Canonical RSE licensees/trustees: **{coverage['canonical_licensees']}**",
        f"- Verified trustee-to-RSE responsibility relationships: **{coverage['canonical_responsibility_relationships']}**",
        f"- Open review items: **{report['checks']['open_review_items']}**",
        "",
        "The relationship uses `RESPONSIBLE_FOR` with role `RSE trustee/licensee`. APRA establishes formal trusteeship and licence responsibility, but the register does not identify outsourced day-to-day administrators.",
        "",
        "## Licence classes",
        "",
        "| Class | Licensees |",
        "|---|---:|",
    ]
    for licence_class, count in coverage["licence_class_counts"].items():
        lines.append(f"| {_cell(licence_class)} | {count} |")
    lines.extend(
        [
            "",
            "## Trustees responsible for multiple scoped RSEs",
            "",
            "| Trustee | RSEs |",
            "|---|---:|",
        ]
    )
    for row in coverage["multi_rse_trustees"]:
        lines.append(f"| {_cell(row['trustee_name'])} | {row['rse_count']} |")
    lines.extend(
        [
            "",
            "## Governance mappings",
            "",
            "| Licence | Trustee | RSE registration | RSE | Predicate |",
            "|---|---|---|---|---|",
        ]
    )
    for row in report["mappings"]:
        lines.append(
            "| "
            + " | ".join(
                _cell(row[key])
                for key in (
                    "licence_number",
                    "trustee_name",
                    "rse_registration",
                    "rse_name",
                    "predicate",
                )
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Integrity checks",
            "",
        ]
    )
    for name, result in report["checks"].items():
        lines.append(f"- `{name}`: **{result}**")
    lines.append("")
    return "\n".join(lines)


def write_apra_governance_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    report = build_apra_governance_report(
        connection,
        scope=scope,
        generated_at=generated_at,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    date = scope["source"]["extract_date"]
    json_path = output_dir / f"apra-rse-governance-report.{date}.json"
    markdown_path = output_dir / f"apra-rse-governance-report.{date}.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    markdown_path.write_text(report_markdown(report), encoding="utf-8")
    return {"report": report, "json_path": json_path, "markdown_path": markdown_path}
