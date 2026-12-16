"""In-memory tamper fixtures; no accepted data or source files are modified."""
import copy
import unittest
from unittest.mock import patch

import validate_acceptance as v


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.approval = v.read(v.HERE / "approval.json")
        self.ledger = v.read(v.HERE / "acceptance-ledger.json")

    def check(self, message):
        self.assertIn(message, v.validate_ledger(self.ledger, self.approval))

    def test_exact_acceptance(self):
        self.assertEqual(v.validate_ledger(self.ledger, self.approval), [])

    def test_full_package_preservation(self):
        result = v.validate()
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["protected_prior_files_verified"], 640)
        self.assertEqual(result["canonical_components_verified"], 14)
        self.assertEqual(result["accepted_research_dispositions"], 3)
        self.assertEqual(result["retained_study_gaps"], 9)
        self.assertEqual(result["prior_research_updates_verified"], 4)
        self.assertEqual(result["prior_gap_updates_verified"], 7)

    def test_missing_decision(self):
        self.ledger["rows"].pop()
        self.check("Decision coverage mismatch")

    def test_duplicate_decision(self):
        self.ledger["rows"][1] = self.ledger["rows"][0]
        self.check("Decision coverage mismatch")

    def test_decision_order(self):
        self.approval["approved_decision_ids"].reverse()
        self.check("Decision coverage mismatch")

    def test_scope_drift(self):
        self.ledger["rows"][2]["accepted_scope"] = "Certify the complete Assembly reply-publication chain"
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

    def test_wrong_date(self):
        self.approval["recorded_on"] = "2026-10-14"
        self.check("Package acceptance status mismatch")

    def test_index_hash_mismatch(self):
        self.approval["approved_review_index"]["sha256"] = "0" * 64
        self.check("Approved index binding mismatch")

    def test_decision_sheet_mismatch(self):
        self.approval["approved_decision_sheet"]["sha256"] = "0" * 64
        self.check("Approved decision sheet binding mismatch")

    def test_study_hash_mismatch(self):
        self.ledger["rows"][0]["study_ref"]["sha256"] = "0" * 64
        self.check("Study binding mismatch")

    def test_wrong_study_pointer(self):
        self.ledger["rows"][0]["study_ref"]["pointer"] = "/recommendations/1"
        self.check("Unresolved study binding")

    def test_wrong_existing_study(self):
        self.ledger["rows"][1]["study_ref"] = copy.deepcopy(self.ledger["rows"][0]["study_ref"])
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
        self.ledger["rows"][2]["gap_dispositions"][0]["substantive_gap_closed"] = True
        self.check("Gap disposition mismatch")

    def test_gap_closed_requires_boolean(self):
        self.ledger["rows"][2]["gap_dispositions"][0]["substantive_gap_closed"] = 0
        self.check("Gap disposition mismatch")

    def test_source_limits_retained(self):
        self.ledger["rows"][1]["retained_source_limits"][0]["limits"] = []
        self.check("Source limits changed")

    def test_source_visual_status_retained(self):
        self.ledger["rows"][1]["retained_source_limits"][0]["visual_status"] = "all_pages_verified"
        self.check("Source limits changed")

    def test_source_edition_retained(self):
        self.ledger["rows"][2]["retained_source_limits"][0]["edition"] = "Verified for 6 August 2026"
        self.check("Source limits changed")

    def test_trigger_retained(self):
        self.ledger["rows"][0]["reconsideration_trigger"] = ""
        self.check("Reconsideration trigger changed")

    def test_current_acceptance_status(self):
        self.ledger["rows"][0]["research_status"] = "pending"
        self.check("Incorrect current acceptance status")

    def test_no_remaining_pending_decisions(self):
        self.ledger["remaining_pending_decisions_in_this_package"] = ["PE1"]
        self.check("Unrecorded acceptance decision")

    def test_chain_incomplete(self):
        self.ledger["operational_authority_chain_complete"] = True
        self.check("Operational or currentness boundary crossed")

    def test_no_current_authority_certificate(self):
        self.ledger["current_authority_certified"] = True
        self.check("Operational or currentness boundary crossed")

    def test_catalogue_count(self):
        self.ledger["catalogue_description_count"] = 676
        self.check("Catalogue count changed")

    def test_prior_update_coverage(self):
        self.ledger["prior_research_updates"].pop()
        self.check("Prior research update coverage mismatch")

    def test_prior_acceptance_pointer(self):
        self.ledger["prior_research_updates"][0]["prior_acceptance_ref"]["pointer"] = "/rows/0"
        self.check("Prior acceptance binding mismatch")

    def test_prior_scope_snapshot(self):
        self.ledger["prior_research_updates"][0]["prior_scope_snapshot"] = ""
        self.check("Prior accepted scope changed")

    def test_prior_status_retained(self):
        self.ledger["prior_research_updates"][0]["current_research_status"] = "full_publication_authority_established"
        self.check("Prior research status mismatch")

    def test_prior_treatment_scope_retained(self):
        self.ledger["prior_research_updates"][1]["current_treatment"] = "Clerk performed every August publication act"
        self.check("Prior treatment scope changed")

    def test_prior_followup_ids(self):
        self.ledger["prior_research_updates"][2]["accepted_followup_ids"] = ["PE2"]
        self.check("Prior research status mismatch")

    def test_prior_gap_coverage(self):
        self.ledger["prior_gap_updates"].pop()
        self.check("Prior gap update coverage mismatch")

    def test_prior_gap_reference(self):
        self.ledger["prior_gap_updates"][0]["prior_gap_ref"]["pointer"] = "/gaps/1"
        self.check("Prior gap binding mismatch")

    def test_prior_gap_status(self):
        self.ledger["prior_gap_updates"][3]["current_status"] = "complete_publication_verified"
        self.check("Prior gap disposition mismatch")

    def test_prior_gap_closed(self):
        self.ledger["prior_gap_updates"][4]["substantive_gap_closed"] = True
        self.check("Prior gap disposition mismatch")

    def test_prior_gap_followups(self):
        self.ledger["prior_gap_updates"][5]["accepted_followup_ids"] = ["PE2"]
        self.check("Prior gap disposition mismatch")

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

    def test_holder_count_requires_integer(self):
        self.ledger["boundaries"]["holder_records_added"] = False
        self.check("Application boundary crossed")

    def test_malformed_pointer_fails_closed(self):
        self.ledger["rows"][0]["study_ref"]["pointer"] = "/recommendations/-1"
        self.check("Unresolved study binding")

    def test_path_escape_fails_closed(self):
        self.ledger["rows"][0]["study_ref"]["path"] = "../outside.json"
        self.check("Malformed reference")

    def test_malformed_ledger_fails_closed(self):
        self.assertTrue(v.validate_ledger(None, self.approval))

    def test_frozen_recommendation_pending(self):
        original = v.load_ref

        def altered(ref, errors):
            doc = original(ref, errors)
            if doc is not None and ref.get("path", "").endswith("tabling/findings.json"):
                doc["recommendations"][0]["user_decision"] = "accepted"
            return doc

        with patch.object(v, "load_ref", side_effect=altered):
            self.check("Frozen review status changed")

    def test_frozen_index_pending(self):
        original = v.load_ref

        def altered(ref, errors):
            doc = original(ref, errors)
            if doc is not None and ref == v.INDEX_REF:
                doc["status"] = "accepted"
            return doc

        with patch.object(v, "load_ref", side_effect=altered):
            self.check("Frozen review status changed")

    def test_preservation_anchor(self):
        self.approval["preservation"]["baseline_ref"]["sha256"] = "0" * 64
        errors = []
        v.validate_preservation(self.approval, errors)
        self.assertIn("Preservation anchor mismatch", errors)

    def test_navigation_before_binding(self):
        self.approval["preservation"]["navigation_before"]["sha256"] = "0" * 64
        errors = []
        v.validate_preservation(self.approval, errors)
        self.assertIn("Navigation before-state mismatch", errors)

    def test_navigation_after_binding(self):
        self.approval["preservation"]["navigation_after_sha256"] = "0" * 64
        errors = []
        v.validate_preservation(self.approval, errors)
        self.assertTrue(any(message.startswith("Reference hash mismatch") for message in errors))

    def test_prior_gap_snapshot_retained(self):
        self.ledger["prior_gap_updates"][0]["prior_gap_snapshot"]["question"] = "Resolved"
        self.check("Prior gap snapshot changed")

    def test_prior_wave1_gap_snapshot_retained(self):
        self.ledger["prior_gap_updates"][3]["prior_gap_snapshot"]["next_evidence"] = ""
        self.check("Prior gap snapshot changed")

    def test_nine_study_gaps_retained(self):
        self.ledger["rows"][2]["gap_dispositions"].pop()
        self.check("Study gap coverage mismatch")

    def test_officer_gap_explicit_status(self):
        self.ledger["rows"][2]["gap_dispositions"][0]["current_status"] = None
        self.check("Gap disposition mismatch")

    def test_proof_edition_retained(self):
        self.ledger["rows"][0]["retained_source_limits"][1]["edition"] = "Final certified record"
        self.check("Source limits changed")

    def test_printing_not_reply_publication(self):
        self.ledger["rows"][0]["accepted_scope"] = "Accept report printing as publication of an agreed reply"
        self.check("Accepted scope drift")

    def test_digest_not_direct_publication_chain(self):
        self.ledger["rows"][1]["research_status"] = "accepted_direct_publication_chain"
        self.check("Incorrect current acceptance status")

    def test_rule_text_not_event_exercise(self):
        self.ledger["rows"][2]["accepted_scope"] = "Accept actual Clerk exercise on 6 August 2026"
        self.check("Accepted scope drift")

    def test_source_access_limit_retained(self):
        self.ledger["rows"][1]["retained_source_limits"][4]["access_status"] = "read"
        self.check("Source limits changed")

    def test_no_row_numeric_application_flag(self):
        self.ledger["rows"][0]["catalogue_applied"] = 0
        self.check("Application boundary crossed")


if __name__ == "__main__":
    unittest.main()
