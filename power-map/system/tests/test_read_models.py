import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from power_map.db import POWER_MAP_ROOT, initialize
from power_map.read_models import build_reform_position_explorer_model
from tests.test_queries import REFORM_ID, TIMESTAMP, seed_query_fixture


class ReformPositionExplorerReadModelTests(unittest.TestCase):
    def test_builds_transport_neutral_model_from_query_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            connection = initialize(Path(directory) / "read-model.sqlite", timestamp=TIMESTAMP)
            try:
                seed_query_fixture(connection)
                model = build_reform_position_explorer_model(
                    connection,
                    REFORM_ID,
                    snapshot_date="2026-09-17",
                    snapshot_sha256="a" * 64,
                )
                schema = json.loads(
                    (
                        POWER_MAP_ROOT
                        / "06-phase3"
                        / "contracts"
                        / "reform-position-explorer.v0.2.0.schema.json"
                    ).read_text(encoding="utf-8")
                )
                Draft202012Validator.check_schema(schema)
                Draft202012Validator(schema, format_checker=FormatChecker()).validate(model)
            finally:
                connection.close()

        self.assertEqual(model["schemaVersion"], "0.2.0")
        self.assertEqual(
            model["dataSource"]["kind"],
            "canonical_query_contract",
        )
        self.assertEqual(model["stats"], {"actors": 2, "claims": 4, "components": 3, "evidenceAnchors": 4})
        self.assertEqual(model["reform"]["reformId"], REFORM_ID)
        self.assertEqual(model["claims"][0]["evidence"][0]["anchorId"], "anc-query-page-4")
        self.assertIn("missing_data", model["controls"])

    def test_rejects_unversioned_snapshot_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            connection = initialize(Path(directory) / "read-model.sqlite", timestamp=TIMESTAMP)
            try:
                seed_query_fixture(connection)
                with self.assertRaisesRegex(ValueError, "snapshot_sha256"):
                    build_reform_position_explorer_model(
                        connection,
                        REFORM_ID,
                        snapshot_date="2026-09-17",
                        snapshot_sha256="not-a-hash",
                    )
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
