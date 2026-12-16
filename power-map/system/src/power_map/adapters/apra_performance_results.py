"""APRA 2021 MySuper performance-test result workbook adapter."""

from __future__ import annotations

from collections import Counter
from io import BytesIO

from .base import AdapterError, AdapterResult, CandidateRecord


class ApraPerformanceResults2021Adapter:
    name = "apra_performance_results_2021"
    version = "0.1.0"
    catalog_source_id = "src-apra-yfys-results-2021"
    scope_id = "apra-mysuper-performance-results-2021"
    canonical_url = (
        "https://www.apra.gov.au/system/files/2021-09/"
        "MySuper%20Performance%20Test%20results.xlsx"
    )

    def parse(self, payload: bytes) -> AdapterResult:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:  # pragma: no cover - configuration failure
            raise RuntimeError("APRA results extraction requires `pip install -e '.[apra]'`") from exc
        try:
            workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
        except Exception as exc:
            raise AdapterError(f"Cannot open APRA results workbook: {exc}") from exc
        try:
            if "Performance test results" not in workbook.sheetnames:
                raise AdapterError("APRA results workbook is missing the results worksheet")
            sheet = workbook["Performance test results"]
            headers = [
                str(value or "").strip()
                for value in next(
                    sheet.iter_rows(min_row=3, max_row=3, max_col=7, values_only=True)
                )
            ]
            expected_headers = [
                "RSE Licensee",
                "RSE",
                "Public offer status",
                "MySuper product name",
                "MySuper product type",
                "Lifestyle strategy indicator",
                "Pass/Fail Indicator",
            ]
            if headers != expected_headers:
                raise AdapterError("APRA 2021 results columns changed")
            rows: list[dict[str, str]] = []
            for values in sheet.iter_rows(min_row=5, max_col=7, values_only=True):
                row = {key: str(value or "").strip() for key, value in zip(headers, values)}
                if not row["RSE"] and not row["MySuper product name"]:
                    continue
                if row["Pass/Fail Indicator"] not in {"Pass", "Pass*", "Fail"}:
                    continue
                rows.append(row)
        finally:
            workbook.close()

        result_counts = Counter(
            "Pass" if row["Pass/Fail Indicator"].startswith("Pass") else "Fail"
            for row in rows
        )
        pass_star = sum(row["Pass/Fail Indicator"] == "Pass*" for row in rows)
        if len(rows) != 80 or result_counts != {"Pass": 67, "Fail": 13} or pass_star != 4:
            raise AdapterError(
                "APRA 2021 result controls failed; expected 80 products, 67 pass, 13 fail and 4 Pass*"
            )
        extracted = "\n".join(
            " | ".join(
                [
                    row["RSE Licensee"],
                    row["RSE"],
                    row["MySuper product name"],
                    row["Pass/Fail Indicator"],
                ]
            )
            for row in rows
        )
        apra_id = {"system": "official_website", "value": "https://www.apra.gov.au"}
        reform_id = {"system": "legislation_measure", "value": "C2021A00046:Schedule2"}
        scheme_id = {"system": "legislation_measure", "value": "C2021A00046:Part6A"}
        event = CandidateRecord(
            source_external_key="performance-test-results:2021-08-31",
            proposed_record_type="event",
            payload={
                "event_id": "evt-apra-first-performance-test-results-2021-08-31",
                "event_type": "test_result",
                "name": "APRA published first MySuper performance-test outcomes",
                "description": "APRA reported outcomes for 80 MySuper products, including 13 failures.",
                "event_date": "2021-08-31",
                "event_end_date": None,
                "date_precision": "day",
                "decision_stage": "implementation",
                "participant_external_ids": [
                    {**apra_id, "role": "test_administrator_and_publisher"},
                    {**scheme_id, "role": "scheme"},
                ],
                "reform_external_ids": [reform_id],
                "jurisdictions": ["AU-COMMONWEALTH"],
                "outcome_status": "implemented",
                "confidence": "high",
                "attributes": {
                    "products_total": 80,
                    "products_pass": 67,
                    "products_fail": 13,
                    "products_pass_due_short_history": 4,
                    "product_identifiers_in_workbook": False,
                },
                "source_anchor": {
                    "anchor_type": "table",
                    "locator": "Performance test results!A3:G84",
                    "paraphrase": (
                        "APRA lists 80 product results: 67 passes (including four short-history passes) and 13 failures."
                    ),
                    "extracted_text": extracted,
                },
            },
        )
        return AdapterResult(
            source_metadata={
                "scope_id": self.scope_id,
                "published_at": "2021-08-31",
                "worksheet": "Performance test results",
                "row_count": len(rows),
                "pass_count": result_counts["Pass"],
                "fail_count": result_counts["Fail"],
                "pass_due_short_history_count": pass_star,
                "durable_product_identifier_count": 0,
                "record_count": 1,
            },
            records=[event],
        )
