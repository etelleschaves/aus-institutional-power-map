"""AusTender contract-notice workbook adapter for the MAS Panel pilot.

The adapter is deliberately strict about the report population and physical
schema.  It produces review candidates only; it does not create canonical
entities, events, or relationships.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any, Iterable

from ..ids import derived_event_id, normalize_name
from .base import AdapterError, AdapterResult, CandidateRecord


class AustenderContractNoticeAdapter:
    name = "austender_contract_notices"
    version = "0.1.0"
    catalog_source_id = "src-austender"
    scope_id = "commonwealth-mas-panel-contract-notices-fy2025-26"
    canonical_url = (
        "https://www.tenders.gov.au/Reports/CnSonShow?AgencyStatus=-1"
        "&DateType=Publish%20Date&DateStart=01-Jul-2025&DateEnd=30-Jun-2026"
        "&SonId=SON3751667"
    )
    sheet_name = "Contract Notice by Standing Off"
    title = "Contract Notice by Standing Offer"
    header_row = 11
    expected_headers = (
        "Agency",
        "SON ID",
        "SON Title",
        "SON Procurement Method",
        "CN ID",
        "Supplier Name",
        "Supplier ABN",
        "Description",
        "Category",
        "CN Procurement Method",
        "Agency Ref. ID",
        "Start Date",
        "End Date",
        "Value (AUD)",
        "Panel Arrangement",
        "Panel ID",
    )
    expected_criteria = {
        "Portfolio / Agency": "All Active and Retired Agencies",
        "Date Range": "1-Jul-2025 to 30-Jun-2026",
        "Date Type": "Publish Date",
        "Value Range (AUD)": "All",
        "Category": "All",
        "SON ID": "SON3751667",
    }

    @staticmethod
    def _text(value: Any) -> str:
        if value is None:
            return ""
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value).strip()

    @staticmethod
    def _date(value: Any, *, field: str, source_row: int) -> str:
        if isinstance(value, datetime):
            return value.date().isoformat()
        if isinstance(value, date):
            return value.isoformat()
        text = AustenderContractNoticeAdapter._text(value)
        for pattern in ("%Y-%m-%d", "%d-%b-%Y", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(text, pattern).date().isoformat()
            except ValueError:
                pass
        raise AdapterError(f"AusTender row {source_row} has invalid {field}: {text!r}")

    @staticmethod
    def _money(value: Any, *, source_row: int) -> str:
        if value is None or isinstance(value, bool):
            raise AdapterError(f"AusTender row {source_row} is missing Value (AUD)")
        if isinstance(value, float) and not math.isfinite(value):
            raise AdapterError(f"AusTender row {source_row} has non-finite Value (AUD)")
        try:
            amount = Decimal(str(value))
        except InvalidOperation as exc:
            raise AdapterError(
                f"AusTender row {source_row} has invalid Value (AUD): {value!r}"
            ) from exc
        if not amount.is_finite() or amount < 0:
            raise AdapterError(
                f"AusTender row {source_row} has invalid Value (AUD): {value!r}"
            )
        return format(amount.quantize(Decimal("0.01")), ".2f")

    @staticmethod
    def valid_abn(value: str) -> bool:
        if len(value) != 11 or not value.isdigit():
            return False
        digits = [int(character) for character in value]
        digits[0] -= 1
        weights = (10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19)
        return sum(digit * weight for digit, weight in zip(digits, weights)) % 89 == 0

    @classmethod
    def _normalize_row(cls, row: dict[str, Any], *, source_row: int) -> dict[str, Any]:
        text_fields = {
            header: cls._text(row.get(header))
            for header in cls.expected_headers
            if header not in {"Start Date", "End Date", "Value (AUD)"}
        }
        required = [
            "Agency",
            "SON ID",
            "SON Title",
            "SON Procurement Method",
            "CN ID",
            "Supplier Name",
            "Description",
            "Category",
            "CN Procurement Method",
            "Panel Arrangement",
            "Panel ID",
        ]
        missing = [field for field in required if not text_fields[field]]
        if missing:
            raise AdapterError(
                f"AusTender row {source_row} is missing required fields: {', '.join(missing)}"
            )
        cn_id = text_fields["CN ID"]
        if not cn_id.startswith("CN") or not cn_id[2:].isdigit():
            raise AdapterError(f"AusTender row {source_row} has malformed CN ID {cn_id!r}")
        if text_fields["SON ID"] != "SON3751667":
            raise AdapterError(
                f"AusTender row {source_row} is outside SON3751667: {text_fields['SON ID']!r}"
            )
        if text_fields["SON Title"] != "Management Advisory Services (MAS Panel)":
            raise AdapterError(
                f"AusTender row {source_row} has unexpected SON title {text_fields['SON Title']!r}"
            )
        if text_fields["Panel Arrangement"] != "Yes" or text_fields["Panel ID"] != "PNL2429":
            raise AdapterError(
                f"AusTender row {source_row} is not the expected MAS panel arrangement"
            )
        start_date = cls._date(row.get("Start Date"), field="Start Date", source_row=source_row)
        end_date = cls._date(row.get("End Date"), field="End Date", source_row=source_row)
        if end_date < start_date:
            raise AdapterError(f"AusTender row {source_row} ends before it starts")
        supplier_abn = text_fields["Supplier ABN"].replace(" ", "")
        if supplier_abn and not supplier_abn.isdigit():
            supplier_abn_status = "malformed"
        elif supplier_abn and not cls.valid_abn(supplier_abn):
            supplier_abn_status = "malformed"
        elif supplier_abn:
            supplier_abn_status = "valid"
        else:
            supplier_abn_status = "missing"

        normalized = {
            "source_row": source_row,
            "agency": text_fields["Agency"],
            "son_id": text_fields["SON ID"],
            "son_title": text_fields["SON Title"],
            "son_procurement_method": text_fields["SON Procurement Method"],
            "cn_id": cn_id,
            "supplier_name": text_fields["Supplier Name"],
            "supplier_abn": supplier_abn,
            "supplier_abn_status": supplier_abn_status,
            "description": text_fields["Description"],
            "category": text_fields["Category"],
            "cn_procurement_method": text_fields["CN Procurement Method"],
            "agency_reference_id": text_fields["Agency Ref. ID"],
            "start_date": start_date,
            "end_date": end_date,
            "reported_value_aud": cls._money(row.get("Value (AUD)"), source_row=source_row),
            "panel_arrangement": text_fields["Panel Arrangement"],
            "panel_id": text_fields["Panel ID"],
        }
        return normalized

    @classmethod
    def normalize_rows(cls, rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized = []
        for index, row in enumerate(rows, start=cls.header_row + 1):
            source_row = int(row.get("source_row") or index)
            if "cn_id" in row:
                row = {
                    "Agency": row.get("agency"),
                    "SON ID": row.get("son_id"),
                    "SON Title": row.get("son_title"),
                    "SON Procurement Method": row.get("son_procurement_method"),
                    "CN ID": row.get("cn_id"),
                    "Supplier Name": row.get("supplier_name"),
                    "Supplier ABN": row.get("supplier_abn"),
                    "Description": row.get("description"),
                    "Category": row.get("category"),
                    "CN Procurement Method": row.get("cn_procurement_method"),
                    "Agency Ref. ID": row.get("agency_reference_id"),
                    "Start Date": row.get("start_date"),
                    "End Date": row.get("end_date"),
                    "Value (AUD)": row.get("reported_value_aud"),
                    "Panel Arrangement": row.get("panel_arrangement"),
                    "Panel ID": row.get("panel_id"),
                }
            normalized.append(cls._normalize_row(row, source_row=source_row))
        if not normalized:
            raise AdapterError("AusTender report contains no contract rows")
        duplicate_cn_ids = sorted(
            cn_id for cn_id, count in Counter(row["cn_id"] for row in normalized).items() if count > 1
        )
        if duplicate_cn_ids:
            raise AdapterError(
                "AusTender report contains duplicate CN IDs: " + ", ".join(duplicate_cn_ids)
            )
        return normalized

    @classmethod
    def parse_report(cls, payload: bytes) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:  # pragma: no cover - configuration failure
            raise RuntimeError(
                "AusTender extraction requires `pip install -e '.[apra]'`"
            ) from exc
        try:
            workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
        except Exception as exc:
            raise AdapterError(f"Cannot open AusTender workbook: {exc}") from exc
        try:
            if workbook.sheetnames != [cls.sheet_name]:
                raise AdapterError(
                    f"AusTender workbook sheets changed; expected only {cls.sheet_name!r}"
                )
            sheet = workbook[cls.sheet_name]
            if cls._text(sheet.cell(1, 1).value) != cls.title:
                raise AdapterError("AusTender workbook title changed")
            criteria = {
                cls._text(sheet.cell(row_number, 1).value): cls._text(
                    sheet.cell(row_number, 2).value
                )
                for row_number in range(4, 10)
            }
            if criteria != cls.expected_criteria:
                raise AdapterError(
                    "AusTender report criteria changed: "
                    + json.dumps(criteria, ensure_ascii=False, sort_keys=True)
                )
            header_values = tuple(
                cls._text(value)
                for value in next(
                    sheet.iter_rows(
                        min_row=cls.header_row,
                        max_row=cls.header_row,
                        max_col=len(cls.expected_headers),
                        values_only=True,
                    )
                )
            )
            if header_values != cls.expected_headers:
                raise AdapterError("AusTender contract report columns changed")
            overflow_headers = [
                cls._text(value)
                for value in next(
                    sheet.iter_rows(
                        min_row=cls.header_row,
                        max_row=cls.header_row,
                        min_col=len(cls.expected_headers) + 1,
                        max_col=max(sheet.max_column, len(cls.expected_headers) + 1),
                        values_only=True,
                    )
                )
                if cls._text(value)
            ]
            if overflow_headers:
                raise AdapterError(
                    "AusTender contract report has unexpected extra columns: "
                    + ", ".join(overflow_headers)
                )
            raw_rows = []
            for source_row, values in enumerate(
                sheet.iter_rows(
                    min_row=cls.header_row + 1,
                    max_col=len(cls.expected_headers),
                    values_only=True,
                ),
                start=cls.header_row + 1,
            ):
                if not any(value is not None for value in values):
                    continue
                raw_rows.append(
                    {"source_row": source_row, **dict(zip(cls.expected_headers, values))}
                )
        finally:
            workbook.close()
        normalized = cls.normalize_rows(raw_rows)
        metadata = cls._metadata(normalized, criteria=criteria)
        return metadata, normalized

    @classmethod
    def _metadata(
        cls, rows: list[dict[str, Any]], *, criteria: dict[str, str] | None = None
    ) -> dict[str, Any]:
        valid_abns = {row["supplier_abn"] for row in rows if row["supplier_abn_status"] == "valid"}
        supplier_names = {row["supplier_name"] for row in rows}
        names_by_abn: dict[str, set[str]] = defaultdict(set)
        abns_by_name: dict[str, set[str]] = defaultdict(set)
        for row in rows:
            if row["supplier_abn_status"] == "valid":
                names_by_abn[row["supplier_abn"]].add(row["supplier_name"])
                abns_by_name[normalize_name(row["supplier_name"])].add(row["supplier_abn"])
        values = [Decimal(row["reported_value_aud"]) for row in rows]
        return {
            "scope_id": cls.scope_id,
            "worksheet": cls.sheet_name,
            "header_row": cls.header_row,
            "physical_columns": list(cls.expected_headers),
            "criteria": dict(criteria or cls.expected_criteria),
            "contract_row_count": len(rows),
            "unique_cn_id_count": len({row["cn_id"] for row in rows}),
            "agency_source_name_count": len({normalize_name(row["agency"]) for row in rows}),
            "supplier_abn_count": len(valid_abns),
            "supplier_source_name_count": len(supplier_names),
            "missing_supplier_abn_row_count": sum(
                row["supplier_abn_status"] == "missing" for row in rows
            ),
            "malformed_supplier_abn_row_count": sum(
                row["supplier_abn_status"] == "malformed" for row in rows
            ),
            "supplier_abns_with_multiple_source_names": sum(
                len(names) > 1 for names in names_by_abn.values()
            ),
            "normalized_supplier_names_with_multiple_abns": sum(
                len(abns) > 1 for abns in abns_by_name.values()
            ),
            "missing_agency_reference_id_row_count": sum(
                not row["agency_reference_id"] for row in rows
            ),
            "reported_value_aud_total": format(sum(values), ".2f"),
            "reported_value_aud_min": format(min(values), ".2f"),
            "reported_value_aud_max": format(max(values), ".2f"),
            "contract_start_min": min(row["start_date"] for row in rows),
            "contract_start_max": max(row["start_date"] for row in rows),
            "contract_end_min": min(row["end_date"] for row in rows),
            "contract_end_max": max(row["end_date"] for row in rows),
            "unavailable_row_fields": [
                "publish_date",
                "consultancy_indicator",
                "amendment_number_or_state",
                "agency_identifier",
                "unspsc_code",
                "cancellation_status",
                "confidentiality_fields",
                "options_or_maximum_end_date",
            ],
        }

    @staticmethod
    def _anchor(row: dict[str, Any], *, paraphrase: str) -> dict[str, Any]:
        extracted = {
            key: value
            for key, value in row.items()
            if key not in {"supplier_abn_status"}
        }
        return {
            "anchor_type": "table_row",
            "locator": (
                f"Contract Notice by Standing Off!row={row['source_row']};"
                f"CN ID={row['cn_id']}"
            ),
            "paraphrase": paraphrase,
            "extracted_text": json.dumps(
                extracted, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ),
        }

    @staticmethod
    def _preferred_name(names: Counter[str]) -> str:
        return sorted(names, key=lambda name: (-names[name], name.casefold(), name))[0]

    @classmethod
    def build_result_from_rows(
        cls,
        rows: Iterable[dict[str, Any]],
        *,
        criteria: dict[str, str] | None = None,
    ) -> AdapterResult:
        normalized = cls.normalize_rows(rows)
        agency_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        supplier_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in normalized:
            agency_rows[normalize_name(row["agency"])].append(row)
            if row["supplier_abn_status"] == "valid":
                supplier_key = f"abn:{row['supplier_abn']}"
            else:
                supplier_key = (
                    f"{row['supplier_abn_status']}:"
                    f"{row['supplier_abn'] or normalize_name(row['supplier_name'])}"
                )
            supplier_rows[supplier_key].append(row)

        records: list[CandidateRecord] = []
        for agency_key, grouped in sorted(agency_rows.items()):
            source_names = Counter(row["agency"] for row in grouped)
            canonical_name = cls._preferred_name(source_names)
            records.append(
                CandidateRecord(
                    source_external_key=f"agency:{agency_key}",
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "organisation",
                        "entity_subtypes": [],
                        "canonical_name": canonical_name,
                        "aliases": [
                            {
                                "name": name,
                                "alias_type": "source_name",
                                "valid_from": None,
                                "valid_to": None,
                            }
                            for name in sorted(source_names)
                            if name != canonical_name
                        ],
                        "external_ids": [],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "tags": ["FISC"],
                        "status": "unknown",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {
                            "source_role": "contracting_entity",
                            "identity_basis": "source_name_only_human_review_required",
                            "contract_notice_count": len(grouped),
                            "source_names": sorted(source_names),
                        },
                        "source_anchors": [
                            cls._anchor(
                                row,
                                paraphrase=(
                                    f"AusTender reports {row['agency']} as the contracting entity "
                                    f"for contract notice {row['cn_id']}."
                                ),
                            )
                            for row in grouped
                        ],
                    },
                )
            )

        supplier_source_keys: dict[int, str] = {}
        for supplier_key, grouped in sorted(supplier_rows.items()):
            source_names = Counter(row["supplier_name"] for row in grouped)
            canonical_name = cls._preferred_name(source_names)
            first = grouped[0]
            valid_abn = first["supplier_abn"] if first["supplier_abn_status"] == "valid" else None
            external_ids = (
                [
                    {
                        "system": "abn",
                        "value": valid_abn,
                        "valid_from": None,
                        "valid_to": None,
                    }
                ]
                if valid_abn
                else []
            )
            source_external_key = f"supplier:{supplier_key}"
            for row in grouped:
                supplier_source_keys[row["source_row"]] = source_external_key
            records.append(
                CandidateRecord(
                    source_external_key=source_external_key,
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "organisation",
                        "entity_subtypes": [],
                        "canonical_name": canonical_name,
                        "aliases": [
                            {
                                "name": name,
                                "alias_type": "source_name",
                                "valid_from": None,
                                "valid_to": None,
                            }
                            for name in sorted(source_names)
                            if name != canonical_name
                        ],
                        "external_ids": external_ids,
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "tags": [],
                        "status": "unknown",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {
                            "source_role": "supplier",
                            "identity_basis": (
                                "valid_abn"
                                if valid_abn
                                else f"{first['supplier_abn_status']}_abn_human_review_required"
                            ),
                            "reported_supplier_abn": first["supplier_abn"] or None,
                            "contract_notice_count": len(grouped),
                            "source_names": sorted(source_names),
                        },
                        "source_anchors": [
                            cls._anchor(
                                row,
                                paraphrase=(
                                    f"AusTender reports {row['supplier_name']} as the supplier "
                                    f"for contract notice {row['cn_id']}."
                                ),
                            )
                            for row in grouped
                        ],
                    },
                )
            )

        for row in sorted(normalized, key=lambda item: item["cn_id"]):
            agency_source_key = f"agency:{normalize_name(row['agency'])}"
            supplier_source_key = supplier_source_keys[row["source_row"]]
            event_id = derived_event_id("austender_cn", row["cn_id"])
            participant_external_ids = []
            if row["supplier_abn_status"] == "valid":
                participant_external_ids.append(
                    {"system": "abn", "value": row["supplier_abn"], "role": "supplier"}
                )
            anchor = cls._anchor(
                row,
                paraphrase=(
                    f"AusTender contract notice {row['cn_id']} reports {row['agency']} "
                    f"procuring from {row['supplier_name']} under {row['son_id']}."
                ),
            )
            records.append(
                CandidateRecord(
                    source_external_key=f"contract:{row['cn_id']}",
                    proposed_record_type="event",
                    payload={
                        "event_id": event_id,
                        "event_type": "contract_award",
                        "name": f"AusTender contract notice {row['cn_id']}",
                        "description": row["description"],
                        "event_date": row["start_date"],
                        "event_end_date": row["end_date"],
                        "date_precision": "day",
                        "decision_stage": None,
                        "participant_external_ids": participant_external_ids,
                        "participant_source_keys": [
                            {"source_external_key": agency_source_key, "role": "contracting_entity"},
                            {"source_external_key": supplier_source_key, "role": "supplier"},
                        ],
                        "reform_external_ids": [],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "outcome_status": "implemented",
                        "confidence": "high",
                        "attributes": {
                            "CN_ID": row["cn_id"],
                            "SON_ID": row["son_id"],
                            "SON_title": row["son_title"],
                            "SON_procurement_method": row["son_procurement_method"],
                            "CN_procurement_method": row["cn_procurement_method"],
                            "agency_reference_id": row["agency_reference_id"] or None,
                            "start_date": row["start_date"],
                            "end_date": row["end_date"],
                            "reported_value_aud": row["reported_value_aud"],
                            "reported_value_semantics": (
                                "AusTender notice value; not actual expenditure, payment, revenue, or profit"
                            ),
                            "description": row["description"],
                            "category_label": row["category"],
                            "panel_arrangement": row["panel_arrangement"],
                            "panel_id": row["panel_id"],
                            "publish_date": None,
                            "consultancy_indicator": None,
                            "amendment_state": None,
                            "source_row": row["source_row"],
                        },
                        "source_anchor": anchor,
                    },
                )
            )
            records.append(
                CandidateRecord(
                    source_external_key=f"procures:{row['cn_id']}",
                    proposed_record_type="relationship",
                    payload={
                        "subject_source_key": agency_source_key,
                        "subject_external_ids": [],
                        "predicate": "PROCURES_FROM",
                        "object_source_key": supplier_source_key,
                        "object_external_ids": (
                            [{"system": "abn", "value": row["supplier_abn"]}]
                            if row["supplier_abn_status"] == "valid"
                            else []
                        ),
                        "valid_from": row["start_date"],
                        "valid_to": row["end_date"],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "reform_id": None,
                        "assertion_type": "declared",
                        "confidence": "high",
                        "resistance_channels": [],
                        "decision_stages": [],
                        "qualifiers": {
                            "CN_ID": row["cn_id"],
                            "SON_ID": row["son_id"],
                            "reported_value_aud": row["reported_value_aud"],
                            "reported_value_semantics": (
                                "AusTender notice value; not actual expenditure, payment, revenue, or profit"
                            ),
                            "start_date": row["start_date"],
                            "end_date": row["end_date"],
                            "category_label": row["category"],
                            "consultancy_indicator": None,
                        },
                        "basis_event_ids": [event_id],
                        "notes": (
                            "This source-backed edge records a reported contractual relationship only. "
                            "It does not establish lobbying, influence, endorsement, value for money, "
                            "or institutional capture."
                        ),
                        "source_anchor": anchor,
                    },
                )
            )

        metadata = cls._metadata(normalized, criteria=criteria)
        metadata.update(
            {
                "agency_candidate_count": len(agency_rows),
                "supplier_candidate_count": len(supplier_rows),
                "event_candidate_count": len(normalized),
                "relationship_candidate_count": len(normalized),
                "record_count": len(records),
            }
        )
        return AdapterResult(source_metadata=metadata, records=records)

    def parse(self, payload: bytes) -> AdapterResult:
        metadata, rows = self.parse_report(payload)
        result = self.build_result_from_rows(rows, criteria=metadata["criteria"])
        result.source_metadata.update(
            {
                key: value
                for key, value in metadata.items()
                if key not in result.source_metadata
            }
        )
        return result


def diff_contract_rows(
    earlier_rows: Iterable[dict[str, Any]],
    later_rows: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Return a deterministic CN-keyed point-in-time diff.

    A changed row is not labelled an official amendment because the downloaded
    report contains no amendment identifier or amendment sequence.
    """

    adapter = AustenderContractNoticeAdapter
    earlier = {row["cn_id"]: row for row in adapter.normalize_rows(earlier_rows)}
    later = {row["cn_id"]: row for row in adapter.normalize_rows(later_rows)}
    compared_fields = (
        "agency",
        "supplier_name",
        "supplier_abn",
        "description",
        "category",
        "cn_procurement_method",
        "agency_reference_id",
        "start_date",
        "end_date",
        "reported_value_aud",
    )
    changes = []
    for cn_id in sorted(set(earlier) | set(later)):
        before = earlier.get(cn_id)
        after = later.get(cn_id)
        if before is None:
            changes.append({"cn_id": cn_id, "change_type": "added", "changed_fields": []})
            continue
        if after is None:
            changes.append({"cn_id": cn_id, "change_type": "removed", "changed_fields": []})
            continue
        changed_fields = [field for field in compared_fields if before[field] != after[field]]
        if not changed_fields:
            continue
        item: dict[str, Any] = {
            "cn_id": cn_id,
            "change_type": "changed_point_in_time_record",
            "changed_fields": changed_fields,
            "before": {field: before[field] for field in changed_fields},
            "after": {field: after[field] for field in changed_fields},
            "official_amendment_status": "not_available_in_report",
        }
        if "reported_value_aud" in changed_fields:
            item["reported_value_delta_aud"] = format(
                Decimal(after["reported_value_aud"]) - Decimal(before["reported_value_aud"]),
                ".2f",
            )
        changes.append(item)
    counts = Counter(change["change_type"] for change in changes)
    return {
        "diff_version": "0.1.0",
        "earlier_contract_count": len(earlier),
        "later_contract_count": len(later),
        "change_counts": dict(sorted(counts.items())),
        "changes": changes,
        "interpretation": (
            "Changes compare two point-in-time exports by CN ID. They are not labelled official "
            "amendments because this report does not expose amendment identifiers or sequence."
        ),
    }
