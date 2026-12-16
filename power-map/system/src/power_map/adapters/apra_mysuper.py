"""APRA MySuper product entities and RSE-to-product offer relationships."""

from __future__ import annotations

from collections import Counter
from io import BytesIO
from typing import Any

from .base import AdapterError, AdapterResult, CandidateRecord


MYSUPER_COLUMNS = (
    "Trustee Name",
    "Trustee ABN",
    "Fund Name",
    "Fund ABN",
    "Registration Number",
    "Fund Type",
    "Current MySuper Product Name",
    "Product Unique Identifier",
    "MySuper Product Type",
)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


class ApraMySuperAdapter:
    name = "apra_mysuper_products"
    version = "0.1.0"
    catalog_source_id = "src-apra-super-register"
    canonical_url = "https://www.apra.gov.au/registers/list-superannuation-institutions"

    @staticmethod
    def _read_rows(workbook: Any) -> list[dict[str, str]]:
        sheet_name = "MySuper Products"
        if sheet_name not in workbook.sheetnames:
            raise AdapterError(f"APRA workbook is missing worksheet {sheet_name!r}")
        iterator = workbook[sheet_name].iter_rows(
            min_row=1,
            max_col=len(MYSUPER_COLUMNS),
            values_only=True,
        )
        try:
            headers = tuple(_text(value) for value in next(iterator))
        except StopIteration as exc:
            raise AdapterError(f"APRA worksheet {sheet_name!r} is empty") from exc
        if headers != MYSUPER_COLUMNS:
            raise AdapterError(
                "APRA MySuper worksheet columns A:I changed; expected "
                + ", ".join(MYSUPER_COLUMNS)
            )
        return [
            {header: _text(value) for header, value in zip(headers, row)}
            for row in iterator
            if any(value is not None for value in row)
        ]

    @staticmethod
    def build_result_from_rows(
        *,
        product_rows: list[dict[str, str]],
        registration_scope: set[str],
        selection_scope_id: str,
        extract_date: str,
        expected_product_count: int | None = None,
    ) -> AdapterResult:
        if expected_product_count is not None and len(product_rows) != expected_product_count:
            raise AdapterError(
                f"Expected {expected_product_count} APRA MySuper products, found {len(product_rows)}"
            )

        products_by_pui: dict[str, dict[str, str]] = {}
        registrations: set[str] = set()
        for row in product_rows:
            required_values = {
                "Current MySuper Product Name": row.get("Current MySuper Product Name", ""),
                "Product Unique Identifier": row.get("Product Unique Identifier", ""),
                "Registration Number": row.get("Registration Number", ""),
                "Fund ABN": row.get("Fund ABN", ""),
                "MySuper Product Type": row.get("MySuper Product Type", ""),
            }
            missing = sorted(key for key, value in required_values.items() if not value)
            if missing:
                raise AdapterError(
                    "APRA MySuper row is missing required values: " + ", ".join(missing)
                )
            pui = row["Product Unique Identifier"]
            if pui in products_by_pui:
                raise AdapterError(f"Duplicate APRA Product Unique Identifier {pui}")
            products_by_pui[pui] = row
            registrations.add(row["Registration Number"])

        missing_registrations = sorted(registration_scope - registrations)
        extra_registrations = sorted(registrations - registration_scope)
        if missing_registrations or extra_registrations:
            details = []
            if missing_registrations:
                details.append("missing " + ", ".join(missing_registrations))
            if extra_registrations:
                details.append("outside scope " + ", ".join(extra_registrations))
            raise AdapterError("APRA MySuper RSE scope mismatch: " + "; ".join(details))

        product_type_counts = Counter(
            row["MySuper Product Type"] for row in products_by_pui.values()
        )
        product_counts_by_rse = Counter(
            row["Registration Number"] for row in products_by_pui.values()
        )
        records: list[CandidateRecord] = []
        for pui, row in sorted(products_by_pui.items()):
            product_name = row["Current MySuper Product Name"]
            registration = row["Registration Number"]
            records.append(
                CandidateRecord(
                    source_external_key=f"product:{pui}",
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "product",
                        "entity_subtypes": ["mysuper_product"],
                        "canonical_name": product_name,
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
                        "status": "current",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {
                            "extract_date": extract_date,
                            "fund_type": row["Fund Type"],
                            "mysuper_product_type": row["MySuper Product Type"],
                            "rse_registration": registration,
                        },
                        "source_locator": (
                            f"MySuper Products!Product Unique Identifier={pui}"
                        ),
                    },
                )
            )
            records.append(
                CandidateRecord(
                    source_external_key=f"rse:{registration}:offers:{pui}",
                    proposed_record_type="relationship",
                    payload={
                        "subject_external_ids": [
                            {
                                "system": "apra_rse_registration",
                                "value": registration,
                            },
                            {"system": "abn", "value": row["Fund ABN"]},
                        ],
                        "predicate": "OFFERS",
                        "object_external_ids": [
                            {
                                "system": "apra_product_unique_identifier",
                                "value": pui,
                            }
                        ],
                        "valid_from": None,
                        "valid_to": None,
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "reform_id": None,
                        "assertion_type": "declared",
                        "confidence": "high",
                        "resistance_channels": ["REGULATORY", "CAPITAL"],
                        "decision_stages": [],
                        "qualifiers": {
                            "as_of": extract_date,
                            "product_name": product_name,
                            "mysuper_product_type": row["MySuper Product Type"],
                            "rse_registration": registration,
                            "source_sheet": "MySuper Products",
                        },
                        "basis_event_ids": [],
                        "notes": (
                            "APRA lists this current MySuper product under the RSE at the "
                            "extract date. The source does not establish the authorisation "
                            "commencement date."
                        ),
                        "source_locator": (
                            f"MySuper Products!Product Unique Identifier={pui}"
                        ),
                    },
                )
            )

        distribution = Counter(product_counts_by_rse.values())
        return AdapterResult(
            source_metadata={
                "extract_date": extract_date,
                "selection_scope_id": selection_scope_id,
                "product_count": len(products_by_pui),
                "selected_rse_count": len(registrations),
                "relationship_count": len(products_by_pui),
                "record_count": len(records),
                "product_type_counts": dict(sorted(product_type_counts.items())),
                "products_per_rse_distribution": {
                    str(count): rse_count for count, rse_count in sorted(distribution.items())
                },
            },
            records=records,
        )

    def parse(
        self,
        payload: bytes,
        *,
        registration_scope: set[str],
        selection_scope_id: str,
        extract_date: str,
        expected_product_count: int | None = None,
    ) -> AdapterResult:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:  # pragma: no cover - configuration failure
            raise RuntimeError(
                "APRA MySuper extraction requires `pip install -e '.[apra]'`"
            ) from exc

        try:
            workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
        except Exception as exc:
            raise AdapterError(f"Cannot open APRA MySuper workbook: {exc}") from exc
        try:
            return self.build_result_from_rows(
                product_rows=self._read_rows(workbook),
                registration_scope=registration_scope,
                selection_scope_id=selection_scope_id,
                extract_date=extract_date,
                expected_product_count=expected_product_count,
            )
        finally:
            workbook.close()

