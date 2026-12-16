"""Manifest-driven, transactional batch identity adjudication."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from typing import Any

from .db import Database, canonical_json, decode_json, normalize_json_value, transactional
from .ids import normalize_external_id, relationship_id, stable_id
from .review import (
    apply_claim_create,
    apply_claim_match,
    apply_entity_create,
    apply_entity_match,
    apply_event_create,
    apply_event_match,
    apply_relationship_create,
    apply_relationship_match,
    apply_review_rejection,
    validate_relationship_types,
)


BATCH_VERSION = "0.1.0"


def _candidate_sha256(candidate: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(candidate).encode("utf-8")).hexdigest()


def _external_identifiers(candidate: dict[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "system": value["system"],
            "value": value["value"],
            "normalized_value": normalize_external_id(value["system"], value["value"]),
        }
        for value in candidate.get("external_ids", [])
    ]


def _identifier_matches(connection: Database, candidate: dict[str, Any]) -> set[str]:
    matches: set[str] = set()
    for external in _external_identifiers(candidate):
        rows = connection.execute(
            """
            SELECT entity_id FROM external_identifiers
            WHERE system = ? AND normalized_value = ?
            """,
            (external["system"], external["normalized_value"]),
        ).fetchall()
        matches.update(row["entity_id"] for row in rows)
    return matches


def _endpoint_matches(connection: Database, identifiers: list[dict[str, Any]]) -> set[str]:
    matches: set[str] = set()
    for external in identifiers:
        rows = connection.execute(
            """
            SELECT entity_id FROM external_identifiers
            WHERE system = ? AND normalized_value = ?
            """,
            (
                external["system"],
                normalize_external_id(external["system"], external["value"]),
            ),
        ).fetchall()
        matches.update(row["entity_id"] for row in rows)
    return matches


def _resolved_reform_id(
    connection: Database,
    candidate: dict[str, Any],
) -> tuple[str | None, str | None]:
    identifiers = candidate.get("reform_external_ids", [])
    if not identifiers:
        return candidate.get("reform_id"), None
    matches = _endpoint_matches(connection, identifiers)
    if len(matches) != 1:
        return None, "the reform reference does not resolve to exactly one entity"
    reform_id = next(iter(matches))
    row = connection.execute(
        "SELECT entity_type FROM entities WHERE entity_id = ?", (reform_id,)
    ).fetchone()
    if not row or row["entity_type"] != "reform":
        return None, "the resolved reform reference is not a reform entity"
    return reform_id, None


def _resolved_event_links(
    connection: Database,
    candidate: dict[str, Any],
) -> tuple[list[dict[str, str]], list[str], str | None]:
    participants: list[dict[str, str]] = []
    for participant in candidate.get("participant_external_ids", []):
        matches = _endpoint_matches(connection, [participant])
        if len(matches) != 1:
            return [], [], "an event participant does not resolve to exactly one entity"
        participants.append(
            {
                "entity_id": next(iter(matches)),
                "role": str(participant.get("role") or "participant"),
            }
        )
    if not participants:
        return [], [], "the event has no resolvable participant"

    reform_ids: set[str] = set()
    for reference in candidate.get("reform_external_ids", []):
        identifiers = reference if isinstance(reference, list) else [reference]
        matches = _endpoint_matches(connection, identifiers)
        if len(matches) != 1:
            return [], [], "an event reform does not resolve to exactly one entity"
        reform_id = next(iter(matches))
        row = connection.execute(
            "SELECT entity_type FROM entities WHERE entity_id = ?", (reform_id,)
        ).fetchone()
        if not row or row["entity_type"] != "reform":
            return [], [], "an event reform reference resolved to a non-reform entity"
        reform_ids.add(reform_id)
    if not reform_ids:
        for participant in participants:
            row = connection.execute(
                "SELECT entity_type FROM entities WHERE entity_id = ?",
                (participant["entity_id"],),
            ).fetchone()
            if row and row["entity_type"] == "reform":
                reform_ids.add(participant["entity_id"])

    unique_participants = {
        (participant["entity_id"], participant["role"]): participant
        for participant in participants
    }
    return list(unique_participants.values()), sorted(reform_ids), None


def _resolved_claim_links(
    connection: Database,
    candidate: dict[str, Any],
) -> tuple[str | None, str | None, str | None, str | None, str | None]:
    claimant_matches = _endpoint_matches(connection, candidate.get("claimant_external_ids", []))
    if len(claimant_matches) != 1:
        return None, None, None, None, "the claimant does not resolve to exactly one entity"
    claimant_id = next(iter(claimant_matches))

    reform_id, reform_error = _resolved_reform_id(connection, candidate)
    if reform_error or not reform_id:
        return None, None, None, None, reform_error or "the claim has no reform"

    component = connection.execute(
        """
        SELECT component_id FROM reform_components
        WHERE reform_id = ? AND component_key = ?
        """,
        (reform_id, candidate.get("component_key")),
    ).fetchall()
    if len(component) != 1:
        return None, None, None, None, "the component does not resolve within the reform"
    component_id = component[0]["component_id"]

    submission_event_id = candidate.get("submission_event_id")
    if submission_event_id:
        event = connection.execute(
            "SELECT 1 FROM events WHERE event_id = ?", (submission_event_id,)
        ).fetchone()
        participant = connection.execute(
            """
            SELECT 1 FROM event_participants
            WHERE event_id = ? AND entity_id = ?
            """,
            (submission_event_id, claimant_id),
        ).fetchone()
        event_reform = connection.execute(
            """
            SELECT 1 FROM event_reforms
            WHERE event_id = ? AND reform_id = ?
            """,
            (submission_event_id, reform_id),
        ).fetchone()
        if not event or not participant or not event_reform:
            return None, None, None, None, "the submission event is not linked to claimant and reform"

    return claimant_id, reform_id, component_id, submission_event_id, None


def _scoped_run(
    connection: Database,
    scope_id: str,
    *,
    adapter_name: str = "apra_rse_register",
) -> dict[str, Any]:
    rows = connection.execute(
        """
        SELECT ir.*, ss.metadata AS snapshot_metadata
        FROM ingest_runs ir
        JOIN source_snapshots ss ON ss.snapshot_id = ir.snapshot_id
        WHERE ir.adapter_name = ? AND ir.status = 'completed'
        ORDER BY ir.completed_at DESC, ir.ingest_run_id DESC
        """,
        (adapter_name,),
    ).fetchall()
    for row in rows:
        run = dict(row)
        metadata = decode_json(run["snapshot_metadata"])
        if metadata.get("selection_scope_id") == scope_id or metadata.get("scope_id") == scope_id:
            run["snapshot_metadata"] = metadata
            return run
    # A previously captured immutable snapshot may predate a later, more specific
    # adapter and therefore lack that adapter's scope metadata. Permit the explicit
    # adapter-name-as-scope convention only when the adapter has exactly one run.
    if scope_id == adapter_name and len(rows) == 1:
        run = dict(rows[0])
        run["snapshot_metadata"] = decode_json(run["snapshot_metadata"])
        return run
    raise ValueError(
        f"No completed {adapter_name} ingest run found for scope {scope_id!r}"
    )


def build_apra_review_batch(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    adapter_name: str = "apra_rse_register",
    expected_entity_count: int | None = None,
    entity_label: str = "RSE",
    source_label: str = "APRA register",
) -> dict[str, Any]:
    """Build a reviewable manifest without changing canonical state."""
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved batch requires a reviewer and authorization note")

    run = _scoped_run(connection, scope["scope_id"], adapter_name=adapter_name)
    rows = connection.execute(
        """
        SELECT q.queue_item_id, q.source_record_id, q.payload AS review_payload,
               sr.source_external_key, sr.proposed_record_type, sr.resolution_status
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'identity'
        ORDER BY sr.source_external_key, q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    expected = (
        expected_entity_count
        if expected_entity_count is not None
        else scope["coverage"]["selected_rses"]
    )
    if len(rows) != expected:
        raise ValueError(
            f"Expected {expected} open APRA review items for the complete scope, found {len(rows)}"
        )

    decisions: list[dict[str, Any]] = []
    held = 0
    identifier_owners: dict[tuple[str, str], list[str]] = defaultdict(list)
    for row in rows:
        if row["proposed_record_type"] != "entity" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {row['queue_item_id']} is not an unmatched entity proposal")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        proposed_id = review_payload.get("proposed_canonical_id")
        identifiers = _external_identifiers(candidate)
        for external in identifiers:
            identifier_owners[(external["system"], external["normalized_value"])].append(
                row["queue_item_id"]
            )

        matches = sorted(_identifier_matches(connection, candidate))
        if not matches and proposed_id and not connection.execute(
            "SELECT 1 FROM entities WHERE entity_id = ?", (proposed_id,)
        ).fetchone():
            action = "create"
            target_entity_id = proposed_id
            rationale = (
                f"Create a canonical {entity_label} entity from the {source_label} candidate. "
                "Its authoritative external identifiers have no canonical conflict."
            )
        elif len(matches) == 1:
            action = "match"
            target_entity_id = matches[0]
            rationale = (
                "Match to the existing canonical entity identified by exactly one trustworthy "
                f"{source_label} identifier match."
            )
        else:
            action = "hold"
            target_entity_id = None
            rationale = "Hold for individual review because identity preconditions are ambiguous."
            held += 1

        decisions.append(
            {
                "action": action,
                "queue_item_id": row["queue_item_id"],
                "source_record_id": row["source_record_id"],
                "source_external_key": row["source_external_key"],
                "expected_candidate_sha256": _candidate_sha256(candidate),
                "target_entity_id": target_entity_id,
                "candidate": {
                    "canonical_name": candidate["canonical_name"],
                    "entity_type": candidate["entity_type"],
                    "external_identifiers": identifiers,
                },
                "rationale": rationale,
            }
        )

    duplicate_identifiers = [
        {
            "system": system,
            "normalized_value": value,
            "queue_item_ids": sorted(owners),
        }
        for (system, value), owners in sorted(identifier_owners.items())
        if value and len(owners) > 1
    ]
    if duplicate_identifiers:
        held += len({item for group in duplicate_identifiers for item in group["queue_item_ids"]})
    if approved and (held or duplicate_identifiers):
        raise ValueError("Cannot approve a batch containing held decisions or duplicate identifiers")

    return normalize_json_value(
        {
            "batch_version": BATCH_VERSION,
            "batch_id": stable_id("rbt", scope["scope_id"], run["ingest_run_id"]),
            "batch_type": "entity_identity_adjudication",
            "adapter_name": adapter_name,
            "scope_id": scope["scope_id"],
            "ingest_run_id": run["ingest_run_id"],
            "generated_at": generated_at,
            "status": "approved" if approved else "draft",
            "approval": {
                "reviewer": reviewer,
                "approved_at": generated_at if approved else None,
                "authorization_note": authorization_note,
            },
            "preconditions": {
                "expected_open_item_count": len(rows),
                "duplicate_identifiers": duplicate_identifiers,
                "held_decision_count": held,
                "apply_requires_explicit_confirmation": True,
            },
            "decision_counts": dict(sorted(Counter(item["action"] for item in decisions).items())),
            "decisions": decisions,
        }
    )


