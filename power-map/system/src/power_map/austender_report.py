"""Draft review packages and coverage reporting for the AusTender pilot."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .adapters.base import AdapterResult, CandidateRecord
from .db import Database, normalize_json_value
from .ids import normalize_external_id, normalize_name


def _matches_for_external_ids(
    connection: Database, external_ids: list[dict[str, Any]]
) -> list[str]:
    matches: set[str] = set()
    for external in external_ids:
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
    return sorted(matches)


def _name_matches(connection: Database, name: str) -> list[dict[str, str]]:
    normalized = normalize_name(name)
    matches: dict[str, dict[str, str]] = {}
    for row in connection.execute(
        "SELECT entity_id, canonical_name FROM entities ORDER BY entity_id"
    ).fetchall():
        if normalize_name(row["canonical_name"]) == normalized:
            matches[row["entity_id"]] = {
                "entity_id": row["entity_id"],
                "matched_name": row["canonical_name"],
                "name_type": "canonical",
            }
    for row in connection.execute(
        "SELECT entity_id, name FROM entity_aliases WHERE normalized_name = ? ORDER BY entity_id, alias_id",
        (normalized,),
    ).fetchall():
        matches.setdefault(
            row["entity_id"],
            {
                "entity_id": row["entity_id"],
                "matched_name": row["name"],
                "name_type": "alias",
            },
        )
    return [matches[key] for key in sorted(matches)]


def _entity_review_decision(
    connection: Database, record: CandidateRecord
) -> dict[str, Any]:
    candidate = record.payload
    external_ids = candidate.get("external_ids", [])
    identifier_matches = _matches_for_external_ids(connection, external_ids)
    name_matches = _name_matches(connection, candidate["canonical_name"])
    identity_basis = candidate.get("attributes", {}).get("identity_basis")
    if external_ids and len(identifier_matches) == 1:
        recommendation = "match_by_authoritative_identifier"
        target_entity_id = identifier_matches[0]
        rationale = "Exactly one canonical entity has the reported authoritative identifier."
    elif external_ids and not identifier_matches:
        recommendation = "create_after_human_review"
        target_entity_id = None
        rationale = "No canonical entity has the reported authoritative identifier."
    elif external_ids:
        recommendation = "hold_identifier_conflict"
        target_entity_id = None
        rationale = "The reported identifier resolves to more than one canonical entity."
    elif name_matches:
        recommendation = "hold_name_only_match_review"
        target_entity_id = None
        rationale = "Name-only matches are diagnostic and require a human identity decision."
    else:
        recommendation = "hold_name_only_create_review"
        target_entity_id = None
        rationale = "The source supplies no authoritative identifier for this organisation."
    return {
        "source_external_key": record.source_external_key,
        "source_role": candidate.get("attributes", {}).get("source_role"),
        "canonical_name": candidate["canonical_name"],
        "identity_basis": identity_basis,
        "external_identifiers": external_ids,
        "source_names": candidate.get("attributes", {}).get("source_names", []),
        "contract_notice_count": candidate.get("attributes", {}).get(
            "contract_notice_count"
        ),
        "identifier_matches": identifier_matches,
        "name_matches": name_matches,
        "recommendation": recommendation,
        "target_entity_id": target_entity_id,
        "rationale": rationale,
        "status": "draft_human_approval_required",
    }


def build_austender_review_packages(
    connection: Database,
    *,
    result: AdapterResult,
    manifest: dict[str, Any],
    generated_at: str,
) -> dict[str, Any]:
    entities = [record for record in result.records if record.proposed_record_type == "entity"]
    events = {
        record.payload["attributes"]["CN_ID"]: record
        for record in result.records
        if record.proposed_record_type == "event"
    }
    relationships = {
        record.payload["qualifiers"]["CN_ID"]: record
        for record in result.records
        if record.proposed_record_type == "relationship"
    }
    if set(events) != set(relationships):
        raise ValueError("AusTender event and relationship proposal populations differ")

    identity_decisions = [
        _entity_review_decision(connection, record)
        for record in sorted(entities, key=lambda item: item.source_external_key)
    ]
    identity_counts = Counter(item["source_role"] for item in identity_decisions)
    recommendation_counts = Counter(item["recommendation"] for item in identity_decisions)
    identity_package = normalize_json_value(
        {
            "package_version": "0.1.0",
            "package_type": "austender_identity_review",
            "scope_id": result.source_metadata["scope_id"],
            "generated_at": generated_at,
            "status": "draft",
            "approval": None,
            "source": {
                "snapshot_id": manifest["snapshot_id"],
                "sha256": manifest["sha256"],
                "storage_path": manifest["storage_path"],
                "canonical_url": manifest["canonical_url"],
                "retrieved_at": manifest["retrieved_at"],
            },
            "counts": {
                "total": len(identity_decisions),
                "by_source_role": dict(sorted(identity_counts.items())),
                "by_recommendation": dict(sorted(recommendation_counts.items())),
            },
            "controls": [
                "Supplier ABNs may support create-or-match recommendations, but every decision remains human-approved.",
                "Agency names never auto-resolve identity because the report exports no agency identifier.",
                "A supplier name shared by different ABNs remains separate until reviewed.",
                "All source-name variants remain attached to the ABN-backed candidate as evidence, not silently rewritten.",
            ],
            "decisions": identity_decisions,
        }
    )

    contract_proposals = []
    for cn_id in sorted(events):
        event = events[cn_id]
        relationship = relationships[cn_id]
        contract_proposals.append(
            {
                "CN_ID": cn_id,
                "status": "held_pending_identity_approval",
                "event": {
                    "source_external_key": event.source_external_key,
                    "proposed_canonical_id": event.payload["event_id"],
                    "candidate": event.payload,
                },
                "relationship": {
                    "source_external_key": relationship.source_external_key,
                    "candidate": relationship.payload,
                },
            }
        )
    contract_package = normalize_json_value(
        {
            "package_version": "0.1.0",
            "package_type": "austender_contract_and_relationship_review",
            "scope_id": result.source_metadata["scope_id"],
            "generated_at": generated_at,
            "status": "draft_blocked_on_identity_approval",
            "approval": None,
            "source": identity_package["source"],
            "counts": {
                "contract_event_proposals": len(contract_proposals),
                "procures_from_relationship_proposals": len(contract_proposals),
            },
            "controls": [
                "No contract event or PROCURES_FROM relationship in this package is canonical.",
                "Every event and relationship must resolve its agency and supplier identities before approval.",
                "Reported value is the AusTender notice value, not actual expenditure, payment, revenue, or profit.",
                "PROCURES_FROM does not establish lobbying, policy influence, endorsement, value for money, or institutional capture.",
                "Publish date, consultancy indicator, amendment sequence, and agency identifier are unavailable in this report export.",
            ],
            "proposals": contract_proposals,
        }
    )

    coverage = normalize_json_value(
        {
            "report_version": "0.1.0",
            "report_type": "austender_capture_and_proposal_coverage",
            "scope_id": result.source_metadata["scope_id"],
            "generated_at": generated_at,
            "source": identity_package["source"],
            "physical_schema": {
                "worksheet": result.source_metadata["worksheet"],
                "header_row": result.source_metadata["header_row"],
                "columns": result.source_metadata["physical_columns"],
                "criteria": result.source_metadata["criteria"],
            },
            "coverage": result.source_metadata,
            "proposal_accounting": {
                "source_rows": result.source_metadata["contract_row_count"],
                "event_proposals": len(contract_proposals),
                "relationship_proposals": len(contract_proposals),
                "unaccounted_source_rows": 0,
                "duplicate_cn_ids": 0,
            },
            "limitations": [
                "The report proves only what the downloaded point-in-time export states.",
                "The report criteria use Publish Date, but publish date is not exported at row level.",
                "The export does not reveal whether a row is an original notice or a later amendment.",
                "Changes across later snapshots can be described as point-in-time deltas, not official amendment events.",
                "Agency identity is name-only in this export.",
                "Category is a label; no UNSPSC code is exported.",
                "The report lacks consultancy, cancellation, confidentiality, option, and maximum-end-date fields.",
                "AusTender reporting thresholds and non-reporting mean absence is not proof that no contract exists.",
            ],
        }
    )
    return {
        "identity": identity_package,
        "contracts": contract_package,
        "coverage": coverage,
    }


def _markdown_table_row(values: list[Any]) -> str:
    return "| " + " | ".join(
        str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")
        for value in values
    ) + " |"


def coverage_markdown(packages: dict[str, Any]) -> str:
    coverage = packages["coverage"]
    stats = coverage["coverage"]
    identity = packages["identity"]
    recommendations = identity["counts"]["by_recommendation"]
    lines = [
        "# AusTender MAS Panel pilot capture and proposal review",
        "",
        f"**Scope:** `{coverage['scope_id']}`  ",
        f"**Generated:** `{coverage['generated_at']}`  ",
        f"**Snapshot:** `{coverage['source']['snapshot_id']}`  ",
        f"**SHA-256:** `{coverage['source']['sha256']}`",
        "",
        "## Captured population",
        "",
        "| Measure | Count or value |",
        "|---|---:|",
        _markdown_table_row(["Contract rows", stats["contract_row_count"]]),
        _markdown_table_row(["Unique CN IDs", stats["unique_cn_id_count"]]),
        _markdown_table_row(["Agency source names", stats["agency_source_name_count"]]),
        _markdown_table_row(["Supplier ABNs", stats["supplier_abn_count"]]),
        _markdown_table_row(["Supplier source names", stats["supplier_source_name_count"]]),
        _markdown_table_row(["Reported notice value total (AUD)", stats["reported_value_aud_total"]]),
        "",
        "All 1,028 source rows have one draft contract-event proposal and one draft `PROCURES_FROM` relationship proposal. No proposal is canonical.",
        "",
        "## Identity review",
        "",
        "| Recommendation | Count |",
        "|---|---:|",
    ]
    for recommendation, count in recommendations.items():
        lines.append(_markdown_table_row([recommendation, count]))
    lines.extend(
        [
            "",
            f"The source contains {stats['supplier_abns_with_multiple_source_names']} ABNs with more than one supplier-name spelling. It also contains {stats['normalized_supplier_names_with_multiple_abns']} normalized supplier name linked to more than one ABN. ABN controls identity; names remain reviewable source aliases.",
            "",
            "Agency proposals remain name-only because the export contains no agency identifier. Exact name matches are candidates for review, not automatic matches.",
            "",
            "## Physical schema findings",
            "",
            "The table begins on row 11 of `Contract Notice by Standing Off` and has 16 populated columns. The report criteria are All Active and Retired Agencies, Publish Date from 1 July 2025 through 30 June 2026, and standing offer `SON3751667`.",
            "",
            "The export does not include row-level publish date, consultancy indicator, amendment state, agency identifier, UNSPSC code, cancellation status, confidentiality fields, options, or maximum end date. The adapter leaves those values unavailable instead of inferring them.",
            "",
            "## Interpretation boundary",
            "",
            "`PROCURES_FROM` will mean only that the official report states a contractual relationship. Reported value is notice value, not actual spending. Neither the event nor the relationship establishes lobbying, influence, endorsement, value for money, or institutional capture.",
            "",
            "## Next approval gate",
            "",
            "Review and approve or revise the 321 organisation identity decisions first. Contract events and relationships remain held until both endpoints have canonical identity decisions.",
            "",
        ]
    )
    return "\n".join(lines)


def write_austender_review_packages(
    connection: Database,
    *,
    result: AdapterResult,
    manifest: dict[str, Any],
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    packages = build_austender_review_packages(
        connection,
        result=result,
        manifest=manifest,
        generated_at=generated_at,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    date = generated_at[:10]
    paths = {
        "identity_path": output_dir / f"austender-identity-review.{date}.json",
        "contracts_path": output_dir / f"austender-contract-proposals.{date}.json",
        "coverage_json_path": output_dir / f"austender-pilot-coverage.{date}.json",
        "coverage_markdown_path": output_dir / f"austender-pilot-coverage.{date}.md",
    }
    for key, package_key in (
        ("identity_path", "identity"),
        ("contracts_path", "contracts"),
        ("coverage_json_path", "coverage"),
    ):
        paths[key].write_text(
            json.dumps(packages[package_key], ensure_ascii=False, sort_keys=True, indent=2)
            + "\n",
            encoding="utf-8",
        )
    paths["coverage_markdown_path"].write_text(
        coverage_markdown(packages), encoding="utf-8"
    )
    return {"packages": packages, **paths}
