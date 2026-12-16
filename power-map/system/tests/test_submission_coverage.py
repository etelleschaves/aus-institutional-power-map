import copy
import json
import tempfile
import unittest
from pathlib import Path

from power_map.submission_coverage import (
    build_submission_import_queue,
    validate_submission_coverage_register,
)


REGISTER = (
    Path(__file__).resolve().parents[2]
    / "05-phase2"
    / "reform"
    / "submission-coverage-register.2026-09-16.json"
)


class SubmissionCoverageTests(unittest.TestCase):
    def _write_manifest(self, manifest):
        temporary = tempfile.TemporaryDirectory()
        path = Path(temporary.name) / "coverage.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.addCleanup(temporary.cleanup)
        return path

    def test_validates_register_and_cross_checks_canonical_and_staged_batches(self):
        result = validate_submission_coverage_register(REGISTER)
        self.assertEqual(result["status"], "valid")
        self.assertEqual(
            result["counts"],
            {
                "total": 18,
                "confirmed_no_public_copy": 1,
                "duplicate": 0,
                "excluded": 0,
                "inaccessible": 0,
                "ingested": 5,
                "located": 9,
                "not_located": 3,
            },
        )
        self.assertEqual(len(result["linked_batches"]), 3)
        self.assertTrue(all(entry["ingest"] for entry in result["entries"][:5]))
        self.assertEqual(
            sum(entry["staging"] is not None for entry in result["entries"]), 9
        )

    def test_builds_deterministic_non_approving_import_queue(self):
        first = build_submission_import_queue(REGISTER)
        second = build_submission_import_queue(REGISTER)
        self.assertEqual(first, second)
        self.assertFalse(first["controls"]["auto_approves_semantic_records"])
        self.assertTrue(first["controls"]["requires_human_claim_review"])
        self.assertEqual(first["counts"]["items"], 13)
        self.assertEqual(first["counts"]["by_action"]["review_proposals"], 9)
        self.assertEqual(first["items"][0]["priority"], "high")
        self.assertEqual(first["items"][-1]["priority"], "low")

    def test_rejects_summary_count_drift(self):
        manifest = json.loads(REGISTER.read_text(encoding="utf-8"))
        manifest["expected_counts"]["located"] += 1
        with self.assertRaisesRegex(ValueError, "counts changed"):
            validate_submission_coverage_register(self._write_manifest(manifest))

    def test_rejects_ingested_entry_not_linked_to_batch(self):
        manifest = json.loads(REGISTER.read_text(encoding="utf-8"))
        changed = copy.deepcopy(manifest)
        changed["entries"][0]["ingest_ref"]["package_id"] = "missing-package"
        with self.assertRaisesRegex(ValueError, "invalid ingest_ref"):
            validate_submission_coverage_register(self._write_manifest(changed))

    def test_rejects_status_action_mismatch(self):
        manifest = json.loads(REGISTER.read_text(encoding="utf-8"))
        manifest["entries"][7]["next_action"] = "recheck_source"
        with self.assertRaisesRegex(ValueError, "invalid for located"):
            validate_submission_coverage_register(self._write_manifest(manifest))

    def test_rejects_staged_entry_not_linked_to_batch(self):
        manifest = json.loads(REGISTER.read_text(encoding="utf-8"))
        changed = copy.deepcopy(manifest)
        changed["entries"][7]["staging_ref"]["package_id"] = "missing-package"
        with self.assertRaisesRegex(ValueError, "invalid staging_ref"):
            validate_submission_coverage_register(self._write_manifest(changed))


if __name__ == "__main__":
    unittest.main()
