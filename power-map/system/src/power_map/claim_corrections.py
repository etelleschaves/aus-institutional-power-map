"""Governed, non-destructive supersession of verified canonical claims."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .db import Database, canonical_json, decode_json, normalize_json_value, transactional
from .ids import stable_id


CORRECTION_VERSION = "0.1.0"
REASON_CODES = {
    "adjudication_correction",
    "evidence_correction",
    "identity_correction",
    "interpretation_correction",
    "scope_correction",
    "other",
}
CLAIM_KINDS = {"position", "recommendation", "diagnosis", "prediction"}
STANCES = {"supports", "opposes", "mixed", "conditional", "neutral", "unclear"}
ASSERTION_TYPES = {"observed", "declared", "derived", "hypothesis"}
CONFIDENCE_VALUES = {"high", "medium", "low"}


def _sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def claim_state(connection: Database, claim_id: str) -> dict[str, Any]:
    """Return the hashable canonical state of one claim, including its evidence links."""
    row = connection.execute(
        """
        SELECT claim_id, claimant_id, reform_id, component_id, submission_event_id,
               claim_kind, stance, statement, reasons, valid_from, valid_to,
               assertion_type, review_status, confidence, created_at, updated_at, notes
        FROM claims WHERE claim_id = ?
        """,
        (claim_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Unknown claim {claim_id}")
    claim = dict(row)
    claim["reasons"] = decode_json(claim["reasons"])
    evidence = [
        dict(item)
        for item in connection.execute(
            """
            SELECT evidence_source_id, anchor_id
            FROM claim_evidence
            WHERE claim_id = ?
            ORDER BY evidence_source_id, anchor_id
            """,
            (claim_id,),
        ).fetchall()
    ]
    return normalize_json_value({"claim": claim, "evidence": evidence})


def claim_state_sha256(connection: Database, claim_id: str) -> str:
    return _sha256(claim_state(connection, claim_id))


def _replacement_with_id(
    predecessor_claim_id: str,
    replacement: dict[str, Any],
) -> dict[str, Any]:
    output = json.loads(json.dumps(replacement))
    if not output.get("claim_id"):
        output["claim_id"] = stable_id(
            "clm",
            "claim-correction",
            predecessor_claim_id,
            _sha256(output),
        )
    return output


def _decision_material(manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        "correction_version": manifest.get("correction_version"),
        "correction_id": manifest.get("correction_id"),
        "record_kind": manifest.get("record_kind"),
        "reason_code": manifest.get("reason_code"),
        "rationale": manifest.get("rationale"),
        "precondition": manifest.get("precondition"),
        "replacement": manifest.get("replacement"),
    }


def claim_correction_decision_sha256(manifest: dict[str, Any]) -> str:
    """Return the checksum that locks an approved correction's decision fields."""
    return _sha256(_decision_material(manifest))


