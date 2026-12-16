"""Approve, preflight and transactionally apply an AusTender manifest.

Approval and application are deliberately separate.  An approved manifest is
immutable input to a later application, and application requires the caller to
repeat a confirmation token containing the exact manifest SHA-256.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any, Callable

from .austender_manifest import _load_json, _schema_errors, validate_manifest
from .db import Database, canonical_json, decode_json, normalize_json_value, transactional
from .ids import alias_id, external_identifier_id, normalize_external_id, normalize_name


APPLICATION_VERSION = "0.1.0"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_record(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def _write_json(path: Path, payload: dict[str, Any], *, immutable: bool = False) -> None:
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if immutable and path.exists():
        if path.read_text(encoding="utf-8") != serialized:
            raise FileExistsError(f"Refusing to replace immutable artifact {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(serialized, encoding="utf-8")


def approval_confirmation_token(manifest_id: str, manifest_sha256: str) -> str:
    return f"APPLY {manifest_id} {manifest_sha256}"


def approve_manifest(
    *,
    root: Path,
    review_manifest_path: Path,
    validation_path: Path,
    package_lock_path: Path,
    approved_manifest_path: Path,
    approval_record_path: Path,
    reviewer: str,
    approved_at: str,
    authorization_note: str,
) -> dict[str, Any]:
    """Create an immutable approved copy; this function performs no database work."""
    if not reviewer.strip():
        raise ValueError("Approval requires a reviewer identifier")
    if not authorization_note.strip():
        raise ValueError("Approval requires an authorization note")
    review_manifest = _load_json(review_manifest_path)
    validation = _load_json(validation_path)
    package_lock = _load_json(package_lock_path)
    review_sha = _sha256_file(review_manifest_path)
    if review_manifest["status"] != "review_ready" or review_manifest["approval"] is not None:
        raise ValueError("Only an unapproved review-ready manifest can be approved")
    if validation["status"] != "pass" or validation["failures"]:
        raise ValueError("The review-ready manifest does not have a passing validation")
    if validation["manifest_sha256"] != review_sha:
        raise ValueError("Validation does not lock the supplied review-ready manifest")
    package_files = {item["path"]: item["sha256"] for item in package_lock["files"]}
    review_relative = str(review_manifest_path.relative_to(root))
    if package_files.get(review_relative) != review_sha:
        raise ValueError("Package lock does not lock the supplied review-ready manifest")
    for relative, expected in package_files.items():
        path = root / relative
        if not path.is_file() or _sha256_file(path) != expected:
            raise ValueError(f"Package file lock failed for {relative}")

    approved = copy.deepcopy(review_manifest)
    approved["status"] = "approved"
    approved["approval"] = {
        "reviewer": reviewer.strip(),
        "approved_at": approved_at,
        "authorization_note": authorization_note.strip(),
    }
    schema = _load_json(
        root
        / "power-map/01-ontology/schemas/austender_procurement_manifest.schema.v0.1.0.json"
    )
    errors = _schema_errors(approved, schema)
    if errors:
        raise ValueError("Approved manifest is invalid: " + "; ".join(errors))
    _write_json(approved_manifest_path, approved, immutable=True)
    approved_sha = _sha256_file(approved_manifest_path)
    approval_record = normalize_json_value(
        {
            "approval_version": APPLICATION_VERSION,
            "approval_type": "austender_procurement_manifest",
            "manifest_id": approved["manifest_id"],
            "status": "approved_manifest_prepared",
            "reviewer": reviewer.strip(),
            "approved_at": approved_at,
            "authorization_note": authorization_note.strip(),
            "canonical_write_authorised": False,
            "separate_apply_confirmation_required": True,
            "review_ready_manifest": {
                "path": review_relative,
                "sha256": review_sha,
            },
            "review_validation": {
                "path": str(validation_path.relative_to(root)),
                "sha256": _sha256_file(validation_path),
            },
            "review_package_lock": {
                "path": str(package_lock_path.relative_to(root)),
                "sha256": _sha256_file(package_lock_path),
            },
            "approved_manifest": {
                "path": str(approved_manifest_path.relative_to(root)),
                "sha256": approved_sha,
            },
            "required_apply_confirmation_token": approval_confirmation_token(
                approved["manifest_id"], approved_sha
            ),
        }
    )
    _write_json(approval_record_path, approval_record, immutable=True)
    return {
        "manifest": approved,
        "manifest_sha256": approved_sha,
        "approval_record": approval_record,
    }


def application_write_plan(manifest: dict[str, Any]) -> dict[str, int]:
    create_entities = [
        item for item in manifest["identity_actions"] if item["action"] == "create"
    ]
    return {
        "evidence_sources": len(manifest["evidence_source_actions"]),
        "evidence_anchors": manifest["counts"]["evidence_anchor_create_total"],
        "entities": len(create_entities),
        "entity_aliases": sum(len(item["record"]["aliases"]) for item in create_entities),
        "external_identifiers": sum(
            len(item["record"]["external_ids"]) for item in create_entities
        ),
        "events": len(manifest["event_actions"]),
        "event_participants": sum(
            len(item["record"]["participants"]) for item in manifest["event_actions"]
        ),
        "event_reforms": sum(
            len(item["record"]["reform_ids"]) for item in manifest["event_actions"]
        ),
        "relationships": len(manifest["relationship_actions"]),
        "relationship_events": sum(
            len(item["record"]["basis_event_ids"])
            for item in manifest["relationship_actions"]
        ),
        "record_evidence": len(manifest["record_evidence_actions"]),
        "ingest_runs": 1,
        "source_records": len(manifest["source_record_actions"]),
        "identity_resolutions": len(manifest["identity_resolution_actions"]),
        "review_queue": len(manifest["review_queue_actions"]),
    }


def preflight_application(
    connection: Database,
    *,
    root: Path,
    approved_manifest_path: Path,
    exclusion_path: Path,
    generated_at: str,
) -> dict[str, Any]:
    """Validate an approved manifest in a read-only canonical transaction."""
    manifest = _load_json(approved_manifest_path)
    if manifest["status"] != "approved" or not manifest.get("approval"):
        raise ValueError("Preflight requires an approved manifest")
    validation = validate_manifest(
        connection,
        root=root,
        manifest=manifest,
        exclusion_ledger=_load_json(exclusion_path),
        manifest_path=approved_manifest_path,
        exclusion_path=exclusion_path,
        require_read_only=True,
    )
    plan = application_write_plan(manifest)
    before = validation["database_state_before"]
    after = dict(before)
    for table, addition in plan.items():
        after[table] = before[table] + addition
    manifest_sha = _sha256_file(approved_manifest_path)
    return normalize_json_value(
        {
            "preflight_version": APPLICATION_VERSION,
            "preflight_type": "austender_procurement_application",
            "generated_at": generated_at,
            "status": validation["status"],
            "canonical_write_performed": False,
            "manifest_id": manifest["manifest_id"],
            "manifest_path": str(approved_manifest_path.relative_to(root)),
            "manifest_sha256": manifest_sha,
            "approval": manifest["approval"],
            "required_apply_confirmation_token": approval_confirmation_token(
                manifest["manifest_id"], manifest_sha
            ),
            "write_plan": plan,
            "database_state_before": before,
            "expected_database_state_after": after,
            "validation_checks": validation["checks"],
            "failures": validation["failures"],
        }
    )


def preflight_markdown(preflight: dict[str, Any]) -> str:
    lines = [
        "# AusTender canonical application preflight",
        "",
        f"**Manifest:** `{preflight['manifest_id']}`  ",
        f"**Manifest SHA-256:** `{preflight['manifest_sha256']}`  ",
        f"**Status:** `{preflight['status']}`  ",
        "**Canonical write performed:** `no`",
        "",
        "## Exact write plan",
        "",
        "| Table | Before | Add | Expected after |",
        "|---|---:|---:|---:|",
    ]
    for table, addition in preflight["write_plan"].items():
        lines.append(
            f"| `{table}` | {preflight['database_state_before'][table]} | "
            f"{addition} | {preflight['expected_database_state_after'][table]} |"
        )
    lines.extend(
        [
            "",
            "## Separate confirmation required",
            "",
            "Application is blocked until the project owner explicitly supplies this exact token:",
            "",
            f"`{preflight['required_apply_confirmation_token']}`",
            "",
            "The application command revalidates every drift lock inside the write transaction. Any failure rolls back the entire transaction. MCP deployment is outside this authorization.",
            "",
        ]
    )
    return "\n".join(lines)


def _existing_ids(
    connection: Database,
    *,
    table: str,
    column: str,
    identifiers: set[str],
) -> set[str]:
    """Return manifest identifiers present in one table, using bounded queries."""
    present: set[str] = set()
    ordered = sorted(identifiers)
    for offset in range(0, len(ordered), 500):
        batch = ordered[offset : offset + 500]
        placeholders = ", ".join("?" for _ in batch)
        rows = connection.execute(
            f"SELECT {column} FROM {table} WHERE {column} IN ({placeholders})",
            batch,
        ).fetchall()
        present.update(row[column] for row in rows)
    return present


def verify_applied_manifest(
    connection: Database,
    *,
    root: Path,
    approved_manifest_path: Path,
    exclusion_path: Path,
    receipt_path: Path,
    generated_at: str,
) -> dict[str, Any]:
    """Independently verify a completed application without modifying canonical data."""
    manifest = _load_json(approved_manifest_path)
    exclusion = _load_json(exclusion_path)
    receipt = _load_json(receipt_path)
    checks: list[dict[str, Any]] = []
    failures: list[str] = []

    def check(
        check_id: str,
        description: str,
        *,
        expected: Any,
        observed: Any,
        passed: bool | None = None,
    ) -> None:
        result = expected == observed if passed is None else passed
        checks.append(
            normalize_json_value(
                {
                    "check_id": check_id,
                    "description": description,
                    "status": "pass" if result else "fail",
                    "expected": expected,
                    "observed": observed,
                }
            )
        )
        if not result:
            failures.append(check_id)

    receipt_body = dict(receipt)
    recorded_receipt_sha = receipt_body.pop("receipt_sha256", None)
    computed_receipt_sha = _sha256_record(receipt_body)
    check(
        "receipt_hash",
        "The immutable application receipt has not changed.",
        expected=recorded_receipt_sha,
        observed=computed_receipt_sha,
    )
    manifest_sha = _sha256_file(approved_manifest_path)
    check(
        "receipt_manifest_lock",
        "The receipt identifies the exact approved manifest on disk.",
        expected={
            "manifest_id": manifest["manifest_id"],
            "manifest_sha256": manifest_sha,
            "status": "applied",
        },
        observed={
            "manifest_id": receipt.get("manifest_id"),
            "manifest_sha256": receipt.get("manifest_sha256"),
            "status": receipt.get("status"),
        },
    )
    check(
        "mcp_boundary",
        "The application receipt records that MCP deployment was not performed.",
        expected=False,
        observed=receipt.get("mcp_deployment_performed"),
    )

    plan = application_write_plan(manifest)
    check(
        "write_plan",
        "Receipt write counts equal the approved manifest write plan.",
        expected=plan,
        observed=receipt.get("write_counts"),
    )
    observed_counts = _affected_counts(connection, list(plan))
    check(
        "database_counts",
        "Live canonical table counts equal the committed receipt counts.",
        expected=receipt.get("database_state_after"),
        observed=observed_counts,
    )

    action_groups = {
        "entities": (
            "entities",
            "entity_id",
            {item["target_entity_id"] for item in manifest["identity_actions"]},
        ),
        "events": (
            "events",
            "event_id",
            {item["event_id"] for item in manifest["event_actions"]},
        ),
        "relationships": (
            "relationships",
            "relationship_id",
            {item["relationship_id"] for item in manifest["relationship_actions"]},
        ),
        "evidence_sources": (
            "evidence_sources",
            "evidence_source_id",
            {item["source_id"] for item in manifest["evidence_source_actions"]},
        ),
        "source_records": (
            "source_records",
            "source_record_id",
            {item["source_record_id"] for item in manifest["source_record_actions"]},
        ),
        "identity_resolutions": (
            "identity_resolutions",
            "resolution_id",
            {
                item["resolution_id"]
                for item in manifest["identity_resolution_actions"]
            },
        ),
        "review_queue": (
            "review_queue",
            "queue_item_id",
            {item["queue_item_id"] for item in manifest["review_queue_actions"]},
        ),
    }
    action_presence: dict[str, dict[str, int]] = {}
    for label, (table, column, expected_ids) in action_groups.items():
        present = _existing_ids(
            connection,
            table=table,
            column=column,
            identifiers=expected_ids,
        )
        missing = expected_ids - present
        action_presence[label] = {
            "expected": len(expected_ids),
            "present": len(present),
            "missing": len(missing),
        }
        check(
            f"{label}_present",
            f"Every approved {label.replace('_', ' ')} action is present.",
            expected=0,
            observed=len(missing),
        )

    expected_anchor_ids = {
        anchor["anchor_id"]
        for item in manifest["evidence_source_actions"]
        for anchor in item["record"]["anchors"]
    } | {
        item["anchor"]["anchor_id"]
        for item in manifest["existing_evidence_anchor_actions"]
    }
    present_anchor_ids = _existing_ids(
        connection,
        table="evidence_anchors",
        column="anchor_id",
        identifiers=expected_anchor_ids,
    )
    action_presence["evidence_anchors"] = {
        "expected": len(expected_anchor_ids),
        "present": len(present_anchor_ids),
        "missing": len(expected_anchor_ids - present_anchor_ids),
    }
    check(
        "evidence_anchors_present",
        "Every approved evidence anchor is present.",
        expected=0,
        observed=len(expected_anchor_ids - present_anchor_ids),
    )

    expected_evidence_links = {
        (
            item["record_kind"],
            item["record_id"],
            item["evidence_source_id"],
            item["anchor_id"],
        )
        for item in manifest["record_evidence_actions"]
    }
    observed_evidence_links = {
        (
            row["record_kind"],
            row["record_id"],
            row["evidence_source_id"],
            row["anchor_id"],
        )
        for row in connection.execute(
            """
            SELECT record_kind, record_id, evidence_source_id, anchor_id
            FROM record_evidence
            """
        ).fetchall()
    }
    missing_evidence_links = expected_evidence_links - observed_evidence_links
    action_presence["record_evidence"] = {
        "expected": len(expected_evidence_links),
        "present": len(expected_evidence_links & observed_evidence_links),
        "missing": len(missing_evidence_links),
    }
    check(
        "record_evidence_present",
        "Every approved record-to-evidence link is present.",
        expected=0,
        observed=len(missing_evidence_links),
    )

    run_action = manifest["ingest_run_action"]
    run = connection.execute(
        """
        SELECT ingest_run_id, adapter_name, adapter_version, snapshot_id,
               started_at, completed_at, status, counts, error
        FROM ingest_runs WHERE ingest_run_id = ?
        """,
        (run_action["ingest_run_id"],),
    ).fetchone()
    observed_run = None
    if run:
        observed_run = {
            "ingest_run_id": run["ingest_run_id"],
            "adapter_name": run["adapter_name"],
            "adapter_version": run["adapter_version"],
            "snapshot_id": run["snapshot_id"],
            "status": run["status"],
            "counts": normalize_json_value(decode_json(run["counts"])),
            "error": run["error"],
        }
    expected_run = {
        "ingest_run_id": run_action["ingest_run_id"],
        "adapter_name": run_action["adapter_name"],
        "adapter_version": run_action["adapter_version"],
        "snapshot_id": run_action["snapshot_id"],
        "status": "completed",
        "counts": run_action["counts"],
        "error": None,
    }
    check(
        "ingest_run",
        "The completed ingest run preserves the approved adapter and audit counts.",
        expected=expected_run,
        observed=observed_run,
    )

    source_rows = connection.execute(
        """
        SELECT source_record_id, source_external_key, proposed_record_type,
               resolution_status, canonical_record_id
        FROM source_records WHERE ingest_run_id = ?
        """,
        (run_action["ingest_run_id"],),
    ).fetchall()
    expected_source_rows = {
        (
            item["source_record_id"],
            item["source_external_key"],
            item["proposed_record_type"],
            item["resolution_status"],
            item["canonical_record_id"],
        )
        for item in manifest["source_record_actions"]
    }
    observed_source_rows = {
        (
            row["source_record_id"],
            row["source_external_key"],
            row["proposed_record_type"],
            row["resolution_status"],
            row["canonical_record_id"],
        )
        for row in source_rows
    }
    check(
        "source_record_audit",
        "Every source record has the approved key, type, resolution and canonical target.",
        expected={"records": len(expected_source_rows), "differences": 0},
        observed={
            "records": len(observed_source_rows),
            "differences": len(expected_source_rows ^ observed_source_rows),
        },
    )

    resolution_counts: dict[str, int] = {}
    record_type_counts: dict[str, int] = {}
    for row in source_rows:
        resolution_counts[row["resolution_status"]] = (
            resolution_counts.get(row["resolution_status"], 0) + 1
        )
        record_type_counts[row["proposed_record_type"]] = (
            record_type_counts.get(row["proposed_record_type"], 0) + 1
        )
    check(
        "resolution_accounting",
        "Resolution-status totals equal the approved ingest accounting.",
        expected=run_action["counts"]["by_resolution_status"],
        observed=resolution_counts,
    )
    check(
        "record_type_accounting",
        "Record-type totals equal the approved ingest accounting.",
        expected=run_action["counts"]["by_record_type"],
        observed=record_type_counts,
    )

    resolved_pairs = {
        (row["proposed_record_type"], row["canonical_record_id"])
        for row in source_rows
        if row["resolution_status"] in {"created", "matched"}
        and row["canonical_record_id"]
    }
    evidenced_pairs = {
        (kind, record_id)
        for kind, record_id, _source_id, _anchor_id in observed_evidence_links
    }
    missing_evidence_records = resolved_pairs - evidenced_pairs
    check(
        "resolved_record_evidence_coverage",
        "Every distinct created or matched canonical record has evidence.",
        expected={"missing": 0},
        observed={
            "resolved_distinct_records": len(resolved_pairs),
            "evidenced_distinct_records": len(resolved_pairs & evidenced_pairs),
            "missing": len(missing_evidence_records),
        },
        passed=not missing_evidence_records,
    )

    expected_unmatched = {
        item["source_record_id"]
        for item in manifest["source_record_actions"]
        if item["resolution_status"] == "unmatched"
        and item["canonical_record_id"] is None
    }
    observed_unmatched = {
        row["source_record_id"]
        for row in source_rows
        if row["resolution_status"] == "unmatched"
        and row["canonical_record_id"] is None
    }
    check(
        "unmatched_records_preserved",
        "The eleven held source records remain unmatched with no canonical target.",
        expected=sorted(expected_unmatched),
        observed=sorted(observed_unmatched),
    )

    queue_rows = connection.execute(
        """
        SELECT queue_item_id, source_record_id, status, reason_code
        FROM review_queue
        WHERE source_record_id IN (
            SELECT source_record_id FROM source_records WHERE ingest_run_id = ?
        )
        """,
        (run_action["ingest_run_id"],),
    ).fetchall()
    expected_queue_ids = {
        item["queue_item_id"] for item in manifest["review_queue_actions"]
    }
    observed_open_queue_ids = {
        row["queue_item_id"] for row in queue_rows if row["status"] == "open"
    }
    check(
        "open_review_queue",
        "Every held record has its approved open review item and no extra run item exists.",
        expected=sorted(expected_queue_ids),
        observed=sorted(observed_open_queue_ids),
    )

    excluded_event_ids = {
        item["event_id"] for item in exclusion["excluded_contracts"]
    }
    present_excluded_events = _existing_ids(
        connection,
        table="events",
        column="event_id",
        identifiers=excluded_event_ids,
    )
    check(
        "excluded_events_absent",
        "All five contracts blocked by the held identity remain absent canonically.",
        expected=[],
        observed=sorted(present_excluded_events),
    )
    held_name = exclusion["held_identities"][0]["source_name"]
    held_entity_count = connection.execute(
        "SELECT COUNT(*) AS count FROM entities WHERE canonical_name = ?",
        (held_name,),
    ).fetchone()["count"]
    check(
        "held_identity_absent",
        "The held National Environmental Protection Agency identity was not created.",
        expected=0,
        observed=held_entity_count,
    )

    consolidations = []
    consolidation_pass = True
    for action in manifest["relationship_actions"]:
        expected_events = set(action["record"]["basis_event_ids"])
        if len(expected_events) <= 1:
            continue
        rows = connection.execute(
            "SELECT event_id FROM relationship_events WHERE relationship_id = ?",
            (action["relationship_id"],),
        ).fetchall()
        observed_events = {row["event_id"] for row in rows}
        matches = expected_events == observed_events
        consolidation_pass = consolidation_pass and matches
        consolidations.append(
            {
                "relationship_id": action["relationship_id"],
                "contract_notice_ids": action["record"]["qualifiers"]["CN_IDs"],
                "basis_event_ids": sorted(observed_events),
                "status": "pass" if matches else "fail",
            }
        )
    check(
        "relationship_consolidations",
        "The four interval-identical relationship consolidations retain both basis events.",
        expected={"consolidations": manifest["counts"]["relationship_consolidations"], "failures": 0},
        observed={
            "consolidations": len(consolidations),
            "failures": sum(item["status"] == "fail" for item in consolidations),
        },
        passed=(
            consolidation_pass
            and len(consolidations) == manifest["counts"]["relationship_consolidations"]
        ),
    )

    snapshot_count = connection.execute(
        "SELECT COUNT(*) AS count FROM source_snapshots WHERE snapshot_id = ?",
        (run_action["snapshot_id"],),
    ).fetchone()["count"]
    check(
        "source_snapshot",
        "The ingest run points to the single archived AusTender source snapshot.",
        expected=1,
        observed=snapshot_count,
    )

    verification_body = normalize_json_value(
        {
            "verification_version": APPLICATION_VERSION,
            "verification_type": "austender_procurement_post_ingest",
            "generated_at": generated_at,
            "status": "pass" if not failures else "fail",
            "canonical_write_performed": False,
            "manifest_id": manifest["manifest_id"],
            "manifest_sha256": manifest_sha,
            "receipt_sha256": recorded_receipt_sha,
            "database_state_observed": observed_counts,
            "action_presence": action_presence,
            "ingest_run": observed_run,
            "coverage": {
                "source_records": len(source_rows),
                "by_record_type": record_type_counts,
                "by_resolution_status": resolution_counts,
                "resolved_distinct_records": len(resolved_pairs),
                "evidenced_distinct_records": len(resolved_pairs & evidenced_pairs),
                "missing_evidence_records": len(missing_evidence_records),
            },
            "unresolved": {
                "held_identity": held_name,
                "unmatched_source_records": len(observed_unmatched),
                "open_review_items": len(observed_open_queue_ids),
                "excluded_contract_notice_ids": sorted(
                    item["CN_ID"] for item in exclusion["excluded_contracts"]
                ),
            },
            "relationship_consolidations": consolidations,
            "checks": checks,
            "failures": failures,
            "mcp_deployment_performed": False,
        }
    )
    return {
        **verification_body,
        "verification_sha256": _sha256_record(verification_body),
    }


def post_ingest_verification_markdown(verification: dict[str, Any]) -> str:
    """Render the concise human-readable companion to the verification record."""
    coverage = verification["coverage"]
    unresolved = verification["unresolved"]
    lines = [
        "# AusTender post-ingest verification",
        "",
        f"**Manifest:** `{verification['manifest_id']}`  ",
        f"**Manifest SHA-256:** `{verification['manifest_sha256']}`  ",
        f"**Receipt SHA-256:** `{verification['receipt_sha256']}`  ",
        f"**Verification status:** `{verification['status']}`  ",
        "**Canonical write performed by verification:** `no`  ",
        "**MCP deployment performed:** `no`",
        "",
        "## Outcome",
        "",
        f"The applied ingest contains {coverage['source_records']:,} source records: "
        f"{coverage['by_resolution_status'].get('created', 0):,} created, "
        f"{coverage['by_resolution_status'].get('matched', 0):,} matched and "
        f"{coverage['by_resolution_status'].get('unmatched', 0):,} unresolved. "
        f"All {coverage['resolved_distinct_records']:,} distinct resolved canonical records "
        "have at least one evidence link.",
        "",
        "## Verification checks",
        "",
        "| Check | Result |",
        "|---|---|",
    ]
    for item in verification["checks"]:
        lines.append(f"| {item['description']} | `{item['status']}` |")
    lines.extend(
        [
            "",
            "## Deliberately unresolved",
            "",
            f"`{unresolved['held_identity']}` remains uncreated. Its five contract notices "
            "remain outside the canonical event and relationship tables, represented by "
            f"{unresolved['unmatched_source_records']} unmatched source records and "
            f"{unresolved['open_review_items']} open review items.",
            "",
            "Excluded contract notices: "
            + ", ".join(f"`{item}`" for item in unresolved["excluded_contract_notice_ids"])
            + ".",
            "",
            "## Boundary",
            "",
            "This report is a read-only verification of the local canonical PostgreSQL state. "
            "It does not register, start or deploy an MCP service.",
            "",
        ]
    )
    return "\n".join(lines)


def _insert_evidence_source(connection: Database, record: dict[str, Any]) -> None:
    connection.execute(
        """
        INSERT INTO evidence_sources(
            evidence_source_id, catalog_source_id, source_type, authority_tier,
            publisher, title, canonical_url, published_at, retrieved_at,
            snapshot_status, content_hash, archived_location, jurisdictions,
            review_status, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record["source_id"],
            record.get("source_catalog_id"),
            record["source_type"],
            record["authority_tier"],
            record["publisher"],
            record["title"],
            record["canonical_url"],
            record.get("published_at"),
            record["retrieved_at"],
            record["snapshot_status"],
            record.get("content_hash"),
            record.get("archived_location"),
            connection.json(record["jurisdictions"]),
            record["review_status"],
            record["created_at"],
            record["updated_at"],
            record.get("notes"),
        ),
    )


