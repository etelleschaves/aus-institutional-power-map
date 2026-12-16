"""APRA 2021 result-to-product identity and continuity review artifacts."""

from __future__ import annotations

import hashlib
import json
import unicodedata
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
from typing import Any

from .db import normalize_json_value


APRA_2021_MYSUPER_REGISTER_URL = (
    "https://www.apra.gov.au/sites/default/files/2021-08/"
    "List%20of%20RSES%20and%20RSE%20Licensees%20and%20MySuper%20"
    "Authorised%20products%20and%20ERFs%2030%20August%202021.xlsx"
)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def normal_name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def _workbook(payload: bytes):
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - configuration failure
        raise RuntimeError("APRA crosswalk extraction requires `pip install -e '.[apra]'`") from exc
    return load_workbook(BytesIO(payload), read_only=True, data_only=True)


def _historical_rows(payload: bytes) -> list[dict[str, Any]]:
    workbook = _workbook(payload)
    try:
        sheet = workbook["Performance test results"]
        headers = [_text(value) for value in next(sheet.iter_rows(min_row=3, max_row=3, max_col=7, values_only=True))]
        rows: list[dict[str, Any]] = []
        for row_number, values in enumerate(
            sheet.iter_rows(min_row=5, max_col=7, values_only=True), start=5
        ):
            row = {key: _text(value) for key, value in zip(headers, values)}
            if row.get("Pass/Fail Indicator") not in {"Pass", "Pass*", "Fail"}:
                continue
            rows.append({**row, "source_row": row_number})
        return rows
    finally:
        workbook.close()


def _current_rows(payload: bytes) -> list[dict[str, Any]]:
    workbook = _workbook(payload)
    try:
        sheet = workbook["MySuper Products"]
        headers = [_text(value) for value in next(sheet.iter_rows(min_row=1, max_row=1, max_col=9, values_only=True))]
        rows: list[dict[str, Any]] = []
        for row_number, values in enumerate(
            sheet.iter_rows(min_row=2, max_col=9, values_only=True), start=2
        ):
            row = {key: _text(value) for key, value in zip(headers, values)}
            if not row.get("Product Unique Identifier"):
                continue
            rows.append({**row, "source_row": row_number})
        return rows
    finally:
        workbook.close()


def apra_mysuper_register_metadata(payload: bytes) -> dict[str, Any]:
    """Return bounded controls for an APRA MySuper register workbook."""
    rows = _current_rows(payload)
    identifiers = {row["Product Unique Identifier"] for row in rows}
    registrations = {row["Registration Number"] for row in rows}
    duplicate_rows = len(rows) - len(identifiers)
    return normalize_json_value(
        {
            "worksheet": "MySuper Products",
            "row_count": len(rows),
            "unique_product_identifier_count": len(identifiers),
            "rse_registration_count": len(registrations),
            "duplicate_identifier_rows": duplicate_rows,
            "durable_product_identifier": "Product Unique Identifier",
        }
    )


