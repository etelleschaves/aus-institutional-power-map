"""Validation for machine-readable policy-submission batch indexes."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from .db import POWER_MAP_ROOT, normalize_json_value


BATCH_MANIFEST_VERSION = "0.1.0"
RECORD_TYPES = {"entity", "event", "relationship", "claim"}


def validate_submission_batch_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("batch_manifest_version") != BATCH_MANIFEST_VERSION:
        raise ValueError(
            f"Unsupported submission batch version {manifest.get('batch_manifest_version')!r}"
        )
    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("Submission batch contains no sources")
    if manifest.get("review_order") != ["entity", "event", "relationship", "claim"]:
        raise ValueError("Submission batch review order must preserve canonical dependencies")
    coverage = manifest.get("coverage") or {}
    if coverage.get("is_complete_submission_universe") is not False or not coverage.get(
        "non_inference"
    ):
        raise ValueError("Submission batch must state its completeness and non-inference boundary")

    project_root = POWER_MAP_ROOT.parent
    seen_packages: set[str] = set()
    seen_catalog_sources: set[str] = set()
    seen_record_keys: set[tuple[str, str]] = set()
    seen_claim_ids: set[str] = set()
    totals: Counter[str] = Counter(sources=len(sources))
    validated: list[dict[str, Any]] = []
    for source in sources:
        package_id = source.get("package_id")
        if not package_id or package_id in seen_packages:
            raise ValueError(f"Duplicate or missing package ID {package_id!r}")
        seen_packages.add(package_id)
        catalog_source_id = source.get("catalog_source_id")
        if not catalog_source_id or catalog_source_id in seen_catalog_sources:
            raise ValueError(f"Duplicate or missing catalog source {catalog_source_id!r}")
        seen_catalog_sources.add(catalog_source_id)

        package_path = Path(source["package_path"])
        if not package_path.is_absolute():
            package_path = project_root / package_path
        package = json.loads(package_path.read_text(encoding="utf-8"))
        if package.get("package_id") != package_id:
            raise ValueError(f"Package ID mismatch for {package_path}")
        if package.get("catalog_source_id") != catalog_source_id:
            raise ValueError(f"Catalog source mismatch for {package_id}")
        if package.get("expected_sha256") != source.get("sha256"):
            raise ValueError(f"SHA-256 mismatch for {package_id}")

        counts: Counter[str] = Counter()
        for record in package.get("records", []):
            record_type = record.get("proposed_record_type")
            if record_type not in RECORD_TYPES:
                raise ValueError(f"Unsupported record type in {package_id}: {record_type!r}")
            key = (package_id, record.get("source_external_key"))
            if not key[1] or key in seen_record_keys:
                raise ValueError(f"Duplicate or missing source record key in {package_id}")
            seen_record_keys.add(key)
            counts[record_type] += 1
            if record_type == "claim":
                claim_id = (record.get("payload") or {}).get("claim_id")
                if not claim_id or claim_id in seen_claim_ids:
                    raise ValueError(f"Duplicate or missing claim ID in {package_id}")
                seen_claim_ids.add(claim_id)
        expected = source.get("expected_records") or {}
        actual = {record_type: counts[record_type] for record_type in sorted(RECORD_TYPES)}
        expected_normalized = {
            record_type: int(expected.get(record_type, 0)) for record_type in sorted(RECORD_TYPES)
        }
        if actual != expected_normalized:
            raise ValueError(f"Record-count mismatch for {package_id}: {actual}")
        totals.update(counts)
        validated.append(
            {
                "package_id": package_id,
                "package_path": package_path.as_posix(),
                "record_counts": actual,
                "sha256": source["sha256"],
            }
        )

    actual_totals = {key: totals[key] for key in ["sources", "entity", "event", "relationship", "claim"]}
    if actual_totals != manifest.get("expected_totals"):
        raise ValueError(
            f"Submission batch totals changed: expected {manifest.get('expected_totals')}, found {actual_totals}"
        )
    return normalize_json_value(
        {
            "batch_id": manifest.get("batch_id"),
            "status": "valid",
            "coverage": coverage,
            "totals": actual_totals,
            "sources": validated,
        }
    )