def build_claim_correction_manifest(
    connection: Database,
    *,
    predecessor_claim_id: str,
    replacement: dict[str, Any],
    reason_code: str,
    rationale: str,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    """Build a drift-locked correction manifest without changing canonical state."""
    if reason_code not in REASON_CODES:
        raise ValueError(f"Unsupported correction reason {reason_code!r}")
    if not str(rationale).strip():
        raise ValueError("A correction rationale is required")
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved correction requires a reviewer and authorization note")
    predecessor = claim_state(connection, predecessor_claim_id)
    if predecessor["claim"]["review_status"] != "verified":
        raise ValueError("Only a verified claim may be the predecessor of a correction")
    successor = _replacement_with_id(predecessor_claim_id, replacement)
    correction_id = stable_id("cor", predecessor_claim_id, successor["claim_id"])
    manifest = {
        "correction_version": CORRECTION_VERSION,
        "correction_id": correction_id,
        "record_kind": "claim",
        "status": "approved" if approved else "draft",
        "generated_at": generated_at,
        "reason_code": reason_code,
        "rationale": rationale,
        "approval": {
            "reviewer": reviewer,
            "approved_at": generated_at if approved else None,
            "authorization_note": authorization_note,
        },
        "precondition": {
            "predecessor_claim_id": predecessor_claim_id,
            "expected_claim_sha256": _sha256(predecessor),
            "expected_review_status": "verified",
        },
        "replacement": successor,
        "apply_requires_explicit_confirmation": True,
    }
    manifest["decision_sha256"] = claim_correction_decision_sha256(manifest)
    return normalize_json_value(manifest)


def _validate_replacement(
    connection: Database,
    predecessor_claim_id: str,
    replacement: dict[str, Any],
) -> list[dict[str, str]]:
    required = {
        "claim_id",
        "claimant_id",
        "reform_id",
        "component_id",
        "submission_event_id",
        "claim_kind",
        "stance",
        "statement",
        "reasons",
        "valid_from",
        "valid_to",
        "assertion_type",
        "confidence",
        "evidence",
    }
    missing = sorted(required - replacement.keys())
    if missing:
        raise ValueError(f"Replacement claim is missing fields: {', '.join(missing)}")
    unexpected = sorted(set(replacement) - required)
    if unexpected:
        raise ValueError(f"Replacement claim has unsupported fields: {', '.join(unexpected)}")
    claim_id = replacement["claim_id"]
    if not isinstance(claim_id, str) or not re.fullmatch(r"clm-[a-f0-9]{32}", claim_id):
        raise ValueError("Replacement claim_id must be a canonical clm- identifier")
    if claim_id == predecessor_claim_id:
        raise ValueError("A correction must use a new replacement claim ID")
    if connection.execute("SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)).fetchone():
        raise ValueError(f"Replacement claim {claim_id} already exists")
    if replacement["claim_kind"] not in CLAIM_KINDS:
        raise ValueError("Replacement claim_kind is invalid")
    if replacement["stance"] not in STANCES:
        raise ValueError("Replacement stance is invalid")
    if replacement["assertion_type"] not in ASSERTION_TYPES:
        raise ValueError("Replacement assertion_type is invalid")
    if replacement["confidence"] not in CONFIDENCE_VALUES:
        raise ValueError("Replacement confidence is invalid")
    if replacement["claim_kind"] == "position" and replacement["assertion_type"] != "declared":
        raise ValueError("A replacement position claim must retain declared assertion semantics")
    if not str(replacement["statement"]).strip():
        raise ValueError("Replacement statement is required")
    reasons = replacement["reasons"]
    if not isinstance(reasons, list) or not reasons or any(not str(item).strip() for item in reasons):
        raise ValueError("Replacement reasons must contain at least one non-empty reason")

    for entity_id, label in (
        (replacement["claimant_id"], "claimant"),
        (replacement["reform_id"], "reform"),
    ):
        if not connection.execute(
            "SELECT 1 FROM entities WHERE entity_id = ?", (entity_id,)
        ).fetchone():
            raise ValueError(f"Unknown replacement {label} {entity_id}")
    reform = connection.execute(
        "SELECT entity_type FROM entities WHERE entity_id = ?",
        (replacement["reform_id"],),
    ).fetchone()
    if reform["entity_type"] != "reform":
        raise ValueError("Replacement reform_id does not identify a reform")
    component = connection.execute(
        "SELECT reform_id FROM reform_components WHERE component_id = ?",
        (replacement["component_id"],),
    ).fetchone()
    if component is None or component["reform_id"] != replacement["reform_id"]:
        raise ValueError("Replacement component does not belong to the replacement reform")

    event_id = replacement["submission_event_id"]
    if event_id:
        event = connection.execute(
            "SELECT 1 FROM events WHERE event_id = ?", (event_id,)
        ).fetchone()
        participant = connection.execute(
            "SELECT 1 FROM event_participants WHERE event_id = ? AND entity_id = ?",
            (event_id, replacement["claimant_id"]),
        ).fetchone()
        reform_link = connection.execute(
            "SELECT 1 FROM event_reforms WHERE event_id = ? AND reform_id = ?",
            (event_id, replacement["reform_id"]),
        ).fetchone()
        if not event or not participant or not reform_link:
            raise ValueError("Replacement submission event is not linked to claimant and reform")

    collisions = connection.execute(
        """
        SELECT claim_id FROM claims
        WHERE claimant_id = ? AND component_id = ?
          AND COALESCE(submission_event_id, '') = COALESCE(?, '')
          AND claim_kind = ? AND review_status <> 'superseded' AND claim_id <> ?
        """,
        (
            replacement["claimant_id"],
            replacement["component_id"],
            event_id,
            replacement["claim_kind"],
            predecessor_claim_id,
        ),
    ).fetchall()
    if collisions:
        raise ValueError("Replacement semantic key conflicts with another active claim")

    evidence = replacement["evidence"]
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("Replacement claim requires at least one evidence link")
    normalized_evidence: list[dict[str, str]] = []
    seen = set()
    for link in evidence:
        if not isinstance(link, dict) or not link.get("evidence_source_id") or not link.get(
            "anchor_id"
        ):
            raise ValueError("Every replacement evidence link needs source and anchor IDs")
        if set(link) != {"evidence_source_id", "anchor_id"}:
            raise ValueError("Replacement evidence links contain unsupported fields")
        pair = (link["evidence_source_id"], link["anchor_id"])
        if pair in seen:
            raise ValueError("Replacement evidence links contain a duplicate")
        seen.add(pair)
        row = connection.execute(
            """
            SELECT es.review_status
            FROM evidence_anchors a
            JOIN evidence_sources es ON es.evidence_source_id = a.evidence_source_id
            WHERE a.anchor_id = ? AND a.evidence_source_id = ?
            """,
            (link["anchor_id"], link["evidence_source_id"]),
        ).fetchone()
        if row is None or row["review_status"] != "verified":
            raise ValueError("Replacement evidence link is missing, inconsistent or unverified")
        normalized_evidence.append(
            {"evidence_source_id": pair[0], "anchor_id": pair[1]}
        )
    return sorted(
        normalized_evidence,
        key=lambda item: (item["evidence_source_id"], item["anchor_id"]),
    )


def _validate_manifest(connection: Database, manifest: dict[str, Any]) -> dict[str, Any]:
    expected_manifest_fields = {
        "correction_version",
        "correction_id",
        "record_kind",
        "status",
        "generated_at",
        "reason_code",
        "rationale",
        "approval",
        "precondition",
        "replacement",
        "decision_sha256",
        "apply_requires_explicit_confirmation",
    }
    if set(manifest) != expected_manifest_fields:
        raise ValueError("Claim-correction manifest fields do not match the governed contract")
    if manifest.get("correction_version") != CORRECTION_VERSION:
        raise ValueError("Unsupported claim-correction version")
    if manifest.get("record_kind") != "claim":
        raise ValueError("Claim-correction manifest has the wrong record kind")
    if manifest.get("status") != "approved":
        raise ValueError("Claim correction must have approved status before application")
    if manifest.get("apply_requires_explicit_confirmation") is not True:
        raise ValueError("Claim correction is missing the explicit-confirmation control")
    if manifest.get("reason_code") not in REASON_CODES:
        raise ValueError("Claim correction has an unsupported reason code")
    if not str(manifest.get("rationale") or "").strip():
        raise ValueError("Claim correction requires a rationale")
    approval = manifest.get("approval") or {}
    if set(approval) != {"reviewer", "approved_at", "authorization_note"}:
        raise ValueError("Claim-correction approval fields do not match the governed contract")
    if not all(
        str(approval.get(field) or "").strip()
        for field in ("reviewer", "approved_at", "authorization_note")
    ):
        raise ValueError("Approved correction is missing reviewer, timestamp or authorization note")
    precondition = manifest.get("precondition") or {}
    if set(precondition) != {
        "predecessor_claim_id",
        "expected_claim_sha256",
        "expected_review_status",
    }:
        raise ValueError("Claim-correction precondition fields do not match the governed contract")
    predecessor_id = precondition.get("predecessor_claim_id")
    if not predecessor_id:
        raise ValueError("Claim correction has no predecessor")
    predecessor = claim_state(connection, predecessor_id)
    if predecessor["claim"]["review_status"] != precondition.get("expected_review_status"):
        raise ValueError("Predecessor claim review status changed after preparation")
    predecessor_hash = _sha256(predecessor)
    if predecessor_hash != precondition.get("expected_claim_sha256"):
        raise ValueError("Predecessor claim changed after correction preparation")
    replacement = manifest.get("replacement") or {}
    expected_correction_id = stable_id("cor", predecessor_id, replacement.get("claim_id"))
    if manifest.get("correction_id") != expected_correction_id:
        raise ValueError("Claim-correction ID does not match predecessor and replacement")
    if manifest.get("decision_sha256") != claim_correction_decision_sha256(manifest):
        raise ValueError("Claim-correction decision changed after approval")
    if connection.execute(
        "SELECT 1 FROM claim_corrections WHERE correction_id = ?",
        (manifest["correction_id"],),
    ).fetchone():
        raise ValueError("Claim correction has already been applied")
    evidence = _validate_replacement(connection, predecessor_id, replacement)
    return {
        "predecessor": predecessor,
        "predecessor_hash": predecessor_hash,
        "predecessor_claim_id": predecessor_id,
        "replacement": replacement,
        "evidence": evidence,
    }


def validate_claim_correction_manifest(
    connection: Database,
    manifest: dict[str, Any],
) -> dict[str, Any]:
    validated = _validate_manifest(connection, manifest)
    return normalize_json_value(
        {
            "status": "valid",
            "correction_id": manifest["correction_id"],
            "predecessor_claim_id": validated["predecessor_claim_id"],
            "replacement_claim_id": validated["replacement"]["claim_id"],
            "predecessor_sha256": validated["predecessor_hash"],
            "evidence_link_count": len(validated["evidence"]),
            "controls": {
                "non_destructive": "The predecessor row and all predecessor evidence remain stored after application.",
                "activation": "The predecessor becomes superseded and the separately identified successor becomes verified atomically.",
            },
        }
    )


@transactional
def apply_claim_correction(
    connection: Database,
    manifest: dict[str, Any],
    *,
    applied_at: str,
) -> dict[str, Any]:
    validated = _validate_manifest(connection, manifest)
    predecessor_id = validated["predecessor_claim_id"]
    replacement = validated["replacement"]

    connection.execute(
        "UPDATE claims SET review_status = 'superseded', updated_at = ? WHERE claim_id = ?",
        (applied_at, predecessor_id),
    )
    connection.execute(
        """
        INSERT INTO claims(
            claim_id, claimant_id, reform_id, component_id, submission_event_id,
            claim_kind, stance, statement, reasons, valid_from, valid_to,
            assertion_type, review_status, confidence, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'verified', ?, ?, ?, ?)
        """,
        (
            replacement["claim_id"],
            replacement["claimant_id"],
            replacement["reform_id"],
            replacement["component_id"],
            replacement["submission_event_id"],
            replacement["claim_kind"],
            replacement["stance"],
            replacement["statement"],
            connection.json(replacement["reasons"]),
            replacement["valid_from"],
            replacement["valid_to"],
            replacement["assertion_type"],
            replacement["confidence"],
            applied_at,
            applied_at,
            f"Correction successor for {predecessor_id}: {manifest['rationale']}",
        ),
    )
    for link in validated["evidence"]:
        connection.execute(
            "INSERT INTO claim_evidence(claim_id, evidence_source_id, anchor_id) VALUES (?, ?, ?)",
            (replacement["claim_id"], link["evidence_source_id"], link["anchor_id"]),
        )

    replacement_hash = claim_state_sha256(connection, replacement["claim_id"])
    manifest_hash = _sha256(manifest)
    approval = manifest["approval"]
    connection.execute(
        """
        INSERT INTO claim_corrections(
            correction_id, predecessor_claim_id, replacement_claim_id, reason_code,
            rationale, reviewer, approved_at, authorization_note,
            predecessor_sha256, replacement_sha256, manifest_sha256, applied_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            manifest["correction_id"],
            predecessor_id,
            replacement["claim_id"],
            manifest["reason_code"],
            manifest["rationale"],
            approval["reviewer"],
            approval["approved_at"],
            approval["authorization_note"],
            validated["predecessor_hash"],
            replacement_hash,
            manifest_hash,
            applied_at,
        ),
    )
    return normalize_json_value(
        {
            "correction_id": manifest["correction_id"],
            "status": "applied",
            "predecessor_claim_id": predecessor_id,
            "predecessor_status": "superseded",
            "replacement_claim_id": replacement["claim_id"],
            "replacement_status": "verified",
            "evidence_link_count": len(validated["evidence"]),
            "predecessor_sha256": validated["predecessor_hash"],
            "replacement_sha256": replacement_hash,
            "manifest_sha256": manifest_hash,
            "applied_at": applied_at,
        }
    )


def load_correction_manifest(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