def _unique_product_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Collapse employer repetitions while rejecting conflicting uses of one PUI."""
    by_identifier: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_identifier[row["Product Unique Identifier"]].append(row)

    identity_fields = (
        "Trustee Name",
        "Trustee ABN",
        "Fund Name",
        "Fund ABN",
        "Registration Number",
        "Fund Type",
        "Current MySuper Product Name",
        "MySuper Product Type",
    )
    unique: list[dict[str, Any]] = []
    for identifier, grouped in sorted(by_identifier.items()):
        signatures = {
            tuple(item.get(field, "") for field in identity_fields) for item in grouped
        }
        if len(signatures) != 1:
            raise ValueError(
                f"APRA Product Unique Identifier {identifier} has conflicting identity fields"
            )
        item = dict(grouped[0])
        item["source_rows"] = sorted(row["source_row"] for row in grouped)
        unique.append(item)
    return unique


def link_apra_2021_product_identifiers(
    historical_rows: list[dict[str, Any]],
    contemporaneous_register_rows: list[dict[str, Any]],
    current_register_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Resolve 2021 result rows to contemporaneous PUIs, then test current continuity."""
    contemporaneous = _unique_product_rows(contemporaneous_register_rows)
    current = _unique_product_rows(current_register_rows)

    by_exact_name: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    by_fund_type: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in contemporaneous:
        by_exact_name[
            (
                normal_name(row["Fund Name"]),
                normal_name(row["Current MySuper Product Name"]),
            )
        ].append(row)
        by_fund_type[
            (
                normal_name(row["Fund Name"]),
                normal_name(row["MySuper Product Type"]),
            )
        ].append(row)

    current_by_identifier = {
        row["Product Unique Identifier"]: row for row in current
    }
    linked: list[dict[str, Any]] = []
    for historical in historical_rows:
        exact = by_exact_name.get(
            (
                normal_name(historical["RSE"]),
                normal_name(historical["MySuper product name"]),
            ),
            [],
        )
        if len(exact) == 1:
            matches = exact
            match_method = "exact_fund_and_product_name"
            identity_status = "exact_name_identifier_candidate_requires_review"
            manual_review_required = True
        else:
            typed = by_fund_type.get(
                (
                    normal_name(historical["RSE"]),
                    normal_name(historical["MySuper product type"]),
                ),
                [],
            )
            matches = typed
            match_method = "unique_product_type_within_exact_fund"
            identity_status = (
                "identifier_candidate_requires_review"
                if len(typed) == 1
                else "unresolved"
            )
            manual_review_required = True

        registry = matches[0] if len(matches) == 1 else None
        identifier = registry["Product Unique Identifier"] if registry else None
        current_row = current_by_identifier.get(identifier) if identifier else None
        linked.append(
            {
                "historical_source_row": historical["source_row"],
                "historical_rse_licensee": historical["RSE Licensee"],
                "historical_rse": historical["RSE"],
                "historical_product_name": historical["MySuper product name"],
                "historical_product_type": historical["MySuper product type"],
                "historical_result": historical["Pass/Fail Indicator"],
                "identity_status": identity_status,
                "match_method": match_method,
                "match_count": len(matches),
                "manual_review_required": manual_review_required,
                "canonical_link_created": False,
                "contemporaneous_product": (
                    {
                        "source_rows": registry["source_rows"],
                        "trustee_name": registry["Trustee Name"],
                        "trustee_abn": registry["Trustee ABN"],
                        "fund_name": registry["Fund Name"],
                        "fund_abn": registry["Fund ABN"],
                        "rse_registration": registry["Registration Number"],
                        "product_name": registry["Current MySuper Product Name"],
                        "product_unique_identifier": identifier,
                        "product_type": registry["MySuper Product Type"],
                    }
                    if registry
                    else None
                ),
                "current_continuity": {
                    "status": (
                        "same_identifier_current"
                        if current_row
                        else "not_in_current_register"
                        if identifier
                        else "not_assessed"
                    ),
                    "current_source_row": current_row["source_row"] if current_row else None,
                    "current_product_name": (
                        current_row["Current MySuper Product Name"] if current_row else None
                    ),
                    "current_rse_registration": (
                        current_row["Registration Number"] if current_row else None
                    ),
                },
            }
        )
    return normalize_json_value(linked)


def build_apra_2021_identifier_continuity(
    historical_payload: bytes,
    contemporaneous_register_payload: bytes,
    current_register_payload: bytes,
    *,
    generated_at: str,
) -> dict[str, Any]:
    """Build the governed 2021 PUI-resolution and current-continuity report."""
    historical = _historical_rows(historical_payload)
    contemporaneous = _current_rows(contemporaneous_register_payload)
    current = _current_rows(current_register_payload)
    result_counts = Counter(
        "Pass" if row["Pass/Fail Indicator"].startswith("Pass") else "Fail"
        for row in historical
    )
    if len(historical) != 80 or result_counts != {"Pass": 67, "Fail": 13}:
        raise ValueError("Historical APRA workbook controls failed")

    links = link_apra_2021_product_identifiers(historical, contemporaneous, current)
    identity_counts = Counter(item["identity_status"] for item in links)
    continuity_counts = Counter(
        item["current_continuity"]["status"] for item in links
    )
    method_counts = Counter(item["match_method"] for item in links)
    return normalize_json_value(
        {
            "continuity_version": "0.1.0",
            "generated_at": generated_at,
            "purpose": (
                "Resolve APRA's August 2021 result rows to the Product Unique "
                "Identifiers in the immediately preceding official register, then "
                "assess current continuity by identifier rather than name."
            ),
            "historical_results_source": {
                "sha256": hashlib.sha256(historical_payload).hexdigest(),
                "worksheet": "Performance test results",
                "rows": len(historical),
                "published_at": "2021-08-31",
                "durable_product_identifiers": False,
            },
            "contemporaneous_register_source": {
                "sha256": hashlib.sha256(contemporaneous_register_payload).hexdigest(),
                "as_of": "2021-08-30",
                **apra_mysuper_register_metadata(contemporaneous_register_payload),
            },
            "current_register_source": {
                "sha256": hashlib.sha256(current_register_payload).hexdigest(),
                **apra_mysuper_register_metadata(current_register_payload),
            },
            "controls": {
                "historical_products": len(historical),
                "historical_pass": result_counts["Pass"],
                "historical_fail": result_counts["Fail"],
                "identifier_confirmed": 0,
                "identifier_candidates_requiring_review": identity_counts[
                    "exact_name_identifier_candidate_requires_review"
                ] + identity_counts[
                    "identifier_candidate_requires_review"
                ],
                "unresolved": identity_counts["unresolved"],
                "exact_name_identifier_candidates": method_counts[
                    "exact_fund_and_product_name"
                ],
                "unique_typed_fund_candidates": method_counts[
                    "unique_product_type_within_exact_fund"
                ],
                "same_identifier_current": continuity_counts["same_identifier_current"],
                "not_in_current_register": continuity_counts["not_in_current_register"],
                "canonical_links_created": 0,
            },
            "identity_policy": {
                "product_unique_identifier_is_authoritative": True,
                "exact_fund_and_product_name_join": (
                    "Held for review even when the contemporaneous register resolves "
                    "the pair to exactly one deduplicated Product Unique Identifier; "
                    "names are supporting evidence, not authoritative identifiers."
                ),
                "renamed_product_join": (
                    "Held for review when an exact fund has exactly one product of the "
                    "same APRA product type but the published product names differ."
                ),
                "current_absence_interpretation": (
                    "Not listed in the current register; this alone does not identify "
                    "the closure, transfer or successor event."
                ),
            },
            "products": links,
        }
    )


