"""Scoped appointments application; policy, named approval and exact token gated.

Preparation is read-only. Application owns one transaction, including the optional
receipt migration. The database receipt survives a failed filesystem export.
Earlier captured, researched and staged packages are never edited.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path

from .appointments_ingest import (
    DOMAIN, ENDPOINT_DRAFT, JSON_FIELDS, NAME, POLICY, TABLES, WORKSPACE,
    load_json, normalized, preflight_manifest, stage_state,
)
from .appointments_pilot import encoded, sha256, verify_selection_lock, write_once
from .db import SYSTEM_ROOT, connect, decode_json
from .ids import alias_id, identity_resolution_id, normalize_name, stable_id

STAGED = DOMAIN / "review/outputs/appointments-ingest.2026-10-01"
POLICY_ACCEPTANCE = DOMAIN / "review/endpoint-policy-acceptance.2026-10-01.json"
ADDENDUM = WORKSPACE / "power-map/00-governance/Appointments_reviewed_endpoint_exception.2026-10-01.md"
STAGING_LOCK_SHA = "6b74292e29d32a5d6c253f4e59d99de8ddd0b3a301abaa0e9585614350a91dc1"
MIGRATION = "0007_canonical_manifest_receipts"
RECEIPTS = "canonical_manifest_receipts"
KEYS = {"entity": ("entities", "entity_id"), "event": ("events", "event_id"),
        "relationship": ("relationships", "relationship_id")}
COLUMNS = {
    "entity": "entity_id entity_type entity_subtypes canonical_name description jurisdictions tags status valid_from valid_to review_status confidence created_at updated_at notes".split(),
    "event": "event_id event_type name description event_date event_end_date date_precision decision_stage jurisdictions outcome_status review_status confidence created_at updated_at notes attributes".split(),
    "relationship": "relationship_id subject_id predicate object_id valid_from valid_to recorded_at superseded_at jurisdictions reform_id assertion_type review_status confidence resistance_channels decision_stages qualifiers derivation_rule input_record_ids hypothesis_text falsification_condition alternative_explanations created_at updated_at notes".split(),
}
ARRAY_DEFAULTS = {"entity_subtypes", "tags", "input_record_ids", "alternative_explanations"}


def digest(value):
    return sha256(encoded(value))


def instant(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.microsecond:
        raise ValueError("Timestamp requires timezone and whole-second precision")
    return result.astimezone(timezone.utc)


def file_lock(path):
    return {"path": str(path.relative_to(WORKSPACE)), "sha256": sha256(path.read_bytes())}


def verify_policy():
    lock = STAGED / "appointments-ingest-lock.json"
    if sha256(lock.read_bytes()) != STAGING_LOCK_SHA:
        raise ValueError("Staging lock changed")
    verify_selection_lock(lock, WORKSPACE)
    policy = load_json(POLICY_ACCEPTANCE)
    allowed = {"scoped_reviewed_canonical_id_endpoints", "implement_and_test_application", "prepare_successor_manifest"}
    if policy["status"] != "approved_scoped_endpoint_exception" or policy["reviewer_codename"] != "P" or {k for k, v in policy["permissions"].items() if v} != allowed:
        raise ValueError("Endpoint policy scope or reviewer changed")
    if policy["approved_contract"] != str(ENDPOINT_DRAFT.relative_to(WORKSPACE)) or policy["research_lock_sha256"] != load_json(STAGED / "appointments-ingest-lock.json")["research_lock_sha256"]:
        raise ValueError("Endpoint acceptance refers to another contract")
    return policy


def review_ready(draft):
    policy = verify_policy()
    if draft["status"] != "draft_requires_named_review_and_endpoint_policy" or draft["approval"] is not None:
        raise ValueError("Expected the unapproved staging draft")
    paths = [POLICY_ACCEPTANCE, ADDENDUM, Path(__file__),
             SYSTEM_ROOT / "tests/test_appointments_apply.py",
             *[SYSTEM_ROOT / "migrations" / b / (MIGRATION + ".sql") for b in ("sqlite", "postgresql")]]
    result = {"version": "0.1.0", "kind": "appointments_scoped_application", "status": "review_ready",
        "reviewer_codename": "P", "reviewer_assignment_is_approval": False, "approval": None,
        "draft": deepcopy(draft), "draft_sha256": digest(draft),
        "policy_acceptance": policy, "artifact_locks": [file_lock(p) for p in paths],
        "staging_lock_sha256": STAGING_LOCK_SHA,
        "write_contract": {
            "atomic": True, "exact_confirmation_required": True,
            "endpoint_rule": "human_reviewed_same_batch_canonical_ids_only",
            "timestamp_rule": "created_at, updated_at and relationship recorded_at use actual application time; domain dates unchanged",
            "receipt_migration": MIGRATION, "receipt_migration_if_missing": "same transaction as canonical application",
            "evidence_sources_and_original_payloads": "unchanged; exact anchored record links added",
            "ingest_run_counts": "preserve original machine counts; current dispositions are in source_records",
            "held_items": "all 18 remain byte-equivalent under normalized database comparison",
            "agent_review": "must be labelled agent-assisted for P; not an independent human signoff",
            "mcp_deploy": False, "http_deploy": False, "site_deploy": False,
        }}
    result["manifest_id"] = stable_id("man", NAME, "application", digest(result))
    return result


def approve(review, *, reviewer, approved_at, authorization_note, authorization_reference,
            approval_origin="explicit_user_authorization"):
    """Prepare a successor only after the user actually approves the exact review artifact."""
    if review != review_ready(review["draft"]):
        raise ValueError("Review-ready manifest changed")
    if reviewer != "P" or approval_origin != "explicit_user_authorization" or not authorization_note.strip() or not authorization_reference.strip():
        raise ValueError("Named P approval requires explicit user authorization, not an agent signoff")
    if instant(approved_at) < instant(review["policy_acceptance"]["recorded_at"]):
        raise ValueError("Manifest approval predates policy acceptance")
    result = deepcopy(review)
    result["status"] = "approved_pending_exact_application_confirmation"
    result["approval"] = {"reviewer_codename": reviewer, "approved_at": approved_at,
        "authorization_note": authorization_note, "authorization_reference": authorization_reference,
        "approval_origin": approval_origin, "review_ready_sha256": digest(review),
        "independent_human_review_asserted": False}
    result.pop("manifest_id")
    result["manifest_id"] = stable_id("man", NAME, "approved_application", digest(result))
    return result


def validate_artifact(manifest, *, require_approval=False):
    review = review_ready(manifest["draft"])
    approval = manifest.get("approval")
    expected = review
    if approval:
        expected = approve(review, reviewer=approval["reviewer_codename"], approved_at=approval["approved_at"],
            authorization_note=approval["authorization_note"], authorization_reference=approval["authorization_reference"],
            approval_origin=approval["approval_origin"])
    if manifest != expected:
        raise ValueError("Application manifest, approval, code or policy changed")
    if require_approval and not approval:
        raise ValueError("Exact manifest has not received named approval")


def confirmation_token(manifest):
    validate_artifact(manifest, require_approval=True)
    return f"APPLY {manifest['manifest_id']} {digest(manifest)}"


def schema_ready(connection):
    if connection.backend == "postgresql":
        exists = bool(connection.execute("SELECT 1 FROM information_schema.tables WHERE table_schema = current_schema() AND table_name = ?", (RECEIPTS,)).fetchone())
    else:
        exists = bool(connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (RECEIPTS,)).fetchone())
    version = bool(connection.execute("SELECT 1 FROM schema_migrations WHERE version = ?", (MIGRATION,)).fetchone())
    if exists != version:
        raise ValueError("Partial receipt migration; manual reconciliation required")
    if exists:
        columns = [d[0] for d in connection.execute(f"SELECT * FROM {RECEIPTS} WHERE 1=0").description]
        if columns != ["manifest_id", "manifest_sha256", "receipt_sha256", "applied_at", "reviewer", "payload"]:
            raise ValueError("Receipt schema changed")
    return exists


def preflight(connection, bundle, manifest):
    validate_artifact(manifest)
    preflight_manifest(connection, bundle, manifest["draft"])
    ready = schema_ready(connection)
    if ready and connection.execute(f"SELECT 1 FROM {RECEIPTS} WHERE manifest_id = ?", (manifest["manifest_id"],)).fetchone():
        raise ValueError("Manifest already applied; use receipt verification")
    rows = canonical_rows(manifest, bundle["prepared_at"])
    return {"status": "technical_checks_pass", "manifest_id": manifest["manifest_id"],
        "manifest_sha256": digest(manifest), "reviewer_codename": "P",
        "endpoint_policy_approved": True, "named_exact_manifest_approved": bool(manifest["approval"]),
        "application_ready": False, "canonical_writes": 0,
        "receipt_migration_pending": not ready,
        "planned_inserts": {k: len(v) for k, v in rows.items()},
        "planned_review_resolutions": 113, "held_review_items": 18,
        "remaining_gates": (["Named approval of this exact successor manifest"] if not manifest["approval"] else [])
            + ["Separate exact-hash application confirmation", "Fresh validation under transaction locks"],
        "deployment_authorized": False}


def decision_note(manifest, binding):
    return json.dumps({"manifest_id": manifest["manifest_id"], "manifest_sha256": digest(manifest),
        "reviewer_codename": "P", "approval_origin": manifest["approval"]["approval_origin"],
        "authorization_reference": manifest["approval"]["authorization_reference"],
        "rationale": binding["rationale"], "endpoint_policy": str(ADDENDUM.relative_to(WORKSPACE))}, sort_keys=True)


def canonical_rows(manifest, timestamp):
    """Exact DB projection; no upserts, invented identifiers, confidence escalation or date changes."""
    result = {t: [] for t in ("entities", "entity_aliases", "events", "event_participants", "relationships", "relationship_events", "record_evidence", "identity_resolutions")}
    for action in manifest["draft"]["actions"]:
        kind, record = action["record_type"], action["record"]
        table, _ = KEYS[kind]
        row = {k: deepcopy(record.get(k, [] if k in ARRAY_DEFAULTS else None)) for k in COLUMNS[kind]}
        row.update(created_at=timestamp, updated_at=timestamp)
        if kind == "relationship":
            row["recorded_at"] = timestamp
        result[table].append(row)
        if kind == "entity":
            if record["external_ids"]:
                raise ValueError("This exception grants no external identifier writes")
            for a in record["aliases"]:
                result["entity_aliases"].append({"alias_id": alias_id(record["entity_id"], a["name"], a["alias_type"], a.get("valid_from")),
                    "entity_id": record["entity_id"], "name": a["name"], "normalized_name": normalize_name(a["name"]),
                    "alias_type": a["alias_type"], "valid_from": a.get("valid_from"), "valid_to": a.get("valid_to"), "created_at": timestamp})
            for b in action["bindings"]:
                method = "human_create" if b["resolution_action"] == "created" else "human_match"
                result["identity_resolutions"].append({"resolution_id": identity_resolution_id(b["source_record_id"], method, action["target_id"]),
                    "source_record_id": b["source_record_id"], "method": method, "canonical_entity_id": action["target_id"],
                    "confidence": record["confidence"], "reviewer": "P", "resolved_at": timestamp,
                    "rationale": decision_note(manifest, b) if manifest["approval"] else "Pending exact manifest approval"})
        elif kind == "event":
            if record["reform_ids"]:
                raise ValueError("No reform expansion authorized")
            result["event_participants"].extend({"event_id": record["event_id"], **p} for p in record["participants"])
        else:
            result["relationship_events"].extend({"relationship_id": record["relationship_id"], "event_id": e} for e in record["basis_event_ids"])
        links = {(e["evidence_source_id"], e["anchor_id"]) for b in action["bindings"] for e in b["evidence_links"]}
        result["record_evidence"].extend({"record_kind": kind, "record_id": action["target_id"], "evidence_source_id": s, "anchor_id": a} for s, a in sorted(links))
    return result


def ownership(manifest):
    actions = manifest["draft"]["actions"]
    ids = {kind: {a["target_id"] for a in actions if a["record_type"] == kind} for kind in KEYS}
    sources = {b["source_record_id"] for a in actions for b in a["bindings"]}
    queues = {b["queue_item_id"] for a in actions for b in a["bindings"]}
    people_sources = {b["source_record_id"] for a in actions if a["record_type"] == "entity" for b in a["bindings"]}
    return {"entities": ("entity_id", ids["entity"]), "entity_aliases": ("entity_id", ids["entity"]),
        "events": ("event_id", ids["event"]), "event_participants": ("event_id", ids["event"]),
        "relationships": ("relationship_id", ids["relationship"]), "relationship_events": ("relationship_id", ids["relationship"]),
        "record_evidence": ("record_id", set().union(*ids.values())),
        "identity_resolutions": ("source_record_id", people_sources),
        "source_records": ("source_record_id", sources), "review_queue": ("queue_item_id", queues)}


def outside_state(connection, manifest):
    owned = ownership(manifest)
    result = {}
    for table in TABLES:
        rows = [normalized(r) for r in connection.execute(f"SELECT * FROM {table}").fetchall()]
        if table in owned:
            field, ids = owned[table]
            rows = [r for r in rows if r[field] not in ids]
        result[table] = digest(sorted(rows, key=encoded))
    return result


def owned_rows(connection, manifest):
    result = {}
    for table, (field, ids) in ownership(manifest).items():
        marks = ",".join("?" for _ in ids)
        result[table] = sorted([normalized(r) for r in connection.execute(f"SELECT * FROM {table} WHERE {field} IN ({marks})", sorted(ids)).fetchall()], key=encoded)
    return result


def assert_projection(connection, manifest, expected):
    actual = owned_rows(connection, manifest)
    for table, rows in expected.items():
        if actual[table] != sorted(rows, key=encoded):
            raise ValueError("Applied row projection mismatch: " + table)


def verify_receipt(connection, bundle, manifest):
    validate_artifact(manifest, require_approval=True)
    if not schema_ready(connection):
        raise ValueError("No receipt schema")
    row = connection.execute(f"SELECT * FROM {RECEIPTS} WHERE manifest_id = ?", (manifest["manifest_id"],)).fetchone()
    if not row:
        raise ValueError("No committed receipt")
    receipt = decode_json(row["payload"])
    if row["manifest_sha256"] != digest(manifest) or row["receipt_sha256"] != digest(receipt) or receipt["manifest_sha256"] != digest(manifest) or row["reviewer"] != "P" or normalized(row)["applied_at"] != receipt["applied_at"]:
        raise ValueError("Receipt integrity failure")
    assert_projection(connection, manifest, canonical_rows(manifest, receipt["applied_at"]))
    state = {"owned": owned_rows(connection, manifest), "stage": stage_state(connection, bundle)}
    if digest(state) != receipt["post_state_sha256"]:
        raise ValueError("Applied or held state drifted since receipt")
    return receipt


def migrate_receipts(connection):
    if schema_ready(connection):
        return False
    script = (SYSTEM_ROOT / "migrations" / connection.backend / (MIGRATION + ".sql")).read_text()
    # This deliberately tiny, locked migration has no procedural SQL or literals
    # containing semicolons. Do not generalize this splitter to other migrations.
    statements = [s.strip() for s in script.split(";") if s.strip() and s.strip() not in ("BEGIN", "COMMIT")]
    for statement in statements:
        connection.execute(statement)
    if connection.backend == "sqlite":
        connection.execute("INSERT INTO schema_migrations(version, applied_at) VALUES (?,?)", (MIGRATION, now()))
    if not schema_ready(connection):
        raise ValueError("Receipt migration failed")
    return True


def insert_rows(connection, rows):
    for table, records in rows.items():
        for row in records:
            columns = list(row)
            connection.execute(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})",
                [connection.json(row[k]) if k in JSON_FIELDS else row[k] for k in columns])


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def apply_manifest(connection, bundle, manifest, *, confirmation, applied_at=None):
    """No call is authorized by policy approval alone. Use only after exact user confirmation."""
    validate_artifact(manifest, require_approval=True)
    if confirmation != confirmation_token(manifest):
        raise ValueError("Missing or incorrect exact application confirmation")
    # Never accidentally commit or roll back a caller's existing transaction.
    active = connection.raw_connection.info.transaction_status != 0 if connection.backend == "postgresql" else connection.raw_connection.in_transaction
    if active:
        raise ValueError("Application requires an idle, dedicated connection")
    timestamp = applied_at or now()
    if instant(timestamp) < instant(manifest["approval"]["approved_at"]):
        raise ValueError("Application predates manifest approval")
    try:
        if connection.backend == "postgresql":
            connection.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
            names = sorted([*TABLES, "predicate_vocabulary", "schema_migrations"])
            connection.execute("LOCK TABLE " + ",".join(names) + " IN SHARE ROW EXCLUSIVE MODE NOWAIT")
        else:
            connection.execute("BEGIN IMMEDIATE")
        if schema_ready(connection):
            if connection.backend == "postgresql":
                connection.execute(f"LOCK TABLE {RECEIPTS} IN SHARE ROW EXCLUSIVE MODE NOWAIT")
            exists = connection.execute(f"SELECT 1 FROM {RECEIPTS} WHERE manifest_id = ?", (manifest["manifest_id"],)).fetchone()
            if exists:
                receipt = verify_receipt(connection, bundle, manifest)
                connection.rollback()
                return receipt
        preflight(connection, bundle, manifest)
        outside = outside_state(connection, manifest)
        original_stage = stage_state(connection, bundle)
        migration_applied = migrate_receipts(connection)
        rows = canonical_rows(manifest, timestamp)
        insert_rows(connection, rows)
        decisions = {b["source_record_id"]: (a, b) for a in manifest["draft"]["actions"] for b in a["bindings"]}
        expected_stage = deepcopy(original_stage)
        queue_decisions = {b["queue_item_id"]: b for _, b in decisions.values()}
        for row in expected_stage["source_records"]:
            if row["source_record_id"] not in decisions:
                continue
            action, binding = decisions[row["source_record_id"]]
            disposition = "created" if binding["resolution_action"] == "created" else "matched"
            connection.execute("UPDATE source_records SET resolution_status=?, canonical_record_id=?, updated_at=? WHERE source_record_id=? AND resolution_status='unmatched' AND canonical_record_id IS NULL",
                (disposition, action["target_id"], timestamp, row["source_record_id"]))
            row.update(resolution_status=disposition, canonical_record_id=action["target_id"], updated_at=timestamp)
        for row in expected_stage["review_queue"]:
            if row["queue_item_id"] not in queue_decisions:
                continue
            note = decision_note(manifest, queue_decisions[row["queue_item_id"]])
            connection.execute("UPDATE review_queue SET status='accepted',resolved_at=?,resolved_by='P',resolution_notes=? WHERE queue_item_id=? AND status='open'",
                (timestamp, note, row["queue_item_id"]))
            row.update(status="accepted", resolved_at=timestamp, resolved_by="P", resolution_notes=note)
        for table in expected_stage:
            expected_stage[table] = sorted(expected_stage[table], key=encoded)
        if stage_state(connection, bundle) != expected_stage:
            raise ValueError("Source/queue resolution or held state mismatch")
        assert_projection(connection, manifest, rows)
        if outside_state(connection, manifest) != outside:
            raise ValueError("Out-of-scope rows changed; rolling back")
        receipt = {"version": "0.1.0", "status": "applied", "manifest_id": manifest["manifest_id"],
            "manifest_sha256": digest(manifest), "applied_at": timestamp, "reviewer_codename": "P",
            "approval": manifest["approval"], "receipt_migration_applied": migration_applied,
            "insert_counts": {k: len(v) for k, v in rows.items()}, "resolved_source_records": 113,
            "held_source_records": 18, "out_of_scope_rows_unchanged": True,
            "target_ids": [a["target_id"] for a in manifest["draft"]["actions"]],
            "post_state_sha256": digest({"owned": owned_rows(connection, manifest), "stage": expected_stage}),
            "deployment_authorized": False}
        connection.execute(f"INSERT INTO {RECEIPTS} (manifest_id,manifest_sha256,receipt_sha256,applied_at,reviewer,payload) VALUES (?,?,?,?,?,?)",
            (manifest["manifest_id"], digest(manifest), digest(receipt), timestamp, "P", connection.json(receipt)))
        verify_receipt(connection, bundle, manifest)
        connection.commit()
        return receipt
    except Exception:
        connection.rollback()
        raise


def apply_and_export(connection, bundle, manifest, *, confirmation, receipt_path, applied_at=None):
    receipt = apply_manifest(connection, bundle, manifest, confirmation=confirmation, applied_at=applied_at)
    # If export fails after commit, retry recovers this exact DB receipt without
    # re-applying or changing its original application timestamp.
    write_once(receipt_path, encoded(receipt))
    return receipt


def review_markdown(manifest, bundle, check):
    actions = manifest["draft"]["actions"]
    entities = {a["target_id"]: a for a in actions if a["record_type"] == "entity"}
    relationships = {a["record"]["basis_event_ids"][0]: a for a in actions if a["record_type"] == "relationship"}
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    lines = ["# Appointments application — exact manifest review", "", "Date: 1 October 2026",
        "", "Designated reviewer: P. Prepared by the assistant as implementation/review material; no completed review or independent human signoff is asserted.",
        "", f"Status: `{manifest['status']}`. The endpoint exception is approved; this successor manifest is not approved or applied.",
        "", f"Manifest ID: `{manifest['manifest_id']}`.  ", f"Manifest SHA-256: `{digest(manifest)}`.",
        "", "## What approval would cover", "",
        "33 people, five distinct bodies, 36 appointment events and 36 MEMBER_OF relationships. Resolve 113 source/review items, including three matches to people created in this same transaction. Preserve all 18 held source/review items and both vacancies.",
        "", "Canonical rows, exact source/evidence links, 41 identity decisions, queue resolutions and a durable database receipt would commit together. The currently missing receipt table would be installed by the locked 0007 migration inside that transaction. This packet applies neither migration nor data.",
        "", "Database creation/update timestamps would use the actual application time. Appointment dates, original source payloads, confidence and evidence-source review status remain as specified. No identifiers or broader influence assertions are invented.",
        "", "## Planned insert counts", "", "| Table | New rows |", "| --- | ---: |"]
    lines += [f"| {table} | {count} |" for table, count in check["planned_inserts"].items()]
    lines += ["", "Plus one database receipt, and the receipt-schema migration if absent. Exactly 113 source rows and 113 review items are updated; original ingest-run machine counts remain unchanged.",
        "", "## Exact identity mappings", "", "| Name | Type | Target ID | Source proposals |", "| --- | --- | --- | ---: |"]
    for a in sorted(entities.values(), key=lambda a: (a["record"]["entity_type"], a["record"]["canonical_name"])):
        r = a["record"]
        lines.append(f"| {cell(r['canonical_name'])} | {r['entity_type']} | `{a['target_id']}` | {len(a['bindings'])} |")
    lines += ["", "## Exact appointment and membership mappings", "",
        "| Person | Body | Role | Start | End | Event ID | Membership ID | Source row ID |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for a in sorted((a for a in actions if a["record_type"] == "event"), key=lambda a: a["record"]["name"]):
        r = a["record"]
        relation = relationships[a["target_id"]]
        edge = relation["record"]
        values = [entities[edge["subject_id"]]["record"]["canonical_name"], entities[edge["object_id"]]["record"]["canonical_name"],
            r["attributes"]["recommended_role"], r["event_date"], r["event_end_date"], a["target_id"], relation["target_id"], a["bindings"][0]["row_id"]]
        lines.append("| " + " | ".join(cell(v) for v in values) + " |")
    lines += ["", "## Held rows — no canonical writes", "", "| Person | Source row | Release condition |", "| --- | --- | --- |"]
    for r in bundle["records"]:
        p = r["payload"]
        if p["hold"] and r["proposed_record_type"] == "entity":
            lines.append("| " + " | ".join(cell(v) for v in (p["candidate"]["canonical_name"], p["row_id"], p["research_recommendation"]["release_condition"])) + " |")
    lines += ["", "## Evidence and approval boundary", "",
        "The [row-by-row research report](../appointments-research.2026-10-01/Appointments_researched_decisions.md) explains the evidence and date decisions. The [machine-readable successor](appointments-application-manifest.review-ready.json) binds every original row, ingest/source/queue ID, candidate hash, exact anchor and rationale through its frozen draft.",
        "", "P is a codename, not permission to manufacture a human signature. If the user delegates P's review to the assistant, record it as agent-assisted review for P. Actual user authorization must be recorded separately.",
        "", "Next: explicit named approval of this exact review-ready manifest. Then generate the immutable approved successor and request its separate exact-hash APPLY confirmation. Any drift requires fresh preparation and approval. MCP, HTTP and site deployment remain paused.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "preflight", "approve", "apply", "verify-receipt"])
    parser.add_argument("--database", default="postgresql:///maw_aus_power_map")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--reviewer")
    parser.add_argument("--authorization-note")
    parser.add_argument("--authorization-reference")
    parser.add_argument("--confirmation")
    args = parser.parse_args()
    bundle = load_json(STAGED / "appointments-staging-bundle.json")
    if args.command == "approve":
        if not all((args.manifest, args.reviewer, args.authorization_note, args.authorization_reference)):
            parser.error("approve requires review-ready --manifest, --reviewer, --authorization-note and --authorization-reference")
        result = approve(load_json(args.manifest), reviewer=args.reviewer, approved_at=now(),
            authorization_note=args.authorization_note, authorization_reference=args.authorization_reference)
        write_once(args.output / "appointments-application-manifest.approved.json", encoded(result))
        print(json.dumps({"status": result["status"], "manifest_id": result["manifest_id"], "manifest_sha256": digest(result), "canonical_writes": 0}, indent=2))
        return
    connection = connect(args.database)
    try:
        if connection.backend != "postgresql":
            raise ValueError("Operational commands require PostgreSQL")
        if args.command != "apply":
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        if args.command == "prepare":
            manifest = review_ready(load_json(STAGED / "appointments-change-manifest.draft.json"))
            result = preflight(connection, bundle, manifest)
            write_once(args.output / "appointments-application-manifest.review-ready.json", encoded(manifest))
            write_once(args.output / "appointments-application-preflight.json", encoded(result))
            write_once(args.output / "Appointments_exact_manifest_review.md", review_markdown(manifest, bundle, result).encode("utf-8"))
        else:
            if not args.manifest:
                parser.error("--manifest is required")
            manifest = load_json(args.manifest)
            if args.command == "apply":
                result = apply_and_export(connection, bundle, manifest, confirmation=args.confirmation,
                    receipt_path=args.output / "appointments-application-receipt.json")
            elif args.command == "verify-receipt":
                result = verify_receipt(connection, bundle, manifest)
            else:
                result = preflight(connection, bundle, manifest)
        print(json.dumps(result, indent=2))
    finally:
        connection.rollback()
        connection.close()


if __name__ == "__main__":
    main()
