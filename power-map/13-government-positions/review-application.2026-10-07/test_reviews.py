"""Mutation tests for scoped acceptance, including approval-versus-hold semantics."""
import copy
import importlib.util
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("review_application_validator", HERE / "validate_reviews.py")
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.ledger = V.read(HERE / "review-ledger.json")
        self.approval = V.read(HERE / "approval.json")

    def validate(self, check_files=False):
        return V.validate(self.ledger, self.approval, check_files=check_files)

    def row(self, decision, offset=0):
        return [r for r in self.ledger["rows"] if r["decision_id"] == decision][offset]

    def test_real_files_and_all_405_claims_validate(self):
        result = self.validate(check_files=True)
        self.assertTrue(result["valid"])
        self.assertEqual(result["target_count"], 405)

    def test_independent_expected_coverage(self):
        self.assertEqual(Counter(r["decision_id"] for r in self.ledger["rows"]), {"P1": 42, "P2": 39, "P3": 4, "P4": 4, "P5": 150, "P6": 151, "P7": 9, "P8": 6})
        self.assertEqual([self.row("P1", i)["target_id"] for i in range(42)], [f"gpo-{i:04}" for i in range(588, 630)])
        self.assertEqual({r["target_id"] for r in self.ledger["rows"] if r["decision_id"] == "P4"}, {"b17-st-035", "b17-st-058", "b17-st-059", "b17-st-081"})

    def test_approved_release_labels_and_mappings(self):
        expected = [
            ("b17-st-012", "gpo-0630", "Shadow Minister for Environment"),
            ("b17-st-064", "gpo-0631", "Shadow Special Minister of State"),
            ("b17-st-076", "gpo-0632", "Shadow Minister for Urban Infrastructure and Cities"),
            ("b17-st-077", "gpo-0633", "Shadow Minister for Brisbane 2032 Olympic and Paralympic Games"),
        ]
        self.assertEqual([(self.row("P3", i)["target_id"], self.row("P3", i)["new_position_id"], self.row("P3", i)["target_label"]) for i in range(4)], expected)

    def test_all_table_labels_have_exactly_one_disposition_overlay(self):
        research = V.read(HERE / V.RESEARCH)
        admitted = {p["id"] for p in V.read(HERE / V.SHADOW)["positions"]}
        indirect = {x["id"] for x in research["table_occurrences"] if x["position_id"] in admitted and x["disposition"] == "admit"}
        direct = {r["target_id"] for r in self.ledger["rows"] if r["decision_id"] in {"P2", "P3", "P4"}}
        self.assertEqual(len(indirect), 42)
        self.assertEqual(len(direct), 47)
        self.assertFalse(indirect & direct)
        self.assertEqual(indirect | direct, {x["id"] for x in research["table_occurrences"]})

    def test_no_frozen_review_status_rewrite(self):
        for p in V.read(HERE / V.SHADOW)["positions"]:
            self.assertEqual(p["review_status"], "unreviewed")
        self.assertEqual(self.row("P1")["effect"], "accept_bounded_description")

    def test_p8_preserves_exact_claim_and_no_propagation(self):
        claims = V.read(HERE / V.TEMPORAL)["claims"]
        for i, source in enumerate(claims):
            self.assertEqual(self.row("P8", i)["accepted_claim_scope"], source["claim_scope"])
            self.assertFalse(self.row("P8", i)["propagation_authorized"])

    def test_loaded_approval_must_equal_bound_file(self):
        self.approval["unexpected"] = "An additional unbound statement"
        with self.assertRaisesRegex(ValueError, "Loaded approval differs"):
            self.validate(check_files=True)

    def test_duplicate_target_does_not_replace_omitted_target(self):
        replacement = copy.deepcopy(self.ledger["rows"][0])
        replacement["id"] = self.ledger["rows"][1]["id"]
        self.ledger["rows"][1] = replacement
        with self.assertRaises(ValueError):
            self.validate()

    def test_wrong_source_hash_rejected(self):
        self.row("P5")["target_ref"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            self.validate()

    def test_source_label_cannot_be_normalised(self):
        self.row("P5")["target_label"] = "Banks"
        with self.assertRaises(ValueError):
            self.validate()

    def test_retrieval_attempt_cannot_be_promoted_to_read(self):
        self.row("P7")["accepted_claim_scope"] = "Source read and accepted"
        with self.assertRaises(ValueError):
            self.validate()

    def test_scope_cannot_be_expanded_by_extra_field(self):
        self.row("P1")["current_status"] = "current"
        with self.assertRaises(ValueError):
            self.validate()

    def test_six_temporal_ids(self):
        self.assertEqual([self.row("P8", i)["target_id"] for i in range(6)], [f"itp-{i:03}" for i in range(1, 7)])

    def test_nine_clarification_ids(self):
        self.assertEqual([self.row("P7", i)["target_id"] for i in range(9)], [f"itc-{i:03}" for i in range(1, 10)])


def mutation_test(change):
    def test(self):
        change(self)
        with self.assertRaises((ValueError, KeyError, TypeError)):
            self.validate()
    return test


MUTATIONS = {
    "missing_target": lambda t: t.ledger["rows"].pop(),
    "extra_target": lambda t: t.ledger["rows"].append(copy.deepcopy(t.ledger["rows"][0])),
    "wrong_pointer": lambda t: t.row("P1")["target_ref"].update(pointer="/positions/1"),
    "wrong_target_id": lambda t: t.row("P5").update(target_id="new-invented-id"),
    "approval_from_p": lambda t: t.approval.update(actor={"kind": "P"}),
    "claim_human_p_review": lambda t: t.ledger["recommendation_actor"].update(human_review_claimed=True),
    "approved_partial_quote": lambda t: t.approval.update(user_statement="Approved P1"),
    "approval_wrong_date": lambda t: t.approval.update(approved_on="2026-10-08"),
    "denied_decision": lambda t: t.approval["decisions"][3].update(decision="denied"),
    "omitted_decision": lambda t: t.approval["decisions"].pop(),
    "omitted_subdecision": lambda t: t.approval["approved_p3_subdecisions"].pop(),
    "approval_identity_merge": lambda t: t.approval["boundaries"].update(identity_merges=True),
    "approval_canonical_import": lambda t: t.approval["boundaries"].update(canonical_import=True),
    "approval_individual_case": lambda t: t.approval["boundaries"].update(individual_identity_cases_approved=1),
    "approval_mcp": lambda t: t.approval["boundaries"].update(mcp_deployment=True),
    "wrong_approval_hash": lambda t: t.ledger["approval_ref"].update(sha256="0" * 64),
    "wrong_approval_pointer": lambda t: t.ledger["approval_ref"].update(pointer="/approved_recommendations"),
    "held_label_promoted": lambda t: t.row("P4").update(effect="admit_exact_description"),
    "held_label_accepted": lambda t: t.row("P4").update(accepted_disposition="accepted"),
    "hold_moved_to_p3": lambda t: t.row("P4").update(decision_id="P3"),
    "variant_alias_accepted": lambda t: t.ledger["limitations"].update(aliases_approved=True),
    "wrong_release_id": lambda t: t.row("P3").update(new_position_id="gpo-0633"),
    "wrong_release_ref": lambda t: t.row("P3")["application_ref"].update(pointer="/positions/3"),
    "wrong_release_hash": lambda t: t.row("P3")["application_ref"].update(sha256="0" * 64),
    "normalised_release_title": lambda t: t.row("P3").update(target_label="Shadow Minister for the Environment"),
    "exclusion_nonexistence": lambda t: t.row("P2").update(accepted_claim_scope="This role does not exist."),
    "membership_source_exact": lambda t: t.row("P6").update(accepted_claim_scope="Exact published title and occupied seat."),
    "decomposition_additive": lambda t: t.row("P6", 150).update(effect="accept_additive_mapping"),
    "temporal_propagation": lambda t: t.row("P8").update(propagation_authorized=True),
    "currentness_claim": lambda t: t.ledger["limitations"].update(currentness_inferred=True),
    "case_adjudicated": lambda t: t.ledger["limitations"].update(identity_cases_adjudicated=1),
    "wrong_counts": lambda t: t.ledger["counts"].update(targets=404),
    "p9_case_approval": lambda t: t.ledger.update(p9_scope="All continuity proposals approved."),
}
for name, mutation in MUTATIONS.items():
    setattr(ReviewTests, "test_reject_" + name, mutation_test(mutation))


if __name__ == "__main__":
    unittest.main()
