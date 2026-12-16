import hashlib
import tempfile
import unittest
from pathlib import Path

from power_map.adapters.austender_contracts import (
    AustenderContractNoticeAdapter,
    diff_contract_rows,
)
from power_map.adapters.base import AdapterError
from power_map.austender_report import build_austender_review_packages
from power_map.db import initialize
from power_map.workflow import capture_austender_report_file


SYSTEM_ROOT = Path(__file__).resolve().parents[1]
REAL_REPORT = (
    SYSTEM_ROOT
    / "data"
    / "raw"
    / "src-austender"
    / "2026"
    / "09"
    / "94"
    / "94f3aa7a57d42b4c8780a3ac04569c25429968f9b7a2062533183f7ac6bd86ec.xlsx"
)


def contract_row(
    *,
    source_row: int,
    cn_id: str,
    agency: str = "Agency One",
    supplier_name: str = "Supplier One",
    supplier_abn: str = "66086210344",
    start_date: str = "2025-07-01",
    end_date: str = "2026-06-30",
    value: str = "100.00",
):
    return {
        "source_row": source_row,
        "Agency": agency,
        "SON ID": "SON3751667",
        "SON Title": "Management Advisory Services (MAS Panel)",
        "SON Procurement Method": "Open tender",
        "CN ID": cn_id,
        "Supplier Name": supplier_name,
        "Supplier ABN": supplier_abn,
        "Description": "Advisory engagement",
        "Category": "Management advisory services",
        "CN Procurement Method": "Open tender",
        "Agency Ref. ID": "REF-1",
        "Start Date": start_date,
        "End Date": end_date,
        "Value (AUD)": value,
        "Panel Arrangement": "Yes",
        "Panel ID": "PNL2429",
    }


class AustenderAdapterTests(unittest.TestCase):
    def test_real_report_physical_schema_and_controls(self):
        payload = REAL_REPORT.read_bytes()
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            "94f3aa7a57d42b4c8780a3ac04569c25429968f9b7a2062533183f7ac6bd86ec",
        )
        result = AustenderContractNoticeAdapter().parse(payload)
        metadata = result.source_metadata
        self.assertEqual(metadata["contract_row_count"], 1028)
        self.assertEqual(metadata["unique_cn_id_count"], 1028)
        self.assertEqual(metadata["agency_candidate_count"], 104)
        self.assertEqual(metadata["supplier_candidate_count"], 217)
        self.assertEqual(metadata["supplier_source_name_count"], 453)
        self.assertEqual(metadata["reported_value_aud_total"], "361662797.32")
        self.assertEqual(metadata["record_count"], 2377)
        self.assertEqual(
            [
                sum(record.proposed_record_type == kind for record in result.records)
                for kind in ("entity", "event", "relationship")
            ],
            [321, 1028, 1028],
        )

    def test_missing_and_malformed_abns_are_reviewable_name_only_candidates(self):
        rows = [
            contract_row(source_row=12, cn_id="CN1", supplier_abn=""),
            contract_row(
                source_row=13,
                cn_id="CN2",
                supplier_name="Supplier Two",
                supplier_abn="123",
            ),
        ]
        result = AustenderContractNoticeAdapter.build_result_from_rows(rows)
        suppliers = [
            record
            for record in result.records
            if record.proposed_record_type == "entity"
            and record.payload["attributes"]["source_role"] == "supplier"
        ]
        self.assertEqual(len(suppliers), 2)
        self.assertTrue(all(record.payload["external_ids"] == [] for record in suppliers))
        self.assertEqual(result.source_metadata["missing_supplier_abn_row_count"], 1)
        self.assertEqual(result.source_metadata["malformed_supplier_abn_row_count"], 1)

    def test_same_supplier_name_with_two_abns_stays_two_identities(self):
        rows = [
            contract_row(source_row=12, cn_id="CN1", supplier_name="Shared Name"),
            contract_row(
                source_row=13,
                cn_id="CN2",
                supplier_name="Shared Name",
                supplier_abn="51194660183",
            ),
        ]
        result = AustenderContractNoticeAdapter.build_result_from_rows(rows)
        suppliers = [
            record
            for record in result.records
            if record.proposed_record_type == "entity"
            and record.payload["attributes"]["source_role"] == "supplier"
        ]
        self.assertEqual(len(suppliers), 2)
        self.assertEqual(result.source_metadata["normalized_supplier_names_with_multiple_abns"], 1)

    def test_duplicate_cn_malformed_cn_and_bad_date_fail_closed(self):
        duplicate = [
            contract_row(source_row=12, cn_id="CN1"),
            contract_row(source_row=13, cn_id="CN1"),
        ]
        with self.assertRaisesRegex(AdapterError, "duplicate CN IDs"):
            AustenderContractNoticeAdapter.build_result_from_rows(duplicate)
        with self.assertRaisesRegex(AdapterError, "malformed CN ID"):
            AustenderContractNoticeAdapter.build_result_from_rows(
                [contract_row(source_row=12, cn_id="contract-one")]
            )
        with self.assertRaisesRegex(AdapterError, "invalid Start Date"):
            AustenderContractNoticeAdapter.build_result_from_rows(
                [contract_row(source_row=12, cn_id="CN1", start_date="not-a-date")]
            )

    def test_point_in_time_diff_preserves_agency_rename_and_negative_value_delta(self):
        earlier = [contract_row(source_row=12, cn_id="CN1", value="125.00")]
        later_row = contract_row(
            source_row=12,
            cn_id="CN1",
            agency="Renamed Agency",
            value="100.00",
        )
        diff = diff_contract_rows(earlier, [later_row])
        self.assertEqual(diff["change_counts"], {"changed_point_in_time_record": 1})
        change = diff["changes"][0]
        self.assertEqual(change["reported_value_delta_aud"], "-25.00")
        self.assertEqual(change["changed_fields"], ["agency", "reported_value_aud"])
        self.assertEqual(change["official_amendment_status"], "not_available_in_report")

    def test_capture_registers_evidence_only_and_writes_draft_packages(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            connection = initialize(
                root / "test.sqlite", timestamp="2026-09-21T15:35:45Z"
            )
            try:
                captured = capture_austender_report_file(
                    connection,
                    source_path=REAL_REPORT,
                    data_root=root / "data",
                    retrieved_at="2026-09-21T15:35:45Z",
                )
                packages = build_austender_review_packages(
                    connection,
                    result=captured["result"],
                    manifest=captured["manifest"],
                    generated_at="2026-09-21T15:35:45Z",
                )
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM source_snapshots").fetchone()[0], 1
                )
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM source_records").fetchone()[0], 0
                )
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM entities").fetchone()[0], 0)
                self.assertEqual(packages["identity"]["status"], "draft")
                self.assertEqual(
                    packages["contracts"]["status"],
                    "draft_blocked_on_identity_approval",
                )
                self.assertEqual(
                    packages["coverage"]["proposal_accounting"]["unaccounted_source_rows"],
                    0,
                )
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
