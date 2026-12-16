"""Mutation tests: guardrails are exercised, not just a happy-path JSON parse."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate import HERE, review_warnings, validate_catalog


class SpineValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((HERE / "catalog.json").read_text())
        cls.schema = json.loads((HERE / "schema.json").read_text())

    def mutated(self, mutate):
        data = copy.deepcopy(self.catalog)
        mutate(data)
        return validate_catalog(data, self.schema)

    def test_catalog_passes(self):
        self.assertEqual(validate_catalog(self.catalog, self.schema), [])

    def test_holder_field_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(holder="not allowed")))

    def test_canonical_import_flag_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["scope"].update(canonical_import_authorized=True)))

    def test_canonical_identity_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(canonical_entity_id="ent-example")))

    def test_false_completeness_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["coverage"][0].update(completion_percentage=100)))

    def test_capacity_claim_rejected_in_seed_version(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(capacity=1)))

    def test_vacancy_inference_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(vacancy_status="vacant")))

    def test_duplicate_identity_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][1].update(id=d["positions"][0]["id"])))

    def test_unknown_source_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0]["evidence"][0].update(source_id="missing")))

    def test_unread_source_rejected(self):
        for state in ("discovery_only", "unavailable"):
            with self.subTest(state=state):
                self.assertTrue(self.mutated(lambda d: d["sources"][0].update(access_state=state)))

    def test_unknown_type_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(role_type_ids=["made_up"])))

    def test_unknown_body_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(body_id="gpb-9999")))

    def test_pool_cannot_masquerade_as_office(self):
        self.assertTrue(self.mutated(lambda d: next(p for p in d["positions"] if p["record_kind"] == "position_pool").update(position_form="office")))

    def test_pool_requires_boundary(self):
        self.assertTrue(self.mutated(lambda d: next(p for p in d["positions"] if p["record_kind"] == "position_pool").update(pool_boundary=None)))

    def test_multiple_function_facets_permitted(self):
        self.assertEqual(self.mutated(lambda d: d["positions"][0].update(function_facets=["constitutional", "parliamentary"])), [])

    def test_invalid_date_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(observed_on="2026-02-30")))

    def test_reversed_validity_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(valid_from="2026-10-05", valid_to="2025-01-01")))

    def test_future_observation_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["positions"][0].update(observed_on="2027-01-01")))

    def test_coverage_omission_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["coverage"].pop()))

    def test_coverage_membership_rejected(self):
        self.assertTrue(self.mutated(lambda d: next(c for c in d["coverage"] if c["record_ids"]).update(record_ids=[])))

    def test_state_is_not_subordinate_commonwealth_scope(self):
        self.assertTrue(self.mutated(lambda d: next(j for j in d["jurisdictions"] if j["id"] == "NSW").update(parent_id="AU")))

    def test_jurisdiction_cycle_rejected(self):
        self.assertTrue(self.mutated(lambda d: next(j for j in d["jurisdictions"] if j["id"] == "NSW").update(parent_id="NSW")))

    def test_protected_hash_drift_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["protected_files"][0].update(sha256="0" * 64)))

    def test_protected_path_traversal_rejected(self):
        self.assertTrue(self.mutated(lambda d: d["protected_files"][0].update(path="../../elsewhere")))

    def test_same_title_is_review_warning_not_identity_constraint(self):
        data = copy.deepcopy(self.catalog)
        position = copy.deepcopy(data["positions"][0])
        position.update(id="gpo-9999", key="separately_identified_test_position")
        data["positions"].append(position)
        next(c for c in data["coverage"] if "gpo-0001" in c["record_ids"])["record_ids"].append(position["id"])
        self.assertEqual(validate_catalog(data, self.schema), [])
        self.assertEqual(len(review_warnings(data)), 1)

    def test_cli_missing_required_field_returns_structured_failure(self):
        data = copy.deepcopy(self.catalog)
        del data["positions"]
        self.assert_cli_failure(json.dumps(data))

    def test_cli_invalid_json_returns_structured_failure(self):
        self.assert_cli_failure("{not JSON")

    def assert_cli_failure(self, content):
        with tempfile.TemporaryDirectory(prefix="government-spine-test-") as directory:
            path = Path(directory) / "invalid.json"
            path.write_text(content)
            result = subprocess.run([sys.executable, str(HERE / "validate.py"), "--catalog", str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(json.loads(result.stdout)["ok"])
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
