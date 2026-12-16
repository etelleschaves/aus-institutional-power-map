#!/usr/bin/env python3
"""P9 adversarial tests; invented cases live in memory, never in release data."""
import copy
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import ValidationError

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p9_continuity", HERE / "validate_continuity.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.docs = m.load_documents()
        self.data = self.docs[m.DATA_NAME]
        self.temporal = json.loads((m.PARENT / "temporal-claims.json").read_text())

    def valid(self):
        return m.validate_semantics(self.data, self.temporal)

    def invalid(self):
        with self.assertRaises((ValueError, KeyError, IndexError, ValidationError)):
            self.valid()

    def claim(self, index, id_):
        c = copy.deepcopy(self.temporal["claims"][index])
        c["id"] = id_
        c["subject_id"] = id_ + "-subject"
        self.temporal["claims"].append(c)
        return c

    def fixture(self, purpose="enrolment", stage="operative"):
        effect = self.claim(4, "synthetic-effect")
        field = "enrolment_effective_event" if purpose == "enrolment" else "electoral_use_event"
        effect.update(purpose=purpose, value="On formal determination" if purpose == "enrolment" else "At the next ordinary federal election")
        effect["evidence"].update(raw_wording=effect["value"], wording_basis="recorded_observation_value")
        effect["evidence"]["fact_ref"]["pointer"] = effect["subject_ref"]["pointer"] + "/" + field
        occurrence = self.claim(3, "synthetic-occurrence")
        occurrence.update(claim_basis="occurrence", event_status="reported_completed", value="2026-10-06")
        occurrence["evidence"].update(raw_wording="6 October 2026", wording_basis="recorded_source_locator_excerpt")
        occurrence["evidence"]["fact_ref"]["pointer"] = occurrence["subject_ref"]["pointer"] + "/determination_completed_on"
        if purpose == "ordinary_federal_election_use":
            occurrence.update(purpose=purpose, temporal_kind="effective_from")
            occurrence["evidence"]["fact_ref"]["pointer"] = occurrence["subject_ref"]["pointer"] + "/ordinary_federal_election_completed_on"
        reference = copy.deepcopy(effect["subject_ref"])
        def endpoint(id_, index):
            ref = copy.deepcopy(reference)
            ref["pointer"] = "/synthetic_records/" + str(index)
            return {"local_record_id": id_, "layer": "membership_description", "record_ref": ref,
                    "source_edition_ref": copy.deepcopy(reference), "evidence_locators": ["Synthetic scoped fixture only"]}
        binding = copy.deepcopy(reference)
        binding["pointer"] += "/operative_rule_binding"
        event_ref = copy.deepcopy(reference)
        event_ref["pointer"] += "/operative_trigger_events/synthetic-qualifying-event"
        support = {"effective_rule_claim_id": effect["id"], "trigger_occurrence_claim_id": occurrence["id"],
                   "trigger_kind": "formal_determination" if purpose == "enrolment" else "ordinary_federal_election",
                   "trigger_event_id": "synthetic-qualifying-event", "trigger_event_context_ref": event_ref,
                   "rule_trigger_evidence": {"observation_id": effect["observation_id"],
                       "source_record_ref": copy.deepcopy(effect["evidence"]["source_record_ref"]), "fact_ref": binding,
                       "raw_wording": "Synthetic rule binds this purpose to this event; no real-world assertion.",
                       "qualifying_trigger_event_id": "synthetic-qualifying-event", "designated_rule_value": effect["value"],
                       "claim_locator": "Synthetic rule paragraph establishing the trigger"}}
        proposal = {"id": "synthetic-proposal", "target_layer": "membership_description", "change_kind": "scope_change",
             "before": [endpoint("synthetic-before", 0)], "after": [endpoint("synthetic-after", 1)],
             "jurisdiction_scope": "ACT announced redistribution only", "chamber_scope": "House of Representatives",
             "event_stage": stage, "event_stage_evidence": [copy.deepcopy(occurrence["evidence"]["fact_ref"]), binding, event_ref],
             "event_stage_claim_id": occurrence["id"] if stage in ("operative", "determined") else None,
             "observed_name_change": "not_assessed", "observed_boundary_change": "reported",
             "official_creation_abolition_statement": None, "effective_claim_ids": [effect["id"]],
             "effective_time_unknown_reason": None, "recommended_identity_outcome": "unresolved",
             "recommendation_rationale": "Synthetic test, no actual identity conclusion.",
             "alternatives": [{"outcome": "continue", "rationale": "Synthetic alternative awaiting evidence."}],
             "reviewer_identity_outcome": None, "review": {"state": "unreviewed", "reviewer": None, "reviewed_on": None, "rationale": None},
             "legacy_input": None, "identity_resolution_method": "explicit_evidence_review_only",
             "boundary_editions_kept_distinct": True, "local_ids_recycled": False, "apply_authorization": None, "applied": False,
             "operative_purpose": purpose if stage == "operative" else None,
             "operative_as_of": "2026-10-07" if stage == "operative" else None,
             "operative_support": support if stage == "operative" else None}
        self.data["proposals"].append(proposal)
        return proposal, effect, occurrence

    def test_recorded_release_and_inherited_full_checks(self):
        result = m.validate()
        self.assertEqual(result["continuity_proposals"], 0)
        self.assertEqual(result["inherited_temporal_pilot"]["temporal_claims"], 6)
        self.assertEqual(result["inherited_temporal_pilot"]["retrieval_clarifications"], 9)
        self.assertEqual(result["inherited_files_checked"], 6)

    def test_no_mutation(self):
        self.fixture()
        before = copy.deepcopy((self.data, self.temporal))
        self.valid()
        self.assertEqual(before, (self.data, self.temporal))

    def test_enrolment_from_explicit_rule_and_determination_allowed(self):
        self.fixture()
        self.valid()

    def test_election_use_from_explicit_rule_and_matching_election_allowed(self):
        self.fixture("ordinary_federal_election_use")
        self.valid()

    def test_determined_from_matching_determination_allowed(self):
        self.fixture(stage="determined")
        self.valid()

    def test_announced_can_remain_pending(self):
        self.fixture(stage="announced")
        self.valid()

    def test_legacy_loophole_reproduced_and_new_contract_rejects(self):
        p, effect, occurrence = self.fixture("ordinary_federal_election_use")
        occurrence.update(purpose="formal_determination", temporal_kind="determination")
        occurrence["evidence"]["fact_ref"]["pointer"] = occurrence["subject_ref"]["pointer"] + "/determination_completed_on"
        p["event_stage_evidence"][0] = copy.deepcopy(occurrence["evidence"]["fact_ref"])
        old = m.inherited()
        olddocs = old.load_documents()
        olddocs["continuity-proposals.json"] = m.legacy_projection(self.data)
        olddocs["temporal-claims.json"] = self.temporal
        self.assertEqual(old.validate_package(documents=olddocs, check_files=False)["status"], "passed")
        self.invalid()

    def test_operative_without_effect_rule_rejected(self):
        p, _, _ = self.fixture()
        p.update(effective_claim_ids=[], effective_time_unknown_reason="No effect evidence")
        self.invalid()

    def test_operative_missing_rule_claim_rejected(self):
        p, _, _ = self.fixture()
        p["operative_support"]["effective_rule_claim_id"] = "missing"
        self.invalid()

    def test_operative_missing_occurrence_claim_rejected(self):
        p, _, _ = self.fixture()
        p["operative_support"]["trigger_occurrence_claim_id"] = "missing"
        self.invalid()

    def test_future_completion_rejected(self):
        _, _, occurrence = self.fixture()
        occurrence["value"] = "2026-10-08"
        occurrence["evidence"]["raw_wording"] = "8 October 2026"
        self.invalid()

    def test_future_effect_rule_cannot_be_operative(self):
        _, effect, _ = self.fixture()
        effect.update(value="2026-10-08", precision="day")
        effect["evidence"]["raw_wording"] = effect["value"]
        effect["evidence"]["fact_ref"]["pointer"] = effect["subject_ref"]["pointer"] + "/enrolment_effective_from"
        self.invalid()

    def test_effect_on_as_of_date_allowed_with_completed_trigger(self):
        p, effect, _ = self.fixture()
        effect.update(value="2026-10-07", precision="day")
        effect["evidence"]["raw_wording"] = effect["value"]
        effect["evidence"]["fact_ref"]["pointer"] = effect["subject_ref"]["pointer"] + "/enrolment_effective_from"
        p["operative_support"]["rule_trigger_evidence"]["designated_rule_value"] = effect["value"]
        self.valid()

    def test_scheduled_trigger_cannot_be_completed(self):
        p, _, occurrence = self.fixture()
        p["event_stage_claim_id"] = p["operative_support"]["trigger_occurrence_claim_id"] = "itp-004"
        p["event_stage_evidence"][0] = self.temporal["claims"][3]["evidence"]["fact_ref"]
        self.invalid()

    def test_election_occurrence_cannot_establish_determination(self):
        self.fixture("ordinary_federal_election_use", stage="determined")
        self.invalid()

    def test_wrong_effect_purpose_rejected(self):
        p, _, _ = self.fixture()
        p["operative_purpose"] = "ordinary_federal_election_use"
        self.invalid()

    def test_unknown_effect_rule_rejected(self):
        _, effect, _ = self.fixture()
        effect.update(value=None, value_state="unknown", precision="unknown", value_reason="Synthetic unknown")
        effect["evidence"].update(raw_wording=None, wording_basis="not_applicable")
        self.invalid()

    def test_unrelated_rule_edition_rejected(self):
        _, effect, _ = self.fixture()
        effect["subject_ref"]["pointer"] = "/source_time_observations/5"
        self.invalid()

    def test_unrelated_occurrence_edition_rejected(self):
        _, _, occurrence = self.fixture()
        occurrence["subject_ref"]["pointer"] = "/source_time_observations/5"
        self.invalid()

    def test_different_rule_and_trigger_editions_cannot_share_multi_target(self):
        p, _, occurrence = self.fixture()
        occurrence["subject_ref"]["pointer"] = "/source_time_observations/5"
        other = copy.deepcopy(p["after"][0])
        other["local_record_id"] = "synthetic-after-2"
        other["record_ref"]["pointer"] = "/synthetic_records/2"
        other["source_edition_ref"] = copy.deepcopy(occurrence["subject_ref"])
        p["after"].append(other)
        self.invalid()

    def test_operative_cannot_cover_an_unsubstantiated_extra_edition(self):
        p, _, _ = self.fixture()
        other = copy.deepcopy(p["after"][0])
        other["local_record_id"] = "synthetic-after-2"
        other["record_ref"]["pointer"] = "/synthetic_records/2"
        other["source_edition_ref"]["pointer"] = "/source_time_observations/5"
        p["after"].append(other)
        self.invalid()

    def test_determined_stage_cannot_postdate_recording(self):
        self.fixture(stage="determined")
        self.data["recorded_on"] = "2026-10-05"
        self.invalid()

    def test_wrong_rule_jurisdiction_rejected(self):
        _, effect, _ = self.fixture()
        effect["applicability_scope"]["jurisdiction_scope"] = "Synthetic other jurisdiction"
        self.invalid()

    def test_wrong_occurrence_chamber_rejected(self):
        _, _, occurrence = self.fixture()
        occurrence["applicability_scope"]["chamber_scope"] = "Senate"
        self.invalid()

    def test_missing_rule_trigger_binding_rejected(self):
        p, _, _ = self.fixture()
        del p["operative_support"]["rule_trigger_evidence"]
        self.invalid()

    def test_binding_cannot_be_from_different_edition(self):
        p, _, _ = self.fixture()
        p["operative_support"]["rule_trigger_evidence"]["fact_ref"]["pointer"] = "/source_time_observations/5/operative_rule_binding"
        self.invalid()

    def test_binding_cannot_be_from_different_source(self):
        p, _, _ = self.fixture()
        p["operative_support"]["rule_trigger_evidence"]["source_record_ref"]["sha256"] = "0" * 64
        self.invalid()

    def test_binding_cannot_be_just_a_source_home_url(self):
        p, _, _ = self.fixture()
        p["operative_support"]["rule_trigger_evidence"]["claim_locator"] = "https://www.aec.gov.au/"
        self.invalid()

    def test_binding_must_be_stage_evidence(self):
        p, _, _ = self.fixture()
        p["event_stage_evidence"].pop(1)
        self.invalid()

    def test_previous_election_is_not_the_rule_designated_event(self):
        p, _, occurrence = self.fixture("ordinary_federal_election_use")
        occurrence["value"] = "2025-05-03"
        occurrence["evidence"]["raw_wording"] = "3 May 2025"
        p["operative_support"]["trigger_event_id"] = "synthetic-previous-election"
        self.invalid()

    def test_rule_qualification_cannot_be_reused_for_different_effect_value(self):
        p, effect, _ = self.fixture("ordinary_federal_election_use")
        effect["value"] = "A different ordinary federal election"
        effect["evidence"]["raw_wording"] = effect["value"]
        self.invalid()

    def test_qualifying_event_identity_is_required(self):
        p, _, _ = self.fixture("ordinary_federal_election_use")
        del p["operative_support"]["trigger_event_id"]
        self.invalid()

    def test_event_context_is_required_as_stage_evidence(self):
        p, _, _ = self.fixture("ordinary_federal_election_use")
        p["event_stage_evidence"].pop(2)
        self.invalid()

    def test_ended_rule_not_operative(self):
        p, effect, _ = self.fixture()
        end = copy.deepcopy(effect)
        end.update(id="synthetic-end", temporal_kind="effective_to", value="2026-10-06", precision="day")
        end["evidence"].update(raw_wording=end["value"], wording_basis="recorded_observation_value")
        end["evidence"]["fact_ref"]["pointer"] = end["subject_ref"]["pointer"] + "/enrolment_effective_to"
        self.temporal["claims"].append(end)
        p["effective_claim_ids"].append(end["id"])
        self.invalid()

    def test_conflicting_rule_cannot_support_operation(self):
        _, effect, _ = self.fixture()
        other = copy.deepcopy(effect)
        other.update(id="synthetic-conflict", value="A different future event")
        other["evidence"]["raw_wording"] = other["value"]
        self.temporal["claims"].append(other)
        self.temporal["conflict_groups"] = [{"id": "synthetic-conflict-group", "claim_ids": [effect["id"], other["id"]], "review_state": "pending", "resolution": None}]
        self.invalid()

    def test_nonoperative_stage_cannot_smuggle_operative_purpose(self):
        p, _, _ = self.fixture(stage="announced")
        p["operative_purpose"] = "enrolment"
        self.invalid()

    def test_loaded_schema_tampering_rejected(self):
        self.docs[m.SCHEMA_NAME]["properties"]["canonical_import_authorized"] = {}
        with self.assertRaises(ValueError):
            m.validate(documents=self.docs)

    def test_loaded_empty_release_tampering_rejected(self):
        self.data["limits"].append("Unreviewed amended release")
        with self.assertRaises(ValueError):
            m.validate(documents=self.docs)

    def test_synthetic_case_cannot_enter_actual_release(self):
        self.fixture()
        with self.assertRaises(ValueError):
            m.validate(documents=self.docs)

    def test_synthetic_facts_cannot_pass_hashed_source_validation(self):
        self.fixture()
        with self.assertRaises((ValueError, KeyError)):
            m.validate_semantics(self.data, self.temporal, check_files=True)

    def test_no_clock_driven_changes(self):
        class NoClock:
            @staticmethod
            def fromisoformat(value):
                from datetime import date
                return date.fromisoformat(value)
            @staticmethod
            def today():
                raise AssertionError("No live clock allowed")
        self.fixture()
        with patch.object(m, "date", NoClock):
            self.valid()

    @contextmanager
    def hashed_fixture(self, purpose="enrolment", corrupt_binding=False, context_date=None, context_event_id=None):
        """Temporary, clearly labelled synthetic evidence for full hash-path QA."""
        p, effect, occurrence = self.fixture(purpose)
        support = p["operative_support"]
        source_id, observation_id = "synthetic-source", "synthetic-observation"
        effect_field = effect["evidence"]["fact_ref"]["pointer"].rsplit("/", 1)[-1]
        occurrence_field = occurrence["evidence"]["fact_ref"]["pointer"].rsplit("/", 1)[-1]
        source_data = {"synthetic_test_only": True,
            "source": {"id": source_id, "access_state": "html_read", "accessed_on": "2026-10-07", "locator": "Synthetic fixture. 6 October 2026. No real event asserted."},
            "edition": {"source_id": source_id, effect_field: effect["value"], occurrence_field: occurrence["value"],
                        "operative_rule_binding": {"purpose": "incorrect-purpose" if corrupt_binding else purpose,
                            "trigger_kind": support["trigger_kind"], "raw_wording": support["rule_trigger_evidence"]["raw_wording"],
                            "qualifying_trigger_event_id": support["trigger_event_id"], "designated_rule_value": effect["value"]},
                        "operative_trigger_events": {support["trigger_event_id"]: {
                            "event_id": context_event_id or support["trigger_event_id"], "trigger_kind": support["trigger_kind"],
                            "completed_on": context_date or occurrence["value"], "source_id": source_id}}},
            "records": [{"id": "synthetic-before"}, {"id": "synthetic-after"}]}
        with tempfile.TemporaryDirectory(prefix="p9-synthetic-test-", dir=HERE) as directory:
            path = Path(directory) / "synthetic-evidence.json"
            raw = json.dumps(source_data).encode()
            path.write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            def ref(pointer):
                return {"file": str(path), "sha256": digest, "pointer": pointer}
            for index, endpoint in enumerate(p["before"] + p["after"]):
                endpoint["record_ref"], endpoint["source_edition_ref"] = ref(f"/records/{index}"), ref("/edition")
            for claim, field in ((effect, effect_field), (occurrence, occurrence_field)):
                claim["subject_ref"] = ref("/edition")
                claim["observation_id"] = observation_id
                claim["evidence"].update(source_id=source_id, source_record_ref=ref("/source"), fact_ref=ref("/edition/" + field))
            observation = copy.deepcopy(self.temporal["observations"][2])
            observation.update(id=observation_id, source_id=source_id, source_record_ref=ref("/source"))
            self.temporal.update(claims=[effect, occurrence], observations=[observation], conflict_groups=[])
            binding = support["rule_trigger_evidence"]
            binding.update(observation_id=observation_id, source_record_ref=ref("/source"), fact_ref=ref("/edition/operative_rule_binding"))
            support["trigger_event_context_ref"] = ref("/edition/operative_trigger_events/" + support["trigger_event_id"])
            p["event_stage_evidence"] = [copy.deepcopy(occurrence["evidence"]["fact_ref"]), copy.deepcopy(binding["fact_ref"]), copy.deepcopy(support["trigger_event_context_ref"])]
            yield p

    def test_full_hashed_enrolment_candidate_is_usable(self):
        with self.hashed_fixture():
            result = m.validate_semantics(self.data, self.temporal, check_files=True)
            self.assertEqual(result["mode"], "candidate_hashed_evidence")
            self.assertEqual(result["evidence_files_checked"], 1)

    def test_full_hashed_election_candidate_is_usable(self):
        with self.hashed_fixture("ordinary_federal_election_use"):
            self.assertEqual(m.validate_semantics(self.data, self.temporal, check_files=True)["status"], "passed")

    def test_full_hashed_binding_must_match_actual_source_fact(self):
        with self.hashed_fixture(corrupt_binding=True):
            with self.assertRaisesRegex(ValueError, "Frozen rule binding"):
                m.validate_semantics(self.data, self.temporal, check_files=True)

    def test_full_hashed_candidate_wrong_hash_rejected(self):
        with self.hashed_fixture() as proposal:
            proposal["after"][0]["record_ref"]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                m.validate_semantics(self.data, self.temporal, check_files=True)

    def test_full_hashed_candidate_wrong_endpoint_id_rejected(self):
        with self.hashed_fixture() as proposal:
            proposal["after"][0]["local_record_id"] = "wrong"
            with self.assertRaisesRegex(ValueError, "Endpoint record ID mismatch"):
                m.validate_semantics(self.data, self.temporal, check_files=True)

    def test_full_hashed_previous_event_context_rejected(self):
        with self.hashed_fixture("ordinary_federal_election_use", context_event_id="synthetic-previous-election"):
            with self.assertRaisesRegex(ValueError, "Frozen occurrence context"):
                m.validate_semantics(self.data, self.temporal, check_files=True)

    def test_full_hashed_same_event_id_with_mismatched_completed_date_rejected(self):
        with self.hashed_fixture("ordinary_federal_election_use", context_date="2025-05-03"):
            with self.assertRaisesRegex(ValueError, "Frozen occurrence context"):
                m.validate_semantics(self.data, self.temporal, check_files=True)


