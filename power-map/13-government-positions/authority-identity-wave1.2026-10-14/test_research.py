import copy
import unittest
from validate_research import HERE, STUDIES, pointer, read, validate_study


class ResearchContractTests(unittest.TestCase):
    def setUp(self):
        self.d = read(HERE / "nsw-assembly" / "findings.json")

    def test_all_study_contracts(self):
        for name in STUDIES:
            self.assertEqual(validate_study(read(HERE / name / "findings.json")), [], name)

    def test_unknown_evidence_source_rejected(self):
        self.d["findings"][0]["evidence"][0]["source_id"] = "unknown"
        self.assertTrue(validate_study(self.d))

    def test_missing_locator_rejected(self):
        del self.d["findings"][0]["evidence"][0]["locator"]
        self.assertTrue(validate_study(self.d))

    def test_applied_recommendation_rejected(self):
        self.d["recommendations"][0]["applied"] = True
        self.assertTrue(validate_study(self.d))

    def test_user_approval_not_invented(self):
        self.d["recommendations"][0]["approval_actor"] = "user"
        self.assertTrue(validate_study(self.d))

    def test_canonical_id_not_allocated(self):
        self.d["position_candidates"][0]["canonical_entity_id"] = "entity-new"
        self.assertTrue(validate_study(self.d))

    def test_holder_data_rejected(self):
        self.d["position_candidates"][0]["holder_names"] = ["synthetic-test"]
        self.assertTrue(validate_study(self.d))

    def test_duplicate_source_rejected(self):
        self.d["sources"].append(copy.deepcopy(self.d["sources"][0]))
        self.assertTrue(validate_study(self.d))

    def test_coverage_denominator_rejected(self):
        self.d["coverage"]["denominator"] += 1
        self.assertTrue(validate_study(self.d))

    def test_missing_candidate_disposition_rejected(self):
        d = read(HERE / "nsw-local-court" / "findings.json")
        d["coverage"]["candidates"].pop()
        self.assertTrue(validate_study(d))

    def test_pointer_escaping(self):
        self.assertEqual(pointer({"a/b": {"~": ["ok"]}}, "/a~1b/~0/0"), "ok")

    def test_mutation_boundary_rejected(self):
        self.d["boundaries"]["catalogue_changed"] = True
        self.assertTrue(validate_study(self.d))


if __name__ == "__main__":
    unittest.main()
