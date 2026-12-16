"""Fail-closed research planning: evidence and identities are not approvals."""
import copy
import json
import unittest

from power_map.appointments_research import CAPTURE, DOMAIN, make_plan, validate_research


class AppointmentsResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.capture = json.loads((CAPTURE / "appointments-review-package.json").read_text())
        cls.research = json.loads((DOMAIN / "review/appointments-research.2026-10-01.json").read_text())
        cls.baseline = json.loads((DOMAIN / "review/canonical-baseline.2026-10-01.json").read_text())

    def validate(self, research=None, baseline=None):
        return validate_research(self.capture, research or self.research, baseline or self.baseline)

    def test_complete_populations_and_explicit_holds(self):
        result = self.validate()
        self.assertEqual(result["occupied_rows"], 42)
        self.assertEqual(result["recommended_people"], 38)
        self.assertEqual(result["vacancies_preserved"], 2)
        self.assertEqual(result["dispositions"], {"recommend_retain": 35, "recommend_correction": 1, "hold": 6})

    def test_plan_is_not_apply_manifest_or_verified_graph(self):
        plan = make_plan(self.capture, self.research, self.baseline)
        self.assertEqual(plan["proposed_entity_count"], 43)
        self.assertIsNone(plan["approval"])
        self.assertTrue(all(not v for v in plan["release"].values()))
        self.assertEqual(len({r["proposed_person_id"] for r in plan["candidate_rows"]}), 38)
        self.assertEqual(sum(r["eligible_after_human_approval"] for r in plan["candidate_rows"]), 36)
        self.assertTrue(all(r["review_status"] == "proposed" for r in plan["candidate_rows"]))
        self.assertTrue(all(r["predicate"] == "MEMBER_OF" for r in plan["candidate_rows"]))
        self.assertNotIn("manifest_id", plan)
        self.assertEqual(plan, make_plan(self.capture, self.research, self.baseline))

    def test_no_sentinel_or_conflict_interval_escapes_hold(self):
        plan = make_plan(self.capture, self.research, self.baseline)
        held = [r for r in plan["candidate_rows"] if r["disposition"] == "hold"]
        self.assertEqual(len(held), 6)
        self.assertTrue(all(r["interval"] is None and not r["eligible_after_human_approval"] for r in held))
        self.assertEqual(sum(r["source_interval"]["to"] == "2099-01-01" for r in held), 4)

    def test_correction_preserves_original_and_needs_two_sources(self):
        plan = make_plan(self.capture, self.research, self.baseline)
        corrected = next(r for r in plan["candidate_rows"] if r["disposition"] == "recommend_correction")
        self.assertEqual(corrected["recommended_name"], "Renée Fry-McKibbin")
        self.assertEqual(corrected["source_interval"]["to"], "2028-02-28")
        self.assertEqual(corrected["interval"]["to"], "2030-02-28")
        research = copy.deepcopy(self.research)
        next(r for r in research["rows"] if r["disposition"] == "recommend_correction")["evidence"] = [research["rows"][0]["evidence"][0]]
        with self.assertRaises(ValueError):
            self.validate(research)

    def test_missing_duplicate_and_falsely_bound_rows_fail(self):
        for mutation in ("missing", "duplicate", "hash", "ordinal"):
            r = copy.deepcopy(self.research)
            if mutation == "missing":
                r["rows"].pop()
            elif mutation == "duplicate":
                r["rows"][1] = copy.deepcopy(r["rows"][0])
            elif mutation == "hash":
                r["rows"][0]["source_row_sha256"] = "0" * 64
            else:
                r["rows"][0]["row_number"] += 1
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)

    def test_missing_evidence_unknown_source_or_blank_anchor_fail(self):
        for mutation in ("missing", "unknown", "blank"):
            r = copy.deepcopy(self.research)
            if mutation == "missing":
                r["rows"][0]["evidence"] = []
            elif mutation == "unknown":
                r["rows"][0]["evidence"][0]["source_id"] = "invented"
            else:
                r["rows"][0]["evidence"][0]["locator"] = ""
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)

    def test_false_approval_and_release_fail(self):
        for mutation in ("approval", "row", "group", "mcp"):
            r = copy.deepcopy(self.research)
            if mutation == "approval":
                r["approval"] = {"reviewer": "invented"}
            elif mutation == "row":
                r["rows"][0]["human_decision"] = "approve"
            elif mutation == "group":
                r["identity_groups"][0]["human_decision"] = "approve"
            else:
                r["release"]["mcp_deploy"] = True
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)

    def test_name_only_merge_and_unresolved_group_fail(self):
        for mutation in ("no_evidence", "no_group", "different_name"):
            r = copy.deepcopy(self.research)
            if mutation == "no_evidence":
                r["identity_groups"][0]["evidence"] = []
            elif mutation == "no_group":
                r["identity_groups"].pop()
            else:
                r["identity_groups"][0]["name"] = "Different person"
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)

    def test_date_normalization_cannot_clear_sentinel_or_change_retain(self):
        for mutation in ("sentinel", "retain", "hold"):
            r = copy.deepcopy(self.research)
            if mutation == "sentinel":
                d = next(d for d in r["rows"] if d["recommended_name"] == "Brad Jones")
                d.update(disposition="recommend_correction", recommended_interval={"from": "2024-01-16", "to": "2030-01-01"})
            elif mutation == "retain":
                r["rows"][0]["recommended_interval"]["to"] = "2030-01-01"
            else:
                d = next(d for d in r["rows"] if d["disposition"] == "hold")
                d["recommended_interval"] = {"from": "2024-01-01", "to": "2025-01-01"}
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)

    def test_changed_person_population_requires_fresh_reconciliation(self):
        baseline = copy.deepcopy(self.baseline)
        baseline["entities"].append({"entity_id": "ent-new", "entity_type": "person"})
        with self.assertRaises(ValueError):
            self.validate(baseline=baseline)

    def test_body_does_not_merge_with_parent_or_lose_evidence(self):
        for mutation in ("merge", "missing", "parent"):
            r = copy.deepcopy(self.research)
            if mutation == "merge":
                r["bodies"][0]["proposed_id"] = r["bodies"][0]["parent_canonical_id"]
            elif mutation == "missing":
                r["bodies"][0]["evidence"] = []
            else:
                r["bodies"][0]["parent_canonical_id"] = "ent-missing"
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.validate(r)


if __name__ == "__main__":
    unittest.main()
