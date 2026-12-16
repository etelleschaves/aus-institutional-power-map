"""Behavioral and fail-closed checks for the bounded read-only CLI."""

import sys

sys.dont_write_bytecode = True

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import query


class QueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = query.load_data()

    def result(self, **kwargs):
        return query.query(self.data, **kwargs)

    def roles(self, result):
        return [role for arrangement in result["arrangements"] for role in arrangement["roles"]]

    def cli(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-B", str(HERE / "query.py"), *args], cwd=cwd, capture_output=True, text=True, timeout=30)

    def test_default_lists_two_arrangements(self):
        result = self.result()
        self.assertEqual(result["operation"], "list")
        self.assertEqual([row["id"] for row in result["arrangements"]], ["ja-arrangement-1", "ja-arrangement-2"])

    def test_counts_are_nonadditive_and_distinct(self):
        result = self.result()
        counts = result["counts"]
        self.assertEqual(counts["arrangement_descriptions"], 2)
        self.assertEqual(counts["participant_scope_assertions"], 2)
        self.assertEqual(counts["selected_role_capacity_descriptions"], 4)
        self.assertEqual(counts["actual_assignments"], 0)
        self.assertEqual(counts["accepted_underlying_office_links"], 0)
        self.assertNotIn("total", counts)
        self.assertIn("nonadditive", result["counting_caution"])

    def test_exact_id_selection(self):
        result = self.result(arrangement="ja-arrangement-2")
        self.assertEqual([row["id"] for row in result["arrangements"]], ["ja-arrangement-2"])

    def test_known_selectors_and_source_labels(self):
        for selector in ("national-cabinet", "National Cabinet", "national cabinet", "ja-arrangement-1"):
            with self.subTest(selector=selector):
                self.assertEqual(self.result(arrangement=selector)["arrangements"][0]["id"], "ja-arrangement-1")
        self.assertEqual(self.result(arrangement="basin-council")["arrangements"][0]["id"], "ja-arrangement-2")

    def test_unknown_or_partial_selector_rejected(self):
        for selector in ("cabinet", "*", "AU", "../sidecar.json", "", 1):
            with self.subTest(selector=selector), self.assertRaises(query.QueryError):
                self.result(arrangement=selector)

    def test_ambiguous_label_rejected(self):
        arrangements = [{"id": "one", "label": "Same"}, {"id": "two", "label": "Same"}]
        with self.assertRaisesRegex(query.QueryError, "Ambiguous"):
            query.resolve_arrangement(arrangements, "same")
        self.assertEqual(query.resolve_arrangement(arrangements, "one"), "one")

    def test_selector_collision_rejected(self):
        arrangements = [{"id": "ja-arrangement-1", "label": "National Cabinet"}, {"id": "other", "label": "national-cabinet"}]
        with self.assertRaisesRegex(query.QueryError, "Ambiguous"):
            query.resolve_arrangement(arrangements, "national-cabinet")

    def test_capacity_filters_descriptions_not_participant_scopes(self):
        result = self.result(capacity="chair")
        self.assertEqual(result["counts"]["selected_role_capacity_descriptions"], 2)
        self.assertEqual(result["counts"]["participant_scope_assertions"], 2)
        self.assertTrue(all(role["role_capacity_kind"] == "chair" for role in self.roles(result)))

    def test_chair_filter_retains_appointment_dependency(self):
        result = self.result(arrangement="basin-council", capacity="chair")
        roles = self.roles(result)
        self.assertEqual(len(roles), 1)
        self.assertEqual(roles[0]["dependency_rules"][0]["id"], "ja-rule-4")
        self.assertEqual(result["counts"]["additional_dependency_rules"], 1)
        self.assertTrue(any(row["claim_id"] == "ja-rule-4" for row in result["evidence"]))

    def test_bad_capacity_rejected(self):
        with self.assertRaises(query.QueryError):
            self.result(capacity="2")

    def test_q1_no_duplicate_office(self):
        result = self.result(question="Q1")
        role = self.roles(result)[0]
        self.assertEqual(role["decision_id"], "JI1")
        self.assertIsNone(role["underlying_office"]["accepted_reference"])
        self.assertIsNone(role["catalogue_position_id"])
        self.assertIn(role["underlying_office"]["eligibility_expression"], " ".join(result["answer"]))
        self.assertIn("No additional catalogue office", " ".join(result["answer"]))

    def test_q2_plural_fragment_is_not_eight_posts(self):
        result = self.result(question="Q2")
        self.assertEqual(result["counts"]["selected_role_capacity_descriptions"], 1)
        role = self.roles(result)[0]
        self.assertEqual(role["decision_id"], "JI2")
        self.assertIsNone(role["numeric_capacity"])
        scope = result["arrangements"][0]["participant_scopes"][0]
        self.assertEqual(scope["basis_kind"], "analyst_mapping_of_office_classes")
        self.assertFalse(scope["current_roster_claimed"])
        self.assertIn(scope["basis"], " ".join(result["answer"]))

    def test_q3_written_appointment_not_portfolio_inference(self):
        result = self.result(question="Q3")
        rule = self.roles(result)[0]["selection_rule"]
        self.assertEqual(rule["kind"], "written_government_appointment_rule")
        self.assertFalse(rule["actual_assignment_asserted"])
        self.assertIn(rule["description"], result["answer"])
        self.assertIn("2025-07-01", result["source_editions"][0]["edition"])
        self.assertIn("does not establish an appointment", " ".join(result["answer"]))

    def test_q4_dependency_prevents_additive_chair_count(self):
        result = self.result(question="Q4")
        chair, member = self.roles(result)
        self.assertEqual(chair["selection_rule"]["depends_on_rule"], member["selection_rule"]["id"])
        self.assertEqual(chair["dependency_rules"][0], member["selection_rule"])
        self.assertFalse(chair["overlap"]["chair_excluded_from_membership"])
        self.assertIn(member["selection_rule"]["description"], " ".join(result["answer"]))
        self.assertIn("do not establish an extra", " ".join(result["answer"]))

    def test_q5_participation_is_not_government_ownership(self):
        result = self.result(question="Q5")
        self.assertEqual(len(result["arrangements"]), 2)
        self.assertTrue(all(row["sovereign_jurisdiction_id"] is None for row in result["arrangements"]))
        self.assertIn("ownership is not asserted", " ".join(result["answer"]))
        self.assertIn("AUS is not treated as an office-bearing government", " ".join(result["answer"]))

    def test_q6_never_promotes_dates_to_currentness(self):
        result = self.result(question="Q6")
        self.assertEqual(len(result["source_editions"]), 2)
        self.assertTrue(all(role["current_status"] == "not_assessed" for role in self.roles(result)))
        self.assertTrue(all(role["valid_from"] is None and role["valid_to"] is None for role in self.roles(result)))
        self.assertIn("No current participation", " ".join(result["answer"]))
        for source in result["sources"]:
            self.assertTrue(all(not date["role_validity_inferred"] for date in source["date_observations"]))

    def test_all_questions_have_auditable_envelope(self):
        for question in query.QUESTION_SPECS:
            with self.subTest(question=question):
                result = self.result(question=question)
                self.assertEqual(result["question"]["id"], question)
                self.assertTrue(result["question"]["bounded_prompt"])
                for key in ("layer", "unit", "review_scope", "source_editions", "unknowns", "sources", "evidence"):
                    self.assertTrue(result[key], key)
                self.assertTrue(all(row["locator"] and row["origin_ref"]["sha256"] for row in result["evidence"]))
                self.assertTrue(all(role["admission_status"] == "held" and not role["case_admitted"] for role in self.roles(result)))

    def test_all_question_prompts_match_frozen_design(self):
        design = json.loads((HERE.parent / "joint-arrangement-design.2026-10-12" / "worked-examples.json").read_text())
        for row in design["query_acceptance_examples"]:
            result = self.result(question=row["id"])
            self.assertEqual(result["question"]["prompt"], row["question"])
            self.assertEqual(result["unit"], row["counting_unit"])
            self.assertNotIn(row["expected"], result["answer"])

    def test_unknown_question_and_free_text_rejected(self):
        for question in ("Q7", "q1", "Who is chair today?", ""):
            with self.subTest(question=question), self.assertRaises(query.QueryError):
                self.result(question=question)

    def test_question_cannot_change_scope_with_filters(self):
        for kwargs in ({"arrangement": "basin-council"}, {"capacity": "chair"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(query.QueryError):
                self.result(question="Q1", **kwargs)

    def test_source_locator_and_limits_are_retained(self):
        result = self.result(question="Q3")
        self.assertEqual({row["id"] for row in result["sources"]}, {"ji-s03", "ji-s08"})
        self.assertTrue(any("clause 8(1)" in row["locator"] for row in result["evidence"]))
        self.assertTrue(any("clause 8 establishment" in unknown for unknown in result["unknowns"]))

    def test_scope_relation_is_not_participant_census(self):
        result = self.result()
        for arrangement in result["arrangements"]:
            for scope in arrangement["participant_scopes"]:
                self.assertEqual(scope["source_universe_relation"], "context_association_not_participant_enumeration")
        self.assertIn("not a participant-government census", query.render_text(result))

    def test_results_are_deterministic(self):
        first = json.dumps(self.result(question="Q4"), sort_keys=True)
        self.assertEqual(first, json.dumps(self.result(question="Q4"), sort_keys=True))
        self.assertEqual(query.render_text(self.result()), query.render_text(self.result()))

    def test_query_does_not_mutate_input(self):
        data = deepcopy(self.data)
        before = deepcopy(data)
        result = query.query(data)
        result["arrangements"][0]["label"] = "mutated output"
        self.assertEqual(data, before)

    def test_changed_fixture_title_rejected(self):
        data = deepcopy(self.data)
        data["arrangements"][0]["label"] = "Invented body"
        with self.assertRaisesRegex(query.QueryError, "validation failed"):
            query.query(data)

    def test_actual_assignment_mutation_rejected(self):
        data = deepcopy(self.data)
        data["selection_rules"][3]["actual_assignment_asserted"] = True
        with self.assertRaises(query.QueryError):
            query.query(data, question="Q3")

    def test_accepted_identity_mutation_rejected(self):
        data = deepcopy(self.data)
        data["office_eligibilities"][0]["accepted_reference"] = "gpo-0001"
        with self.assertRaises(query.QueryError):
            query.query(data, question="Q1")

    def test_missing_fixture_section_rejected(self):
        data = deepcopy(self.data)
        del data["sources"]
        with self.assertRaises(query.QueryError):
            query.query(data)

    def test_validation_exception_is_fail_closed(self):
        with patch("validate_sidecar.validate_data", side_effect=RuntimeError("unavailable")):
            with self.assertRaisesRegex(query.QueryError, "could not complete"):
                self.result()

    def test_cli_json_runs_from_outside_package(self):
        process = self.cli("--question", "Q3", "--json", cwd="/private/tmp")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout)["question"]["id"], "Q3")
        self.assertEqual(process.stderr, "")

    def test_cli_default_text_is_legible_and_bounded(self):
        process = self.cli("--arrangement", "national-cabinet", "--capacity", "member")
        self.assertEqual(process.returncode, 0, process.stderr)
        for text in ("Layer:", "Unit:", "Review scope", "JI2 HELD", "Frozen source editions:", "Sources and claim locators:", "Unknowns and limits:"):
            self.assertIn(text, process.stdout)
        self.assertNotIn("JI1 HELD", process.stdout)

    def test_cli_bad_selectors_exit_nonzero(self):
        for args in (("--arrangement", "unknown"), ("--question", "Q7"), ("--capacity", "observer"), ("--question", "Q3", "--capacity", "chair"), ("--list", "--question", "Q1")):
            with self.subTest(args=args):
                process = self.cli(*args)
                self.assertEqual(process.returncode, 2)
                self.assertEqual(process.stdout, "")
                self.assertTrue(process.stderr)

    def test_cli_cannot_skip_validation_or_select_external_input(self):
        for option in ("--skip-check", "--skip-validation", "--input", "--data", "--serve", "--deploy", "--ques"):
            with self.subTest(option=option):
                process = self.cli(option)
                self.assertEqual(process.returncode, 2)
                self.assertEqual(process.stdout, "")

    def test_cli_help_describes_bounded_queries(self):
        process = self.cli("--help")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("Q1,Q2,Q3,Q4,Q5,Q6", process.stdout)
        self.assertIn("not arbitrary natural language", " ".join(process.stdout.split()))

    def test_cli_does_not_write_local_files(self):
        def snapshot():
            return {str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in HERE.rglob("*") if path.is_file()}
        before = snapshot()
        process = self.cli("--list", "--json")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(snapshot(), before)


if __name__ == "__main__":
    unittest.main()
