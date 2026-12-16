"""Persist adapter output, resolve exact identities and populate review queues."""

from __future__ import annotations

from typing import Any

from .adapters.base import AdapterResult, CandidateRecord
from .db import Database, decode_json, transactional
from .ids import (
    identity_resolution_id,
    ingest_run_id,
    normalize_external_id,
    review_item_id,
    source_record_id,
    stable_id,
)


@transactional
def register_snapshot(
    connection: Database,
    manifest: dict[str, Any],
    *,
    source_type: str,
    timestamp: str,
) -> None:
    catalog = connection.execute(
        "SELECT * FROM source_catalog WHERE catalog_source_id = ?", (manifest["catalog_source_id"],)
    ).fetchone()
    if not catalog:
        raise ValueError(f"Unknown source catalog entry {manifest['catalog_source_id']}")

    connection.execute(
        """
        INSERT INTO evidence_sources(
            evidence_source_id, catalog_source_id, source_type, authority_tier,
            publisher, title, canonical_url, published_at, retrieved_at,
            snapshot_status, content_hash, archived_location, jurisdictions,
            review_status, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT DO NOTHING
        """,
        (
            manifest["evidence_source_id"], manifest["catalog_source_id"], source_type,
            catalog["evidence_tier"], catalog["publisher"],
            f"{catalog['name']} snapshot {manifest['retrieved_at']}", manifest["canonical_url"],
            (
                manifest["metadata"].get("published_at")
                or manifest["metadata"].get("extract_date")
            ),
            manifest["retrieved_at"], "archived",
            f"sha256:{manifest['sha256']}", manifest["storage_path"],
            connection.json(decode_json(catalog["jurisdictions"])),
            "proposed", timestamp, timestamp, "Machine-captured source snapshot; assertions remain reviewable.",
        ),
    )
    connection.execute(
        """
        INSERT INTO source_snapshots(
            snapshot_id, evidence_source_id, catalog_source_id, canonical_url,
            retrieved_at, content_type, sha256, byte_length, storage_path,
            adapter_name, adapter_version, metadata
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
        """,
        (
            manifest["snapshot_id"], manifest["evidence_source_id"], manifest["catalog_source_id"],
            manifest["canonical_url"], manifest["retrieved_at"], manifest["content_type"],
            manifest["sha256"], manifest["byte_length"], manifest["storage_path"],
            manifest["adapter_name"], manifest["adapter_version"], connection.json(manifest["metadata"]),
        ),
    )


def _entity_matches(connection: Database, payload: dict[str, Any]) -> set[str]:
    matches: set[str] = set()
    for external in payload.get("external_ids", []):
        rows = connection.execute(
            """
            SELECT entity_id FROM external_identifiers
            WHERE system = ? AND normalized_value = ?
            """,
            (external["system"], normalize_external_id(external["system"], external["value"])),
        ).fetchall()
        matches.update(row["entity_id"] for row in rows)
    return matches


def _event_matches(connection: Database, payload: dict[str, Any]) -> set[str]:
    participant_ids: set[str] = set()
    for external in payload.get("participant_external_ids", []):
        rows = connection.execute(
            """
            SELECT entity_id FROM external_identifiers
            WHERE system = ? AND normalized_value = ?
            """,
            (external["system"], normalize_external_id(external["system"], external["value"])),
        ).fetchall()
        participant_ids.update(row["entity_id"] for row in rows)
    if not participant_ids:
        return set()
    placeholders = ",".join("?" for _ in participant_ids)
    rows = connection.execute(
        f"""
        SELECT DISTINCT e.event_id
        FROM events e
        JOIN event_participants p ON p.event_id = e.event_id
        WHERE e.event_type = ? AND e.event_date = ? AND p.entity_id IN ({placeholders})
        """,
        (payload["event_type"], payload["event_date"], *sorted(participant_ids)),
    ).fetchall()
    return {row["event_id"] for row in rows}


