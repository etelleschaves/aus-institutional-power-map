"""Evidence-first research register for unresolved historical product lineage."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from .db import Database, canonical_json, normalize_json_value
from .queries import list_historical_product_outcomes


LINEAGE_EVENT_TYPES = [
    "closure",
    "merger",
    "name_change",
    "product_authorisation_cancellation",
    "successor_identified",
    "transfer",
]


def build_historical_product_lineage_register(
    connection: Database,
    *,
    snapshot_date: str,
    snapshot_sha256: str,
    generated_at: str,
) -> dict[str, Any]:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", snapshot_date):
        raise ValueError("snapshot_date must use YYYY-MM-DD")
    if not re.fullmatch(r"[a-f0-9]{64}", snapshot_sha256):
        raise ValueError("snapshot_sha256 must be 64 lowercase hexadecimal characters")
    query = list_historical_product_outcomes(
        connection,
        current_presence="not_present_in_current_snapshot",
        limit=200,
    )
    if query["truncated"]:
        raise ValueError("Lineage register requires every not-present historical product")
    items = []
    for outcome in query["outcomes"]:
        items.append(
            {
                "product_id": outcome["product_id"],
                "product_unique_identifier": outcome["product_unique_identifier"],
                "historical_product_name": outcome["historical_product_name"],
                "canonical_product_name": outcome["canonical_product_name"],
                "historical_rse": outcome["historical_rse"],
                "performance_test_event_id": outcome["event_id"],
                "result_2021": outcome["result"],
                "absence_observation": {
                    "classification": "not_present_in_current_snapshot",
                    "snapshot_date": snapshot_date,
                    "basis": (
                        "The approved 2021 PUI is represented by a historical-status "
                        "canonical product rather than a current-status product."
                    ),
                },
                "research_status": "pending",
                "candidate_hypotheses": [],
                "lineage_events": [],
                "research_notes": None,
            }
        )
    items.sort(
        key=lambda item: (
            item["historical_product_name"].casefold(),
            item["product_unique_identifier"],
        )
    )
    return normalize_json_value(
        {
            "schema_version": "0.1.0",
            "register_id": "apra-2021-historical-product-lineage-research",
            "generated_at": generated_at,
            "snapshot": {
                "date": snapshot_date,
                "sha256": snapshot_sha256,
            },
            "dataset_id": query["dataset_id"],
            "research_protocol": {
                "scope": (
                    "Investigate why each 2021 APRA PUI is not represented as a "
                    "current-status product in the canonical snapshot."
                ),
                "allowed_lineage_event_types": LINEAGE_EVENT_TYPES,
                "required_event_fields": [
                    "event_type",
                    "event_date",
                    "date_precision",
                    "affected_product_id",
                    "official_evidence_source_id",
                    "official_evidence_anchor_id",
                    "review_status",
                    "confidence",
                ],
                "acceptable_evidence": [
                    "APRA register or official APRA notice",
                    "official fund, trustee, court, regulator, or government announcement",
                    "statutory instrument, transfer approval, or successor disclosure",
                ],
                "prohibited_inferences": [
                    "Do not infer closure from current-register absence.",
                    "Do not infer a successor from name similarity, shared trustee, or shared RSE alone.",
                    "Do not convert a research hypothesis into a canonical event before human review.",
                ],
            },
            "counts": {
                "candidates": len(items),
                "pending": len(items),
                "evidence_backed": 0,
            },
            "items": items,
            "controls": query["controls"],
        }
    )


def write_historical_product_lineage_register(
    connection: Database,
    *,
    snapshot_date: str,
    snapshot_sha256: str,
    generated_at: str,
    output_path: Path,
) -> dict[str, Any]:
    register = build_historical_product_lineage_register(
        connection,
        snapshot_date=snapshot_date,
        snapshot_sha256=snapshot_sha256,
        generated_at=generated_at,
    )
    payload = (canonical_json(register) + "\n").encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(payload)
    return {
        "output": output_path,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "counts": register["counts"],
    }
