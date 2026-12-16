"""Approved APRA 2021 result-to-product identities and product-level events."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from .adapters.base import AdapterError, AdapterResult, CandidateRecord
from .apra_2021_crosswalk import _historical_rows, _current_rows, _unique_product_rows
from .db import normalize_json_value
from .ids import derived_event_id, entity_id_from_external


DECISION_SET_ID = "apra-2021-performance-result-product-identities"
PRODUCT_ADAPTER_NAME = "apra_mysuper_tested_products_2021"
PRODUCT_SCOPE_ID = PRODUCT_ADAPTER_NAME
RESULT_ADAPTER_NAME = "apra_product_performance_results_2021"
RESULT_SCOPE_ID = "apra-mysuper-performance-results-2021"
RESULT_DATE = "2021-08-31"


def build_apra_2021_identity_decisions(
    continuity_payload: bytes,
    *,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    """Convert the reviewed continuity report into a drift-locked decision manifest."""
    if approved and (not reviewer or not authorization_note):
        raise ValueError("An approved decision manifest requires reviewer and authorization note")
    report = json.loads(continuity_payload)
    controls = report.get("controls", {})
    expected_controls = {
        "historical_products": 80,
        "historical_pass": 67,
        "historical_fail": 13,
        "exact_name_identifier_candidates": 74,
        "unique_typed_fund_candidates": 6,
        "identifier_candidates_requiring_review": 80,
        "unresolved": 0,
        "canonical_links_created": 0,
    }
    for key, expected in expected_controls.items():
        if controls.get(key) != expected:
            raise ValueError(
                f"Continuity control {key!r} changed: expected {expected}, found {controls.get(key)!r}"
            )

    decisions: list[dict[str, Any]] = []
    for product in sorted(report.get("products", []), key=lambda item: item["historical_source_row"]):
        registered = product.get("contemporaneous_product")
        if not registered or not registered.get("product_unique_identifier"):
            raise ValueError(
                f"Historical row {product.get('historical_source_row')} has no PUI candidate"
            )
        if product.get("identity_status") not in {
            "exact_name_identifier_candidate_requires_review",
            "identifier_candidate_requires_review",
        }:
            raise ValueError(
                f"Historical row {product['historical_source_row']} has unexpected identity status"
            )
        method = product["match_method"]
        if method not in {
            "exact_fund_and_product_name",
            "unique_product_type_within_exact_fund",
        }:
            raise ValueError(
                f"Historical row {product['historical_source_row']} has unexpected match method"
            )
        pui = registered["product_unique_identifier"]
        decisions.append(
            {
                "action": "accept_mapping" if approved else "proposed_mapping",
                "historical_source_row": product["historical_source_row"],
                "historical_rse_licensee": product["historical_rse_licensee"],
                "historical_rse": product["historical_rse"],
                "result_product_name": product["historical_product_name"],
                "register_trustee_name": registered["trustee_name"],
                "register_fund_name": registered["fund_name"],
                "register_product_name": registered["product_name"],
                "historical_product_type": product["historical_product_type"],
                "register_product_type": registered["product_type"],
                "historical_result": product["historical_result"],
                "product_unique_identifier": pui,
                "rse_registration": registered["rse_registration"],
                "historical_register_source_rows": registered["source_rows"],
                "match_method": method,
                "mapping_confidence": (
                    "high" if method == "exact_fund_and_product_name" else "medium"
                ),
                "target_entity_id": entity_id_from_external(
                    "apra_product_unique_identifier", pui
                ),
                "event_id": derived_event_id(
                    RESULT_ADAPTER_NAME, f"{RESULT_DATE}:{pui}"
                ),
                "rationale": (
                    "Accept the unique exact fund-and-product-name mapping to the "
                    "contemporaneous APRA PUI."
                    if method == "exact_fund_and_product_name"
                    else "Accept the unique same-fund, same-APRA-product-type mapping "
                    "after explicit review of the differing published labels."
                ),
            }
        )

    if len(decisions) != 80:
        raise ValueError(f"Expected 80 mapping decisions, found {len(decisions)}")
    counts = Counter(item["match_method"] for item in decisions)
    result_counts = Counter(
        "Pass" if item["historical_result"].startswith("Pass") else "Fail"
        for item in decisions
    )
    return normalize_json_value(
        {
            "decision_manifest_version": "0.1.0",
            "decision_set_id": DECISION_SET_ID,
            "generated_at": generated_at,
            "status": "approved" if approved else "draft",
            "approval": {
                "reviewer": reviewer,
                "approved_at": generated_at if approved else None,
                "authorization_note": authorization_note,
            },
            "source_controls": {
                "continuity_report_sha256": hashlib.sha256(continuity_payload).hexdigest(),
                "historical_results_sha256": report["historical_results_source"]["sha256"],
                "historical_register_sha256": report["contemporaneous_register_source"]["sha256"],
                "current_register_sha256": report["current_register_source"]["sha256"],
            },
            "decision_counts": {
                "total": len(decisions),
                "accepted": len(decisions) if approved else 0,
                "exact_name": counts["exact_fund_and_product_name"],
                "label_variant": counts["unique_product_type_within_exact_fund"],
                "pass": result_counts["Pass"],
                "fail": result_counts["Fail"],
            },
            "semantics": {
                "approval_scope": (
                    "Identity of each 2021 result row with the listed Product Unique Identifier."
                ),
                "does_not_establish": [
                    "product closure",
                    "product merger",
                    "product transfer",
                    "product successor",
                    "historical RSE-to-product offering dates beyond the source snapshot",
                ],
            },
            "decisions": decisions,
        }
    )


def validate_apra_2021_identity_decisions(
    manifest: dict[str, Any],
    *,
    require_approved: bool = True,
) -> dict[str, Any]:
    if manifest.get("decision_manifest_version") != "0.1.0":
        raise ValueError("Unsupported APRA 2021 decision-manifest version")
    if manifest.get("decision_set_id") != DECISION_SET_ID:
        raise ValueError("Unexpected APRA 2021 decision-set ID")
    if require_approved and manifest.get("status") != "approved":
        raise ValueError("APRA 2021 identity decisions are not approved")
    approval = manifest.get("approval", {})
    if require_approved and not all(
        approval.get(key) for key in ("reviewer", "approved_at", "authorization_note")
    ):
        raise ValueError("Approved APRA 2021 identity decisions lack approval metadata")

    decisions = manifest.get("decisions", [])
    if len(decisions) != 80:
        raise ValueError(f"Expected 80 APRA 2021 identity decisions, found {len(decisions)}")
    rows: set[int] = set()
    identifiers: set[str] = set()
    events: set[str] = set()
    methods: Counter[str] = Counter()
    results: Counter[str] = Counter()
    for decision in decisions:
        expected_action = "accept_mapping" if require_approved else decision.get("action")
        if decision.get("action") != expected_action:
            raise ValueError("APRA 2021 decision contains an unapproved action")
        row = decision.get("historical_source_row")
        pui = decision.get("product_unique_identifier")
        event_id = decision.get("event_id")
        if not isinstance(row, int) or not pui or not event_id:
            raise ValueError("APRA 2021 decision is missing row, PUI or event ID")
        if row in rows or pui in identifiers or event_id in events:
            raise ValueError("APRA 2021 decisions contain duplicate rows, PUIs or events")
        rows.add(row)
        identifiers.add(pui)
        events.add(event_id)
        expected_entity = entity_id_from_external("apra_product_unique_identifier", pui)
        expected_event = derived_event_id(RESULT_ADAPTER_NAME, f"{RESULT_DATE}:{pui}")
        if decision.get("target_entity_id") != expected_entity:
            raise ValueError(f"APRA 2021 decision row {row} has a changed entity target")
        if event_id != expected_event:
            raise ValueError(f"APRA 2021 decision row {row} has a changed event target")
        method = decision.get("match_method")
        methods[method] += 1
        result = decision.get("historical_result", "")
        results["Pass" if result.startswith("Pass") else "Fail"] += 1
        if not decision.get("rationale"):
            raise ValueError(f"APRA 2021 decision row {row} has no rationale")

    expected_counts = {
        "total": 80,
        "accepted": 80 if require_approved else manifest.get("decision_counts", {}).get("accepted"),
        "exact_name": 74,
        "label_variant": 6,
        "pass": 67,
        "fail": 13,
    }
    for key, expected in expected_counts.items():
        if manifest.get("decision_counts", {}).get(key) != expected:
            raise ValueError(f"APRA 2021 decision count {key!r} changed")
    if methods != {
        "exact_fund_and_product_name": 74,
        "unique_product_type_within_exact_fund": 6,
    }:
        raise ValueError("APRA 2021 decision match-method distribution changed")
    if results != {"Pass": 67, "Fail": 13}:
        raise ValueError("APRA 2021 decision outcome distribution changed")
    return normalize_json_value(manifest)


def write_apra_2021_identity_decisions(
    continuity_path: Path,
    output_path: Path,
    *,
    generated_at: str,
    approved: bool = False,
    reviewer: str | None = None,
    authorization_note: str | None = None,
) -> dict[str, Any]:
    manifest = build_apra_2021_identity_decisions(
        continuity_path.read_bytes(),
        generated_at=generated_at,
        approved=approved,
        reviewer=reviewer,
        authorization_note=authorization_note,
    )
    validate_apra_2021_identity_decisions(manifest, require_approved=approved)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def load_apra_2021_identity_decisions(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return validate_apra_2021_identity_decisions(manifest)


class ApraTestedProducts2021Adapter:
    name = PRODUCT_ADAPTER_NAME
    version = "0.1.0"
    scope_id = PRODUCT_SCOPE_ID
    catalog_source_id = "src-apra-mysuper-register-2021"
    canonical_url = (
        "https://www.apra.gov.au/sites/default/files/2021-08/"
        "List%20of%20RSES%20and%20RSE%20Licensees%20and%20MySuper%20"
        "Authorised%20products%20and%20ERFs%2030%20August%202021.xlsx"
    )

    def __init__(self, decisions: dict[str, Any]):
        self.decisions = validate_apra_2021_identity_decisions(decisions)

    @staticmethod
    def build_result_from_rows(
        register_rows: list[dict[str, Any]],
        decisions: list[dict[str, Any]],
    ) -> AdapterResult:
        unique_rows = {
            row["Product Unique Identifier"]: row for row in _unique_product_rows(register_rows)
        }
        records: list[CandidateRecord] = []
        type_counts: Counter[str] = Counter()
        for decision in sorted(decisions, key=lambda item: item["product_unique_identifier"]):
            pui = decision["product_unique_identifier"]
            row = unique_rows.get(pui)
            if not row:
                raise AdapterError(f"Approved PUI {pui} is absent from the 2021 register")
            expected = {
                "Current MySuper Product Name": decision["register_product_name"],
                "Fund Name": decision["register_fund_name"],
                "Registration Number": decision["rse_registration"],
                "MySuper Product Type": decision["register_product_type"],
            }
            changed = [key for key, value in expected.items() if row.get(key) != value]
            if changed or row.get("source_rows") != decision["historical_register_source_rows"]:
                raise AdapterError(
                    f"Approved PUI {pui} no longer matches the historical register: "
                    + ", ".join(changed or ["source rows"])
                )
            type_counts[row["MySuper Product Type"]] += 1
            extracted = " | ".join(
                [
                    row["Trustee Name"],
                    row["Fund Name"],
                    row["Registration Number"],
                    row["Current MySuper Product Name"],
                    pui,
                    row["MySuper Product Type"],
                ]
            )
            records.append(
                CandidateRecord(
                    source_external_key=f"tested-product:{pui}",
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "product",
                        "entity_subtypes": ["mysuper_product"],
                        "canonical_name": row["Current MySuper Product Name"],
                        "aliases": [],
                        "external_ids": [
                            {
                                "system": "apra_product_unique_identifier",
                                "value": pui,
                                "valid_from": None,
                                "valid_to": None,
                            }
                        ],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "tags": ["CAP"],
                        "status": "historical",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {
                            "as_of": "2021-08-30",
                            "fund_name": row["Fund Name"],
                            "fund_type": row["Fund Type"],
                            "mysuper_product_type": row["MySuper Product Type"],
                            "rse_registration": row["Registration Number"],
                            "result_identity_decision_set": DECISION_SET_ID,
                        },
                        "source_anchors": [
                            {
                                "anchor_type": "row",
                                "locator": f"MySuper Products!A{source_row}:I{source_row}",
                                "paraphrase": (
                                    f"APRA lists {row['Current MySuper Product Name']} under "
                                    f"PUI {pui} at 30 August 2021."
                                ),
                                "extracted_text": extracted,
                            }
                            for source_row in row["source_rows"]
                        ],
                    },
                )
            )
        return AdapterResult(
            source_metadata={
                "scope_id": PRODUCT_SCOPE_ID,
                "as_of": "2021-08-30",
                "product_count": len(records),
                "record_count": len(records),
                "product_type_counts": dict(sorted(type_counts.items())),
                "decision_set_id": DECISION_SET_ID,
            },
            records=records,
        )

    def parse(self, payload: bytes) -> AdapterResult:
        digest = hashlib.sha256(payload).hexdigest()
        expected = self.decisions["source_controls"]["historical_register_sha256"]
        if digest != expected:
            raise AdapterError("Historical APRA register hash does not match the approved decisions")
        return self.build_result_from_rows(_current_rows(payload), self.decisions["decisions"])


class ApraProductResults2021Adapter:
    name = RESULT_ADAPTER_NAME
    version = "0.1.0"
    scope_id = RESULT_SCOPE_ID
    catalog_source_id = "src-apra-yfys-results-2021"
    canonical_url = (
        "https://www.apra.gov.au/system/files/2021-09/"
        "MySuper%20Performance%20Test%20results.xlsx"
    )

    def __init__(self, decisions: dict[str, Any]):
        self.decisions = validate_apra_2021_identity_decisions(decisions)

    @staticmethod
    def build_result_from_rows(
        result_rows: list[dict[str, Any]],
        decisions: list[dict[str, Any]],
    ) -> AdapterResult:
        rows = {row["source_row"]: row for row in result_rows}
        records: list[CandidateRecord] = []
        outcome_counts: Counter[str] = Counter()
        for decision in sorted(decisions, key=lambda item: item["historical_source_row"]):
            source_row = decision["historical_source_row"]
            row = rows.get(source_row)
            if not row:
                raise AdapterError(f"Approved result row {source_row} is absent from the workbook")
            expected = {
                "RSE Licensee": decision["historical_rse_licensee"],
                "RSE": decision["historical_rse"],
                "MySuper product name": decision["result_product_name"],
                "MySuper product type": decision["historical_product_type"],
                "Pass/Fail Indicator": decision["historical_result"],
            }
            changed = [key for key, value in expected.items() if row.get(key) != value]
            if changed:
                raise AdapterError(
                    f"Approved result row {source_row} changed: " + ", ".join(changed)
                )
            published_result = row["Pass/Fail Indicator"]
            outcome = "pass" if published_result.startswith("Pass") else "fail"
            outcome_counts[outcome] += 1
            pui = decision["product_unique_identifier"]
            extracted = " | ".join(
                [
                    row["RSE Licensee"],
                    row["RSE"],
                    row["MySuper product name"],
                    row["MySuper product type"],
                    published_result,
                ]
            )
            records.append(
                CandidateRecord(
                    source_external_key=f"product-result:{RESULT_DATE}:{pui}",
                    proposed_record_type="event",
                    payload={
                        "event_id": decision["event_id"],
                        "event_type": "test_result",
                        "name": (
                            f"{decision['register_product_name']} — 2021 MySuper "
                            "performance-test result"
                        ),
                        "description": (
                            f"APRA reported {published_result} for "
                            f"{row['MySuper product name']}."
                        ),
                        "event_date": RESULT_DATE,
                        "event_end_date": None,
                        "date_precision": "day",
                        "decision_stage": "implementation",
                        "participant_external_ids": [
                            {
                                "system": "apra_product_unique_identifier",
                                "value": pui,
                                "role": "tested_product",
                            }
                        ],
                        "reform_external_ids": [
                            {
                                "system": "legislation_measure",
                                "value": "C2021A00046:Schedule2",
                            }
                        ],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "outcome_status": "completed",
                        "confidence": decision["mapping_confidence"],
                        "attributes": {
                            "result": outcome,
                            "published_result_indicator": published_result,
                            "pass_due_to_short_history": published_result == "Pass*",
                            "product_unique_identifier": pui,
                            "historical_result_source_row": source_row,
                            "historical_rse": row["RSE"],
                            "historical_product_name": row["MySuper product name"],
                            "historical_product_type": row["MySuper product type"],
                            "identity_match_method": decision["match_method"],
                            "identity_decision_set": DECISION_SET_ID,
                            "aggregate_event_id": (
                                "evt-apra-first-performance-test-results-2021-08-31"
                            ),
                        },
                        "source_anchor": {
                            "anchor_type": "row",
                            "locator": f"Performance test results!A{source_row}:G{source_row}",
                            "paraphrase": (
                                f"APRA reports {published_result} for "
                                f"{row['MySuper product name']}."
                            ),
                            "extracted_text": extracted,
                        },
                    },
                )
            )
        if outcome_counts != {"pass": 67, "fail": 13}:
            raise AdapterError("Product-result outcome controls changed")
        return AdapterResult(
            source_metadata={
                "scope_id": RESULT_SCOPE_ID,
                "published_at": RESULT_DATE,
                "event_count": len(records),
                "record_count": len(records),
                "pass_count": outcome_counts["pass"],
                "fail_count": outcome_counts["fail"],
                "decision_set_id": DECISION_SET_ID,
            },
            records=records,
        )

    def parse(self, payload: bytes) -> AdapterResult:
        digest = hashlib.sha256(payload).hexdigest()
        expected = self.decisions["source_controls"]["historical_results_sha256"]
        if digest != expected:
            raise AdapterError("Historical APRA results hash does not match the approved decisions")
        return self.build_result_from_rows(_historical_rows(payload), self.decisions["decisions"])
