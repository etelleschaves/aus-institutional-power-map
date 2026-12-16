"""Offline negative guardrails using copies of the current noncanonical trial.

These checks test packet semantics, not historical accuracy or import readiness.
They never run the validator's writing main function or touch sources/network/DB.
"""
from copy import deepcopy
import json
from pathlib import Path
import unittest

import validate_packet as validator


class TrialPacketGuardrailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run = Path(__file__).resolve().parents[1]
        cls.original_trial = json.loads((run / "model-trial.json").read_text())
        receipt = json.loads((run / "capture-receipt.json").read_text())
        cls.original_receipts = {r["inventory_id"]: r for r in receipt["records"]}

    def setUp(self):
        self.trial = deepcopy(self.original_trial)
        self.receipts = deepcopy(self.original_receipts)

    def row(self, trial_id):
        return next(row for row in self.trial["rows"] if row["trial_id"] == trial_id)

    def rejected(self, message):
        with self.assertRaisesRegex(ValueError, message):
            validator.validate_rows(self.trial, self.receipts)

    def test_current_partial_trial_is_valid(self):
        validator.validate_rows(self.trial, self.receipts)

    def test_held_row_cannot_assert_an_observation(self):
        self.row("T06")["observation"] = {"summary": "Invented resident statement"}
        self.rejected("Blocked row claims evidence")

    def test_held_anchor_cannot_be_marked_read(self):
        self.row("T06")["source_anchors"][0]["text_check"] = "read_from_retained_source"
        self.rejected("Held source falsely verified")

    def test_anchor_hash_must_match_capture_receipt(self):
        self.row("T01")["source_anchors"][0]["sha256"] = "0" * 64
        self.rejected("Anchor hash mismatch")

    def test_snapshot_id_must_match_capture_receipt(self):
        self.row("T01")["source_anchors"][0]["snapshot_id"] = "snap-not-the-captured-source"
        self.rejected("Snapshot mismatch")

    def test_archive_status_cannot_promote_a_held_source(self):
        self.row("T06")["source_anchors"][0]["archive_status"] = "archived_restricted"
        self.rejected("Archive state mismatch")

    def test_pdf_page_must_be_in_recorded_bounds_and_integer(self):
        anchor = self.row("T01")["source_anchors"][0]
        last_page = self.receipts[anchor["inventory_id"]]["pages"]
        for bad_page in (0, -1, last_page + 1, "11", None):
            with self.subTest(page=bad_page):
                anchor["pdf_page"] = bad_page
                self.rejected("Bad page")

    def test_archived_anchor_requires_locator(self):
        self.row("T01")["source_anchors"][0]["locator"] = ""
        self.rejected("Missing locator")

    def test_unique_people_denominator_cannot_be_invented(self):
        self.row("T07")["observation"]["unique_people"] = 0
        self.rejected("People denominator invented")

    def test_counts_cannot_be_silently_aggregated(self):
        self.row("T07")["observation"]["aggregation_performed"] = True
        self.rejected("Counts silently combined")

    def test_canonical_identifiers_are_not_allowed(self):
        self.row("T01")["canonical_ids"] = ["ent-synthetic-not-approved"]
        self.rejected("Canonical assertion")

    def test_row_canonical_import_cannot_be_enabled(self):
        self.row("T01")["canonical_import_ready"] = True
        self.rejected("Canonical assertion")

    def test_packet_canonical_import_cannot_be_enabled(self):
        self.trial["import_ready"] = True
        self.rejected("Authority overreach")

    def test_packet_cannot_claim_canonical_writes(self):
        self.trial["canonical_writes"] = 1
        self.rejected("Authority overreach")

    def test_conditional_referral_cannot_lose_its_condition(self):
        self.row("T01")["observation"]["condition"] = ""
        self.rejected("Conditional referral lost")

    def test_report_attributed_authority_cannot_become_verified_grant(self):
        self.row("T02")["observation"]["grant_instrument_verified"] = True
        self.rejected("Authority overclaim")

    def test_recommended_commencement_cannot_become_verified_legal_effect(self):
        self.row("T03")["observation"]["legal_commencement_verified_in_trial"] = True
        self.rejected("Legal overclaim")

    def test_obligation_cannot_become_verified_delivery(self):
        self.row("T09")["observation"]["performance_verified"] = True
        self.rejected("Obligation conflated with delivery")

    def test_date_conflict_cannot_be_silently_resolved(self):
        self.row("T10")["observation"]["conflict_resolved"] = True
        self.rejected("Date conflict silently resolved")

    def test_unperformed_ocr_cannot_be_claimed_complete(self):
        self.row("T11")["ocr_completed"] = True
        self.rejected("Unperformed OCR claimed")

    def test_geographic_extents_cannot_be_asserted_equivalent(self):
        self.row("T12")["observation"]["geographic_equivalence_asserted"] = True
        self.rejected("Extents conflated")

    def test_trial_cannot_claim_complete_extraction(self):
        self.trial["full_extraction_completed"] = True
        self.rejected("Unsupported completeness")

    def test_holds_and_interpretation_limits_cannot_be_removed(self):
        for field in ("holds", "interpretation_limits"):
            with self.subTest(field=field):
                self.trial = deepcopy(self.original_trial)
                self.row("T01")[field] = []
                self.rejected("Limits missing")

    def test_reference_cannot_expand_approved_scope(self):
        self.row("T01")["reference_only_source_ids"] = ["OUTSIDE-APPROVED-SCOPE"]
        self.rejected("Reference beyond approved scope")

    def test_source_backed_row_requires_archived_support(self):
        self.row("T06")["trial_state"] = "source_backed_partial"
        self.row("T06")["observation"] = {"summary": "Invented unsupported observation"}
        self.rejected("No evidence for observation")

    def test_trial_slots_cannot_be_silently_dropped(self):
        self.trial["rows"].pop()
        self.rejected("Expected twelve trial slots")

    def test_trial_identifiers_must_be_exact(self):
        self.row("T12")["trial_id"] = "T13"
        self.rejected("Trial IDs")


if __name__ == "__main__":
    unittest.main()
