"""Deterministic canonical snapshot and ingest-audit exports."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from .db import Database, canonical_json, decode_json, normalize_json_value, transactional
from .ids import export_run_id


JSON_COLUMNS = {
    "entity_type_vocabulary": set(),
    "predicate_vocabulary": {"subject_types", "object_types"},
    "resistance_channel_vocabulary": set(),
    "decision_stage_vocabulary": set(),
    "source_catalog": {"jurisdictions", "external_identifiers"},
    "evidence_sources": {"jurisdictions"},
    "source_snapshots": {"metadata"},
    "evidence_anchors": set(),
    "entities": {"entity_subtypes", "jurisdictions", "tags"},
    "entity_aliases": set(),
    "external_identifiers": set(),
    "events": {"jurisdictions", "attributes"},
    "event_participants": set(),
    "event_reforms": set(),
    "relationships": {"jurisdictions", "resistance_channels", "decision_stages", "qualifiers", "input_record_ids", "alternative_explanations"},
    "relationship_events": set(),
    "record_evidence": set(),
    "reform_components": set(),
    "claims": {"reasons"},
    "claim_evidence": set(),
    "claim_corrections": set(),
}

ORDER_COLUMNS = {
    "entity_type_vocabulary": "entity_type",
    "predicate_vocabulary": "predicate",
    "resistance_channel_vocabulary": "channel",
    "decision_stage_vocabulary": "ordinal",
    "source_catalog": "catalog_source_id",
    "evidence_sources": "evidence_source_id",
    "source_snapshots": "snapshot_id",
    "evidence_anchors": "anchor_id",
    "entities": "entity_id",
    "entity_aliases": "alias_id",
    "external_identifiers": "external_identifier_id",
    "events": "event_id",
    "event_participants": "event_id, entity_id, role",
    "event_reforms": "event_id, reform_id",
    "relationships": "relationship_id",
    "relationship_events": "relationship_id, event_id",
    "record_evidence": "record_kind, record_id, evidence_source_id, anchor_id",
    "reform_components": "reform_id, sort_order, component_id",
    "claims": "reform_id, component_id, claimant_id, claim_id",
    "claim_evidence": "claim_id, evidence_source_id, anchor_id",
    "claim_corrections": "applied_at, correction_id",
}

BOOLEAN_COLUMNS = {
    "source_catalog": {"defines_coverage_universe"},
}


def _rows(connection: Database, table: str) -> list[dict[str, Any]]:
    rows = connection.execute(f"SELECT * FROM {table} ORDER BY {ORDER_COLUMNS[table]}").fetchall()
    output: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        for column in JSON_COLUMNS[table]:
            item[column] = decode_json(item[column])
        for column in BOOLEAN_COLUMNS.get(table, set()):
            item[column] = bool(item[column])
        output.append(normalize_json_value(item))
    return output


def canonical_snapshot(connection: Database, *, snapshot_date: str) -> dict[str, Any]:
    return {
        "schema_version": "0.3.0",
        "snapshot_date": snapshot_date,
        "tables": {table: _rows(connection, table) for table in JSON_COLUMNS},
    }


def ingest_audit(connection: Database, *, generated_at: str) -> dict[str, Any]:
    coverage = []
    for run in connection.execute(
        "SELECT ingest_run_id, adapter_name, adapter_version, snapshot_id, status, counts FROM ingest_runs ORDER BY ingest_run_id"
    ).fetchall():
        status_counts = {
            row["resolution_status"]: row["count"]
            for row in connection.execute(
                "SELECT resolution_status, COUNT(*) AS count FROM source_records WHERE ingest_run_id = ? GROUP BY resolution_status ORDER BY resolution_status",
                (run["ingest_run_id"],),
            ).fetchall()
        }
        coverage.append(
            {
                "ingest_run_id": run["ingest_run_id"],
                "adapter_name": run["adapter_name"],
                "adapter_version": run["adapter_version"],
                "snapshot_id": run["snapshot_id"],
                "status": run["status"],
                "declared_counts": decode_json(run["counts"]),
                "current_resolution_counts": status_counts,
            }
        )

    unmatched = [
        dict(row)
        for row in connection.execute(
            """
            SELECT source_record_id, source_external_key, proposed_record_type,
                   resolution_status, canonical_record_id
            FROM source_records
            WHERE resolution_status IN ('parsed', 'unmatched', 'error')
            ORDER BY source_record_id
            """
        ).fetchall()
    ]
    review_queue = []
    for row in connection.execute(
        """
        SELECT queue_item_id, queue_type, source_record_id, proposed_action,
               reason_code, priority, payload, status, created_at
        FROM review_queue WHERE status = 'open' ORDER BY queue_item_id
        """
    ).fetchall():
        item = dict(row)
        item["payload"] = decode_json(item["payload"])
        review_queue.append(item)
    return {
        "generated_at": normalize_json_value(generated_at),
        "coverage": coverage,
        "unmatched_records": unmatched,
        "open_review_items": review_queue,
    }


@transactional
def write_exports(
    connection: Database,
    *,
    output_dir: Path,
    snapshot_date: str,
    generated_at: str,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    canonical = canonical_snapshot(connection, snapshot_date=snapshot_date)
    canonical_bytes = (canonical_json(canonical) + "\n").encode("utf-8")
    digest = hashlib.sha256(canonical_bytes).hexdigest()
    canonical_path = output_dir / "canonical-snapshot.json"
    audit_path = output_dir / "ingest-audit.json"
    canonical_path.write_bytes(canonical_bytes)
    audit_path.write_text(canonical_json(ingest_audit(connection, generated_at=generated_at)) + "\n", encoding="utf-8")

    counts = {table: len(rows) for table, rows in canonical["tables"].items()}
    connection.execute(
        """
        INSERT INTO export_runs(
            export_run_id, snapshot_date, created_at, sha256, storage_path, record_counts
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT (export_run_id) DO UPDATE SET
            snapshot_date = excluded.snapshot_date,
            created_at = excluded.created_at,
            sha256 = excluded.sha256,
            storage_path = excluded.storage_path,
            record_counts = excluded.record_counts
        """,
        (
            export_run_id(snapshot_date, digest), snapshot_date, generated_at, digest,
            canonical_path.as_posix(), connection.json(counts),
        ),
    )
    return {
        "canonical_path": canonical_path,
        "audit_path": audit_path,
        "sha256": digest,
        "record_counts": counts,
    }
