"""Human review operations for unresolved source records."""

from __future__ import annotations

from typing import Any

from .db import Database, decode_json, transactional
from .ids import (
    alias_id,
    external_identifier_id,
    identity_resolution_id,
    normalize_external_id,
    normalize_name,
)


def _open_item(connection: Database, queue_item_id: str) -> tuple[Any, Any, dict[str, Any]]:
    item = connection.execute(
        "SELECT * FROM review_queue WHERE queue_item_id = ?", (queue_item_id,)
    ).fetchone()
    if not item:
        raise ValueError(f"Unknown review item {queue_item_id}")
    if item["status"] != "open":
        raise ValueError(f"Review item {queue_item_id} is already {item['status']}")
    record = connection.execute(
        "SELECT * FROM source_records WHERE source_record_id = ?", (item["source_record_id"],)
    ).fetchone()
    if not record:
        raise ValueError(f"Missing source record for review item {queue_item_id}")
    return item, record, decode_json(item["payload"])


def _link_evidence(
    connection: Database,
    *,
    record_kind: str,
    record_id: str,
    review_payload: dict[str, Any],
) -> None:
    for anchor_id in _review_anchor_ids(review_payload):
        connection.execute(
            """
            INSERT INTO record_evidence(
                record_kind, record_id, evidence_source_id, anchor_id
            ) VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (record_kind, record_id, review_payload["evidence_source_id"], anchor_id),
        )


def _review_anchor_ids(review_payload: dict[str, Any]) -> list[str]:
    anchor_ids = review_payload.get("anchor_ids")
    if anchor_ids is None:
        anchor_ids = [review_payload["anchor_id"]]
    if not isinstance(anchor_ids, list) or not anchor_ids:
        raise ValueError("Review proposal has no evidence anchors")
    normalized = [str(anchor_id) for anchor_id in anchor_ids]
    if len(set(normalized)) != len(normalized):
        raise ValueError("Review proposal contains duplicate evidence anchors")
    return normalized


def _add_entity_names_and_ids(
    connection: Database,
    *,
    entity_id: str,
    candidate: dict[str, Any],
    timestamp: str,
) -> None:
    alias_type_map = {
        "acronym": "abbreviation",
        "document_alias": "common_name",
        "document_name": "common_name",
        "short_name": "common_name",
    }
    for alias in candidate.get("aliases", []):
        alias_type = alias_type_map.get(alias["alias_type"], alias["alias_type"])
        connection.execute(
            """
            INSERT INTO entity_aliases(
                alias_id, entity_id, name, normalized_name, alias_type,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                alias_id(entity_id, alias["name"], alias_type, alias.get("valid_from")),
                entity_id, alias["name"], normalize_name(alias["name"]), alias_type,
                alias.get("valid_from"), alias.get("valid_to"), timestamp,
            ),
        )
    for external in candidate.get("external_ids", []):
        connection.execute(
            """
            INSERT INTO external_identifiers(
                external_identifier_id, entity_id, system, value, normalized_value,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                external_identifier_id(entity_id, external["system"], external["value"]),
                entity_id, external["system"], external["value"],
                normalize_external_id(external["system"], external["value"]),
                external.get("valid_from"), external.get("valid_to"), timestamp,
            ),
        )


def apply_entity_create(
    connection: Database,
    queue_item_id: str,
    *,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> str:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "entity":
        raise ValueError("accept_entity_create only accepts entity review items")
    candidate = review_payload["candidate"]
    entity_id = review_payload.get("proposed_canonical_id")
    if not entity_id:
        raise ValueError("Entity candidate has no deterministic canonical ID")
    if connection.execute("SELECT 1 FROM entities WHERE entity_id = ?", (entity_id,)).fetchone():
        raise ValueError(f"Entity {entity_id} already exists; use accept_entity_match")

    connection.execute(
        """
        INSERT INTO entities(
            entity_id, entity_type, entity_subtypes, canonical_name, description,
            jurisdictions, tags, status, valid_from, valid_to, review_status,
            confidence, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            entity_id, candidate["entity_type"], connection.json(candidate.get("entity_subtypes", [])),
            candidate["canonical_name"], None, connection.json(candidate["jurisdictions"]),
            connection.json(candidate.get("tags", [])), candidate.get("status", "unknown"),
            candidate.get("valid_from"), candidate.get("valid_to"), "verified", "high",
            timestamp, timestamp, notes,
        ),
    )
    _add_entity_names_and_ids(connection, entity_id=entity_id, candidate=candidate, timestamp=timestamp)
    _link_evidence(connection, record_kind="entity", record_id=entity_id, review_payload=review_payload)
    connection.execute(
        """
        INSERT INTO identity_resolutions(
            resolution_id, source_record_id, method, canonical_entity_id,
            confidence, reviewer, resolved_at, rationale
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            identity_resolution_id(record["source_record_id"], "human_create", entity_id),
            record["source_record_id"], "human_create", entity_id, "high", reviewer,
            timestamp, notes,
        ),
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'created', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (entity_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )
    return entity_id


@transactional
def accept_entity_create(
    connection: Database,
    queue_item_id: str,
    *,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> str:
    return apply_entity_create(
        connection,
        queue_item_id,
        reviewer=reviewer,
        timestamp=timestamp,
        notes=notes,
    )


def apply_entity_match(
    connection: Database,
    queue_item_id: str,
    *,
    canonical_entity_id: str,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "entity":
        raise ValueError("accept_entity_match only accepts entity review items")
    if not connection.execute("SELECT 1 FROM entities WHERE entity_id = ?", (canonical_entity_id,)).fetchone():
        raise ValueError(f"Unknown canonical entity {canonical_entity_id}")
    candidate = review_payload["candidate"]
    _add_entity_names_and_ids(connection, entity_id=canonical_entity_id, candidate=candidate, timestamp=timestamp)
    _link_evidence(connection, record_kind="entity", record_id=canonical_entity_id, review_payload=review_payload)
    connection.execute(
        """
        INSERT INTO identity_resolutions(
            resolution_id, source_record_id, method, canonical_entity_id,
            confidence, reviewer, resolved_at, rationale
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            identity_resolution_id(record["source_record_id"], "human_match", canonical_entity_id),
            record["source_record_id"], "human_match", canonical_entity_id, "high", reviewer,
            timestamp, notes,
        ),
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'matched', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (canonical_entity_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )


@transactional
def accept_entity_match(
    connection: Database,
    queue_item_id: str,
    *,
    canonical_entity_id: str,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    apply_entity_match(
        connection,
        queue_item_id,
        canonical_entity_id=canonical_entity_id,
        reviewer=reviewer,
        timestamp=timestamp,
        notes=notes,
    )


def apply_review_rejection(
    connection: Database,
    queue_item_id: str,
    *,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    item, record, _ = _open_item(connection, queue_item_id)
    connection.execute(
        "UPDATE source_records SET resolution_status = 'rejected', updated_at = ? WHERE source_record_id = ?",
        (timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'rejected', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )


@transactional
def supersede_review_items(
    connection: Database,
    queue_item_ids: list[str],
    *,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> int:
    unique_ids = list(dict.fromkeys(queue_item_ids))
    if not unique_ids:
        raise ValueError("At least one review item is required for supersession")
    items: list[tuple[str, str]] = []
    for queue_item_id in unique_ids:
        item = connection.execute(
            "SELECT status, source_record_id FROM review_queue WHERE queue_item_id = ?",
            (queue_item_id,),
        ).fetchone()
        if not item:
            raise ValueError(f"Unknown review item {queue_item_id}")
        if item["status"] != "open":
            raise ValueError(
                f"Review item {queue_item_id} is already {item['status']}"
            )
        if not item["source_record_id"]:
            raise ValueError(f"Review item {queue_item_id} has no source record")
        items.append((queue_item_id, item["source_record_id"]))
    for queue_item_id, source_record_id in items:
        connection.execute(
            """
            UPDATE source_records
            SET resolution_status = 'superseded', updated_at = ?
            WHERE source_record_id = ?
            """,
            (timestamp, source_record_id),
        )
        connection.execute(
            """
            UPDATE review_queue
            SET status = 'superseded', resolved_at = ?, resolved_by = ?, resolution_notes = ?
            WHERE queue_item_id = ?
            """,
            (timestamp, reviewer, notes, queue_item_id),
        )
    return len(items)


def _add_event_links(
    connection: Database,
    *,
    event_id: str,
    participants: list[dict[str, str]],
    reform_ids: list[str],
) -> None:
    for participant in participants:
        connection.execute(
            "INSERT INTO event_participants(event_id, entity_id, role) VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
            (event_id, participant["entity_id"], participant["role"]),
        )
    for reform_id in reform_ids:
        connection.execute(
            "INSERT INTO event_reforms(event_id, reform_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (event_id, reform_id),
        )


def apply_event_create(
    connection: Database,
    queue_item_id: str,
    *,
    event_id: str,
    participants: list[dict[str, str]],
    reform_ids: list[str],
    reviewer: str,
    timestamp: str,
    notes: str,
) -> str:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "event":
        raise ValueError("apply_event_create only accepts event review items")
    candidate = review_payload["candidate"]
    if connection.execute("SELECT 1 FROM events WHERE event_id = ?", (event_id,)).fetchone():
        raise ValueError(f"Event {event_id} already exists; use a match decision")
    for participant in participants:
        if not connection.execute(
            "SELECT 1 FROM entities WHERE entity_id = ?", (participant["entity_id"],)
        ).fetchone():
            raise ValueError(f"Unknown event participant {participant['entity_id']}")
    for reform_id in reform_ids:
        row = connection.execute(
            "SELECT entity_type FROM entities WHERE entity_id = ?", (reform_id,)
        ).fetchone()
        if not row or row["entity_type"] != "reform":
            raise ValueError(f"Unknown or non-reform event reform {reform_id}")

    connection.execute(
        """
        INSERT INTO events(
            event_id, event_type, name, description, event_date, event_end_date,
            date_precision, decision_stage, jurisdictions, outcome_status,
            review_status, confidence, created_at, updated_at, notes, attributes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            candidate["event_type"],
            candidate["name"],
            candidate.get("description"),
            candidate.get("event_date"),
            candidate.get("event_end_date"),
            candidate["date_precision"],
            candidate.get("decision_stage"),
            connection.json(candidate["jurisdictions"]),
            candidate["outcome_status"],
            "verified",
            candidate.get("confidence", "high"),
            timestamp,
            timestamp,
            notes,
            connection.json(candidate.get("attributes", {})),
        ),
    )
    _add_event_links(
        connection,
        event_id=event_id,
        participants=participants,
        reform_ids=reform_ids,
    )
    _link_evidence(
        connection,
        record_kind="event",
        record_id=event_id,
        review_payload=review_payload,
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'created', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (event_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )
    return event_id


def apply_event_match(
    connection: Database,
    queue_item_id: str,
    *,
    event_id: str,
    participants: list[dict[str, str]],
    reform_ids: list[str],
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "event":
        raise ValueError("apply_event_match only accepts event review items")
    if not connection.execute("SELECT 1 FROM events WHERE event_id = ?", (event_id,)).fetchone():
        raise ValueError(f"Unknown canonical event {event_id}")
    _add_event_links(
        connection,
        event_id=event_id,
        participants=participants,
        reform_ids=reform_ids,
    )
    _link_evidence(
        connection,
        record_kind="event",
        record_id=event_id,
        review_payload=review_payload,
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'matched', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (event_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )


@transactional
def reject_review_item(
    connection: Database,
    queue_item_id: str,
    *,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    apply_review_rejection(
        connection,
        queue_item_id,
        reviewer=reviewer,
        timestamp=timestamp,
        notes=notes,
    )


def validate_relationship_types(
    connection: Database,
    *,
    subject_id: str,
    predicate: str,
    object_id: str,
) -> None:
    subject = connection.execute(
        "SELECT entity_type FROM entities WHERE entity_id = ?", (subject_id,)
    ).fetchone()
    object_row = connection.execute(
        "SELECT entity_type FROM entities WHERE entity_id = ?", (object_id,)
    ).fetchone()
    vocabulary = connection.execute(
        "SELECT subject_types, object_types FROM predicate_vocabulary WHERE predicate = ?",
        (predicate,),
    ).fetchone()
    if not subject or not object_row:
        raise ValueError("Relationship subject and object must both be canonical entities")
    if not vocabulary:
        raise ValueError(f"Unknown relationship predicate {predicate}")
    subject_types = decode_json(vocabulary["subject_types"])
    object_types = decode_json(vocabulary["object_types"])
    if subject["entity_type"] not in subject_types:
        raise ValueError(
            f"Predicate {predicate} does not allow subject type {subject['entity_type']}"
        )
    if object_row["entity_type"] not in object_types:
        raise ValueError(
            f"Predicate {predicate} does not allow object type {object_row['entity_type']}"
        )


def apply_relationship_create(
    connection: Database,
    queue_item_id: str,
    *,
    relationship_id: str,
    subject_id: str,
    object_id: str,
    reform_id: str | None = None,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> str:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "relationship":
        raise ValueError("apply_relationship_create only accepts relationship review items")
    candidate = review_payload["candidate"]
    validate_relationship_types(
        connection,
        subject_id=subject_id,
        predicate=candidate["predicate"],
        object_id=object_id,
    )
    if connection.execute(
        "SELECT 1 FROM relationships WHERE relationship_id = ?", (relationship_id,)
    ).fetchone():
        raise ValueError(f"Relationship {relationship_id} already exists; use a match decision")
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
            relationship_id,
            subject_id,
            candidate["predicate"],
            object_id,
            candidate.get("valid_from"),
            candidate.get("valid_to"),
            timestamp,
            None,
            connection.json(candidate["jurisdictions"]),
            reform_id if reform_id is not None else candidate.get("reform_id"),
            candidate.get("assertion_type", "declared"),
            "verified",
            candidate.get("confidence", "high"),
            connection.json(candidate.get("resistance_channels", [])),
            connection.json(candidate.get("decision_stages", [])),
            connection.json(candidate.get("qualifiers", {})),
            candidate.get("derivation_rule"),
            connection.json(candidate.get("input_record_ids", [])),
            candidate.get("hypothesis_text"),
            candidate.get("falsification_condition"),
            connection.json(candidate.get("alternative_explanations", [])),
            timestamp,
            timestamp,
            notes,
        ),
    )
    for event_id in candidate.get("basis_event_ids", []):
        connection.execute(
            "INSERT INTO relationship_events(relationship_id, event_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (relationship_id, event_id),
        )
    _link_evidence(
        connection,
        record_kind="relationship",
        record_id=relationship_id,
        review_payload=review_payload,
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'created', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (relationship_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )
    return relationship_id


def apply_relationship_match(
    connection: Database,
    queue_item_id: str,
    *,
    relationship_id: str,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "relationship":
        raise ValueError("apply_relationship_match only accepts relationship review items")
    if not connection.execute(
        "SELECT 1 FROM relationships WHERE relationship_id = ?", (relationship_id,)
    ).fetchone():
        raise ValueError(f"Unknown canonical relationship {relationship_id}")
    _link_evidence(
        connection,
        record_kind="relationship",
        record_id=relationship_id,
        review_payload=review_payload,
    )
    connection.execute(
        "UPDATE source_records SET resolution_status = 'matched', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (relationship_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )


def _link_claim_evidence(
    connection: Database,
    *,
    claim_id: str,
    review_payload: dict[str, Any],
) -> None:
    for anchor_id in _review_anchor_ids(review_payload):
        connection.execute(
            """
            INSERT INTO claim_evidence(claim_id, evidence_source_id, anchor_id)
            VALUES (?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (claim_id, review_payload["evidence_source_id"], anchor_id),
        )


def apply_claim_create(
    connection: Database,
    queue_item_id: str,
    *,
    claim_id: str,
    claimant_id: str,
    reform_id: str,
    component_id: str,
    submission_event_id: str | None,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> str:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "claim":
        raise ValueError("apply_claim_create only accepts claim review items")
    if connection.execute("SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)).fetchone():
        raise ValueError(f"Claim {claim_id} already exists; use a match decision")

    candidate = review_payload["candidate"]
    component = connection.execute(
        "SELECT reform_id FROM reform_components WHERE component_id = ?", (component_id,)
    ).fetchone()
    if not component or component["reform_id"] != reform_id:
        raise ValueError("Claim component does not belong to the resolved reform")
    if not connection.execute(
        "SELECT 1 FROM entities WHERE entity_id = ?", (claimant_id,)
    ).fetchone():
        raise ValueError(f"Unknown claimant {claimant_id}")
    if submission_event_id and not connection.execute(
        "SELECT 1 FROM events WHERE event_id = ?", (submission_event_id,)
    ).fetchone():
        raise ValueError(f"Unknown submission event {submission_event_id}")

    connection.execute(
        """
        INSERT INTO claims(
            claim_id, claimant_id, reform_id, component_id, submission_event_id,
            claim_kind, stance, statement, reasons, valid_from, valid_to,
            assertion_type, review_status, confidence, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            claim_id,
            claimant_id,
            reform_id,
            component_id,
            submission_event_id,
            candidate.get("claim_kind", "position"),
            candidate["stance"],
            candidate["statement"],
            connection.json(candidate.get("reasons", [])),
            candidate.get("valid_from"),
            candidate.get("valid_to"),
            candidate.get("assertion_type", "declared"),
            "verified",
            candidate.get("confidence", "high"),
            timestamp,
            timestamp,
            notes,
        ),
    )
    _link_claim_evidence(connection, claim_id=claim_id, review_payload=review_payload)
    connection.execute(
        "UPDATE source_records SET resolution_status = 'created', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (claim_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )
    return claim_id


def apply_claim_match(
    connection: Database,
    queue_item_id: str,
    *,
    claim_id: str,
    reviewer: str,
    timestamp: str,
    notes: str,
) -> None:
    item, record, review_payload = _open_item(connection, queue_item_id)
    if record["proposed_record_type"] != "claim":
        raise ValueError("apply_claim_match only accepts claim review items")
    if not connection.execute("SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)).fetchone():
        raise ValueError(f"Unknown canonical claim {claim_id}")
    _link_claim_evidence(connection, claim_id=claim_id, review_payload=review_payload)
    connection.execute(
        "UPDATE source_records SET resolution_status = 'matched', canonical_record_id = ?, updated_at = ? WHERE source_record_id = ?",
        (claim_id, timestamp, record["source_record_id"]),
    )
    connection.execute(
        "UPDATE review_queue SET status = 'accepted', resolved_at = ?, resolved_by = ?, resolution_notes = ? WHERE queue_item_id = ?",
        (timestamp, reviewer, notes, item["queue_item_id"]),
    )
