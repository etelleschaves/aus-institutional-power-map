"""APRA RSE-licensee entities and trustee responsibility relationships."""

from __future__ import annotations

from collections import Counter
from io import BytesIO
from typing import Any

from .base import AdapterError, AdapterResult, CandidateRecord


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


class ApraGovernanceAdapter:
    name = "apra_rse_governance"
    version = "0.1.0"
    catalog_source_id = "src-apra-super-register"
    canonical_url = "https://www.apra.gov.au/registers/list-superannuation-institutions"

    @staticmethod
    def _read_rows(workbook: Any, sheet_name: str, required: set[str]) -> list[dict[str, str]]:
        if sheet_name not in workbook.sheetnames:
            raise AdapterError(f"APRA workbook is missing worksheet {sheet_name!r}")
        iterator = workbook[sheet_name].iter_rows(values_only=True)
        try:
            headers = [_text(value) for value in next(iterator)]
        except StopIteration as exc:
            raise AdapterError(f"APRA worksheet {sheet_name!r} is empty") from exc
        missing = sorted(required - set(headers))
        if missing:
            raise AdapterError(
                f"APRA worksheet {sheet_name!r} is missing columns: {', '.join(missing)}"
            )
        return [
            {header: _text(value) for header, value in zip(headers, row)}
            for row in iterator
            if any(value is not None for value in row)
        ]

    @staticmethod
    def build_result_from_rows(
        *,
        rse_rows: list[dict[str, str]],
        licensee_rows: list[dict[str, str]],
        registration_scope: set[str],
        selection_scope_id: str,
        extract_date: str,
    ) -> AdapterResult:
        rse_by_registration: dict[str, dict[str, str]] = {}
        for row in rse_rows:
            registration = row["Registration Number"]
            if not registration:
                raise AdapterError("APRA List of RSE row has no registration number")
            if registration in rse_by_registration:
                raise AdapterError(f"Duplicate APRA RSE registration {registration}")
            rse_by_registration[registration] = row
        missing_rses = sorted(registration_scope - set(rse_by_registration))
        if missing_rses:
            raise AdapterError(
                "APRA governance scope contains registrations absent from List of RSE: "
                + ", ".join(missing_rses)
            )

        licensee_by_abn: dict[str, dict[str, str]] = {}
        for row in licensee_rows:
            abn = row["Trustee ABN"]
            if not abn:
                raise AdapterError("APRA List of Licensee row has no trustee ABN")
            if abn in licensee_by_abn:
                raise AdapterError(f"Duplicate APRA licensee ABN {abn}")
            licensee_by_abn[abn] = row

        selected_rses = [rse_by_registration[value] for value in sorted(registration_scope)]
        selected_licensees: dict[str, dict[str, str]] = {}
        for rse in selected_rses:
            trustee_abn = rse["Trustee ABN"]
            licensee = licensee_by_abn.get(trustee_abn)
            if not licensee:
                raise AdapterError(
                    f"RSE {rse['Registration Number']} trustee ABN {trustee_abn} is absent from List of Licensee"
                )
            for key in ("Trustee Name", "Licence Number", "Class of Licence"):
                if rse[key] != licensee[key]:
                    raise AdapterError(
                        f"RSE {rse['Registration Number']} {key} does not match List of Licensee"
                    )
            selected_licensees[trustee_abn] = licensee

        rse_counts = Counter(row["Trustee ABN"] for row in selected_rses)
        records: list[CandidateRecord] = []
        for trustee_abn, licensee in sorted(
            selected_licensees.items(), key=lambda item: (item[1]["Licence Number"], item[0])
        ):
            licence_number = licensee["Licence Number"]
            records.append(
                CandidateRecord(
                    source_external_key=f"licensee:{licence_number}",
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "organisation",
                        "entity_subtypes": ["rse_licensee", "superannuation_trustee"],
                        "canonical_name": licensee["Trustee Name"],
                        "aliases": [],
                        "external_ids": [
                            {
                                "system": "apra_rse_licensee",
                                "value": licence_number,
                                "valid_from": None,
                                "valid_to": None,
                            },
                            {
                                "system": "abn",
                                "value": trustee_abn,
                                "valid_from": None,
                                "valid_to": None,
                            },
                        ],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "tags": ["REG", "CAP"],
                        "status": "current",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {
                            "licence_class": licensee["Class of Licence"],
                            "extract_date": extract_date,
                            "selected_rse_count": rse_counts[trustee_abn],
                        },
                        "source_locator": f"List of Licensee!Licence Number={licence_number}",
                    },
                )
            )

        for rse in selected_rses:
            records.append(
                CandidateRecord(
                    source_external_key=(
                        f"trustee:{rse['Licence Number']}:responsible-for:{rse['Registration Number']}"
                    ),
                    proposed_record_type="relationship",
                    payload={
                        "subject_external_ids": [
                            {"system": "apra_rse_licensee", "value": rse["Licence Number"]},
                            {"system": "abn", "value": rse["Trustee ABN"]},
                        ],
                        "predicate": "RESPONSIBLE_FOR",
                        "object_external_ids": [
                            {"system": "apra_rse_registration", "value": rse["Registration Number"]},
                            {"system": "abn", "value": rse["Fund ABN"]},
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
                            "role": "RSE trustee/licensee",
                            "licence_number": rse["Licence Number"],
                            "licence_class": rse["Class of Licence"],
                            "rse_registration": rse["Registration Number"],
                            "source_sheet": "List of RSE",
                        },
                        "basis_event_ids": [],
                        "notes": (
                            "APRA identifies the RSE licensee as trustee for this RSE. "
                            "This records formal responsibility, not outsourced operational administration."
                        ),
                        "source_locator": (
                            f"List of RSE!Registration Number={rse['Registration Number']}"
                        ),
                    },
                )
            )

        return AdapterResult(
            source_metadata={
                "extract_date": extract_date,
                "selection_scope_id": selection_scope_id,
                "selected_rse_count": len(selected_rses),
                "selected_licensee_count": len(selected_licensees),
                "relationship_count": len(selected_rses),
                "record_count": len(records),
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
    ) -> AdapterResult:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:  # pragma: no cover - configuration failure
            raise RuntimeError(
                "APRA governance extraction requires `pip install -e '.[apra]'`"
            ) from exc

        try:
            workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
        except Exception as exc:
            raise AdapterError(f"Cannot open APRA governance workbook: {exc}") from exc
        try:
            rse_rows = self._read_rows(
                workbook,
                "List of RSE",
                {
                    "Fund ABN",
                    "Registration Number",
                    "Fund Name",
                    "Trustee ABN",
                    "Trustee Name",
                    "Licence Number",
                    "Class of Licence",
                },
            )
            licensee_rows = self._read_rows(
                workbook,
                "List of Licensee",
                {"Trustee ABN", "Licence Number", "Trustee Name", "Class of Licence"},
            )
            return self.build_result_from_rows(
                rse_rows=rse_rows,
                licensee_rows=licensee_rows,
                registration_scope=registration_scope,
                selection_scope_id=selection_scope_id,
                extract_date=extract_date,
            )
        finally:
            workbook.close()