def _insert_anchor(
    connection: Database,
    *,
    evidence_source_id: str,
    anchor: dict[str, Any],
    created_at: str,
) -> None:
    connection.execute(
        """
        INSERT INTO evidence_anchors(
            anchor_id, evidence_source_id, anchor_type, locator, paraphrase,
            verbatim_quote, created_at, extracted_text
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            anchor["anchor_id"],
            evidence_source_id,
            anchor["anchor_type"],
            anchor["locator"],
            anchor["paraphrase"],
            anchor.get("verbatim_quote"),
            created_at,
            anchor.get("extracted_text"),
        ),
    )


def _insert_entity(connection: Database, record: dict[str, Any]) -> None:
    connection.execute(
        """
        INSERT INTO entities(
            entity_id, entity_type, entity_subtypes, canonical_name, description,
            jurisdictions, tags, status, valid_from, valid_to, review_status,
            confidence, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record["entity_id"],
            record["entity_type"],
            connection.json(record["entity_subtypes"]),
            record["canonical_name"],
            record.get("description"),
            connection.json(record["jurisdictions"]),
            connection.json(record["tags"]),
            record["status"],
            record.get("valid_from"),
            record.get("valid_to"),
            record["review_status"],
            record["confidence"],
            record["created_at"],
            record["updated_at"],
            record.get("notes"),
        ),
    )
    for alias in record["aliases"]:
        connection.execute(
            """
            INSERT INTO entity_aliases(
                alias_id, entity_id, name, normalized_name, alias_type,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                alias_id(
                    record["entity_id"],
                    alias["name"],
                    alias["alias_type"],
                    alias.get("valid_from"),
                ),
                record["entity_id"],
                alias["name"],
                normalize_name(alias["name"]),
                alias["alias_type"],
                alias.get("valid_from"),
                alias.get("valid_to"),
                record["created_at"],
            ),
        )
    for external in record["external_ids"]:
        connection.execute(
            """
            INSERT INTO external_identifiers(
                external_identifier_id, entity_id, system, value, normalized_value,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                external_identifier_id(
                    record["entity_id"], external["system"], external["value"]
                ),
                record["entity_id"],
                external["system"],
                external["value"],
                normalize_external_id(external["system"], external["value"]),
                external.get("valid_from"),
                external.get("valid_to"),
                record["created_at"],
            ),
        )