def write_apra_2021_identifier_continuity(
    historical_path: Path,
    contemporaneous_register_path: Path,
    current_register_path: Path,
    *,
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    report = build_apra_2021_identifier_continuity(
        historical_path.read_bytes(),
        contemporaneous_register_path.read_bytes(),
        current_register_path.read_bytes(),
        generated_at=generated_at,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "apra-2021-identifier-continuity.json"
    markdown_path = output_dir / "apra-2021-identifier-continuity.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    controls = report["controls"]
    lines = [
        "# APRA 2021 MySuper identifier continuity",
        "",
        f"Generated: {generated_at}",
        "",
        "The 30 August 2021 APRA register supplies the durable product identifier missing from the 31 August result workbook. The join is non-canonical until its review statuses are accepted.",
        "",
        "## Controls",
        "",
        f"- Historical results: {controls['historical_products']} ({controls['historical_pass']} pass; {controls['historical_fail']} fail)",
        f"- Exact fund-and-product-name identifier candidates requiring review: {controls['exact_name_identifier_candidates']}",
        f"- Unique same-fund, same-product-type candidates requiring review: {controls['unique_typed_fund_candidates']}",
        f"- Total identifier candidates requiring review: {controls['identifier_candidates_requiring_review']}",
        f"- Unresolved: {controls['unresolved']}",
        f"- Same identifier in the current register: {controls['same_identifier_current']}",
        f"- Not listed in the current register: {controls['not_in_current_register']}",
        "- Canonical links created: 0",
        "",
        "A current-register absence is not interpreted as a closure, merger, transfer or successor without separate event evidence.",
        "",
        "## Name variants requiring closer adjudication",
        "",
        "| Result row | 2021 fund | Result-workbook name | Register name | Product type | PUI | Result |",
        "|---:|---|---|---|---|---|---|",
    ]
    for item in report["products"]:
        if (
            item["match_method"] != "unique_product_type_within_exact_fund"
            or not item["contemporaneous_product"]
        ):
            continue
        registry = item["contemporaneous_product"]
        values = [
            str(item["historical_source_row"]),
            item["historical_rse"],
            item["historical_product_name"],
            registry["product_name"],
            item["historical_product_type"],
            registry["product_unique_identifier"],
            item["historical_result"],
        ]
        lines.append("| " + " | ".join(value.replace("|", "\\|") for value in values) + " |")

    lines.extend(
        [
            "",
            "## Full identifier mapping",
            "",
            "| Result row | 2021 fund | 2021 product | PUI | Identity status | Current status | Current name |",
            "|---:|---|---|---|---|---|---|",
        ]
    )
    for item in report["products"]:
        registry = item["contemporaneous_product"] or {}
        continuity = item["current_continuity"]
        values = [
            str(item["historical_source_row"]),
            item["historical_rse"],
            item["historical_product_name"],
            registry.get("product_unique_identifier") or "unresolved",
            item["identity_status"],
            continuity["status"],
            continuity.get("current_product_name") or "",
        ]
        lines.append("| " + " | ".join(value.replace("|", "\\|") for value in values) + " |")
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"report": report, "json_path": json_path, "markdown_path": markdown_path}


def build_apra_2021_product_crosswalk(
    historical_payload: bytes,
    current_payload: bytes,
    *,
    generated_at: str,
) -> dict[str, Any]:
    historical = _historical_rows(historical_payload)
    current = _current_rows(current_payload)
    result_counts = Counter(
        "Pass" if row["Pass/Fail Indicator"].startswith("Pass") else "Fail"
        for row in historical
    )
    if len(historical) != 80 or result_counts != {"Pass": 67, "Fail": 13}:
        raise ValueError("Historical APRA workbook controls failed")

    current_by_names: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in current:
        key = (
            normal_name(row["Fund Name"]),
            normal_name(row["Current MySuper Product Name"]),
        )
        current_by_names[key].append(row)

    candidates: list[dict[str, Any]] = []
    for row in historical:
        key = (normal_name(row["RSE"]), normal_name(row["MySuper product name"]))
        matches = current_by_names.get(key, [])
        candidate_status = (
            "hold_for_identity_review" if len(matches) == 1 else
            "ambiguous_name_match" if len(matches) > 1 else
            "no_exact_name_match"
        )
        candidates.append(
            {
                "historical_source_row": row["source_row"],
                "historical_rse_licensee": row["RSE Licensee"],
                "historical_rse": row["RSE"],
                "historical_product_name": row["MySuper product name"],
                "historical_result": row["Pass/Fail Indicator"],
                "match_method": "nfkc_casefolded_exact_rse_and_product_name",
                "match_count": len(matches),
                "status": candidate_status,
                "canonical_link_created": False,
                "current_candidates": [
                    {
                        "current_source_row": match["source_row"],
                        "trustee_name": match["Trustee Name"],
                        "fund_name": match["Fund Name"],
                        "fund_abn": match["Fund ABN"],
                        "rse_registration": match["Registration Number"],
                        "product_name": match["Current MySuper Product Name"],
                        "product_unique_identifier": match["Product Unique Identifier"],
                    }
                    for match in matches
                ],
            }
        )

    exact = [item for item in candidates if item["status"] == "hold_for_identity_review"]
    exact_results = Counter(
        "Pass" if item["historical_result"].startswith("Pass") else "Fail"
        for item in exact
    )
    return normalize_json_value(
        {
            "crosswalk_version": "0.1.0",
            "generated_at": generated_at,
            "purpose": "Generate review candidates only; never infer continuity or create canonical links from names.",
            "historical_source": {
                "sha256": hashlib.sha256(historical_payload).hexdigest(),
                "worksheet": "Performance test results",
                "rows": len(historical),
                "durable_product_identifiers": False,
            },
            "current_source": {
                "sha256": hashlib.sha256(current_payload).hexdigest(),
                "worksheet": "MySuper Products",
                "rows": len(current),
                "durable_product_identifier": "Product Unique Identifier",
            },
            "controls": {
                "historical_pass": result_counts["Pass"],
                "historical_fail": result_counts["Fail"],
                "exact_name_candidates": len(exact),
                "exact_name_candidate_pass": exact_results["Pass"],
                "exact_name_candidate_fail": exact_results["Fail"],
                "unmatched_or_ambiguous": len(candidates) - len(exact),
                "canonical_links_created": 0,
            },
            "identity_policy": {
                "name_pair_is_identifier": False,
                "automatic_linking_allowed": False,
                "required_follow_up": "Find a contemporaneous identifier-bearing APRA source or complete documented manual identity review.",
            },
            "candidates": candidates,
        }
    )


def write_apra_2021_product_crosswalk(
    historical_path: Path,
    current_path: Path,
    *,
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    report = build_apra_2021_product_crosswalk(
        historical_path.read_bytes(), current_path.read_bytes(), generated_at=generated_at
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "apra-2021-to-current-product-crosswalk.json"
    markdown_path = output_dir / "apra-2021-to-current-product-crosswalk.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    controls = report["controls"]
    lines = [
        "# APRA 2021-to-current MySuper product crosswalk",
        "",
        f"Generated: {generated_at}",
        "",
        "This is a review artifact, not a canonical identity mapping. The 2021 results workbook does not provide Product Unique Identifiers or RSE registration numbers, so an exact name pair is only a candidate.",
        "",
        "## Controls",
        "",
        f"- Historical products: {report['historical_source']['rows']}",
        f"- Exact name-pair candidates: {controls['exact_name_candidates']} ({controls['exact_name_candidate_pass']} pass; {controls['exact_name_candidate_fail']} fail)",
        f"- Unmatched or ambiguous: {controls['unmatched_or_ambiguous']}",
        "- Canonical links created: 0",
        "",
        "## Exact name-pair candidates held for review",
        "",
        "| 2021 row | 2021 RSE | 2021 product | Result | Current PUI | RSE registration |",
        "|---:|---|---|---|---|---|",
    ]
    for item in report["candidates"]:
        if item["status"] != "hold_for_identity_review":
            continue
        current = item["current_candidates"][0]
        values = [
            str(item["historical_source_row"]),
            item["historical_rse"],
            item["historical_product_name"],
            item["historical_result"],
            current["product_unique_identifier"],
            current["rse_registration"],
        ]
        lines.append("| " + " | ".join(value.replace("|", "\\|") for value in values) + " |")
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"report": report, "json_path": json_path, "markdown_path": markdown_path}
