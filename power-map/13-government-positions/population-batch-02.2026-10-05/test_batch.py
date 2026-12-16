"""Adversarial checks for additive population, body-index accounting and provenance."""

import copy
import unittest

from validate_batch import load_bundle, validate_bundle


class PopulationBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

    def mutate(self, action):
        bundle = copy.deepcopy(self.bundle)
        action(bundle)
        return validate_bundle(bundle)

    def linked_row(self, bundle):
        return next(r for r in bundle["universe"]["rows"] if r["context_ids"])

    def test_bundle_passes(self):
        self.assertEqual(validate_bundle(self.bundle), [])

    def test_missing_index_row_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"].pop()))

    def test_duplicate_index_label_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"][1].update(label=b["universe"]["rows"][0]["label"])))

    def test_bad_index_sequence_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"][1].update(row_number=1)))

    def test_national_completion_claim_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"].update(national_completion_percentage=100)))

    def test_canonical_link_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"][0].update(canonical_entity_id="ent-fake")))

    def test_holder_field_in_research_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["departments"]["position_seeds"][0].update(holder="not permitted")))

    def test_holder_field_in_index_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"][0].update(holder="not permitted")))

    def test_missing_context_rejected(self):
        self.assertTrue(self.mutate(lambda b: self.linked_row(b).update(context_ids=["gpb-9999"])))

    def test_missing_position_link_rejected(self):
        self.assertTrue(self.mutate(lambda b: self.linked_row(b).update(position_ids=[])))

    def test_false_position_coverage_rejected(self):
        self.assertTrue(self.mutate(lambda b: self.linked_row(b).update(position_coverage="complete")))

    def test_parent_row_change_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["positions"][0].update(title="Changed old title")))

    def test_parent_hash_drift_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64)))

    def test_parent_path_escape_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(path="../../outside")))

    def test_lost_research_seed_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["boards"]["position_seeds"].pop()))

    def test_new_position_count_inflation_rejected(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["source_row_accounting"].update(total_new_positions=999)))

    def test_defence_not_counted_as_new(self):
        self.assertTrue(self.mutate(lambda b: next(r for r in b["manifest"]["department_secretary_dispositions"] if r["disposition"] == "existing_position_reused").update(disposition="new_position")))

    def test_advisory_council_not_governing(self):
        self.assertTrue(self.mutate(lambda b: next(p for p in b["catalog"]["positions"] if p["key"] == "au_nhmrc_council_chair").update(function_facets=["administration"])))

    def test_source_evidence_preserved(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["boards"]["position_seeds"][0].update(locator="Different evidence")))

    def test_unread_source_cannot_support_position(self):
        self.assertTrue(self.mutate(lambda b: next(s for s in b["catalog"]["sources"] if s["id"] == "batch2-secretaries").update(access_state="discovery_only")))


if __name__ == "__main__":
    unittest.main()
