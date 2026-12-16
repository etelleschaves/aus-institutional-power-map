import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from power_map.adapters import ApraGovernanceAdapter, ApraMySuperAdapter
from power_map.apra_governance_report import build_apra_governance_report
from power_map.apra_mysuper_report import build_apra_mysuper_report
from power_map.db import decode_json, initialize
from power_map.pipeline import ingest_result, register_snapshot
from power_map.review_batch import (
    apply_review_batch,
    build_apra_licensee_review_batch,
    build_apra_product_offer_review_batch,
    build_apra_product_review_batch,
    build_apra_relationship_review_batch,
    build_apra_review_batch,
)
from power_map.snapshot import capture_bytes
from power_map.workflow import TEST_FIXTURES, ingest_apra_file


class ReviewBatchTests(unittest.TestCase):
    def _setup(self, root: Path):
        scope = {
            "scope_version": "0.1.0",
            "scope_id": "test-complete-apra-scope",
            "scope_rule": "Select both fixture RSEs.",
            "source": {"extract_date": "2026-09-07", "workbook_sha256": "a" * 64},
            "coverage": {"selected_rses": 2, "all_mysuper_products": 2},
            "selection": {"rse_registrations": ["R1001693", "R1004489"]},
        }
        scope_path = root / "scope.json"
        scope_path.write_text(json.dumps(scope), encoding="utf-8")
        connection = initialize(root / "test.sqlite", timestamp="2026-09-10T15:00:00Z")
        ingest_apra_file(
            connection,
            source_path=TEST_FIXTURES / "apra-rse-register-sample.xml",
            data_root=root / "data",
            retrieved_at="2026-09-10T15:00:00Z",
            scope_path=scope_path,
        )
        return connection, scope

    def test_applies_complete_approved_create_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            connection, scope = self._setup(Path(directory))
            try:
                manifest = build_apra_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:00:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approved by the test owner.",
                )
                receipt = apply_review_batch(
                    connection,
                    manifest,
                    applied_at="2026-09-12T15:01:00Z",
                )
                self.assertEqual(manifest["decision_counts"], {"create": 2})
                self.assertEqual(receipt["counts"], {"create": 2})
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM entities").fetchone()[0], 2)
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM review_queue WHERE status = 'open'"
                    ).fetchone()[0],
                    0,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM source_records WHERE resolution_status = 'created'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM external_identifiers").fetchone()[0],
                    4,
                )
            finally:
                connection.close()

    def test_batch_rolls_back_all_creations_when_one_decision_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            connection, scope = self._setup(Path(directory))
            try:
                row = connection.execute(
                    """
                    SELECT q.queue_item_id, q.payload
                    FROM review_queue q
                    JOIN source_records sr ON sr.source_record_id = q.source_record_id
                    WHERE sr.source_external_key = ?
                    """,
                    ("rse:R1004489",),
                ).fetchone()
                payload = decode_json(row["payload"])
                payload["candidate"]["entity_type"] = "not_in_vocabulary"
                connection.execute(
                    "UPDATE review_queue SET payload = ? WHERE queue_item_id = ?",
                    (connection.json(payload), row["queue_item_id"]),
                )
                connection.commit()
                manifest = build_apra_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:00:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approved by the test owner.",
                )

                with self.assertRaises(sqlite3.IntegrityError):
                    apply_review_batch(
                        connection,
                        manifest,
                        applied_at="2026-09-12T15:01:00Z",
                    )
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM entities").fetchone()[0], 0)
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM review_queue WHERE status = 'open'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM source_records WHERE resolution_status = 'unmatched'"
                    ).fetchone()[0],
                    2,
                )
            finally:
                connection.close()

    def test_refuses_to_apply_a_draft_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            connection, scope = self._setup(Path(directory))
            try:
                manifest = build_apra_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:00:00Z",
                )
                with self.assertRaisesRegex(ValueError, "approved status"):
                    apply_review_batch(
                        connection,
                        manifest,
                        applied_at="2026-09-12T15:01:00Z",
                    )
            finally:
                connection.close()

    def test_applies_licensees_then_formal_responsibility_relationships(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            connection, scope = self._setup(root)
            scope["coverage"]["selected_trustees"] = 1
            try:
                rse_batch = build_apra_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:00:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture RSEs.",
                )
                apply_review_batch(
                    connection,
                    rse_batch,
                    applied_at="2026-09-12T15:01:00Z",
                )

                licensee = {
                    "Trustee ABN": "94006457987",
                    "Trustee Name": "AustralianSuper Pty Ltd",
                    "Licence Number": "L0001291",
                    "Class of Licence": "Public offer entities",
                }
                governance_result = ApraGovernanceAdapter.build_result_from_rows(
                    rse_rows=[
                        {
                            "Fund ABN": "65714394898",
                            "Registration Number": "R1001693",
                            "Fund Name": "AustralianSuper",
                            **licensee,
                        },
                        {
                            "Fund ABN": "64971749321",
                            "Registration Number": "R1004489",
                            "Fund Name": "HESTA",
                            **licensee,
                        },
                    ],
                    licensee_rows=[licensee],
                    registration_scope={"R1001693", "R1004489"},
                    selection_scope_id=scope["scope_id"],
                    extract_date="2026-09-07",
                )
                manifest = capture_bytes(
                    b"governance-fixture",
                    data_root=root / "data",
                    catalog_source_id="src-apra-super-register",
                    canonical_url="https://example.test/apra.xlsx",
                    retrieved_at="2026-09-12T15:02:00Z",
                    content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    adapter_name="apra_rse_governance",
                    adapter_version="0.1.0",
                    metadata={"selection_scope_id": scope["scope_id"]},
                )
                register_snapshot(
                    connection,
                    manifest,
                    source_type="official_register_workbook",
                    timestamp="2026-09-12T15:02:00Z",
                )
                counts = ingest_result(
                    connection,
                    adapter_name="apra_rse_governance",
                    adapter_version="0.1.0",
                    manifest=manifest,
                    result=governance_result,
                    timestamp="2026-09-12T15:02:00Z",
                )
                self.assertEqual(counts["unmatched"], 3)

                licensee_batch = build_apra_licensee_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:03:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture licensee.",
                )
                apply_review_batch(
                    connection,
                    licensee_batch,
                    applied_at="2026-09-12T15:04:00Z",
                )
                relationship_batch = build_apra_relationship_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:05:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture trustee responsibilities.",
                )
                relationship_receipt = apply_review_batch(
                    connection,
                    relationship_batch,
                    applied_at="2026-09-12T15:06:00Z",
                )
                report = build_apra_governance_report(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:07:00Z",
                )

                self.assertEqual(relationship_receipt["counts"], {"create": 2})
                self.assertEqual(report["coverage"]["canonical_licensees"], 1)
                self.assertEqual(
                    report["coverage"]["canonical_responsibility_relationships"], 2
                )
                self.assertTrue(all(value is True or value == 0 for value in report["checks"].values()))
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM relationships WHERE predicate = 'RESPONSIBLE_FOR'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM record_evidence WHERE record_kind = 'relationship'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM review_queue WHERE status = 'open'"
                    ).fetchone()[0],
                    0,
                )
            finally:
                connection.close()

    def test_applies_products_then_rse_offer_relationships(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            connection, scope = self._setup(root)
            try:
                rse_batch = build_apra_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:00:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture RSEs.",
                )
                apply_review_batch(
                    connection,
                    rse_batch,
                    applied_at="2026-09-12T15:01:00Z",
                )

                product_result = ApraMySuperAdapter.build_result_from_rows(
                    product_rows=[
                        {
                            "Trustee Name": "AustralianSuper Pty Ltd",
                            "Trustee ABN": "94006457987",
                            "Fund Name": "AustralianSuper",
                            "Fund ABN": "65714394898",
                            "Registration Number": "R1001693",
                            "Fund Type": "Public offer fund",
                            "Current MySuper Product Name": "AustralianSuper MySuper",
                            "Product Unique Identifier": "65714394898856",
                            "MySuper Product Type": "Generic",
                        },
                        {
                            "Trustee Name": "H.E.S.T. Australia Ltd.",
                            "Trustee ABN": "66006818695",
                            "Fund Name": "HESTA",
                            "Fund ABN": "64971749321",
                            "Registration Number": "R1004489",
                            "Fund Type": "Public offer fund",
                            "Current MySuper Product Name": "HESTA MySuper",
                            "Product Unique Identifier": "64971749321001",
                            "MySuper Product Type": "Generic",
                        },
                    ],
                    registration_scope={"R1001693", "R1004489"},
                    selection_scope_id=scope["scope_id"],
                    extract_date="2026-09-07",
                    expected_product_count=2,
                )
                manifest = capture_bytes(
                    b"mysuper-fixture",
                    data_root=root / "data",
                    catalog_source_id="src-apra-super-register",
                    canonical_url="https://example.test/apra.xlsx",
                    retrieved_at="2026-09-12T15:02:00Z",
                    content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    adapter_name="apra_mysuper_products",
                    adapter_version="0.1.0",
                    metadata={"selection_scope_id": scope["scope_id"]},
                )
                register_snapshot(
                    connection,
                    manifest,
                    source_type="official_register_workbook",
                    timestamp="2026-09-12T15:02:00Z",
                )
                counts = ingest_result(
                    connection,
                    adapter_name="apra_mysuper_products",
                    adapter_version="0.1.0",
                    manifest=manifest,
                    result=product_result,
                    timestamp="2026-09-12T15:02:00Z",
                )
                self.assertEqual(counts["unmatched"], 4)

                product_batch = build_apra_product_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:03:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture products.",
                )
                apply_review_batch(
                    connection,
                    product_batch,
                    applied_at="2026-09-12T15:04:00Z",
                )
                offer_batch = build_apra_product_offer_review_batch(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:05:00Z",
                    approved=True,
                    reviewer="test-reviewer",
                    authorization_note="Approve fixture RSE product offers.",
                )
                offer_receipt = apply_review_batch(
                    connection,
                    offer_batch,
                    applied_at="2026-09-12T15:06:00Z",
                )
                report = build_apra_mysuper_report(
                    connection,
                    scope=scope,
                    generated_at="2026-09-12T15:07:00Z",
                )

                self.assertEqual(offer_receipt["counts"], {"create": 2})
                self.assertEqual(report["coverage"]["canonical_products"], 2)
                self.assertEqual(report["coverage"]["canonical_offers"], 2)
                self.assertTrue(
                    all(value is True or value == 0 for value in report["checks"].values())
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM entities WHERE entity_type = 'product'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM relationships WHERE predicate = 'OFFERS'"
                    ).fetchone()[0],
                    2,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM review_queue WHERE status = 'open'"
                    ).fetchone()[0],
                    0,
                )
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
