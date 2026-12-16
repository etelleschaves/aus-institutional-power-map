#!/usr/bin/env python3
"""Validate Phase 0 schemas, controlled terms, source inventory and pilot fixtures."""

from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "01-ontology" / "schemas"
VOCAB_PATH = ROOT / "01-ontology" / "controlled-vocabulary.v0.2.0.json"
SOURCE_INVENTORY_PATH = ROOT / "02-sources" / "source-inventory.v0.1.0.json"
FIXTURE_PATH = ROOT / "03-pilots" / "fixtures" / "phase0-sample-records.v0.1.0.json"
CANONICAL_SNAPSHOT_PATH = (
    ROOT
    / "05-phase2"
    / "reform"
    / "canonical-export.2026-09-17"
    / "canonical-snapshot.json"
)
CORRECTION_MANIFEST_PATH = (
    ROOT / "04-validation" / "correction-demo" / "approved-manifest.json"
)

SCHEMA_PATHS = {
    "entity": SCHEMA_DIR / "entity.schema.v0.1.0.json",
    "event": SCHEMA_DIR / "event.schema.v0.1.0.json",
    "relationship": SCHEMA_DIR / "relationship.schema.v0.1.0.json",
    "evidence": SCHEMA_DIR / "evidence.schema.v0.1.0.json",
}

LATEST_SCHEMA_PATHS = {
    **SCHEMA_PATHS,
    "entity": SCHEMA_DIR / "entity.schema.v0.2.0.json",
    "relationship": SCHEMA_DIR / "relationship.schema.v0.2.0.json",
}

EXTENSION_SCHEMA_PATHS = {
    "reform_component": SCHEMA_DIR / "reform_component.schema.v0.1.0.json",
    "claim": SCHEMA_DIR / "claim.schema.v0.1.0.json",
    "claim_correction_manifest": (
        SCHEMA_DIR / "claim_correction_manifest.schema.v0.1.0.json"
    ),
}