def mutation(path, value):
    def test(self):
        proposal, _, _ = self.fixture()
        target = proposal
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        self.invalid()
    return test


for name, path, value in [
    ("null_purpose", ["operative_purpose"], None),
    ("unsupported_purpose", ["operative_purpose"], "by_election_use"),
    ("null_support", ["operative_support"], None),
    ("null_as_of", ["operative_as_of"], None),
    ("future_as_of", ["operative_as_of"], "2026-10-08"),
    ("as_of_before_read", ["operative_as_of"], "2026-10-06"),
    ("invalid_calendar_date", ["operative_as_of"], "2026-02-30"),
    ("wrong_trigger_kind", ["operative_support", "trigger_kind"], "ordinary_federal_election"),
    ("identity_outcome_unauthorised", ["reviewer_identity_outcome"], "continue"),
    ("reviewer_unauthorised", ["review", "reviewer"], "P"),
    ("review_state_unauthorised", ["review", "state"], "approved"),
    ("apply_unauthorised", ["apply_authorization"], "P1-P9"),
    ("applied_unauthorised", ["applied"], True),
    ("id_recycling_unauthorised", ["local_ids_recycled"], True),
    ("boundary_merge_unauthorised", ["boundary_editions_kept_distinct"], False),
    ("automatic_identity_unauthorised", ["identity_resolution_method"], "exact_name"),
    ("unknown_field", ["current_status"], "current"),
]:
    setattr(ContinuityTests, "test_" + name, mutation(path, value))


if __name__ == "__main__":
    unittest.main(verbosity=2)
