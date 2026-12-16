#!/usr/bin/env python3
"""Independent semantic adversarial tests; synthetic cases are never saved as data."""
import copy
from datetime import date
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
from jsonschema import ValidationError

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("implementation_models", HERE / "validate_models.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.docs = m.load_documents()
        self.temporal = self.docs["temporal-claims.json"]
        self.continuity = self.docs["continuity-proposals.json"]
        self.clarifications = self.docs["retrieval-clarifications.json"]

    def valid(self, full=False):
        return m.validate_package(documents=self.docs, check_files=full)

    def invalid(self, full=False):
        with self.assertRaises((ValueError, KeyError, IndexError, ValidationError)):
            self.valid(full)

    def fixture_claim(self, index=4, id_="fixture-claim"):
        claim = copy.deepcopy(self.temporal["claims"][index])
        claim["id"] = id_
        self.temporal["claims"].append(claim)
        return claim

    def day_effect(self, id_="fixture-start", kind="effective_from", value="2027-01-02", purpose="ordinary_federal_election_use"):
        c = self.fixture_claim(id_=id_)
        c.update(value=value, precision="day", temporal_kind=kind, purpose=purpose)
        field = ("electoral_use_on" if kind == "effective_from" else "electoral_use_until") if purpose == "ordinary_federal_election_use" else ("enrolment_effective_from" if kind == "effective_from" else "enrolment_effective_to")
        c["evidence"]["fact_ref"]["pointer"] = "/source_time_observations/3/" + field
        c["evidence"].update(raw_wording=value, wording_basis="recorded_observation_value")
        return c

    def proposal(self):
        claim = self.temporal["claims"][4]
        ref = copy.deepcopy(claim["subject_ref"])
        def endpoint(id_, index):
            r = copy.deepcopy(ref)
            r["pointer"] = f"/fixture_records/{index}"
            return {"local_record_id": id_, "layer": "membership_description", "record_ref": r,
                    "source_edition_ref": ref, "evidence_locators": ["Synthetic before/after locator"]}
        p = {"id": "fixture-proposal", "target_layer": "membership_description", "change_kind": "scope_change",
             "before": [endpoint("fixture-before", 0)], "after": [endpoint("fixture-after", 1)],
             "jurisdiction_scope": "ACT announced redistribution only", "chamber_scope": "House of Representatives",
             "event_stage": "announced", "event_stage_evidence": [ref], "event_stage_claim_id": None,
             "observed_name_change": "not_assessed", "observed_boundary_change": "reported",
             "official_creation_abolition_statement": None, "effective_claim_ids": [claim["id"]],
             "effective_time_unknown_reason": None, "recommended_identity_outcome": "unresolved",
             "recommendation_rationale": "Synthetic test only; no actual identity conclusion.",
             "alternatives": [{"outcome": "continue", "rationale": "Candidate continuity, requiring evidence."}],
             "reviewer_identity_outcome": None, "review": {"state": "unreviewed", "reviewer": None, "reviewed_on": None, "rationale": None},
             "legacy_input": None, "identity_resolution_method": "explicit_evidence_review_only",
             "boundary_editions_kept_distinct": True, "local_ids_recycled": False, "apply_authorization": None, "applied": False}
        self.continuity["proposals"].append(p)
        return p

    def test_release_passes_with_three_hashed_inputs(self):
        result = self.valid(True)
        self.assertEqual((result["retrieval_clarifications"], result["temporal_claims"], result["evidence_files_checked"]), (9, 6, 3))

    def test_validation_does_not_mutate(self):
        original = copy.deepcopy(self.docs)
        self.valid(True)
        self.assertEqual(original, self.docs)

    def test_no_clock_driven_completion(self):
        class NoClock:
            fromisoformat = staticmethod(date.fromisoformat)
            @staticmethod
            def today():
                raise AssertionError("Validation must not consult current date")
        with patch.object(m, "date", NoClock):
            self.valid(True)
        self.assertEqual(self.temporal["claims"][3]["event_status"], "planned")

    def test_release_cannot_drop_all_claims(self):
        self.temporal["claims"] = []
        self.invalid(True)

    def test_release_cannot_drop_one_claim(self):
        self.temporal["claims"].pop()
        self.invalid(True)

    def test_release_cannot_drop_observations(self):
        self.temporal["observations"].pop()
        self.invalid(True)

    def test_known_claim_requires_wording_provenance(self):
        self.temporal["claims"][0]["evidence"]["wording_basis"] = "not_applicable"
        self.invalid(True)

    def test_attempt_dates_remain_attempts(self):
        self.assertTrue(all(r["read_on"] is None for r in self.clarifications["clarifications"]))
        self.assertEqual(len(self.clarifications["clarifications"]), 9)

    def test_missing_attempt_rejected(self):
        self.clarifications["clarifications"].pop()
        self.invalid()

    def test_wrong_legacy_row_rejected(self):
        self.clarifications["clarifications"][0]["legacy_temporal_ref"]["pointer"] = "/rows/10"
        self.invalid()

    def test_wrong_source_pointer_rejected(self):
        self.clarifications["clarifications"][0]["legacy_source_ref"]["pointer"] = "/sources/632"
        self.invalid(True)

    def test_duplicate_legacy_row_rejected(self):
        self.clarifications["clarifications"][1]["legacy_temporal_ref"] = self.clarifications["clarifications"][0]["legacy_temporal_ref"]
        self.invalid()

    def test_attempt_cannot_be_read(self):
        self.clarifications["clarifications"][0]["read_on"] = "2026-10-07"
        self.invalid()

    def test_original_date_not_rewritten(self):
        self.clarifications["clarifications"][0]["original_observed_on"] = "2026-10-06"
        self.invalid()

    def test_legacy_hash_bound(self):
        self.clarifications["clarifications"][0]["legacy_temporal_ref"]["sha256"] = "0" * 64
        self.invalid()

    def test_failed_observation_cannot_support_claim(self):
        self.temporal["observations"][0].update(access_state="unavailable", observation_kind="access_attempt", read_on=None)
        self.invalid()

    def test_substantive_read_needs_date(self):
        self.temporal["observations"][0]["read_on"] = None
        self.invalid()

    def test_observation_source_hash_bound(self):
        for observation in self.temporal["observations"]:
            observation["source_record_ref"]["sha256"] = "0" * 64
        self.invalid(True)

    def test_false_source_wording_rejected(self):
        self.temporal["claims"][0]["evidence"]["raw_wording"] = "Published 10 April 2025"
        self.invalid(True)

    def test_altered_claim_value_rejected(self):
        self.temporal["claims"][0]["value"] = "2025-04-11"
        self.temporal["claims"][0]["evidence"]["raw_wording"] = "11 April 2025"
        self.invalid(True)

    def test_unknown_needs_reason(self):
        self.temporal["claims"][5]["value_reason"] = ""
        self.invalid()

    def test_unknown_cannot_invent_value(self):
        self.temporal["claims"][5]["value"] = "2026-10-08"
        self.invalid()

    def test_actual_planned_event_cannot_auto_complete(self):
        self.temporal["claims"][3]["event_status"] = "reported_completed"
        self.invalid()

    def test_future_occurrence_rejected(self):
        c = self.fixture_claim(3)
        c.update(claim_basis="occurrence", event_status="reported_completed")
        c["evidence"]["fact_ref"]["pointer"] = "/source_time_observations/3/determination_completed_on"
        self.invalid()

    def test_synthetic_past_occurrence_keeps_planned_claim(self):
        c = self.fixture_claim(3)
        c.update(claim_basis="occurrence", event_status="reported_completed", value="2026-10-06")
        c["evidence"].update(raw_wording="6 October 2026")
        c["evidence"]["fact_ref"]["pointer"] = "/source_time_observations/3/determination_completed_on"
        self.valid()
        self.assertEqual(self.temporal["claims"][3]["event_status"], "planned")
        self.invalid(True)  # No fabricated completion enters the actual release.

    def test_synthetic_future_rule_need_not_be_completed(self):
        c = self.day_effect()
        c["subject_id"] = "fixture-future-rule"
        self.valid()
        self.assertIsNone(c["event_status"])

    def test_event_only_calendar_invention_rejected(self):
        self.temporal["claims"][4]["value"] = "next federal election on 2027-01-01"
        self.temporal["claims"][4]["evidence"]["raw_wording"] = self.temporal["claims"][4]["value"]
        self.invalid()

    def test_event_only_year_label_is_not_synthetic_day(self):
        c = self.fixture_claim()
        c.update(subject_id="fixture-election-label", value="2025 federal election")
        c["evidence"]["raw_wording"] = c["value"]
        self.valid()

    def test_year_cannot_be_made_first_january(self):
        self.temporal["claims"][0].update(value="2025-01-01")
        self.temporal["claims"][0]["evidence"]["raw_wording"] = "2025"
        self.invalid()

    def test_impossible_calendar_day_rejected(self):
        self.temporal["claims"][0].update(value="2025-02-30")
        self.temporal["claims"][0]["evidence"]["raw_wording"] = "30 February 2025"
        self.invalid()

    def test_conflicts_preserved_with_pending_group(self):
        c = self.fixture_claim(0)
        c["value"] = "2025-04-11"
        c["evidence"]["raw_wording"] = "11 April 2025"
        self.temporal["conflict_groups"] = [{"id": "fixture-conflict", "claim_ids": ["itp-001", c["id"]], "review_state": "pending", "resolution": None}]
        self.valid()
        self.assertEqual(len(self.temporal["claims"]), 7)

    def test_conflicts_cannot_be_silently_submitted(self):
        c = self.fixture_claim(0)
        c["value"] = "2025-04-11"
        c["evidence"]["raw_wording"] = "11 April 2025"
        self.invalid()

    def test_conflict_missing_claim_rejected(self):
        self.temporal["conflict_groups"] = [{"id": "fixture-conflict", "claim_ids": ["itp-001", "missing"], "review_state": "pending", "resolution": None}]
        self.invalid()

    def test_scoped_reverse_interval_rejected(self):
        self.day_effect().update(subject_id="fixture-interval")
        self.day_effect("fixture-end", "effective_to", "2027-01-01").update(subject_id="fixture-interval")
        self.invalid()

    def test_different_purposes_do_not_force_date_order(self):
        self.day_effect().update(subject_id="fixture-interval")
        self.day_effect("fixture-end", "effective_to", "2027-01-01", "enrolment").update(subject_id="fixture-interval")
        self.valid()

    def test_read_only_pending_proposal_contract(self):
        self.proposal()
        self.valid()

    def test_split_allows_one_to_many(self):
        p = self.proposal()
        p["change_kind"] = "split"
        other = copy.deepcopy(p["after"][0])
        other["local_record_id"] = "fixture-after2"
        other["record_ref"]["pointer"] = "/fixture_records/2"
        p["after"].append(other)
        self.valid()

    def test_merge_allows_many_to_one(self):
        p = self.proposal()
        p["change_kind"] = "merge"
        other = copy.deepcopy(p["before"][0])
        other["local_record_id"] = "fixture-before2"
        other["record_ref"]["pointer"] = "/fixture_records/2"
        p["before"].append(other)
        self.valid()

    def test_legacy_rename_does_not_approve(self):
        p = self.proposal()
        p.update(change_kind="rename", recommended_identity_outcome="continue")
        p["alternatives"] = [{"outcome": "distinct", "rationale": "Different identity remains possible."}]
        p["legacy_input"] = {"proposed_relation": "same_office_renamed", "source_ref": p["before"][0]["record_ref"]}
        self.valid()
        self.assertIsNone(p["reviewer_identity_outcome"])

    def test_pending_design_cannot_approve_identity(self):
        self.proposal()["reviewer_identity_outcome"] = "continue"
        self.invalid()

    def test_pending_design_cannot_assign_reviewer(self):
        self.proposal()["review"]["reviewer"] = "P"
        self.invalid()

    def test_no_automatic_name_resolution(self):
        self.proposal()["identity_resolution_method"] = "exact_name"
        self.invalid()

    def test_capacity_is_not_identity(self):
        p = self.proposal()
        p["legacy_input"] = {"proposed_relation": "concurrent_capacity", "source_ref": p["before"][0]["record_ref"]}
        self.invalid()

    def test_no_layer_conflation(self):
        self.proposal()["after"][0]["layer"] = "boundary_edition"
        self.invalid()

    def test_distinct_boundary_ids(self):
        p = self.proposal()
        p["target_layer"] = "boundary_edition"
        for endpoint in p["before"] + p["after"]:
            endpoint.update(layer="boundary_edition", local_record_id="same-id")
        self.invalid()

    def test_unrelated_effect_source_edition_rejected(self):
        p = self.proposal()
        p["after"][0]["source_edition_ref"]["pointer"] = "/source_time_observations/5"
        self.invalid()

    def test_other_jurisdiction_claim_rejected(self):
        self.proposal()["jurisdiction_scope"] = "New South Wales"
        self.invalid()

    def test_other_chamber_claim_rejected(self):
        self.proposal()["chamber_scope"] = "Senate"
        self.invalid()

    def test_page_update_is_not_effective_time(self):
        self.proposal()["effective_claim_ids"] = ["itp-001"]
        self.invalid()

    def test_completed_stage_needs_occurrence(self):
        p = self.proposal()
        p.update(event_stage="determined", event_stage_claim_id="itp-004")
        self.invalid()

    def test_no_effective_claim_needs_unknown_reason(self):
        self.proposal()["effective_claim_ids"] = []
        self.invalid()

    def test_unknown_effective_time_allowed(self):
        self.proposal().update(effective_claim_ids=[], effective_time_unknown_reason="No effective instrument inspected.")
        self.valid()

    def test_alternatives_required(self):
        self.proposal()["alternatives"] = []
        self.invalid()

    def test_alternative_must_differ(self):
        self.proposal()["alternatives"][0]["outcome"] = "unresolved"
        self.invalid()

    def test_missing_before_requires_creation(self):
        self.proposal()["before"] = []
        self.invalid()

    def test_creation_may_omit_before(self):
        self.proposal().update(before=[], change_kind="creation")
        self.valid()

    def test_missing_after_requires_abolition(self):
        self.proposal()["after"] = []
        self.invalid()

    def test_abolition_may_omit_after(self):
        self.proposal().update(after=[], change_kind="abolition")
        self.valid()

    def test_schema_bypass_rejected(self):
        self.docs["temporal-schema.json"]["properties"]["canonical_import_authorized"] = {}
        self.temporal["canonical_import_authorized"] = True
        self.invalid(True)

    def test_continuity_schema_bypass_rejected(self):
        self.docs["continuity-schema.json"]["properties"]["proposals"]["items"]["properties"]["reviewer_identity_outcome"] = {}
        self.proposal()["reviewer_identity_outcome"] = "continue"
        self.invalid(True)


def mutation_test(file_name, path, value):
    def test(self):
        target = self.docs[file_name]
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        self.invalid()
    return test


for name, file_name, path, value in [
    ("no_canonical_import", "temporal-claims.json", ["canonical_import_authorized"], True),
    ("no_holder_layer", "temporal-claims.json", ["holders_included"], True),
    ("no_validity_changes", "temporal-claims.json", ["position_validity_changed"], True),
    ("no_propagation", "temporal-claims.json", ["claims", 0, "propagation_targets"], ["gpo-0005.valid_from"]),
    ("no_claim_apply", "temporal-claims.json", ["claims", 0, "applied"], True),
    ("no_extra_current_status", "temporal-claims.json", ["claims", 0, "current_status"], "current"),
    ("no_source_date_meaning_substitution", "temporal-claims.json", ["claims", 0, "temporal_kind"], "publication"),
    ("no_purpose_substitution", "temporal-claims.json", ["claims", 4, "purpose"], "by_election_use"),
    ("no_subject_id_substitution", "temporal-claims.json", ["claims", 0, "subject_id"], "gpo-0005"),
    ("no_subject_layer_substitution", "temporal-claims.json", ["claims", 0, "subject_layer"], "geographic_context"),
    ("no_scope_substitution", "temporal-claims.json", ["claims", 0, "claim_scope"], "An office commenced on this date."),
    ("no_legacy_rewrite", "retrieval-clarifications.json", ["clarifications", 0, "legacy_fields_rewritten"], True),
    ("no_failed_attempt_fact", "retrieval-clarifications.json", ["clarifications", 0, "substantive_claims"], ["office absent"]),
]:
    setattr(ModelTests, "test_" + name, mutation_test(file_name, path, value))


if __name__ == "__main__":
    unittest.main(verbosity=2)