def _source_anchors(record: CandidateRecord) -> list[dict[str, Any]]:
    anchors = record.payload.get("source_anchors")
    if anchors is None:
        return [record.payload.get("source_anchor") or {}]
    if not isinstance(anchors, list) or not anchors:
        raise ValueError(
            f"Source record {record.source_external_key} must have at least one evidence anchor"
        )
    if not all(isinstance(anchor, dict) for anchor in anchors):
        raise ValueError(
            f"Source record {record.source_external_key} has an invalid evidence anchor"
        )
    return anchors


def _create_anchors(
    connection: Database,
    *,
    evidence_source_id: str,
    record: CandidateRecord,
    timestamp: str,
) -> list[str]:
    source_anchors = _source_anchors(record)
    anchor_ids: list[str] = []
    for index, source_anchor in enumerate(source_anchors, start=1):
        anchor_type = str(source_anchor.get("anchor_type") or "register_entry")
        fallback_locator = (
            record.source_external_key
            if len(source_anchors) == 1
            else f"{record.source_external_key} anchor {index}"
        )
        locator = str(
            source_anchor.get("locator")
            or record.payload.get("source_locator")
            or fallback_locator
        )
        anchor = stable_id("anc", evidence_source_id, anchor_type, locator)
        paraphrase = str(
            source_anchor.get("paraphrase")
            or (
                f"Source record {record.source_external_key} supports a proposed "
                f"{record.proposed_record_type} record."
            )
        )
        connection.execute(
            """
            INSERT INTO evidence_anchors(
                anchor_id, evidence_source_id, anchor_type, locator, paraphrase,
                verbatim_quote, created_at, extracted_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                anchor,
                evidence_source_id,
                anchor_type,
                locator,
                paraphrase,
                source_anchor.get("verbatim_quote"),
                timestamp,
                source_anchor.get("extracted_text"),
            ),
        )
        anchor_ids.append(anchor)
    return anchor_ids


def _record_evidence(
    connection: Database,
    *,
    record_kind: str,
    record_id: str,
    evidence_source_id: str,
    anchor_id: str,
) -> None:
    connection.execute(
        """
        INSERT INTO record_evidence(
            record_kind, record_id, evidence_source_id, anchor_id
        ) VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
        """,
        (record_kind, record_id, evidence_source_id, anchor_id),
    )


@transactional
def ingest_result(
    connection: Database,
    *,
    adapter_name: str,
    adapter_version: str,
    manifest: dict[str, Any],
    result: AdapterResult,
    timestamp: str,
) -> dict[str, int]:
    run_id = ingest_run_id(adapter_name, adapter_version, manifest["snapshot_id"])
    existing = connection.execute(
        "SELECT counts FROM ingest_runs WHERE ingest_run_id = ? AND status = 'completed'", (run_id,)
    ).fetchone()
    if existing:
        return decode_json(existing["counts"])

    connection.execute(
        """
        INSERT INTO ingest_runs(
            ingest_run_id, adapter_name, adapter_version, snapshot_id,
            started_at, completed_at, status, counts, error
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (ingest_run_id) DO UPDATE SET
            adapter_name = excluded.adapter_name,
            adapter_version = excluded.adapter_version,
            snapshot_id = excluded.snapshot_id,
            started_at = excluded.started_at,
            completed_at = excluded.completed_at,
            status = excluded.status,
            counts = excluded.counts,
            error = excluded.error
        """,
        (
            run_id, adapter_name, adapter_version, manifest["snapshot_id"],
            timestamp, None, "running", connection.json({}), None,
        ),
    )

    counts = {"parsed": 0, "matched": 0, "unmatched": 0, "created": 0, "rejected": 0, "error": 0}
    for record in result.records:
        counts["parsed"] += 1
        source_id = source_record_id(
            adapter_name,
            adapter_version,
            manifest["snapshot_id"],
            record.source_external_key,
            record.proposed_record_type,
        )
        connection.execute(
            """
            INSERT INTO source_records(
                source_record_id, ingest_run_id, source_external_key,
                proposed_record_type, payload, resolution_status,
                canonical_record_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (source_record_id) DO UPDATE SET
                ingest_run_id = excluded.ingest_run_id,
                source_external_key = excluded.source_external_key,
                proposed_record_type = excluded.proposed_record_type,
                payload = excluded.payload,
                resolution_status = excluded.resolution_status,
                canonical_record_id = excluded.canonical_record_id,
                created_at = excluded.created_at,
                updated_at = excluded.updated_at
            """,
            (
                source_id, run_id, record.source_external_key, record.proposed_record_type,
                connection.json(record.payload), "parsed", None, timestamp, timestamp,
            ),
        )
        anchor_ids = _create_anchors(
            connection,
            evidence_source_id=manifest["evidence_source_id"],
            record=record,
            timestamp=timestamp,
        )

        if record.proposed_record_type == "entity":
            matches = _entity_matches(connection, record.payload)
        elif record.proposed_record_type == "event":
            matches = _event_matches(connection, record.payload)
        else:
            matches = set()

        if len(matches) == 1:
            canonical_id = next(iter(matches))
            resolution_method = "exact_external_id" if record.proposed_record_type == "entity" else "exact_external_id"
            connection.execute(
                "UPDATE source_records SET resolution_status = 'matched', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
                (canonical_id, timestamp, source_id),
            )
            if record.proposed_record_type == "entity":
                connection.execute(
                    """
                    INSERT INTO identity_resolutions(
                        resolution_id, source_record_id, method, canonical_entity_id,
                        confidence, reviewer, resolved_at, rationale
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
                    """,
                    (
                        identity_resolution_id(source_id, resolution_method, canonical_id), source_id,
                        resolution_method, canonical_id, "high", None, timestamp,
                        "Exactly one canonical entity matched a trustworthy external identifier.",
                    ),
                )
            for anchor_id in anchor_ids:
                _record_evidence(
                    connection,
                    record_kind=record.proposed_record_type,
                    record_id=canonical_id,
                    evidence_source_id=manifest["evidence_source_id"],
                    anchor_id=anchor_id,
                )
            counts["matched"] += 1
            continue

        reason_code = "no_external_identifier_match" if not matches else "conflicting_external_identifier_matches"
        priority = "normal" if not matches else "high"
        queue_id = review_item_id(source_id, reason_code)
        queue_payload = {
            "candidate": record.payload,
            "candidate_matches": sorted(matches),
            "proposed_canonical_id": None,
            "evidence_source_id": manifest["evidence_source_id"],
            "anchor_id": anchor_ids[0],
            "anchor_ids": anchor_ids,
        }
        if record.proposed_record_type == "entity" and record.payload.get("external_ids"):
            first = record.payload["external_ids"][0]
            from .ids import entity_id_from_external

            queue_payload["proposed_canonical_id"] = entity_id_from_external(first["system"], first["value"])
        connection.execute(
            "UPDATE source_records SET resolution_status = 'unmatched', updated_at = ? WHERE source_record_id = ?",
            (timestamp, source_id),
        )
        connection.execute(
            """
            INSERT INTO review_queue(
                queue_item_id, queue_type, source_record_id, proposed_action,
                reason_code, priority, payload, status, created_at,
                resolved_at, resolved_by, resolution_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (queue_item_id) DO UPDATE SET
                queue_type = excluded.queue_type,
                source_record_id = excluded.source_record_id,
                proposed_action = excluded.proposed_action,
                reason_code = excluded.reason_code,
                priority = excluded.priority,
                payload = excluded.payload,
                status = excluded.status,
                created_at = excluded.created_at,
                resolved_at = excluded.resolved_at,
                resolved_by = excluded.resolved_by,
                resolution_notes = excluded.resolution_notes
            """,
            (
                queue_id,
                "identity" if record.proposed_record_type == "entity" else "assertion",
                source_id,
                f"create_or_match_{record.proposed_record_type}",
                reason_code,
                priority,
                connection.json(queue_payload),
                "open",
                timestamp,
                None,
                None,
                None,
            ),
        )
        counts["unmatched"] += 1

    connection.execute(
        "UPDATE ingest_runs SET completed_at = ?, status = 'completed', counts = ? WHERE ingest_run_id = ?",
        (timestamp, connection.json(counts), run_id),
    )
    return counts
