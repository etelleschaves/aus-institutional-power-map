"""Load reviewed Phase 0 records into the normalized verification database."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .db import Database, transactional
from .ids import alias_id, external_identifier_id, normalize_external_id, normalize_name


def _insert_evidence(connection: Database, record: dict[str, Any]) -> None:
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
            record["source_id"], record.get("source_catalog_id"), record["source_type"],
            record["authority_tier"], record["publisher"], record["title"], record["canonical_url"],
            record.get("published_at"), record["retrieved_at"], record["snapshot_status"],
            record.get("content_hash"), record.get("archived_location"),
            connection.json(record["jurisdictions"]), record["review_status"],
            record["created_at"], record["updated_at"], record.get("notes"),
        ),
    )
    for anchor in record["anchors"]:
        connection.execute(
            """
            INSERT INTO evidence_anchors(
                anchor_id, evidence_source_id, anchor_type, locator, paraphrase,
                verbatim_quote, created_at, extracted_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                anchor["anchor_id"], record["source_id"], anchor["anchor_type"],
                anchor["locator"], anchor["paraphrase"], anchor.get("verbatim_quote"),
                record["created_at"], anchor.get("extracted_text"),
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
        ON CONFLICT DO NOTHING
        """,
        (
            record["entity_id"], record["entity_type"], connection.json(record.get("entity_subtypes", [])),
            record["canonical_name"], record.get("description"), connection.json(record["jurisdictions"]),
            connection.json(record.get("tags", [])), record["status"], record.get("valid_from"),
            record.get("valid_to"), record["review_status"], record["confidence"],
            record["created_at"], record["updated_at"], record.get("notes"),
        ),
    )
    for alias in record["aliases"]:
        connection.execute(
            """
            INSERT INTO entity_aliases(
                alias_id, entity_id, name, normalized_name, alias_type,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                alias_id(record["entity_id"], alias["name"], alias["alias_type"], alias.get("valid_from")),
                record["entity_id"], alias["name"], normalize_name(alias["name"]), alias["alias_type"],
                alias.get("valid_from"), alias.get("valid_to"), record["created_at"],
            ),
        )
    for external in record["external_ids"]:
        connection.execute(
            """
            INSERT INTO external_identifiers(
                external_identifier_id, entity_id, system, value, normalized_value,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                external_identifier_id(record["entity_id"], external["system"], external["value"]),
                record["entity_id"], external["system"], external["value"],
                normalize_external_id(external["system"], external["value"]),
                external.get("valid_from"), external.get("valid_to"), record["created_at"],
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
        ON CONFLICT DO NOTHING
        """,
        (
            record["event_id"], record["event_type"], record["name"], record.get("description"),
            record.get("event_date"), record.get("event_end_date"), record["date_precision"],
            record.get("decision_stage"), connection.json(record["jurisdictions"]),
            record["outcome_status"], record["review_status"], record["confidence"],
            record["created_at"], record["updated_at"], record.get("notes"),
            connection.json(record.get("attributes", {})),
        ),
    )
    for participant in record["participants"]:
        connection.execute(
            "INSERT INTO event_participants(event_id, entity_id, role) VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
            (record["event_id"], participant["entity_id"], participant["role"]),
        )
    for reform_id in record["reform_ids"]:
        connection.execute(
            "INSERT INTO event_reforms(event_id, reform_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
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
        ON CONFLICT DO NOTHING
        """,
        (
            record["relationship_id"], record["subject_id"], record["predicate"], record["object_id"],
            record.get("valid_from"), record.get("valid_to"), record["recorded_at"],
            record.get("superseded_at"), connection.json(record["jurisdictions"]), record.get("reform_id"),
            record["assertion_type"], record["review_status"], record["confidence"],
            connection.json(record["resistance_channels"]), connection.json(record["decision_stages"]),
            connection.json(record["qualifiers"]), record.get("derivation_rule"),
            connection.json(record.get("input_record_ids", [])), record.get("hypothesis_text"),
            record.get("falsification_condition"), connection.json(record.get("alternative_explanations", [])),
            record["created_at"], record["updated_at"], record.get("notes"),
        ),
    )
    for event_id in record["basis_event_ids"]:
        connection.execute(
            "INSERT INTO relationship_events(relationship_id, event_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (record["relationship_id"], event_id),
        )


@transactional
def load_fixture(connection: Database, path: Path) -> None:
    fixture = json.loads(path.read_text(encoding="utf-8"))
    records = fixture["records"]
    for record in records:
        if record["record_type"] == "evidence":
            _insert_evidence(connection, record)
    for record in records:
        if record["record_type"] == "entity":
            _insert_entity(connection, record)
    for record in records:
        if record["record_type"] == "event":
            _insert_event(connection, record)
    for record in records:
        if record["record_type"] == "relationship":
            _insert_relationship(connection, record)

    for record in records:
        if record["record_type"] == "evidence":
            for anchor in record["anchors"]:
                for target_id in anchor["supports_record_ids"]:
                    kind = "entity" if target_id.startswith("ent-") else "event" if target_id.startswith("evt-") else "relationship"
                    connection.execute(
                        """
                        INSERT INTO record_evidence(
                            record_kind, record_id, evidence_source_id, anchor_id
                        ) VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
                        """,
                        (kind, target_id, record["source_id"], anchor["anchor_id"]),
                    )