def _insert_event(connection: Database, record: dict[str, Any]) -> None:
    connection.execute(
        """
        INSERT INTO events(
            event_id, event_type, name, description, event_date, event_end_date,
            date_precision, decision_stage, jurisdictions, outcome_status,
            review_status, confidence, created_at, updated_at, notes, attributes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record["event_id"],
            record["event_type"],
            record["name"],
            record.get("description"),
            record.get("event_date"),
            record.get("event_end_date"),
            record["date_precision"],
            record.get("decision_stage"),
            connection.json(record["jurisdictions"]),
            record["outcome_status"],
            record["review_status"],
            record["confidence"],
            record["created_at"],
            record["updated_at"],
            record.get("notes"),
            connection.json(record.get("attributes", {})),
        ),
    )
    for participant in record["participants"]:
        connection.execute(
            "INSERT INTO event_participants(event_id, entity_id, role) VALUES (?, ?, ?)",
            (record["event_id"], participant["entity_id"], participant["role"]),
        )
    for reform_id in record["reform_ids"]:
        connection.execute(
            "INSERT INTO event_reforms(event_id, reform_id) VALUES (?, ?)",
            (record["event_id"], reform_id),
        )


def _insert_relationship(connection: Database, record: dict[str, Any]) -> None:
    connection.execute(
        """
        INSERT INTO relationships(
            relationship_id, subject_id, predicate, object_id, valid_from, valid_to,
            recorded_at, superseded_at, jurisdictions, reform_id, assertion_type,
            review_status, confidence, resistance_channels, decision_stages,
            qualifiers, derivation_rule, input_record_ids, hypothesis_text,
            falsification_condition, alternative_explanations, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record["relationship_id"],
            record["subject_id"],
            record["predicate"],
            record["object_id"],
            record.get("valid_from"),
            record.get("valid_to"),
            record["recorded_at"],
            record.get("superseded_at"),
            connection.json(record["jurisdictions"]),
            record.get("reform_id"),
            record["assertion_type"],
            record["review_status"],
            record["confidence"],
            connection.json(record["resistance_channels"]),
            connection.json(record["decision_stages"]),
            connection.json(record["qualifiers"]),
            record.get("derivation_rule"),
            connection.json(record["input_record_ids"]),
            record.get("hypothesis_text"),
            record.get("falsification_condition"),
            connection.json(record["alternative_explanations"]),
            record["created_at"],
            record["updated_at"],
            record.get("notes"),
        ),
    )
    for event_id in record["basis_event_ids"]:
        connection.execute(
            "INSERT INTO relationship_events(relationship_id, event_id) VALUES (?, ?)",
            (record["relationship_id"], event_id),
        )


