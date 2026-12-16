import unittest
import validate_acceptance as v


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.approval = v.read(v.HERE / "approval.json")
        self.ledger = v.read(v.HERE / "acceptance-ledger.json")

    def check(self, message):
        self.assertIn(message, v.validate_ledger(self.ledger, self.approval))

    def test_exact_acceptance(self):
        self.assertEqual(v.validate_ledger(self.ledger, self.approval), [])

    def test_missing_decision(self):
        self.ledger["rows"].pop()
        self.check("Decision coverage mismatch")

    def test_duplicate_decision(self):
        self.ledger["rows"][1] = self.ledger["rows"][0]
        self.check("Decision coverage mismatch")

    def test_scope_drift(self):
        self.ledger["rows"][0]["accepted_scope"] = "Merge all judicial offices"
        self.check("Accepted scope drift")

    def test_wrong_user_quote(self):
        self.approval["user_instruction"] = "apply everything"
        self.check("User instruction mismatch")

    def test_wrong_actor(self):
        self.ledger["approval_actor"] = "P"
        self.check("Wrong approval actor")

    def test_no_human_review_claim(self):
        self.approval["recommendation_actor"]["human_review_claimed"] = True
        self.check("Reviewer attribution changed")

    def test_index_hash_mismatch(self):
        self.approval["approved_review_index"]["sha256"] = "0" * 64
        self.check("Approved index binding mismatch")

    def test_study_hash_mismatch(self):
        self.ledger["rows"][0]["study_ref"]["sha256"] = "0" * 64
        self.check("Study binding mismatch")

    def test_wrong_study_pointer(self):
        self.ledger["rows"][0]["study_ref"]["pointer"] = "/recommendations/1"
        self.check("Unresolved study binding")

    def test_wrong_existing_study_pointer(self):
        self.ledger["rows"][1]["study_ref"]["pointer"] = "/recommendations/1"
        self.check("Study binding mismatch")

    def test_source_unresolved_snapshot_retained(self):
        self.ledger["rows"][0]["source_unresolved_snapshot"].pop()
        self.check("Source question snapshot changed")

    def test_source_gap_snapshot_retained(self):
        self.ledger["rows"][1]["source_gaps_snapshot"].pop()
        self.check("Source question snapshot changed")

    def test_substantive_unresolved_retained(self):
        self.ledger["rows"][0]["retained_unresolved"].pop()
        self.check("Substantive questions changed")

    def test_gap_status_mapping(self):
        self.ledger["rows"][1]["gap_dispositions"][0]["current_status"] = "resolved"
        self.check("Gap disposition mismatch")

    def test_no_substantive_gap_closed(self):
        self.ledger["rows"][3]["gap_dispositions"][0]["substantive_gap_closed"] = True
        self.check("Gap disposition mismatch")

    def test_source_limits_retained(self):
        self.ledger["rows"][1]["retained_source_limits"][0]["limits"] = []
        self.check("Source limits changed")

    def test_source_visual_status_retained(self):
        self.ledger["rows"][1]["retained_source_limits"][0]["visual_status"] = "all_pages_verified"
        self.check("Source limits changed")

    def test_source_edition_retained(self):
        self.ledger["rows"][3]["retained_source_limits"][1]["edition"]["edition_alignment_verified"] = True
        self.check("Source limits changed")

    def test_trigger_retained(self):
        self.ledger["rows"][0]["reconsideration_trigger"] = ""
        self.check("Reconsideration trigger changed")

    def test_current_acceptance_status(self):
        self.ledger["rows"][0]["research_status"] = "pending"
        self.check("Incorrect current acceptance status")

    def test_bounded_comparison_resolved(self):
        self.ledger["resolved_research_comparisons"] = []
        self.check("Research comparisons not resolved exactly")

    def test_no_remaining_pending_decisions(self):
        self.ledger["remaining_pending_decisions_in_this_package"] = ["LCF1"]
        self.check("Research comparisons not resolved exactly")

    def test_prior_update_coverage(self):
        self.ledger["prior_research_updates"].pop()
        self.check("Prior research update coverage mismatch")

    def test_prior_acceptance_pointer(self):
        self.ledger["prior_research_updates"][0]["prior_acceptance_ref"]["pointer"] = "/rows/4"
        self.check("Prior acceptance binding mismatch")

    def test_prior_scope_snapshot(self):
        self.ledger["prior_research_updates"][0]["prior_scope_snapshot"] = ""
        self.check("Prior accepted scope changed")

    def test_lc2_evidence_pointer(self):
        self.ledger["prior_research_updates"][0]["prior_evidence_gap_ref"]["pointer"] = "/gaps/1"
        self.check("Prior LC2 evidence binding mismatch")

    def test_lc2_date(self):
        self.ledger["prior_research_updates"][0]["research_transition_date"] = "2026-03-27"
        self.check("Bounded Chief-office resolution changed")

    def test_lc2_status(self):
        self.ledger["prior_research_updates"][0]["current_evidence_gap_status"] = "unresolved"
        self.check("Bounded Chief-office resolution changed")

    def test_lc2_scope(self):
        self.ledger["prior_research_updates"][0]["current_treatment"] = "All magistrate offices merged"
        self.check("Bounded Chief-office resolution changed")

    def test_prior_status_retained(self):
        self.ledger["prior_research_updates"][3]["current_research_status"] = "purchasing_authority_established"
        self.check("Prior research status mismatch")

    def test_no_application(self):
        self.ledger["rows"][0]["canonical_applied"] = True
        self.check("Application boundary crossed")

    def test_no_prior_application(self):
        self.ledger["prior_research_updates"][0]["canonical_applied"] = True
        self.check("Application boundary crossed")

    def test_global_holds_retained(self):
        self.ledger["retained_global_holds"].pop()
        self.check("Global holds changed")

    def test_no_hold_release(self):
        self.ledger["rows"][0]["global_holds_released"] = ["JI1"]
        self.check("Application boundary crossed")

    def test_no_outreach(self):
        self.approval["boundaries"]["outreach"] = True
        self.check("Application boundary crossed")

    def test_no_holders(self):
        self.ledger["boundaries"]["holder_records_added"] = 1
        self.check("Application boundary crossed")

    def test_malformed_pointer_fails_closed(self):
        self.ledger["rows"][0]["study_ref"]["pointer"] = "/recommendations/-1"
        self.check("Unresolved study binding")

    def test_path_escape_fails_closed(self):
        self.ledger["rows"][0]["study_ref"]["path"] = "../outside.json"
        self.check("Malformed reference")


if __name__ == "__main__":
    unittest.main()
