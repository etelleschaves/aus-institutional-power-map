"""Build and validate the APRA MySuper RSE pilot selection manifest."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from .ids import normalize_name


APRA_REGISTER_PAGE_URL = "https://www.apra.gov.au/registers/list-superannuation-institutions"
APRA_WORKBOOK_URL = (
    "https://www.apra.gov.au/system/files/2026-09/"
    "List%20of%20RSES%20and%20RSE%20Licensees%20and%20MySuper%20Authorised%20products%20"
    "7%20September%202026.xlsx"
)
SCOPE_VERSION = "0.1.0"

REQUIRED_COLUMNS = {
    "List of RSE": {
        "Fund ABN",
        "Registration Number",
        "Fund Name",
        "Fund Type",
        "Fund Status",
        "Trustee ABN",
        "Trustee Name",
        "Licence Number",
        "Class of Licence",
    },
    "List of Licensee": {
        "Trustee ABN",
        "Licence Number",
        "Trustee Name",
        "Class of Licence",
    },
    "MySuper Products": {
        "Trustee Name",
        "Trustee ABN",
        "Fund Name",
        "Fund ABN",
        "Registration Number",
        "Fund Type",
        "Current MySuper Product Name",
        "Product Unique Identifier",
        "MySuper Product Type",
    },
}


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _read_rows(workbook: Any, sheet_name: str) -> list[dict[str, str]]:
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"APRA workbook is missing worksheet {sheet_name!r}")
    iterator = workbook[sheet_name].iter_rows(values_only=True)
    try:
        headers = [_text(value) for value in next(iterator)]
    except StopIteration as exc:
        raise ValueError(f"APRA worksheet {sheet_name!r} is empty") from exc
    missing = sorted(REQUIRED_COLUMNS[sheet_name] - set(headers))
    if missing:
        raise ValueError(f"APRA worksheet {sheet_name!r} is missing columns: {', '.join(missing)}")
    return [
        {header: _text(value) for header, value in zip(headers, row)}
        for row in iterator
        if any(value is not None for value in row)
    ]


def _duplicate_groups(rows: Iterable[dict[str, str]], key: str, *, normalize: bool = False) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        value = row[key]
        group_key = normalize_name(value) if normalize else value
        if group_key:
            groups[group_key].append(row["Registration Number"])
    return [
        {"value": value, "registrations": sorted(registrations)}
        for value, registrations in sorted(groups.items())
        if len(registrations) > 1
    ]


def build_scope_from_rows(
    *,
    rse_rows: list[dict[str, str]],
    licensee_rows: list[dict[str, str]],
    product_rows: list[dict[str, str]],
    extract_date: str,
    workbook_sha256: str,
    page_url: str = APRA_REGISTER_PAGE_URL,
    workbook_url: str = APRA_WORKBOOK_URL,
) -> dict[str, Any]:
    """Return a deterministic selection manifest from validated workbook rows."""
    if not product_rows:
        raise ValueError("APRA MySuper Products worksheet contains no records")

    rse_by_registration: dict[str, dict[str, str]] = {}
    duplicate_rse_registrations: list[str] = []
    for row in rse_rows:
        registration = row["Registration Number"]
        if not registration:
            raise ValueError("APRA List of RSE contains a row without a registration number")
        if registration in rse_by_registration:
            duplicate_rse_registrations.append(registration)
        rse_by_registration[registration] = row
    if duplicate_rse_registrations:
        raise ValueError(
            "APRA List of RSE contains duplicate registration numbers: "
            + ", ".join(sorted(set(duplicate_rse_registrations)))
        )

    registrations = sorted({row["Registration Number"] for row in product_rows})
    if "" in registrations:
        raise ValueError("APRA MySuper Products contains a row without an RSE registration number")
    missing_rses = sorted(set(registrations) - set(rse_by_registration))
    if missing_rses:
        raise ValueError(
            "MySuper product registrations absent from List of RSE: " + ", ".join(missing_rses)
        )

    selected_rows = [rse_by_registration[registration] for registration in registrations]
    selected_trustee_abns = sorted({row["Trustee ABN"] for row in selected_rows if row["Trustee ABN"]})
    licensee_abns = {row["Trustee ABN"] for row in licensee_rows if row["Trustee ABN"]}
    missing_licensees = sorted(set(selected_trustee_abns) - licensee_abns)

    product_identifier_counts = Counter(row["Product Unique Identifier"] for row in product_rows)
    duplicate_product_identifiers = sorted(
        identifier
        for identifier, count in product_identifier_counts.items()
        if identifier and count > 1
    )
    products_per_registration = Counter(row["Registration Number"] for row in product_rows)

    return {
        "scope_version": SCOPE_VERSION,
        "scope_id": f"apra-mysuper-rses-{extract_date}",
        "title": f"APRA current MySuper RSE pilot scope at {extract_date}",
        "scope_rule": "Select each RSE whose registration number appears in the MySuper Products worksheet.",
        "source": {
            "publisher": "Australian Prudential Regulation Authority",
            "register_page_url": page_url,
            "workbook_url": workbook_url,
            "workbook_sha256": workbook_sha256,
            "extract_date": extract_date,
            "worksheets": {
                "List of RSE": f"A1:N{len(rse_rows) + 1}",
                "List of Licensee": f"A1:E{len(licensee_rows) + 1}",
                "MySuper Products": f"A1:K{len(product_rows) + 1}",
            },
        },
        "coverage": {
            "all_rses": len(rse_rows),
            "all_licensees": len(licensee_rows),
            "all_mysuper_products": len(product_rows),
            "selected_rses": len(registrations),
            "selected_trustees": len(selected_trustee_abns),
            "excluded_rses": len(rse_rows) - len(registrations),
        },
        "selection": {
            "rse_registrations": registrations,
            "product_type_counts": dict(
                sorted(Counter(row["MySuper Product Type"] for row in product_rows).items())
            ),
            "fund_type_counts": dict(
                sorted(Counter(row["Fund Type"] for row in selected_rows).items())
            ),
            "fund_status_counts": dict(
                sorted(Counter(row["Fund Status"] for row in selected_rows).items())
            ),
            "multi_product_rses": [
                {
                    "registration": registration,
                    "fund_name": rse_by_registration[registration]["Fund Name"],
                    "product_count": count,
                }
                for registration, count in sorted(products_per_registration.items())
                if count > 1
            ],
        },
        "quality_checks": {
            "all_product_registrations_match_rse_list": not missing_rses,
            "all_selected_trustees_match_licensee_list": not missing_licensees,
            "missing_licensee_abns": missing_licensees,
            "duplicate_product_identifiers": duplicate_product_identifiers,
            "duplicate_selected_fund_abns": _duplicate_groups(selected_rows, "Fund ABN"),
            "duplicate_selected_normalized_fund_names": _duplicate_groups(
                selected_rows, "Fund Name", normalize=True
            ),
        },
        "data_minimisation": {
            "retained_fields": [
                "selected RSE registration numbers",
                "aggregate RSE, licensee, trustee and product counts",
                "aggregate fund, status and MySuper product types",
                "fund names and product counts only for multi-product RSE diagnostics",
            ],
            "excluded_fields": [
                "register addresses",
                "postal addresses",
                "contact persons",
                "telephone numbers",
                "facsimile numbers",
                "employer names and ABNs",
                "row-level MySuper product names and identifiers",
            ],
            "note": "The scope manifest stores registrations and aggregate checks, not contact, address, employer or row-level product data.",
        },
    }


def extract_mysuper_scope(
    source_path: Path,
    *,
    extract_date: str,
    page_url: str = APRA_REGISTER_PAGE_URL,
    workbook_url: str = APRA_WORKBOOK_URL,
) -> dict[str, Any]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - configuration failure
        raise RuntimeError(
            "APRA scope extraction requires `pip install -e '.[apra]'`"
        ) from exc

    payload = source_path.read_bytes()
    workbook = load_workbook(source_path, read_only=True, data_only=True)
    try:
        return build_scope_from_rows(
            rse_rows=_read_rows(workbook, "List of RSE"),
            licensee_rows=_read_rows(workbook, "List of Licensee"),
            product_rows=_read_rows(workbook, "MySuper Products"),
            extract_date=extract_date,
            workbook_sha256=hashlib.sha256(payload).hexdigest(),
            page_url=page_url,
            workbook_url=workbook_url,
        )
    finally:
        workbook.close()


def registrations_from_scope(scope: dict[str, Any]) -> set[str]:
    try:
        values = scope["selection"]["rse_registrations"]
        scope_id = scope["scope_id"]
    except (KeyError, TypeError) as exc:
        raise ValueError("Invalid APRA scope manifest") from exc
    registrations = {_text(value) for value in values}
    if not scope_id or not registrations or "" in registrations:
        raise ValueError("APRA scope manifest has an empty scope ID or registration")
    if len(registrations) != len(values):
        raise ValueError("APRA scope manifest contains duplicate registrations")
    return registrations
