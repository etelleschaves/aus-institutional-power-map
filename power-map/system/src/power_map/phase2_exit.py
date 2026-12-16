"""Repeatable Phase 2 exit audit over canonical state and governed artifacts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .db import POWER_MAP_ROOT, Database, canonical_json, normalize_json_value
from .queries import list_historical_product_outcomes


def _check(check_id: str, title: str, passed: bool, evidence: Any) -> dict[str, Any]:
    return {
        "check_id": check_id,
        "title": title,
        "status": "pass" if passed else "fail",
        "evidence": normalize_json_value(evidence),
    }


def audit_phase2_exit(
    connection: Database,
    *,
    audit_date: str,
    generated_at: str,
) -> dict[str, Any]:
    release_path = POWER_MAP_ROOT / "01-ontology" / "releases" / "ontology-release.v0.3.0.json"
    release = json.loads(release_path.read_text(encoding="utf-8"))
    component_hash_failures = []
    for component in release["components"]:
        path = POWER_MAP_ROOT / component["path"]
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
        if actual != component["sha256"]:
            component_hash_failures.append(
                {
                    "path": component["path"],
                    "expected": component["sha256"],
                    "actual": actual,
                }
            )

    open_reviews = connection.execute(
        "SELECT COUNT(*) AS count FROM review_queue WHERE status = 'open'"
    ).fetchone()["count"]
    pui_collisions = connection.execute(
        """
        SELECT normalized_value, COUNT(DISTINCT entity_id) AS entity_count
        FROM external_identifiers
        WHERE system = 'apra_product_unique_identifier'
        GROUP BY normalized_value
        HAVING COUNT(DISTINCT entity_id) > 1
        """
    ).fetchall()
    snapshot_integrity = connection.execute(
        """
        SELECT COUNT(*) AS snapshot_count,
               SUM(CASE WHEN sha256 IS NULL OR length(sha256) <> 64 THEN 1 ELSE 0 END)
                   AS invalid_hash_count,
               SUM(CASE WHEN storage_path IS NULL OR storage_path = '' THEN 1 ELSE 0 END)
                   AS missing_storage_path_count
        FROM source_snapshots
        """
    ).fetchone()
    verified_claims = connection.execute(
        "SELECT COUNT(*) AS count FROM claims WHERE review_status = 'verified'"
    ).fetchone()["count"]
    claim_evidence = connection.execute(
        """
        SELECT COUNT(*) AS link_count, COUNT(DISTINCT claim_id) AS claim_count
        FROM claim_evidence
        WHERE claim_id IN (SELECT claim_id FROM claims WHERE review_status = 'verified')
        """
    ).fetchone()

    outcome_query = list_historical_product_outcomes(connection, limit=200)
    outcomes = outcome_query["outcomes"]
    outcome_counts = {
        "total": len(outcomes),
        "pass": sum(1 for item in outcomes if item["result"] == "pass"),
        "fail": sum(1 for item in outcomes if item["result"] == "fail"),
        "pass_star": sum(1 for item in outcomes if item["pass_due_to_short_history"]),
        "present": sum(
            1
            for item in outcomes
            if item["current_presence"] == "present_in_current_snapshot"
        ),
        "not_present": sum(
            1
            for item in outcomes
            if item["current_presence"] == "not_present_in_current_snapshot"
        ),
        "exact_name": sum(
            1
            for item in outcomes
            if item["identity_match_method"] == "exact_fund_and_product_name"
        ),
        "reviewed_variant": sum(
            1
            for item in outcomes
            if item["identity_match_method"] != "exact_fund_and_product_name"
        ),
        "missing_result_evidence": sum(
            1
            for item in outcomes
            if not any(evidence["evidence_kind"] == "outcome" for evidence in item["evidence"])
        ),
        "missing_identity_evidence": sum(
            1
            for item in outcomes
            if not any(
                evidence["evidence_kind"] == "product_identity"
                for evidence in item["evidence"]
            )
        ),
    }
    expected_outcomes = {
        "total": 80,
        "pass": 67,
        "fail": 13,
        "pass_star": 4,
        "present": 41,
        "not_present": 39,
        "exact_name": 74,
        "reviewed_variant": 6,
        "missing_result_evidence": 0,
        "missing_identity_evidence": 0,
    }

    qa_path = (
        POWER_MAP_ROOT
        / "04-validation"
        / "corpus-qa-2026"
        / "performance-test-position-corpus-qa.2026-09-20.json"
    )
    qa = json.loads(qa_path.read_text(encoding="utf-8"))
    decision_path = (
        POWER_MAP_ROOT
        / "05-phase2"
        / "reform"
        / "apra-2021-result-product-identity-decisions.2026-09-20.json"
    )
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    receipt_paths = [
        POWER_MAP_ROOT
        / "05-phase2"
        / "reform"
        / "apra-2021-historical-product-entity-receipt.2026-09-20.json",
        POWER_MAP_ROOT
        / "05-phase2"
        / "reform"
        / "apra-2021-product-result-event-receipt.2026-09-20.json",
    ]
    receipts = [json.loads(path.read_text(encoding="utf-8")) for path in receipt_paths]

    checks = [
        _check(
            "ontology_frozen",
            "Ontology 0.3.0 is the frozen implementation baseline",
            release.get("release_version") == "0.3.0"
            and release.get("status") == "frozen_implementation_baseline",
            {"release_version": release.get("release_version"), "status": release.get("status")},
        ),
        _check(
            "ontology_component_hashes",
            "Every frozen ontology component retains its recorded hash",
            not component_hash_failures,
            {"component_count": len(release["components"]), "failures": component_hash_failures},
        ),
        _check(
            "validation_exception_disclosed",
            "The independent-coding limitation is explicit and no agreement is claimed",
            release["validation"].get("independent_coding_response_filed") is False
            and release["validation"].get("inter_coder_agreement_claimed") is False
            and bool(release["validation"].get("exception")),
            release["validation"],
        ),
        _check(
            "review_queue_closed",
            "No canonical review item remains open",
            open_reviews == 0,
            {"open_review_items": open_reviews},
        ),
        _check(
            "source_snapshot_integrity",
            "Captured source snapshots have hash and storage metadata",
            snapshot_integrity["snapshot_count"] > 0
            and snapshot_integrity["invalid_hash_count"] == 0
            and snapshot_integrity["missing_storage_path_count"] == 0,
            dict(snapshot_integrity),
        ),
        _check(
            "position_corpus_qa",
            "The 51-claim reform-position corpus passes all automated checks",
            qa.get("automated_status") == "pass"
            and qa["counts"].get("claims") == 51
            and qa["counts"].get("failed_checks") == 0,
            {
                "path": qa_path.relative_to(POWER_MAP_ROOT).as_posix(),
                "automated_status": qa.get("automated_status"),
                "human_review_status": qa.get("human_review_status"),
                "counts": qa.get("counts"),
            },
        ),
        _check(
            "claim_evidence_coverage",
            "Every verified claim has at least one exact evidence link",
            verified_claims == 51 and claim_evidence["claim_count"] == verified_claims,
            {
                "verified_claims": verified_claims,
                "claims_with_evidence": claim_evidence["claim_count"],
                "evidence_links": claim_evidence["link_count"],
            },
        ),
        _check(
            "historical_outcome_corpus",
            "All 80 APRA 2021 product outcomes match the approved corpus and evidence totals",
            outcome_counts == expected_outcomes,
            {"actual": outcome_counts, "expected": expected_outcomes},
        ),
        _check(
            "pui_uniqueness",
            "No APRA Product Unique Identifier resolves to multiple canonical entities",
            not pui_collisions,
            {"collisions": [dict(row) for row in pui_collisions]},
        ),
        _check(
            "historical_identity_approval",
            "The 80 result-to-PUI decisions and their applications are approved and receipted",
            decision.get("status") == "approved"
            and len(decision.get("decisions", [])) == 80
            and all(receipt.get("status") == "applied" for receipt in receipts),
            {
                "decision_status": decision.get("status"),
                "decision_count": len(decision.get("decisions", [])),
                "receipt_statuses": [receipt.get("status") for receipt in receipts],
            },
        ),
    ]
    failed = [item for item in checks if item["status"] == "fail"]
    status = "fail" if failed else "pass_with_documented_validation_exception"
    return normalize_json_value(
        {
            "schema_version": "0.1.0",
            "audit": "phase_2_exit",
            "audit_date": audit_date,
            "generated_at": generated_at,
            "status": status,
            "checks": checks,
            "counts": {
                "checks": len(checks),
                "passed": len(checks) - len(failed),
                "failed": len(failed),
            },
            "exit_decision": (
                "Phase 2 implementation gates pass. The project may proceed while retaining "
                "the explicit independent-coding validation exception and without claiming "
                "inter-coder agreement."
                if not failed
                else "Phase 2 remains open until the failed checks are resolved."
            ),
            "operational_boundary": (
                "This audit does not authorize MCP registration, process startup, remote "
                "deployment, or a live application connection."
            ),
        }
    )


def write_phase2_exit_audit(
    report: dict[str, Any],
    *,
    output_dir: Path,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    basename = f"phase-2-exit-audit.{report['audit_date']}"
    json_path = output_dir / f"{basename}.json"
    markdown_path = output_dir / f"{basename}.md"
    json_path.write_text(canonical_json(report) + "\n", encoding="utf-8")
    lines = [
        "# Phase 2 exit audit",
        "",
        f"**Audit date:** {report['audit_date']}  ",
        f"**Status:** `{report['status']}`  ",
        f"**Checks:** {report['counts']['passed']} passed; {report['counts']['failed']} failed",
        "",
        "## Exit decision",
        "",
        report["exit_decision"],
        "",
        "## Checks",
        "",
        "| Check | Status | Evidence summary |",
        "| --- | --- | --- |",
    ]
    for item in report["checks"]:
        evidence = json.dumps(item["evidence"], ensure_ascii=False, sort_keys=True)
        lines.append(
            f"| `{item['check_id']}` — {item['title']} | **{item['status']}** | "
            f"{evidence.replace('|', '–')} |"
        )
    lines.extend(
        [
            "",
            "## Retained exception",
            "",
            "The blank independent-coding response remains a declared limitation. This audit does not claim inter-coder agreement and does not erase the governed exception attached to ontology 0.3.0.",
            "",
            "## Deployment boundary",
            "",
            report["operational_boundary"],
            "",
        ]
    )
    markdown_path.write_text("\n".join(lines), encoding="utf-8")
    return {"json_path": json_path, "markdown_path": markdown_path}