def _affected_counts(connection: Database, tables: list[str]) -> dict[str, int]:
    return {
        table: connection.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()[
            "count"
        ]
        for table in tables
    }


@transactional
def apply_approved_manifest(
    connection: Database,
    *,
    root: Path,
    approved_manifest_path: Path,
    exclusion_path: Path,
    confirmation_token: str,
    applied_at: str,
    failure_injector: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Apply every action atomically after exact-hash confirmation and live revalidation."""
    manifest = _load_json(approved_manifest_path)
    manifest_sha = _sha256_file(approved_manifest_path)
    required_token = approval_confirmation_token(manifest["manifest_id"], manifest_sha)
    if confirmation_token != required_token:
        raise ValueError("Exact manifest confirmation token was not supplied")
    if manifest["status"] != "approved" or not manifest.get("approval"):
        raise ValueError("Application requires an approved manifest")
    validation = validate_manifest(
        connection,
        root=root,
        manifest=manifest,
        exclusion_ledger=_load_json(exclusion_path),
        manifest_path=approved_manifest_path,
        exclusion_path=exclusion_path,
        require_read_only=False,
    )
    if validation["status"] != "pass":
        raise ValueError("Live manifest revalidation failed")
    plan = application_write_plan(manifest)
    tables = list(plan)
    before = _affected_counts(connection, tables)

    for action in manifest["evidence_source_actions"]:
        record = action["record"]
        _insert_evidence_source(connection, record)
        for anchor in record["anchors"]:
            _insert_anchor(
                connection,
                evidence_source_id=record["source_id"],
                anchor=anchor,
                created_at=record["created_at"],
            )
    for action in manifest["existing_evidence_anchor_actions"]:
        _insert_anchor(
            connection,
            evidence_source_id=action["evidence_source_id"],
            anchor=action["anchor"],
            created_at=applied_at,
        )
    if failure_injector:
        failure_injector("evidence")

    for action in manifest["identity_actions"]:
        if action["action"] == "create":
            _insert_entity(connection, action["record"])
    if failure_injector:
        failure_injector("entities")

    for action in manifest["event_actions"]:
        _insert_event(connection, action["record"])
    if failure_injector:
        failure_injector("events")

    for action in manifest["relationship_actions"]:
        _insert_relationship(connection, action["record"])
    if failure_injector:
        failure_injector("relationships")

    for action in manifest["record_evidence_actions"]:
        connection.execute(
            """
            INSERT INTO record_evidence(
                record_kind, record_id, evidence_source_id, anchor_id
            ) VALUES (?, ?, ?, ?)
            """,
            (
                action["record_kind"],
                action["record_id"],
                action["evidence_source_id"],
                action["anchor_id"],
            ),
        )

    run = manifest["ingest_run_action"]
    connection.execute(
        """
        INSERT INTO ingest_runs(
            ingest_run_id, adapter_name, adapter_version, snapshot_id,
            started_at, completed_at, status, counts, error
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run["ingest_run_id"],
            run["adapter_name"],
            run["adapter_version"],
            run["snapshot_id"],
            applied_at,
            applied_at,
            "completed",
            connection.json(run["counts"]),
            None,
        ),
    )
    for action in manifest["source_record_actions"]:
        connection.execute(
            """
            INSERT INTO source_records(
                source_record_id, ingest_run_id, source_external_key,
                proposed_record_type, payload, resolution_status,
                canonical_record_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                action["source_record_id"],
                action["ingest_run_id"],
                action["source_external_key"],
                action["proposed_record_type"],
                connection.json(action["payload"]),
                action["resolution_status"],
                action["canonical_record_id"],
                applied_at,
                applied_at,
            ),
        )
    reviewer = manifest["approval"]["reviewer"]
    for action in manifest["identity_resolution_actions"]:
        connection.execute(
            """
            INSERT INTO identity_resolutions(
                resolution_id, source_record_id, method, canonical_entity_id,
                confidence, reviewer, resolved_at, rationale
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                action["resolution_id"],
                action["source_record_id"],
                action["method"],
                action["canonical_entity_id"],
                action["confidence"],
                reviewer,
                applied_at,
                action["rationale"],
            ),
        )
    for action in manifest["review_queue_actions"]:
        connection.execute(
            """
            INSERT INTO review_queue(
                queue_item_id, queue_type, source_record_id, proposed_action,
                reason_code, priority, payload, status, created_at,
                resolved_at, resolved_by, resolution_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                action["queue_item_id"],
                action["queue_type"],
                action["source_record_id"],
                action["proposed_action"],
                action["reason_code"],
                action["priority"],
                connection.json(action["payload"]),
                "open",
                applied_at,
                None,
                None,
                None,
            ),
        )
    if failure_injector:
        failure_injector("audit")

    after = _affected_counts(connection, tables)
    expected_after = {table: before[table] + addition for table, addition in plan.items()}
    if after != expected_after:
        raise ValueError(
            f"Post-application counts differ from the approved plan: {after} != {expected_after}"
        )
    receipt_body = normalize_json_value(
        {
            "receipt_version": APPLICATION_VERSION,
            "receipt_type": "austender_procurement_manifest_application",
            "status": "applied",
            "manifest_id": manifest["manifest_id"],
            "manifest_path": str(approved_manifest_path.relative_to(root)),
            "manifest_sha256": manifest_sha,
            "reviewer": reviewer,
            "approved_at": manifest["approval"]["approved_at"],
            "applied_at": applied_at,
            "database_state_before": before,
            "database_state_after": after,
            "write_counts": plan,
            "open_review_items_preserved": len(manifest["review_queue_actions"]),
            "mcp_deployment_performed": False,
        }
    )
    return {**receipt_body, "receipt_sha256": _sha256_record(receipt_body)}
