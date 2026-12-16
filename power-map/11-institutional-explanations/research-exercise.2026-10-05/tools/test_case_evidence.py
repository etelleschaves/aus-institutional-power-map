"""Offline controls for frozen evidence and non-destructive projection writes."""
import copy
from pathlib import Path
import tempfile
import unittest

import build_case_evidence as case


class CaseEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot, cls.model, cls.hashes = case.load_inputs()
        cls.projection = case.project(cls.snapshot, cls.model, cls.hashes)

    def test_frozen_inputs_and_all_archived_sources(self):
        self.assertEqual(self.hashes[case.SNAPSHOT], case.SNAPSHOT_SHA)
        self.assertEqual(len(self.projection["canonical_records"]["milestone_events"]), 7)
        self.assertEqual(len(self.projection["canonical_records"]["relationships"]), 3)
        self.assertTrue(self.projection["archived_source_byte_checks"])

    def test_seed_hash_drift_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["snapshotSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "seed drift"):
            case.validate_structure(self.snapshot, model)
        with self.assertRaisesRegex(ValueError, "hash drift"):
            case.read_checked(case.ROOT / case.SNAPSHOT, "0" * 64, "seed")

    def test_outcome_count_drift_is_rejected(self):
        model = copy.deepcopy(self.model)
        model["outcomes"].pop()
        with self.assertRaisesRegex(ValueError, "Product count drift"):
            case.validate_structure(self.snapshot, model)

    def test_claim_period_drift_is_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["tables"]["claims"][0]["reform_id"] = case.REFORM
        with self.assertRaisesRegex(ValueError, "Claim period/scope drift"):
            case.validate_structure(snapshot, self.model)
        snapshot["tables"]["claims"][0]["reform_id"] = case.LATER_REFORM
        snapshot["tables"]["claims"][0]["valid_from"] = "2021-06-22"
        with self.assertRaisesRegex(ValueError, "Claim period/date drift"):
            case.validate_structure(snapshot, self.model)

    def test_source_hash_drift_is_rejected(self):
        source = copy.deepcopy(self.projection["canonical_records"]["evidence_sources"][0])
        source["content_hash"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "Archived source.*hash drift"):
            case.verify_sources([source])

    def test_aggregate_event_is_not_an_81st_product(self):
        self.assertEqual(len(self.projection["canonical_records"]["product_result_events"]), 80)
        self.assertNotIn(case.AGGREGATE, {r["eventId"] for r in self.model["outcomes"]})
        self.assertFalse(self.projection["scope"]["aggregate_event_is_additional_product"])

    def test_original_fields_and_review_states_are_not_promoted(self):
        selected = self.projection["canonical_records"]
        for output_key, input_key, key in (("entities", "entities", "entity_id"),
                                           ("milestone_events", "events", "event_id"),
                                           ("product_result_events", "events", "event_id"),
                                           ("relationships", "relationships", "relationship_id"),
                                           ("evidence_sources", "evidence_sources", "evidence_source_id")):
            originals = case.indexed(self.snapshot["tables"][input_key], key)
            for record in selected[output_key]:
                self.assertEqual(record, originals[record[key]])
        self.assertTrue(any(s["review_status"] == "proposed" for s in selected["evidence_sources"]))

    def test_no_causal_or_lifecycle_promotion(self):
        interpretation = self.projection["interpretation"]
        self.assertEqual(interpretation["causal_conclusions"], [])
        self.assertEqual(interpretation["lifecycle_conclusions"], [])
        self.assertEqual(self.projection["historical_product_outcomes"], self.model)
        self.assertEqual(self.projection["position_coverage"]["2021_position_claims"], 0)
        self.assertEqual(self.projection["position_coverage"]["2026_position_claims"], 51)

    def test_source_traversal_and_symlinks_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            with self.assertRaisesRegex(ValueError, "Unsafe relative"):
                case.safe_path(base, "../escape")
            (base / "link").symlink_to(case.ROOT)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                case.safe_path(base, "link/anything")

    def test_write_new_or_identical_only_and_seal_blocks_write(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory).resolve()
            self.assertEqual(case.write_once(packet, b"original"), "created")
            self.assertEqual(case.write_once(packet, b"original"), "existing_byte_identical")
            with self.assertRaisesRegex(ValueError, "no overwrite"):
                case.write_once(packet, b"changed")
            self.assertEqual((packet / "evidence-bindings.json").read_bytes(), b"original")
            (packet / "packet-lock.json").touch()
            with self.assertRaisesRegex(ValueError, "sealed"):
                case.write_once(packet, b"original")

    def test_output_symlink_is_never_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory).resolve()
            (packet / "evidence-bindings.json").symlink_to(case.ROOT / case.SNAPSHOT)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                case.write_once(packet, b"anything")


if __name__ == "__main__":
    unittest.main()
