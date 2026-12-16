import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from power_map.db import POWER_MAP_ROOT


class CommonwealthAppointmentsPilotScopeTests(unittest.TestCase):
    def setUp(self):
        self.scope_path = (
            POWER_MAP_ROOT
            / "09-appointments-interlocks"
            / "commonwealth-appointments-pilot-scope.v0.1.0.json"
        )
        self.schema_path = (
            POWER_MAP_ROOT
            / "01-ontology"
            / "schemas"
            / "commonwealth_appointments_pilot_scope.schema.v0.1.0.json"
        )
        self.scorecard_path = (
            POWER_MAP_ROOT
            / "09-appointments-interlocks"
            / "domain-3-selection-scorecard.2026-09-27.json"
        )

    def test_scope_validates_and_retains_population_boundary(self):
        schema = json.loads(self.schema_path.read_text(encoding="utf-8"))
        scope = json.loads(self.scope_path.read_text(encoding="utf-8"))

        Draft202012Validator.check_schema(schema)
        Draft202012Validator(
            schema,
            format_checker=FormatChecker(),
        ).validate(scope)

        pages = scope["source"]["pages"]
        self.assertEqual(len(pages), 5)
        self.assertEqual(sum(p["expected_occupied_rows"] for p in pages), 42)
        self.assertEqual(sum(p["expected_vacancy_rows"] for p in pages), 2)
        self.assertEqual(scope["population"]["expected_totals"]["occupied_rows"], 42)

    def test_mapping_uses_only_existing_predicates_and_blocks_generic_director_edge(self):
        scope = json.loads(self.scope_path.read_text(encoding="utf-8"))
        vocabulary = json.loads(
            (
                POWER_MAP_ROOT
                / "01-ontology"
                / "controlled-vocabulary.v0.2.0.json"
            ).read_text(encoding="utf-8")
        )

        allowed = {predicate["name"] for predicate in vocabulary["predicates"]}
        mapped = {
            relationship["predicate"]
            for relationship in scope["canonical_mapping"]["relationships"]
        }
        self.assertEqual(mapped, {"MEMBER_OF", "HOLDS_OFFICE", "APPOINTS"})
        self.assertTrue(mapped <= allowed)

        shared = scope["canonical_mapping"]["derived_application_views"][0]
        self.assertEqual(shared["name"], "shared_appointee")
        self.assertFalse(shared["canonical_relationship_created"])
        self.assertIn("SHARES_DIRECTOR_WITH", shared["prohibited_label"])

    def test_scorecard_is_reproducible_and_recommends_appointments(self):
        scorecard = json.loads(self.scorecard_path.read_text(encoding="utf-8"))
        weights = {criterion["id"]: criterion["weight"] for criterion in scorecard["criteria"]}
        self.assertEqual(sum(weights.values()), 100)
        self.assertEqual(scorecard["weight_total"], 100)

        for candidate in scorecard["candidates"]:
            calculated = sum(
                weights[criterion_id] * rating / 5
                for criterion_id, rating in candidate["ratings"].items()
            )
            self.assertEqual(set(candidate["ratings"]), set(weights))
            self.assertAlmostEqual(candidate["weighted_score"], calculated, places=8)

        ranked = sorted(
            scorecard["candidates"],
            key=lambda candidate: candidate["weighted_score"],
            reverse=True,
        )
        self.assertEqual(ranked[0]["id"], "treasury_portfolio_current_appointments")
        self.assertEqual(
            scorecard["recommendation"]["candidate_id"],
            ranked[0]["id"],
        )

    def test_release_gates_prevent_premature_execution(self):
        scope = json.loads(self.scope_path.read_text(encoding="utf-8"))
        gates = scope["release_gates"]
        self.assertTrue(gates["coworker_scope_approval_required"])
        for name, value in gates.items():
            if name != "coworker_scope_approval_required":
                self.assertFalse(value, name)


if __name__ == "__main__":
    unittest.main()