def build_apra_licensee_review_batch(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    return build_apra_review_batch(
        connection,
        scope=scope,
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
        adapter_name="apra_rse_governance",
        expected_entity_count=scope["coverage"]["selected_trustees"],
        entity_label="RSE licensee/trustee",
    )


def build_source_entity_review_batch(
    connection: Database,
    *,
    scope_id: str,
    adapter_name: str,
    expected_entity_count: int,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    entity_label: str = "source-backed",
    source_label: str = "authoritative source",
) -> dict[str, Any]:
    return build_apra_review_batch(
        connection,
        scope={"scope_id": scope_id, "coverage": {}},
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
        adapter_name=adapter_name,
        expected_entity_count=expected_entity_count,
        entity_label=entity_label,
        source_label=source_label,
    )


def build_apra_product_review_batch(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    return build_apra_review_batch(
        connection,
        scope=scope,
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
        adapter_name="apra_mysuper_products",
        expected_entity_count=scope["coverage"]["all_mysuper_products"],
        entity_label="MySuper product",
    )


def build_apra_relationship_review_batch(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    adapter_name: str = "apra_rse_governance",
    expected_relationship_count: int | None = None,
    relationship_label: str = "trustee-to-RSE formal-responsibility",
    subject_label: str = "trustee",
    object_label: str = "RSE",
    source_label: str = "APRA",
) -> dict[str, Any]:
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved batch requires a reviewer and authorization note")
    run = _scoped_run(
        connection,
        scope["scope_id"],
        adapter_name=adapter_name,
    )
    rows = connection.execute(
        """
        SELECT q.queue_item_id, q.source_record_id, q.payload AS review_payload,
               sr.source_external_key, sr.proposed_record_type, sr.resolution_status
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'relationship'
        ORDER BY sr.source_external_key, q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    expected = (
        expected_relationship_count
        if expected_relationship_count is not None
        else scope["coverage"]["selected_rses"]
    )
    if len(rows) != expected:
        raise ValueError(
            f"Expected {expected} open APRA relationship review items, found {len(rows)}"
        )

    decisions: list[dict[str, Any]] = []
    held = 0
    relationship_owners: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["proposed_record_type"] != "relationship" or row["resolution_status"] != "unmatched":
            raise ValueError(
                f"Review item {row['queue_item_id']} is not an unmatched relationship proposal"
            )
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        subject_matches = sorted(
            _endpoint_matches(connection, candidate.get("subject_external_ids", []))
        )
        object_matches = sorted(
            _endpoint_matches(connection, candidate.get("object_external_ids", []))
        )
        target_relationship_id = None
        subject_id = subject_matches[0] if len(subject_matches) == 1 else None
        object_id = object_matches[0] if len(object_matches) == 1 else None
        reform_id, reform_error = _resolved_reform_id(connection, candidate)
        if subject_id and object_id and not reform_error:
            try:
                validate_relationship_types(
                    connection,
                    subject_id=subject_id,
                    predicate=candidate["predicate"],
                    object_id=object_id,
                )
            except ValueError as exc:
                action = "hold"
                rationale = f"Hold for ontology review: {exc}"
                held += 1
            else:
                target_relationship_id = relationship_id(
                    subject_id,
                    candidate["predicate"],
                    object_id,
                    candidate.get("valid_from"),
                    candidate.get("valid_to"),
                )
                existing = connection.execute(
                    "SELECT 1 FROM relationships WHERE relationship_id = ?",
                    (target_relationship_id,),
                ).fetchone()
                action = "match" if existing else "create"
                rationale = (
                    f"Create the declared {source_label} {relationship_label} relationship."
                    if action == "create"
                    else "Match the source record to the existing identical canonical relationship."
                )
        else:
            action = "hold"
            rationale = (
                f"Hold because {reform_error}."
                if reform_error
                else (
                    f"Hold because the {subject_label} or {object_label} endpoint does not resolve "
                    "to exactly one canonical entity."
                )
            )
            held += 1
        if target_relationship_id:
            relationship_owners[target_relationship_id].append(row["queue_item_id"])
        decisions.append(
            {
                "action": action,
                "queue_item_id": row["queue_item_id"],
                "source_record_id": row["source_record_id"],
                "source_external_key": row["source_external_key"],
                "expected_candidate_sha256": _candidate_sha256(candidate),
                "relationship_id": target_relationship_id,
                "subject_id": subject_id,
                "predicate": candidate["predicate"],
                "object_id": object_id,
                "qualifiers": candidate.get("qualifiers", {}),
                "reform_id": reform_id,
                "rationale": rationale,
            }
        )

    duplicate_relationships = [
        {"relationship_id": key, "queue_item_ids": sorted(owners)}
        for key, owners in sorted(relationship_owners.items())
        if len(owners) > 1
    ]
    if approved and (held or duplicate_relationships):
        raise ValueError(
            "Cannot approve a relationship batch containing held or duplicate decisions"
        )
    return normalize_json_value(
        {
            "batch_version": BATCH_VERSION,
            "batch_id": stable_id(
                "rbt", scope["scope_id"], run["ingest_run_id"], "relationships"
            ),
            "batch_type": "relationship_assertion_adjudication",
            "adapter_name": adapter_name,
            "scope_id": scope["scope_id"],
            "ingest_run_id": run["ingest_run_id"],
            "generated_at": generated_at,
            "status": "approved" if approved else "draft",
            "approval": {
                "reviewer": reviewer,
                "approved_at": generated_at if approved else None,
                "authorization_note": authorization_note,
            },
            "preconditions": {
                "expected_open_item_count": len(rows),
                "duplicate_relationships": duplicate_relationships,
                "held_decision_count": held,
                "apply_requires_explicit_confirmation": True,
            },
            "decision_counts": dict(
                sorted(Counter(item["action"] for item in decisions).items())
            ),
            "decisions": decisions,
        }
    )


def build_source_relationship_review_batch(
    connection: Database,
    *,
    scope_id: str,
    adapter_name: str,
    expected_relationship_count: int,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    relationship_label: str = "source-backed",
    source_label: str = "authoritative source",
) -> dict[str, Any]:
    return build_apra_relationship_review_batch(
        connection,
        scope={"scope_id": scope_id},
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
        adapter_name=adapter_name,
        expected_relationship_count=expected_relationship_count,
        relationship_label=relationship_label,
        subject_label="subject",
        object_label="object",
        source_label=source_label,
    )


def build_source_event_review_batch(
    connection: Database,
    *,
    scope_id: str,
    adapter_name: str,
    expected_event_count: int,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    source_label: str = "authoritative source",
) -> dict[str, Any]:
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved batch requires a reviewer and authorization note")
    run = _scoped_run(connection, scope_id, adapter_name=adapter_name)
    rows = connection.execute(
        """
        SELECT q.queue_item_id, q.source_record_id, q.payload AS review_payload,
               sr.source_external_key, sr.proposed_record_type, sr.resolution_status
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'event'
        ORDER BY sr.source_external_key, q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    if len(rows) != expected_event_count:
        raise ValueError(
            f"Expected {expected_event_count} open event review items, found {len(rows)}"
        )

    decisions: list[dict[str, Any]] = []
    held = 0
    event_owners: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["proposed_record_type"] != "event" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {row['queue_item_id']} is not an unmatched event")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        participants, reform_ids, link_error = _resolved_event_links(connection, candidate)
        event_id = candidate.get("event_id")
        if not event_id or link_error:
            action = "hold"
            rationale = f"Hold because {link_error or 'the event has no deterministic ID'}."
            held += 1
        else:
            existing = connection.execute(
                "SELECT 1 FROM events WHERE event_id = ?", (event_id,)
            ).fetchone()
            action = "match" if existing else "create"
            rationale = (
                f"Create the event stated by the {source_label}."
                if action == "create"
                else "Match the source record to the existing identical canonical event."
            )
            event_owners[event_id].append(row["queue_item_id"])
        decisions.append(
            {
                "action": action,
                "queue_item_id": row["queue_item_id"],
                "source_record_id": row["source_record_id"],
                "source_external_key": row["source_external_key"],
                "expected_candidate_sha256": _candidate_sha256(candidate),
                "event_id": event_id,
                "participants": participants,
                "reform_ids": reform_ids,
                "rationale": rationale,
            }
        )
    duplicate_events = [
        {"event_id": event_id, "queue_item_ids": sorted(owners)}
        for event_id, owners in sorted(event_owners.items())
        if len(owners) > 1
    ]
    if approved and (held or duplicate_events):
        raise ValueError("Cannot approve an event batch containing held or duplicate decisions")
    return normalize_json_value(
        {
            "batch_version": BATCH_VERSION,
            "batch_id": stable_id("rbt", scope_id, run["ingest_run_id"], "events"),
            "batch_type": "event_assertion_adjudication",
            "adapter_name": adapter_name,
            "scope_id": scope_id,
            "ingest_run_id": run["ingest_run_id"],
            "generated_at": generated_at,
            "status": "approved" if approved else "draft",
            "approval": {
                "reviewer": reviewer,
                "approved_at": generated_at if approved else None,
                "authorization_note": authorization_note,
            },
            "preconditions": {
                "expected_open_item_count": len(rows),
                "duplicate_events": duplicate_events,
                "held_decision_count": held,
                "apply_requires_explicit_confirmation": True,
            },
            "decision_counts": dict(
                sorted(Counter(item["action"] for item in decisions).items())
            ),
            "decisions": decisions,
        }
    )


def build_apra_product_offer_review_batch(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    return build_apra_relationship_review_batch(
        connection,
        scope=scope,
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
        adapter_name="apra_mysuper_products",
        expected_relationship_count=scope["coverage"]["all_mysuper_products"],
        relationship_label="RSE-to-MySuper-product offer",
        subject_label="RSE",
        object_label="product",
    )


def build_source_claim_review_batch(
    connection: Database,
    *,
    scope_id: str,
    adapter_name: str,
    expected_claim_count: int,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
    source_label: str = "authoritative source",
) -> dict[str, Any]:
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved batch requires a reviewer and authorization note")
    run = _scoped_run(connection, scope_id, adapter_name=adapter_name)
    rows = connection.execute(
        """
        SELECT q.queue_item_id, q.source_record_id, q.payload AS review_payload,
               sr.source_external_key, sr.proposed_record_type, sr.resolution_status
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'claim'
        ORDER BY sr.source_external_key, q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    if len(rows) != expected_claim_count:
        raise ValueError(
            f"Expected {expected_claim_count} open claim review items, found {len(rows)}"
        )

    decisions: list[dict[str, Any]] = []
    held = 0
    claim_owners: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["proposed_record_type"] != "claim" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {row['queue_item_id']} is not an unmatched claim")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        claimant_id, reform_id, component_id, submission_event_id, link_error = (
            _resolved_claim_links(connection, candidate)
        )
        claim_id = candidate.get("claim_id")
        if not claim_id or link_error:
            action = "hold"
            rationale = f"Hold because {link_error or 'the claim has no deterministic ID'}."
            held += 1
        else:
            existing = connection.execute(
                "SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)
            ).fetchone()
            action = "match" if existing else "create"
            rationale = (
                f"Create the component-level position stated by the {source_label}."
                if action == "create"
                else "Match the source record to the existing identical canonical claim."
            )
            claim_owners[claim_id].append(row["queue_item_id"])
        decisions.append(
            {
                "action": action,
                "queue_item_id": row["queue_item_id"],
                "source_record_id": row["source_record_id"],
                "source_external_key": row["source_external_key"],
                "expected_candidate_sha256": _candidate_sha256(candidate),
                "claim_id": claim_id,
                "claimant_id": claimant_id,
                "reform_id": reform_id,
                "component_id": component_id,
                "submission_event_id": submission_event_id,
                "rationale": rationale,
            }
        )
    duplicate_claims = [
        {"claim_id": claim_id, "queue_item_ids": sorted(owners)}
        for claim_id, owners in sorted(claim_owners.items())
        if len(owners) > 1
    ]
    if approved and (held or duplicate_claims):
        raise ValueError("Cannot approve a claim batch containing held or duplicate decisions")
    return normalize_json_value(
        {
            "batch_version": BATCH_VERSION,
            "batch_id": stable_id("rbt", scope_id, run["ingest_run_id"], "claims"),
            "batch_type": "claim_assertion_adjudication",
            "adapter_name": adapter_name,
            "scope_id": scope_id,
            "ingest_run_id": run["ingest_run_id"],
            "generated_at": generated_at,
            "status": "approved" if approved else "draft",
            "approval": {
                "reviewer": reviewer,
                "approved_at": generated_at if approved else None,
                "authorization_note": authorization_note,
            },
            "preconditions": {
                "expected_open_item_count": len(rows),
                "duplicate_claims": duplicate_claims,
                "held_decision_count": held,
                "apply_requires_explicit_confirmation": True,
            },
            "decision_counts": dict(
                sorted(Counter(item["action"] for item in decisions).items())
            ),
            "decisions": decisions,
        }
    )


def validate_claim_review_batch(
    connection: Database,
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    if manifest.get("batch_version") != BATCH_VERSION:
        raise ValueError(f"Unsupported review batch version {manifest.get('batch_version')!r}")
    if manifest.get("batch_type") != "claim_assertion_adjudication":
        raise ValueError("Claim batch validator received the wrong batch type")
    if manifest.get("status") != "approved":
        raise ValueError("Review batch must have approved status before application")
    approval = manifest.get("approval") or {}
    if not approval.get("reviewer") or not approval.get("approved_at") or not approval.get(
        "authorization_note"
    ):
        raise ValueError("Approved review batch is missing reviewer, timestamp or authorization note")
    decisions = manifest.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("Review batch contains no decisions")
    if manifest.get("preconditions", {}).get("expected_open_item_count") != len(decisions):
        raise ValueError("Review batch decision count does not match its precondition")
    queue_ids = [decision.get("queue_item_id") for decision in decisions]
    claim_ids = [decision.get("claim_id") for decision in decisions]
    if len(set(queue_ids)) != len(queue_ids) or len(set(claim_ids)) != len(claim_ids):
        raise ValueError("Claim review batch contains duplicate queue or claim IDs")

    run = _scoped_run(connection, manifest["scope_id"], adapter_name=manifest["adapter_name"])
    if run["ingest_run_id"] != manifest.get("ingest_run_id"):
        raise ValueError("Review batch ingest run no longer matches the selected scope")
    current_rows = connection.execute(
        """
        SELECT q.queue_item_id
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'claim'
        ORDER BY q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    if {row["queue_item_id"] for row in current_rows} != set(queue_ids):
        raise ValueError("Open claim review queue changed after preparation")

    validated: list[dict[str, Any]] = []
    for decision in decisions:
        if decision.get("action") not in {"create", "match"}:
            raise ValueError(f"Unsupported or unresolved claim action {decision.get('action')!r}")
        row = connection.execute(
            """
            SELECT q.status, q.payload AS review_payload, sr.source_record_id,
                   sr.source_external_key, sr.proposed_record_type, sr.resolution_status
            FROM review_queue q
            JOIN source_records sr ON sr.source_record_id = q.source_record_id
            WHERE q.queue_item_id = ?
            """,
            (decision["queue_item_id"],),
        ).fetchone()
        if not row or row["status"] != "open" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {decision['queue_item_id']} is no longer open and unmatched")
        if row["source_record_id"] != decision["source_record_id"]:
            raise ValueError(f"Source-record mismatch for {decision['queue_item_id']}")
        if row["source_external_key"] != decision["source_external_key"]:
            raise ValueError(f"Source key mismatch for {decision['queue_item_id']}")
        if row["proposed_record_type"] != "claim":
            raise ValueError(f"Review item {decision['queue_item_id']} is not a claim proposal")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        if _candidate_sha256(candidate) != decision.get("expected_candidate_sha256"):
            raise ValueError(f"Candidate changed for {decision['queue_item_id']}")
        claimant_id, reform_id, component_id, submission_event_id, link_error = (
            _resolved_claim_links(connection, candidate)
        )
        expected_links = (
            decision.get("claimant_id"),
            decision.get("reform_id"),
            decision.get("component_id"),
            decision.get("submission_event_id"),
        )
        if link_error or (claimant_id, reform_id, component_id, submission_event_id) != expected_links:
            raise ValueError(f"Claim links changed for {decision['queue_item_id']}")
        claim_id = candidate.get("claim_id")
        if claim_id != decision.get("claim_id"):
            raise ValueError(f"Claim ID changed for {decision['queue_item_id']}")
        existing = connection.execute(
            "SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)
        ).fetchone()
        if decision["action"] == "create" and existing:
            raise ValueError(f"Claim {claim_id} already exists")
        if decision["action"] == "match" and not existing:
            raise ValueError(f"Claim {claim_id} no longer exists")
        if not decision.get("rationale"):
            raise ValueError(f"Decision {decision['queue_item_id']} has no rationale")
        validated.append({**decision, "candidate": candidate})
    return validated


def validate_event_review_batch(
    connection: Database,
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    if manifest.get("batch_version") != BATCH_VERSION:
        raise ValueError(f"Unsupported review batch version {manifest.get('batch_version')!r}")
    if manifest.get("batch_type") != "event_assertion_adjudication":
        raise ValueError("Event batch validator received the wrong batch type")
    if manifest.get("status") != "approved":
        raise ValueError("Review batch must have approved status before application")
    approval = manifest.get("approval") or {}
    if not approval.get("reviewer") or not approval.get("approved_at") or not approval.get(
        "authorization_note"
    ):
        raise ValueError("Approved review batch is missing reviewer, timestamp or authorization note")
    decisions = manifest.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("Review batch contains no decisions")
    if manifest.get("preconditions", {}).get("expected_open_item_count") != len(decisions):
        raise ValueError("Review batch decision count does not match its precondition")
    queue_ids = [decision.get("queue_item_id") for decision in decisions]
    event_ids = [decision.get("event_id") for decision in decisions]
    if len(set(queue_ids)) != len(queue_ids) or len(set(event_ids)) != len(event_ids):
        raise ValueError("Event review batch contains duplicate queue or event IDs")

    run = _scoped_run(
        connection,
        manifest["scope_id"],
        adapter_name=manifest["adapter_name"],
    )
    if run["ingest_run_id"] != manifest.get("ingest_run_id"):
        raise ValueError("Review batch ingest run no longer matches the selected scope")
    current_rows = connection.execute(
        """
        SELECT q.queue_item_id
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'event'
        ORDER BY q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    if {row["queue_item_id"] for row in current_rows} != set(queue_ids):
        raise ValueError("Open event review queue changed after preparation")

    validated: list[dict[str, Any]] = []
    for decision in decisions:
        if decision.get("action") not in {"create", "match"}:
            raise ValueError(f"Unsupported or unresolved event action {decision.get('action')!r}")
        row = connection.execute(
            """
            SELECT q.status, q.payload AS review_payload, sr.source_record_id,
                   sr.source_external_key, sr.proposed_record_type, sr.resolution_status
            FROM review_queue q
            JOIN source_records sr ON sr.source_record_id = q.source_record_id
            WHERE q.queue_item_id = ?
            """,
            (decision["queue_item_id"],),
        ).fetchone()
        if not row or row["status"] != "open" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {decision['queue_item_id']} is no longer open and unmatched")
        if row["source_record_id"] != decision["source_record_id"]:
            raise ValueError(f"Source-record mismatch for {decision['queue_item_id']}")
        if row["source_external_key"] != decision["source_external_key"]:
            raise ValueError(f"Source key mismatch for {decision['queue_item_id']}")
        if row["proposed_record_type"] != "event":
            raise ValueError(f"Review item {decision['queue_item_id']} is not an event proposal")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        if _candidate_sha256(candidate) != decision.get("expected_candidate_sha256"):
            raise ValueError(f"Candidate changed for {decision['queue_item_id']}")
        participants, reform_ids, link_error = _resolved_event_links(connection, candidate)
        if link_error:
            raise ValueError(f"Event links changed for {decision['queue_item_id']}: {link_error}")
        participant_pairs = sorted((item["entity_id"], item["role"]) for item in participants)
        decision_pairs = sorted(
            (item["entity_id"], item["role"]) for item in decision.get("participants", [])
        )
        if participant_pairs != decision_pairs or reform_ids != decision.get("reform_ids"):
            raise ValueError(f"Event links changed for {decision['queue_item_id']}")
        event_id = candidate.get("event_id")
        if event_id != decision.get("event_id"):
            raise ValueError(f"Event ID changed for {decision['queue_item_id']}")
        existing = connection.execute(
            "SELECT 1 FROM events WHERE event_id = ?", (event_id,)
        ).fetchone()
        if decision["action"] == "create" and existing:
            raise ValueError(f"Event {event_id} already exists")
        if decision["action"] == "match" and not existing:
            raise ValueError(f"Event {event_id} no longer exists")
        if not decision.get("rationale"):
            raise ValueError(f"Decision {decision['queue_item_id']} has no rationale")
        validated.append({**decision, "candidate": candidate})
    return validated


def validate_relationship_review_batch(
    connection: Database,
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    if manifest.get("batch_version") != BATCH_VERSION:
        raise ValueError(f"Unsupported review batch version {manifest.get('batch_version')!r}")
    if manifest.get("batch_type") != "relationship_assertion_adjudication":
        raise ValueError("Relationship batch validator received the wrong batch type")
    if manifest.get("status") != "approved":
        raise ValueError("Review batch must have approved status before application")
    approval = manifest.get("approval") or {}
    if not approval.get("reviewer") or not approval.get("approved_at") or not approval.get(
        "authorization_note"
    ):
        raise ValueError("Approved review batch is missing reviewer, timestamp or authorization note")
    decisions = manifest.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("Review batch contains no decisions")
    if manifest.get("preconditions", {}).get("expected_open_item_count") != len(decisions):
        raise ValueError("Review batch decision count does not match its precondition")
    queue_ids = [decision.get("queue_item_id") for decision in decisions]
    relationship_ids = [decision.get("relationship_id") for decision in decisions]
    if len(set(queue_ids)) != len(queue_ids) or len(set(relationship_ids)) != len(
        relationship_ids
    ):
        raise ValueError("Relationship review batch contains duplicate queue or relationship IDs")

    run = _scoped_run(
        connection,
        manifest["scope_id"],
        adapter_name=manifest.get("adapter_name", "apra_rse_governance"),
    )
    if run["ingest_run_id"] != manifest.get("ingest_run_id"):
        raise ValueError("Review batch ingest run no longer matches the selected scope")
    current_rows = connection.execute(
        """
        SELECT q.queue_item_id
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'assertion'
          AND sr.proposed_record_type = 'relationship'
        ORDER BY q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    if {row["queue_item_id"] for row in current_rows} != set(queue_ids):
        raise ValueError("Open relationship review queue changed after preparation")

    validated: list[dict[str, Any]] = []
    for decision in decisions:
        if decision.get("action") not in {"create", "match"}:
            raise ValueError(f"Unsupported or unresolved relationship action {decision.get('action')!r}")
        row = connection.execute(
            """
            SELECT q.status, q.payload AS review_payload, sr.source_record_id,
                   sr.source_external_key, sr.proposed_record_type, sr.resolution_status
            FROM review_queue q
            JOIN source_records sr ON sr.source_record_id = q.source_record_id
            WHERE q.queue_item_id = ?
            """,
            (decision["queue_item_id"],),
        ).fetchone()
        if not row or row["status"] != "open" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {decision['queue_item_id']} is no longer open and unmatched")
        if row["source_record_id"] != decision["source_record_id"]:
            raise ValueError(f"Source-record mismatch for {decision['queue_item_id']}")
        if row["source_external_key"] != decision["source_external_key"]:
            raise ValueError(f"Source key mismatch for {decision['queue_item_id']}")
        if row["proposed_record_type"] != "relationship":
            raise ValueError(f"Review item {decision['queue_item_id']} is not a relationship proposal")
        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        if _candidate_sha256(candidate) != decision.get("expected_candidate_sha256"):
            raise ValueError(f"Candidate changed for {decision['queue_item_id']}")
        subject_matches = _endpoint_matches(
            connection, candidate.get("subject_external_ids", [])
        )
        object_matches = _endpoint_matches(connection, candidate.get("object_external_ids", []))
        if subject_matches != {decision.get("subject_id")} or object_matches != {
            decision.get("object_id")
        }:
            raise ValueError(f"Endpoint resolution changed for {decision['queue_item_id']}")
        validate_relationship_types(
            connection,
            subject_id=decision["subject_id"],
            predicate=candidate["predicate"],
            object_id=decision["object_id"],
        )
        expected_id = relationship_id(
            decision["subject_id"],
            candidate["predicate"],
            decision["object_id"],
            candidate.get("valid_from"),
            candidate.get("valid_to"),
        )
        if expected_id != decision.get("relationship_id"):
            raise ValueError(f"Relationship ID changed for {decision['queue_item_id']}")
        reform_id, reform_error = _resolved_reform_id(connection, candidate)
        if reform_error or reform_id != decision.get("reform_id"):
            raise ValueError(f"Reform resolution changed for {decision['queue_item_id']}")
        existing = connection.execute(
            "SELECT 1 FROM relationships WHERE relationship_id = ?", (expected_id,)
        ).fetchone()
        if decision["action"] == "create" and existing:
            raise ValueError(f"Relationship {expected_id} already exists")
        if decision["action"] == "match" and not existing:
            raise ValueError(f"Relationship {expected_id} no longer exists")
        if not decision.get("rationale"):
            raise ValueError(f"Decision {decision['queue_item_id']} has no rationale")
        validated.append({**decision, "candidate": candidate})
    return validated


def validate_review_batch(connection: Database, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    if manifest.get("batch_version") != BATCH_VERSION:
        raise ValueError(f"Unsupported review batch version {manifest.get('batch_version')!r}")
    if manifest.get("status") != "approved":
        raise ValueError("Review batch must have approved status before application")
    approval = manifest.get("approval") or {}
    if not approval.get("reviewer") or not approval.get("approved_at") or not approval.get(
        "authorization_note"
    ):
        raise ValueError("Approved review batch is missing reviewer, timestamp or authorization note")

    decisions = manifest.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("Review batch contains no decisions")
    if manifest.get("preconditions", {}).get("expected_open_item_count") != len(decisions):
        raise ValueError("Review batch decision count does not match its precondition")

    queue_ids = [decision.get("queue_item_id") for decision in decisions]
    source_ids = [decision.get("source_record_id") for decision in decisions]
    if len(set(queue_ids)) != len(queue_ids) or len(set(source_ids)) != len(source_ids):
        raise ValueError("Review batch contains duplicate queue or source-record IDs")

    if manifest.get("batch_type") != "entity_identity_adjudication":
        raise ValueError("Identity batch validator received the wrong batch type")
    adapter_name = manifest.get("adapter_name", "apra_rse_register")
    run = _scoped_run(connection, manifest["scope_id"], adapter_name=adapter_name)
    if run["ingest_run_id"] != manifest.get("ingest_run_id"):
        raise ValueError("Review batch ingest run no longer matches the selected scope")
    current_rows = connection.execute(
        """
        SELECT q.queue_item_id
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open' AND q.queue_type = 'identity'
        ORDER BY q.queue_item_id
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    current_queue_ids = {row["queue_item_id"] for row in current_rows}
    if current_queue_ids != set(queue_ids):
        raise ValueError("Open review queue changed after the batch manifest was prepared")

    batch_identifiers: dict[tuple[str, str], str] = {}
    validated: list[dict[str, Any]] = []
    for decision in decisions:
        action = decision.get("action")
        if action not in {"create", "match", "reject"}:
            raise ValueError(f"Unsupported or unresolved batch action {action!r}")
        row = connection.execute(
            """
            SELECT q.status, q.payload AS review_payload, sr.source_record_id,
                   sr.source_external_key, sr.proposed_record_type, sr.resolution_status
            FROM review_queue q
            JOIN source_records sr ON sr.source_record_id = q.source_record_id
            WHERE q.queue_item_id = ?
            """,
            (decision["queue_item_id"],),
        ).fetchone()
        if not row or row["status"] != "open" or row["resolution_status"] != "unmatched":
            raise ValueError(f"Review item {decision['queue_item_id']} is no longer open and unmatched")
        if row["source_record_id"] != decision["source_record_id"]:
            raise ValueError(f"Source-record mismatch for {decision['queue_item_id']}")
        if row["source_external_key"] != decision["source_external_key"]:
            raise ValueError(f"Source key mismatch for {decision['queue_item_id']}")
        if row["proposed_record_type"] != "entity":
            raise ValueError(f"Review item {decision['queue_item_id']} is not an entity proposal")

        review_payload = decode_json(row["review_payload"])
        candidate = review_payload["candidate"]
        if _candidate_sha256(candidate) != decision.get("expected_candidate_sha256"):
            raise ValueError(f"Candidate changed for {decision['queue_item_id']}")
        if not decision.get("rationale"):
            raise ValueError(f"Decision {decision['queue_item_id']} has no rationale")

        target = decision.get("target_entity_id")
        existing_matches = _identifier_matches(connection, candidate)
        if action == "create":
            if target != review_payload.get("proposed_canonical_id"):
                raise ValueError(f"Create target changed for {decision['queue_item_id']}")
            if connection.execute("SELECT 1 FROM entities WHERE entity_id = ?", (target,)).fetchone():
                raise ValueError(f"Create target {target} already exists")
            if existing_matches:
                raise ValueError(
                    f"Create decision {decision['queue_item_id']} conflicts with entities "
                    + ", ".join(sorted(existing_matches))
                )
        elif action == "match":
            if not target or not connection.execute(
                "SELECT 1 FROM entities WHERE entity_id = ?", (target,)
            ).fetchone():
                raise ValueError(f"Match target {target!r} does not exist")
            if existing_matches - {target}:
                raise ValueError(f"Match decision {decision['queue_item_id']} has identifier conflicts")

        if action != "reject":
            for external in _external_identifiers(candidate):
                key = (external["system"], external["normalized_value"])
                previous_target = batch_identifiers.get(key)
                if previous_target and previous_target != target:
                    raise ValueError(
                        f"Identifier {external['system']}:{external['normalized_value']} "
                        "is assigned to multiple batch targets"
                    )
                batch_identifiers[key] = target
        validated.append({**decision, "candidate": candidate})
    return validated


@transactional
def apply_review_batch(
    connection: Database,
    manifest: dict[str, Any],
    *,
    applied_at: str,
) -> dict[str, Any]:
    """Validate every decision, then apply the batch as one database transaction."""
    if manifest.get("batch_type") == "claim_assertion_adjudication":
        decisions = validate_claim_review_batch(connection, manifest)
        reviewer = manifest["approval"]["reviewer"]
        results: list[dict[str, Any]] = []
        counts: Counter[str] = Counter()
        for decision in decisions:
            action = decision["action"]
            if action == "create":
                canonical_id = apply_claim_create(
                    connection,
                    decision["queue_item_id"],
                    claim_id=decision["claim_id"],
                    claimant_id=decision["claimant_id"],
                    reform_id=decision["reform_id"],
                    component_id=decision["component_id"],
                    submission_event_id=decision.get("submission_event_id"),
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            else:
                canonical_id = decision["claim_id"]
                apply_claim_match(
                    connection,
                    decision["queue_item_id"],
                    claim_id=canonical_id,
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            counts[action] += 1
            results.append(
                {
                    "queue_item_id": decision["queue_item_id"],
                    "source_record_id": decision["source_record_id"],
                    "action": action,
                    "canonical_claim_id": canonical_id,
                }
            )
        return normalize_json_value(
            {
                "receipt_version": BATCH_VERSION,
                "batch_id": manifest["batch_id"],
                "scope_id": manifest["scope_id"],
                "ingest_run_id": manifest["ingest_run_id"],
                "reviewer": reviewer,
                "approved_at": manifest["approval"]["approved_at"],
                "applied_at": applied_at,
                "status": "applied",
                "counts": dict(sorted(counts.items())),
                "results": results,
            }
        )

    if manifest.get("batch_type") == "event_assertion_adjudication":
        decisions = validate_event_review_batch(connection, manifest)
        reviewer = manifest["approval"]["reviewer"]
        results: list[dict[str, Any]] = []
        counts: Counter[str] = Counter()
        for decision in decisions:
            action = decision["action"]
            if action == "create":
                canonical_id = apply_event_create(
                    connection,
                    decision["queue_item_id"],
                    event_id=decision["event_id"],
                    participants=decision["participants"],
                    reform_ids=decision["reform_ids"],
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            else:
                canonical_id = decision["event_id"]
                apply_event_match(
                    connection,
                    decision["queue_item_id"],
                    event_id=canonical_id,
                    participants=decision["participants"],
                    reform_ids=decision["reform_ids"],
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            counts[action] += 1
            results.append(
                {
                    "queue_item_id": decision["queue_item_id"],
                    "source_record_id": decision["source_record_id"],
                    "action": action,
                    "canonical_event_id": canonical_id,
                }
            )
        return normalize_json_value(
            {
                "receipt_version": BATCH_VERSION,
                "batch_id": manifest["batch_id"],
                "scope_id": manifest["scope_id"],
                "ingest_run_id": manifest["ingest_run_id"],
                "reviewer": reviewer,
                "approved_at": manifest["approval"]["approved_at"],
                "applied_at": applied_at,
                "status": "applied",
                "counts": dict(sorted(counts.items())),
                "results": results,
            }
        )

    if manifest.get("batch_type") == "relationship_assertion_adjudication":
        decisions = validate_relationship_review_batch(connection, manifest)
        reviewer = manifest["approval"]["reviewer"]
        results: list[dict[str, Any]] = []
        counts: Counter[str] = Counter()
        for decision in decisions:
            action = decision["action"]
            if action == "create":
                canonical_id = apply_relationship_create(
                    connection,
                    decision["queue_item_id"],
                    relationship_id=decision["relationship_id"],
                    subject_id=decision["subject_id"],
                    object_id=decision["object_id"],
                    reform_id=decision.get("reform_id"),
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            else:
                canonical_id = decision["relationship_id"]
                apply_relationship_match(
                    connection,
                    decision["queue_item_id"],
                    relationship_id=canonical_id,
                    reviewer=reviewer,
                    timestamp=applied_at,
                    notes=decision["rationale"],
                )
            counts[action] += 1
            results.append(
                {
                    "queue_item_id": decision["queue_item_id"],
                    "source_record_id": decision["source_record_id"],
                    "action": action,
                    "canonical_relationship_id": canonical_id,
                }
            )
        return normalize_json_value(
            {
                "receipt_version": BATCH_VERSION,
                "batch_id": manifest["batch_id"],
                "scope_id": manifest["scope_id"],
                "ingest_run_id": manifest["ingest_run_id"],
                "reviewer": reviewer,
                "approved_at": manifest["approval"]["approved_at"],
                "applied_at": applied_at,
                "status": "applied",
                "counts": dict(sorted(counts.items())),
                "results": results,
            }
        )

    decisions = validate_review_batch(connection, manifest)
    reviewer = manifest["approval"]["reviewer"]
    results: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for decision in decisions:
        action = decision["action"]
        if action == "create":
            entity_id = apply_entity_create(
                connection,
                decision["queue_item_id"],
                reviewer=reviewer,
                timestamp=applied_at,
                notes=decision["rationale"],
            )
        elif action == "match":
            entity_id = decision["target_entity_id"]
            apply_entity_match(
                connection,
                decision["queue_item_id"],
                canonical_entity_id=entity_id,
                reviewer=reviewer,
                timestamp=applied_at,
                notes=decision["rationale"],
            )
        else:
            entity_id = None
            apply_review_rejection(
                connection,
                decision["queue_item_id"],
                reviewer=reviewer,
                timestamp=applied_at,
                notes=decision["rationale"],
            )
        counts[action] += 1
        results.append(
            {
                "queue_item_id": decision["queue_item_id"],
                "source_record_id": decision["source_record_id"],
                "action": action,
                "canonical_entity_id": entity_id,
            }
        )

    return normalize_json_value(
        {
            "receipt_version": BATCH_VERSION,
            "batch_id": manifest["batch_id"],
            "scope_id": manifest["scope_id"],
            "ingest_run_id": manifest["ingest_run_id"],
            "reviewer": reviewer,
            "approved_at": manifest["approval"]["approved_at"],
            "applied_at": applied_at,
            "status": "applied",
            "counts": dict(sorted(counts.items())),
            "results": results,
        }
    )