ID_FIELDS = {
    "entity": "entity_id",
    "event": "event_id",
    "relationship": "relationship_id",
    "evidence": "source_id",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def source_references(record: dict[str, Any]) -> set[str]:
    references = set(record.get("source_ids", []))
    for alias in record.get("aliases", []):
        references.update(alias.get("source_ids", []))
    for external_id in record.get("external_ids", []):
        references.update(external_id.get("source_ids", []))
    return references


def validate() -> list[str]:
    errors: list[str] = []
    vocab = load_json(VOCAB_PATH)
    source_inventory = load_json(SOURCE_INVENTORY_PATH)
    fixture = load_json(FIXTURE_PATH)
    schemas = {name: load_json(path) for name, path in SCHEMA_PATHS.items()}
    latest_schemas = {name: load_json(path) for name, path in LATEST_SCHEMA_PATHS.items()}
    extension_schemas = {
        name: load_json(path) for name, path in EXTENSION_SCHEMA_PATHS.items()
    }

    schemas_to_check = {
        **schemas,
        **{f"latest_{key}": value for key, value in latest_schemas.items()},
        **extension_schemas,
    }
    for name, schema in schemas_to_check.items():
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as exc:  # jsonschema provides useful exception text
            errors.append(f"Schema {name} is invalid: {exc}")

    records = fixture.get("records", [])
    records_by_id: dict[str, dict[str, Any]] = {}
    records_by_type: dict[str, list[dict[str, Any]]] = {key: [] for key in SCHEMA_PATHS}

    for index, record in enumerate(records):
        record_type = record.get("record_type")
        if record_type not in schemas:
            errors.append(f"Record {index} has unknown record_type {record_type!r}")
            continue
        validator = Draft202012Validator(schemas[record_type], format_checker=FormatChecker())
        for issue in sorted(validator.iter_errors(record), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in issue.path) or "<root>"
            errors.append(f"{record_type} record {index} at {location}: {issue.message}")

        record_id = record.get(ID_FIELDS[record_type])
        if record_id in records_by_id:
            errors.append(f"Duplicate record ID: {record_id}")
        elif record_id:
            records_by_id[record_id] = record
        records_by_type[record_type].append(record)

    entity_ids = {record["entity_id"] for record in records_by_type["entity"]}
    event_ids = {record["event_id"] for record in records_by_type["event"]}
    relationship_ids = {record["relationship_id"] for record in records_by_type["relationship"]}
    evidence_ids = {record["source_id"] for record in records_by_type["evidence"]}
    assertion_ids = entity_ids | event_ids | relationship_ids

    # Controlled vocabularies must agree with their schema enums.
    entity_schema_types = set(latest_schemas["entity"]["properties"]["entity_type"]["enum"])
    if entity_schema_types != set(vocab["entity_types"]):
        errors.append("Entity types differ between schema and controlled vocabulary")

    relationship_schema_predicates = set(
        latest_schemas["relationship"]["properties"]["predicate"]["enum"]
    )
    vocabulary_predicates = {item["name"] for item in vocab["predicates"]}
    if relationship_schema_predicates != vocabulary_predicates:
        errors.append("Predicates differ between schema and controlled vocabulary")

    event_schema_types = set(latest_schemas["event"]["properties"]["event_type"]["enum"])
    if event_schema_types != set(vocab["event_types"]):
        errors.append("Event types differ between schema and controlled vocabulary")

    evidence_schema_types = set(
        latest_schemas["evidence"]["properties"]["source_type"]["enum"]
    )
    if evidence_schema_types != set(vocab["source_types"]):
        errors.append("Source types differ between schema and controlled vocabulary")

    allowed_subtypes = set(vocab["entity_subtypes"])
    allowed_tags = set(vocab["node_tags"])
    for entity in records_by_type["entity"]:
        unknown_subtypes = set(entity.get("entity_subtypes", [])) - allowed_subtypes
        if unknown_subtypes:
            errors.append(f"{entity['entity_id']} uses unknown subtypes: {sorted(unknown_subtypes)}")
        unknown_tags = set(entity.get("tags", [])) - allowed_tags
        if unknown_tags:
            errors.append(f"{entity['entity_id']} uses unknown tags: {sorted(unknown_tags)}")
        start = parse_date(entity.get("valid_from"))
        end = parse_date(entity.get("valid_to"))
        if start and end and end < start:
            errors.append(f"{entity['entity_id']} has valid_to earlier than valid_from")

    for event in records_by_type["event"]:
        for participant in event["participants"]:
            if participant["entity_id"] not in entity_ids:
                errors.append(f"{event['event_id']} references missing participant {participant['entity_id']}")
        for reform_id in event["reform_ids"]:
            target = records_by_id.get(reform_id)
            if not target or target.get("entity_type") != "reform":
                errors.append(f"{event['event_id']} references non-reform reform_id {reform_id}")
        start = parse_date(event.get("event_date"))
        end = parse_date(event.get("event_end_date"))
        if start and end and end < start:
            errors.append(f"{event['event_id']} has event_end_date earlier than event_date")

    predicate_defs = {item["name"]: item for item in vocab["predicates"]}
    for relationship in records_by_type["relationship"]:
        relationship_id = relationship["relationship_id"]
        subject = records_by_id.get(relationship["subject_id"])
        obj = records_by_id.get(relationship["object_id"])
        if not subject:
            errors.append(f"{relationship_id} references missing subject {relationship['subject_id']}")
        if not obj:
            errors.append(f"{relationship_id} references missing object {relationship['object_id']}")

        definition = predicate_defs.get(relationship["predicate"])
        if definition and subject and subject.get("entity_type") not in definition["subject_types"]:
            errors.append(
                f"{relationship_id} subject type {subject.get('entity_type')} is invalid for {relationship['predicate']}"
            )
        if definition and obj and obj.get("entity_type") not in definition["object_types"]:
            errors.append(
                f"{relationship_id} object type {obj.get('entity_type')} is invalid for {relationship['predicate']}"
            )

        reform_id = relationship.get("reform_id")
        if reform_id:
            reform = records_by_id.get(reform_id)
            if not reform or reform.get("entity_type") != "reform":
                errors.append(f"{relationship_id} references non-reform reform_id {reform_id}")

        for event_id in relationship.get("basis_event_ids", []):
            if event_id not in event_ids:
                errors.append(f"{relationship_id} references missing event {event_id}")

        start = parse_date(relationship.get("valid_from"))
        end = parse_date(relationship.get("valid_to"))
        if start and end and end < start:
            errors.append(f"{relationship_id} has valid_to earlier than valid_from")

        recorded_at = parse_datetime(relationship.get("recorded_at"))
        superseded_at = parse_datetime(relationship.get("superseded_at"))
        if recorded_at and superseded_at and superseded_at < recorded_at:
            errors.append(f"{relationship_id} has superseded_at earlier than recorded_at")

        if relationship["predicate"] == "AMENDS" and subject and subject.get("status") == "proposed":
            errors.append(f"{relationship_id} uses AMENDS for a merely proposed reform")

    # Every source reference in the fixture must resolve to an evidence record.
    for record_id, record in records_by_id.items():
        if record["record_type"] == "evidence":
            continue
        for source_id in source_references(record):
            if source_id not in evidence_ids:
                errors.append(f"{record_id} references missing evidence {source_id}")

    for evidence in records_by_type["evidence"]:
        for anchor in evidence["anchors"]:
            for supported_id in anchor["supports_record_ids"]:
                if supported_id not in assertion_ids:
                    errors.append(
                        f"{evidence['source_id']} anchor {anchor['anchor_id']} supports missing record {supported_id}"
                    )

    # The source catalog must be internally unique and include every evidence family used.
    inventory_ids: set[str] = set()
    for source in source_inventory.get("sources", []):
        source_id = source.get("source_id")
        if not source_id:
            errors.append("Source inventory contains an entry without source_id")
            continue
        if source_id in inventory_ids:
            errors.append(f"Duplicate source inventory ID: {source_id}")
        inventory_ids.add(source_id)
        if source.get("evidence_tier") not in {1, 2, 3}:
            errors.append(f"{source_id} has invalid evidence_tier")
        if not str(source.get("canonical_url", "")).startswith("https://"):
            errors.append(f"{source_id} does not use an HTTPS canonical URL")

    for evidence in records_by_type["evidence"]:
        catalog_id = evidence.get("source_catalog_id") or evidence["source_id"]
        if catalog_id not in inventory_ids:
            errors.append(f"{evidence['source_id']} references missing source catalog entry {catalog_id}")

    # Basic fixture coverage: Phase 0 must exercise every core record type.
    for record_type, typed_records in records_by_type.items():
        if not typed_records:
            errors.append(f"Fixture contains no {record_type} records")

    # Exercise the 0.3.0 extension schemas against the reviewed canonical fixture.
    canonical = load_json(CANONICAL_SNAPSHOT_PATH)["tables"]
    anchor_ids_by_claim: dict[str, list[str]] = {}
    for link in canonical["claim_evidence"]:
        anchor_ids_by_claim.setdefault(link["claim_id"], []).append(link["anchor_id"])
    component_validator = Draft202012Validator(
        extension_schemas["reform_component"], format_checker=FormatChecker()
    )
    for component in canonical["reform_components"]:
        instance = {"schema_version": "0.1.0", "record_type": "reform_component", **component}
        for issue in sorted(
            component_validator.iter_errors(instance), key=lambda item: list(item.path)
        ):
            location = ".".join(str(part) for part in issue.path) or "<root>"
            errors.append(
                f"reform_component {component['component_id']} at {location}: {issue.message}"
            )
    claim_validator = Draft202012Validator(
        extension_schemas["claim"], format_checker=FormatChecker()
    )
    for claim in canonical["claims"]:
        instance = {
            "schema_version": "0.1.0",
            "record_type": "claim",
            **claim,
            "source_anchor_ids": sorted(anchor_ids_by_claim.get(claim["claim_id"], [])),
        }
        for issue in sorted(claim_validator.iter_errors(instance), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in issue.path) or "<root>"
            errors.append(f"claim {claim['claim_id']} at {location}: {issue.message}")

    correction_validator = Draft202012Validator(
        extension_schemas["claim_correction_manifest"], format_checker=FormatChecker()
    )
    correction_manifest = load_json(CORRECTION_MANIFEST_PATH)
    for issue in sorted(
        correction_validator.iter_errors(correction_manifest), key=lambda item: list(item.path)
    ):
        location = ".".join(str(part) for part in issue.path) or "<root>"
        errors.append(f"claim correction manifest at {location}: {issue.message}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print(f"Phase 0 validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"- {error}")
        return 1

    fixture = load_json(FIXTURE_PATH)
    counts: dict[str, int] = {}
    for record in fixture["records"]:
        counts[record["record_type"]] = counts.get(record["record_type"], 0) + 1
    summary = ", ".join(f"{key}={counts[key]}" for key in sorted(counts))
    canonical = load_json(CANONICAL_SNAPSHOT_PATH)["tables"]
    print(
        f"Phase 0 validation passed: {summary}, "
        f"reform_component={len(canonical['reform_components'])}, "
        f"claim={len(canonical['claims'])}, correction_manifest=1"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
