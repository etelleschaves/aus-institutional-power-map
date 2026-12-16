import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from power_map.apra_report import write_apra_review_report
from power_map.db import initialize
from power_map.fixture_loader import load_fixture
from power_map.review import _add_entity_names_and_ids
from power_map.workflow import PHASE0_FIXTURE, TEST_FIXTURES, build_demo, ingest_apra_file


class WorkflowTests(unittest.TestCase):
    def _build(self, root: Path):
        return build_demo(
            database_target=root / "power-map.db",
            data_root=root / "data",
            output_dir=root / "export",
        )

    def test_clean_rebuild_is_byte_deterministic(self):
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first_root = Path(first_dir)
            second_root = Path(second_dir)
            first = self._build(first_root)
            second = self._build(second_root)

            self.assertEqual(first["sha256"], second["sha256"])
            self.assertEqual(
                (first_root / "export" / "canonical-snapshot.json").read_bytes(),
                (second_root / "export" / "canonical-snapshot.json").read_bytes(),
            )
            self.assertEqual(
                (first_root / "export" / "ingest-audit.json").read_bytes(),
                (second_root / "export" / "ingest-audit.json").read_bytes(),
            )

    def test_initialization_and_fixture_load_are_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "power-map.db"
            first = initialize(database, timestamp="2026-09-10T15:00:00Z")
            load_fixture(first, PHASE0_FIXTURE)
            first.close()
            second = initialize(database, timestamp="2026-09-10T16:00:00Z")
            try:
                load_fixture(second, PHASE0_FIXTURE)
                self.assertEqual(second.execute("SELECT COUNT(*) FROM entities").fetchone()[0], 5)
                self.assertEqual(second.execute("PRAGMA foreign_key_check").fetchall(), [])
            finally:
                second.close()

    def test_document_short_name_maps_to_canonical_common_name(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "power-map.db"
            connection = initialize(database, timestamp="2026-09-10T15:00:00Z")
            try:
                load_fixture(connection, PHASE0_FIXTURE)
                _add_entity_names_and_ids(
                    connection,
                    entity_id="ent-australian-treasury",
                    candidate={
                        "aliases": [
                            {
                                "name": "Commonwealth Treasury Office",
                                "alias_type": "short_name",
                                "valid_from": None,
                                "valid_to": None,
                            }
                        ]
                    },
                    timestamp="2026-09-10T15:01:00Z",
                )
                alias = connection.execute(
                    "SELECT alias_type FROM entity_aliases WHERE name = ?",
                    ("Commonwealth Treasury Office",),
                ).fetchone()
                self.assertEqual(alias["alias_type"], "common_name")
            finally:
                connection.close()

    def test_scoped_apra_ingest_produces_unmatched_identity_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scope = {
                "scope_version": "0.1.0",
                "scope_id": "test-mysuper-scope",
                "scope_rule": "Select the test RSE.",
                "source": {
                    "extract_date": "2026-09-07",
                    "register_page_url": "https://example.test/register",
                    "workbook_url": "https://example.test/register.xlsx",
                    "workbook_sha256": "a" * 64,
                },
                "coverage": {
                    "all_rses": 2,
                    "all_licensees": 2,
                    "all_mysuper_products": 1,
                    "selected_rses": 1,
                    "selected_trustees": 1,
                    "excluded_rses": 1,
                },
                "selection": {"rse_registrations": ["R1004489"]},
            }
            scope_path = root / "scope.json"
            scope_path.write_text(json.dumps(scope), encoding="utf-8")
            connection = initialize(root / "test.sqlite", timestamp="2026-09-10T15:00:00Z")
            try:
                counts = ingest_apra_file(
                    connection,
                    source_path=TEST_FIXTURES / "apra-rse-register-sample.xml",
                    data_root=root / "data",
                    retrieved_at="2026-09-10T15:00:00Z",
                    scope_path=scope_path,
                )
                written = write_apra_review_report(
                    connection,
                    scope=scope,
                    output_dir=root / "report",
                    generated_at="2026-09-10T15:00:00Z",
                )
                report = written["report"]
                self.assertEqual(counts["parsed"], 1)
                self.assertEqual(report["ingest"]["adapter_version"], "0.2.0")
                self.assertEqual(report["ingest"]["current_resolution_counts"], {"unmatched": 1})
                self.assertEqual(report["identity_checks"]["duplicate_group_count"], 0)
                self.assertEqual(len(report["unmatched_records"]), 1)
                self.assertTrue(written["markdown_path"].exists())
            finally:
                connection.close()

    def test_audit_has_complete_disposition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self._build(root)
            audit = json.loads((root / "export" / "ingest-audit.json").read_text(encoding="utf-8"))
            by_adapter = {item["adapter_name"]: item for item in audit["coverage"]}
            self.assertEqual(by_adapter["treasury_consultation"]["current_resolution_counts"], {"matched": 3})
            self.assertEqual(
                by_adapter["apra_rse_register"]["current_resolution_counts"],
                {"created": 1, "unmatched": 1},
            )
            self.assertEqual(len(audit["unmatched_records"]), 1)
            self.assertEqual(audit["unmatched_records"][0]["source_external_key"], "rse:R1004489")
            self.assertEqual(len(audit["open_review_items"]), 1)
            self.assertEqual(result["created_entity_id"], "ent-3987d1702e27584bb62699e870eb1202")

            connection = sqlite3.connect(str(root / "power-map.db"))
            try:
                self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
                external_ids = connection.execute(
                    "SELECT system, normalized_value FROM external_identifiers WHERE entity_id = ? ORDER BY system",
                    (result["created_entity_id"],),
                ).fetchall()
                self.assertEqual(external_ids, [("abn", "65714394898"), ("apra_rse_registration", "R1001693")])
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
