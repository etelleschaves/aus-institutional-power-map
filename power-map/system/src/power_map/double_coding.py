"""Integrity checks for blind independent double-coding packets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


FORBIDDEN_DISCLOSURE_KEYS = {
    "claim_id",
    "canonical_stance",
    "current_stance",
    "evidence_anchor_id",
    "evidence_anchor_ids",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _walk_keys(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_keys(child)


def validate_blind_double_coding_packet(
    manifest_path: Path,
    template_path: Path,
) -> dict[str, Any]:
    """Verify source integrity, completeness, and absence of canonical answer leakage."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    template = json.loads(template_path.read_text(encoding="utf-8"))
    failures: list[dict[str, Any]] = []

    disclosure_keys = sorted(
        FORBIDDEN_DISCLOSURE_KEYS.intersection(_walk_keys(manifest))
        | FORBIDDEN_DISCLOSURE_KEYS.intersection(_walk_keys(template))
    )
    if disclosure_keys:
        failures.append(
            {
                "check": "canonical_answer_disclosure",
                "keys": disclosure_keys,
            }
        )

    documents = manifest.get("documents", [])
    components = manifest.get("components", [])
    document_ids = [item.get("assignment_id") for item in documents]
    component_keys = [item.get("component_key") for item in components]
    if len(document_ids) != len(set(document_ids)) or None in document_ids:
        failures.append({"check": "unique_document_ids", "values": document_ids})
    if len(component_keys) != len(set(component_keys)) or None in component_keys:
        failures.append({"check": "unique_component_keys", "values": component_keys})

    source_results = []
    for document in documents:
        declared_path = document.get("source_file")
        source_path = (manifest_path.parent / declared_path).resolve() if declared_path else None
        exists = bool(source_path and source_path.is_file())
        actual_hash = _sha256(source_path) if source_path and exists else None
        expected_hash = document.get("sha256")
        hash_matches = bool(actual_hash and actual_hash == expected_hash)
        source_results.append(
            {
                "assignment_id": document.get("assignment_id"),
                "source_file": declared_path,
                "exists": exists,
                "hash_matches": hash_matches,
                "actual_sha256": actual_hash,
            }
        )
        if not exists or not hash_matches:
            failures.append(
                {
                    "check": "source_integrity",
                    "assignment_id": document.get("assignment_id"),
                    "exists": exists,
                    "expected_sha256": expected_hash,
                    "actual_sha256": actual_hash,
                }
            )

    responses = template.get("responses", {})
    expected_cells = {(document_id, key) for document_id in document_ids for key in component_keys}
    actual_cells = {
        (document_id, key)
        for document_id, component_responses in responses.items()
        for key in component_responses
    }
    if expected_cells != actual_cells:
        failures.append(
            {
                "check": "complete_assignment_matrix",
                "missing": sorted([list(item) for item in expected_cells - actual_cells]),
                "unexpected": sorted([list(item) for item in actual_cells - expected_cells]),
            }
        )

    nonblank_cells = []
    for document_id, component_responses in responses.items():
        for component_key, response in component_responses.items():
            if any(
                (
                    response.get("addressed") is not None,
                    response.get("stance") is not None,
                    response.get("statement") is not None,
                    bool(response.get("reasons")),
                    bool(response.get("evidence_locators")),
                    response.get("exclusion_reason") is not None,
                )
            ):
                nonblank_cells.append([document_id, component_key])
    if nonblank_cells:
        failures.append({"check": "blank_template", "nonblank_cells": nonblank_cells})

    return {
        "packet_id": manifest.get("packet_id"),
        "status": "pass" if not failures else "fail",
        "counts": {
            "documents": len(document_ids),
            "components": len(component_keys),
            "expected_response_cells": len(expected_cells),
            "verified_sources": sum(
                1 for item in source_results if item["exists"] and item["hash_matches"]
            ),
            "failures": len(failures),
        },
        "source_results": source_results,
        "failures": failures,
        "controls": {
            "blindness": "The packet contains source documents and coding rules, but no canonical claim IDs, canonical stance labels, or canonical evidence-anchor IDs.",
            "scope": "This check verifies packet integrity and blinding, not the substantive quality of a later human coding submission.",
        },
    }
