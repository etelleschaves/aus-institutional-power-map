#!/usr/bin/env python3
"""Offline schema probes using synthetic fixtures only; never opens a database.

Run with power-map/system/.venv/bin/python. The bundled Python was checked but
does not include jsonschema. The only output is this run's compatibility receipt.
"""

from __future__ import annotations

import copy
import hashlib
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


RUN_DIR = Path(__file__).resolve().parent.parent
POWER_MAP = RUN_DIR.parent.parent
OUTPUT = RUN_DIR / "model-compatibility-results.json"
FIXTURE_TIME = "2000-01-01T00:00:00Z"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run() -> dict:
    release_path = POWER_MAP / "01-ontology/releases/ontology-release.v0.3.0.json"
    release = json.loads(release_path.read_text())
    frozen_hashes = {item["path"]: item["sha256"] for item in release["components"]}
    input_paths = {
        "event_schema": "01-ontology/schemas/event.schema.v0.1.0.json",
        "claim_schema": "01-ontology/schemas/claim.schema.v0.1.0.json",
        "vocabulary": "01-ontology/controlled-vocabulary.v0.2.0.json",
    }
    documents = {}
    inputs = {}
    checks = []
    for key, relative in input_paths.items():
        path = POWER_MAP / relative
        actual_hash = digest(path)
        expected_hash = frozen_hashes[relative]
        matches = actual_hash == expected_hash
        inputs[key] = {
            "path_relative_to_power_map": relative,
            "sha256": actual_hash,
            "frozen_release_sha256": expected_hash,
            "matches_frozen_release": matches,
        }
        checks.append({
            "check_id": f"frozen_hash_{key}",
            "expected": expected_hash,
            "actual": actual_hash,
            "expectation_met": matches,
        })
        documents[key] = json.loads(path.read_text())

    def schema_probe(check_id: str, schema_key: str, fixture: dict,
                     expected_valid: bool, limitation: str) -> None:
        schema = documents[schema_key]
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errors = sorted(validator.iter_errors(fixture), key=lambda e: str(list(e.path)))
        actual_valid = not errors
        checks.append({
            "check_id": check_id,
            "schema": schema_key,
            "expected": "valid" if expected_valid else "invalid",
            "actual": "valid" if actual_valid else "invalid",
            "expectation_met": actual_valid == expected_valid,
            "fixture_is_synthetic": True,
            "fixture": fixture,
            "validation_errors": [
                {"instance_path": list(error.path), "message": error.message}
                for error in errors
            ],
            "interpretation_limit": limitation,
        })

    event_base = {
        "schema_version": "0.1.0",
        "record_type": "event",
        "event_id": "evt-synthetic-waterloo-model-probe",
        "event_type": "decision",
        "name": "Synthetic model compatibility fixture, not a historical event",
        "event_date": "2000-01-01",
        "date_precision": "day",
        "decision_stage": "authorization",
        "participants": [{"entity_id": "ent-synthetic-fixture-actor", "role": "fixture_actor"}],
        "reform_ids": ["ent-synthetic-fixture-reform"],
        "jurisdictions": ["synthetic_fixture_only"],
        "outcome_status": "unknown",
        "review_status": "proposed",
        "confidence": "low",
        "source_ids": ["src-synthetic-fixture-source"],
        "created_at": FIXTURE_TIME,
        "updated_at": FIXTURE_TIME,
    }
    enum_values = {
        "decision": ("authorization", "unknown"),
        "publication": ("rulemaking", "unknown"),
        "commencement": ("implementation", "commenced"),
        "submission_made": ("consultation", "completed"),
    }
    for event_type, (stage, outcome) in enum_values.items():
        fixture = copy.deepcopy(event_base)
        fixture.update(event_type=event_type, decision_stage=stage, outcome_status=outcome)
        schema_probe(
            f"event_type_{event_type}", "event_schema", fixture, True,
            "Only schema compatibility; IDs do not resolve to real entities or evidence.",
        )

    conditional = copy.deepcopy(event_base)
    conditional["outcome_status"] = "conditional"
    schema_probe(
        "conditional_outcome_not_in_event_enum", "event_schema", conditional, False,
        "Conditional meaning needs an accurate allowed state and separately preserved detail; no enum change is approved.",
    )
    source_local = copy.deepcopy(event_base)
    source_local["participants"][0]["entity_id"] = "waterloo-local:resident-document-001"
    schema_probe(
        "source_local_participant_not_canonical_id", "event_schema", source_local, False,
        "A source-local key is not a canonical person. A conforming ent- prefix alone would still not prove identity.",
    )
    claim = {
        "schema_version": "0.1.0",
        "record_type": "claim",
        "claim_id": "clm-00000000000000000000000000000001",
        "claimant_id": "ent-synthetic-fixture-actor",
        "reform_id": "ent-synthetic-fixture-reform",
        "component_id": "cmp-00000000000000000000000000000001",
        "submission_event_id": None,
        "claim_kind": "position",
        "stance": "conditional",
        "statement": "Synthetic schema fixture, not a Waterloo source assertion.",
        "reasons": [],
        "valid_from": None,
        "valid_to": None,
        "assertion_type": "declared",
        "review_status": "proposed",
        "confidence": "low",
        "source_anchor_ids": ["anc-synthetic-fixture-anchor"],
        "created_at": FIXTURE_TIME,
        "updated_at": FIXTURE_TIME,
    }
    schema_probe(
        "claim_schema_allows_null_submission_event", "claim_schema", claim, True,
        "NOT runtime QA acceptance: corpus_qa.py:207 requires a submission event for position claims. No runtime or DB check was performed.",
    )

    predicates = {item["name"] for item in documents["vocabulary"]["predicates"]}
    missing_families = {
        "delegation": ["DELEGATES_TO", "DELEGATES_AUTHORITY_TO", "REQUESTS_AUTHORITY_FROM"],
        "obligation": ["OBLIGATES", "OBLIGED_TO", "REQUIRES", "REQUIRES_DELIVERY_OF"],
        "spatial": ["WITHIN", "CONTAINS", "OVERLAPS", "COVERS", "LOCATED_IN"],
    }
    for family, names in missing_families.items():
        present = sorted(set(names) & predicates)
        checks.append({
            "check_id": f"no_explicit_{family}_predicates",
            "candidate_names_checked": names,
            "expected": [],
            "actual": present,
            "expectation_met": not present,
            "interpretation_limit": "Exact-name absence check only. Broader semantic limitations are documented in Model_semantics_findings.md; no existing predicate may be repurposed by this probe.",
        })

    failures = [check["check_id"] for check in checks if not check["expectation_met"]]
    return {
        "kind": "waterloo_offline_synthetic_model_compatibility_probe",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "script_sha256": digest(Path(__file__).resolve()),
        "ontology_release": {
            "version": release["release_version"],
            "path_relative_to_power_map": str(release_path.relative_to(POWER_MAP)),
            "sha256": digest(release_path),
        },
        "runtime": {"python": platform.python_version(), "jsonschema": version("jsonschema")},
        "controls": {
            "offline": True,
            "synthetic_in_memory_ids_only": True,
            "database_opened": False,
            "canonical_writes": 0,
            "source_evidence_claims_tested": 0,
            "ontology_changes": 0,
            "import_readiness_established": False,
        },
        "not_tested": [
            "Runtime corpus QA or database integrity",
            "Canonical identity resolution or endpoint approval",
            "Evidence accuracy, availability, rights or privacy",
            "Historical or legal interpretation of any Waterloo source",
        ],
        "input_files": inputs,
        "vocabulary_predicate_names": sorted(predicates),
        "checks": checks,
        "summary": {
            "checks": len(checks),
            "expectations_met": len(checks) - len(failures),
            "unexpected_results": failures,
            "passed": not failures,
        },
    }


if __name__ == "__main__":
    receipt = run()
    OUTPUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(OUTPUT), **receipt["summary"]}, indent=2))
    raise SystemExit(0 if receipt["summary"]["passed"] else 1)
