"""Mutation checks keep the readable research exercise explicitly bounded."""
import copy
import unittest
import validate_assessment as check


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projection = check.evidence.build()
        cls.case = check.read("case-assessment.json")
        cls.follow_on = check.read("ndis-pricing-follow-on.json")

    def test_actual_assessment(self):
        check.check_assessment(self.case, self.follow_on, self.projection)

    def test_reject_case_promotions(self):
        mutations = [
            lambda d: d["controls"].update(phase4_exit_passed=True),
            lambda d: d["controls"].update(canonical_writes=1),
            lambda d: d["questions"][3].update({"2026_positions_reused_as_2021": True}),
            lambda d: d["local_observations"][0].update(position_or_influence_inferred=True),
            lambda d: d["local_observations"][1].update(canonical_relationship_created=True),
            lambda d: d["local_observations"][2].update(consecutive_fail_assessments_for_restriction=1),
            lambda d: d["outcome_limits"].update(products=81),
            lambda d: d["outcome_limits"].update(absence_interpreted_as_exit=True),
            lambda d: d["connective_review_candidates"][0].update(applied=True),
            lambda d: d["discovery_only"][0].update(search_excerpts_promoted_to_findings=True),
            lambda d: d["questions"][0].update(evidence=["invented"]),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                document = copy.deepcopy(self.case)
                mutate(document)
                with self.assertRaises(ValueError):
                    check.check_assessment(document, self.follow_on, self.projection)

    def test_reject_follow_on_promotions(self):
        mutations = [
            lambda d: d.update(canonical_import_allowed=True),
            lambda d: d.update(source_material_reuse_clearance=True),
            lambda d: d["selected_case"].update(october_instrument_substitution_allowed=True),
            lambda d: d["selected_case"]["consultation_dates"].update(actual_provider_closing_date="2024-03-10"),
            lambda d: d["sources"][-1].update(verified_paraphrase="Unopened document finding"),
            lambda d: d["selected_case"]["questions"][4].update(question="What caused the outcome?"),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                document = copy.deepcopy(self.follow_on)
                mutate(document)
                with self.assertRaises(ValueError):
                    check.check_assessment(self.case, document, self.projection)

    def test_lock_population_is_exact(self):
        entries = [{"path": name, "sha256": "a" * 64} for name in check.LOCKED_FILES]
        check.check_lock_entries(entries)
        for changed in (entries[:-1], entries + entries[:1], entries + [{"path": "/tmp/unrelated", "sha256": "a" * 64}]):
            with self.subTest(entries=len(changed)):
                with self.assertRaises(ValueError):
                    check.check_lock_entries(changed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
