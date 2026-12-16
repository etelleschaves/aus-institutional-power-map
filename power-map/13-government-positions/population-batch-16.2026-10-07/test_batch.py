"""Mutation tests for batch16 preservation, source reconciliation and review gates."""
import copy
import unittest
from unittest.mock import patch
import validate_batch as v


def position(b, offset=0):
    return b["catalog.json"]["positions"][504 + offset]


def coverage(b, domain="political_executive"):
    return next(r for r in b["catalog.json"]["coverage"]
                if r["jurisdiction_id"] == "AU" and r["domain"] == domain)


def observation(b, title):
    return next(r for r in b["research-ministry.json"]["observations"] if r["title"] == title)


def source(b, sid, changes, research=False):
    rows = b["catalog.json"]["sources"]
    if research:
        rows = [s for name in v.RESEARCH_DIGESTS for s in b[name]["sources"]]
    next(s for s in rows if s["id"] == sid).update(changes)


def mutate_source_both(b, sid, **changes):
    source(b, sid, changes)
    source(b, sid, changes, research=True)


def time_row(b, sid="b16-identity-aec-act-announcement"):
    return next(r for r in b["source-temporality.json"]["rows"] if r["source_id"] == sid)


MUTATIONS = {
    "parent_position_changed": lambda b: b["catalog.json"]["positions"][0].update(title="Changed"),
    "parent_position_deleted": lambda b: b["catalog.json"]["positions"].pop(0),
    "parent_positions_reordered": lambda b: b["catalog.json"]["positions"].reverse(),
    "parent_body_changed": lambda b: b["catalog.json"]["bodies"][1].update(label="Ministry employer"),
    "parent_source_changed": lambda b: b["catalog.json"]["sources"][0].update(scope="Current verified establishment"),
    "parent_pdf_relabelled": lambda b: next(s for s in b["catalog.json"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "parent_template_changed": lambda b: b["catalog.json"]["role_types"][0].update(label="Changed"),
    "shadow_template_added": lambda b: b["catalog.json"]["role_types"].append({"id":"shadow_minister","label":"Shadow Minister","family_id":"political_executive","status":"analytical_template","existence_rule":"New"}),
    "jurisdiction_changed": lambda b: b["catalog.json"]["jurisdictions"][0].update(label="Changed"),
    "ontology_release_changed": lambda b: b["catalog.json"].update(canonical_ontology_version="0.4.0"),
    "holders_enabled": lambda b: b["catalog.json"]["scope"].update(holders_included=True),
    "canonical_import_enabled": lambda b: b["catalog.json"]["scope"].update(canonical_import_authorized=True),
    "outreach_enabled": lambda b: b["catalog.json"]["scope"].update(outreach="permitted"),
    "schema_extra_properties_enabled": lambda b: b["schema.json"].update(additionalProperties=True),
    "inherited_index_changed": lambda b: b["body-universe.json"].update(approved=True),
    "new_position_removed": lambda b: b["catalog.json"]["positions"].pop(),
    "new_position_extra": lambda b: b["catalog.json"]["positions"].append(copy.deepcopy(position(b))),
    "new_position_id_reused": lambda b: position(b).update(id="gpo-0002"),
    "new_position_key_reused": lambda b: position(b).update(key="au_prime_minister"),
    "new_position_title_shortened": lambda b: position(b).update(title="Minister"),
    "new_position_context_department": lambda b: position(b).update(body_id="gpb-0001"),
    "new_position_source_extra_guide": lambda b: position(b)["evidence"].append({"source_id":"b16-ministry-s03","locator":"Treasury","claim_scope":"existence_and_label_only"}),
    "new_position_locator_wrong_row": lambda b: position(b)["evidence"][0].update(locator="Prime Minister and Cabinet; Title column; main table row 99 (header excluded)"),
    "new_position_source_failed": lambda b: position(b)["evidence"][0].update(source_id="b16-identity-aph-infosheet-attempt"),
    "new_position_source_unknown": lambda b: position(b)["evidence"][0].update(source_id="missing"),
    "new_position_source_inherited": lambda b: position(b)["evidence"][0].update(source_id="cw-s02"),
    "new_position_unknown_holder_field": lambda b: position(b).update(holder="Someone"),
    "new_position_authority_claim": lambda b: position(b)["evidence"][0].update(claim_scope="legal_power"),
    "committee_context_swapped": lambda b: position(b,75).update(body_id="gpb-0267"),
    "committee_secretary_as_office": lambda b: position(b,77).update(position_form="office"),
    "committee_chair_as_secretary": lambda b: position(b,75).update(role_type_ids=["parliament_committee_secretary"]),
    "committee_title_synthesised": lambda b: position(b,75).update(title="Chair of the Economics Committee"),
    "committee_evidence_wrong_chamber": lambda b: position(b,75)["evidence"][0].update(source_id="b16-committee-senate-membership"),
    "new_context_wrong_label": lambda b: b["catalog.json"]["bodies"][265].update(label="Economics Legislation Committee"),
    "new_context_wrong_source": lambda b: b["catalog.json"]["bodies"][265].update(source_ids=["b16-ministry-s02"]),
    "new_context_canonical": lambda b: b["catalog.json"]["bodies"][265].update(canonical_entity_id="ent-unapproved"),
    "source_url_changed": lambda b: mutate_source_both(b,"b16-ministry-s02",url="https://example.com/replacement"),
    "failed_attempt_upgraded": lambda b: mutate_source_both(b,"b16-committee-attempt-house-home",access_state="html_read"),
    "new_pdf_claim": lambda b: mutate_source_both(b,"b16-ministry-s02",access_state="pdf_read"),
    "source_observation_date_changed": lambda b: mutate_source_both(b,"b16-ministry-s02",accessed_on="2025-07-01"),
    "source_extra_effective_field": lambda b: next(s for s in b["catalog.json"]["sources"] if s["id"]=="b16-ministry-s02").update(effective_from="2025-07-01"),
    "sources_reordered": lambda b: b["catalog.json"]["sources"].append(b["catalog.json"]["sources"].pop(-2)),
    "coverage_status_promoted": lambda b: coverage(b).update(status="complete"),
    "coverage_next_action_erased": lambda b: coverage(b).update(next_action="Nothing remains"),
    "coverage_unrelated_changed": lambda b: b["catalog.json"]["coverage"][0].update(next_action="Changed"),
    "coverage_new_reference_missing": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_failed_source_added": lambda b: coverage(b)["source_ids"].append("b16-committee-attempt-house-home"),
    "coverage_denominator_invented": lambda b: coverage(b).update(denominator=83),
    "coverage_new_cell": lambda b: b["catalog.json"]["coverage"].append(copy.deepcopy(coverage(b))),
    "ministry_observation_deleted": lambda b: b["research-ministry.json"]["observations"].pop(),
    "ministry_parenthetical_merged": lambda b: observation(b,"Deputy Prime Minister").update(disposition="reuse",existing_position_id="gpo-0002"),
    "ministry_assistant_treasurer_wrong_type": lambda b: observation(b,"Assistant Treasurer").update(role_type_recommendation="assistant_minister"),
    "ministry_pm_added_twice": lambda b: observation(b,"Prime Minister").update(disposition="include"),
    "ministry_deferred_role_included": lambda b: observation(b,"Leader of the House").update(disposition="include"),
    "ministry_compound_title_split": lambda b: observation(b,"Minister for Trade and Tourism").update(title="Minister for Trade"),
    "ministry_parenthetical_wrong_parent": lambda b: observation(b,"Deputy Prime Minister").update(parent_main_observation_id="b16-ministry-observation-001"),
    "ministry_source_denominator_invented": lambda b: b["ministry-universe.json"].update(national_position_denominator=83),
    "ministry_currentness_claim": lambda b: b["ministry-universe.json"].update(extraction_state="complete_current_establishment"),
    "ministry_asat_changed": lambda b: b["ministry-universe.json"].update(source_document_as_at="2026-10-07"),
    "ministry_source_date_into_validity": lambda b: b["ministry-universe.json"].update(role_effective_from="2025-07-01"),
    "ministry_observation_mapping_wrong": lambda b: b["ministry-universe.json"]["rows"][1].update(position_id="gpo-0506"),
    "ministry_reuse_key_assigned": lambda b: b["ministry-universe.json"]["rows"][0].update(new_position_key="new_prime_minister"),
    "ministry_deferred_id_assigned": lambda b: next(r for r in b["ministry-universe.json"]["rows"] if r["disposition"]=="deferred").update(position_id="gpo-0505"),
    "ministry_row_missing": lambda b: b["ministry-universe.json"]["rows"].pop(),
    "committee_sample_as_census": lambda b: b["committee-sample.json"].update(selection_kind="complete_parliamentary_universe"),
    "committee_counts_rounded_up": lambda b: b["committee-sample.json"].update(evidenced_descriptions=9),
    "committee_deferral_removed": lambda b: b["committee-sample.json"]["rows"][1].update(deferred_roles=[]),
    "committee_deferral_absence_claim": lambda b: b["research-committees.json"]["selections"][1]["deferred_roles"][0].update(absence_inferred=True),
    "committee_sample_id_wrong": lambda b: b["committee-sample.json"]["rows"][1].update(body_id="gpb-0266"),
    "committee_seed_type_changed": lambda b: b["research-committees.json"]["position_seeds"][0].update(role_type_ids=["committee_secretariat"]),
    "context_parent_inferred": lambda b: b["context-scope.json"]["rows"][1].update(parent_body_id="gpb-0004"),
    "context_chamber_wrong": lambda b: b["context-scope.json"]["rows"][2].update(chamber_context="House of Representatives"),
    "context_government_replaced": lambda b: b["context-scope.json"]["rows"][0].update(action="add"),
    "time_observation_missing": lambda b: b["source-temporality.json"]["rows"].pop(),
    "time_future_event_completed": lambda b: time_row(b).update(determination_completed_on="2026-10-08"),
    "time_future_date_moved": lambda b: time_row(b).update(planned_determination_on="2026-10-07"),
    "time_source_update_into_validity": lambda b: time_row(b).update(effective_from="2026-07-08"),
    "time_electoral_event_invented": lambda b: time_row(b).update(electoral_use_from="2026-10-08"),
    "time_role_validity_approved": lambda b: b["source-temporality.json"].update(position_validity_assessed=True),
    "time_context_date_adopted": lambda b: time_row(b,"b16-committee-house-home").update(adopted_as_position_validity=True),
    "time_asat_date_changed": lambda b: time_row(b,"b16-ministry-s02").update(document_as_at="2026-10-07"),
    "time_publication_invented": lambda b: time_row(b,"b16-ministry-s02").update(publication_date="2025-07-01"),
    "applicability_approved": lambda b: b["applicability-observations.json"]["rows"][0].update(review_status="approved"),
    "applicability_absence_inferred": lambda b: b["applicability-observations.json"]["rows"][0].update(proposed_applicability_status="structurally_inapplicable"),
    "applicability_denominator_invented": lambda b: b["applicability-observations.json"]["rows"][0].update(denominator=83,completion_percentage=100),
    "applicability_baseline_modified": lambda b: b["applicability-observations.json"].update(baseline_modified=True),
    "applicability_failed_evidence": lambda b: b["applicability-observations.json"]["rows"][0].update(source_ids=["b16-committee-attempt-house-home"]),
    "applicability_new_scope": lambda b: b["applicability-observations.json"]["rows"][0].update(jurisdiction_id="NSW"),
    "applicability_evidence_empty": lambda b: b["applicability-observations.json"]["rows"][0].update(source_ids=[]),
    "applicability_baseline_hash_wrong": lambda b: b["applicability-observations.json"]["baseline"].update(sha256="0"*64),
    "identity_proposal_approved": lambda b: b["identity-review.json"]["proposals"][0].update(status="approved"),
    "identity_template_applied": lambda b: b["identity-review.json"].update(new_templates_added=["shadow_minister"]),
    "identity_seat_added": lambda b: b["identity-review.json"].update(seat_records_added=["seat-new"]),
    "identity_continuity_applied": lambda b: b["identity-review.json"].update(continuity_decisions_applied=["same-as"]),
    "identity_input_hash_wrong": lambda b: b["identity-review.json"]["research_input"].update(sha256="0"*64),
    "identity_source_future_completed": lambda b: next(r for r in b["research-identity.json"]["source_time_observations"] if r["source_id"]=="b16-identity-aec-act-announcement").update(determination_completed_on="2026-10-08"),
    "manifest_count_wrong": lambda b: b["batch-manifest.json"]["expected_counts"].update(positions=588),
    "manifest_added_ids_missing": lambda b: b["batch-manifest.json"]["added_position_ids"].pop(),
    "manifest_new_template_listed": lambda b: b["batch-manifest.json"].update(added_role_type_ids=["shadow_minister"]),
    "manifest_pdf_list_erased": lambda b: b["batch-manifest.json"].update(inherited_pdf_source_ids=[]),
    "manifest_parent_hash_wrong": lambda b: b["batch-manifest.json"]["parent_files"][0].update(sha256="0"*64),
    "manifest_parent_path_escape": lambda b: b["batch-manifest.json"]["parent_files"][0].update(path="../outside.json"),
    "manifest_foundation_hash_wrong": lambda b: b["batch-manifest.json"]["foundation_files"][0].update(sha256="0"*64),
    "manifest_research_hash_wrong": lambda b: b["batch-manifest.json"]["research_files"][0].update(sha256="0"*64),
    "sidecar_canonical_import_enabled": lambda b: b["ministry-universe.json"].update(canonical_import_authorized=True),
    "sidecar_holder_included": lambda b: b["committee-sample.json"].update(holders_included=True),
    "sidecar_extra_field": lambda b: b["context-scope.json"].update(holder_names=[]),
    "bundle_unknown_file": lambda b: b.update({"holders.json": []}),
}
POSITION_FIELD_MUTATIONS = {
    "record_kind": "position_pool", "position_form": "organisational_job", "jurisdiction_id": "NSW",
    "government_level": "state", "role_type_ids": ["political_adviser"], "function_facets": ["parliamentary"],
    "classification_status": "approved", "identity_status": "verified", "canonical_entity_id": "ent-new",
    "existence_basis": "conditional_description", "current_status": "current", "vacancy_status": "vacant",
    "observed_on": "2025-07-01", "valid_from": "2025-07-01", "valid_to": "2026-10-07",
    "capacity": 1, "pool_boundary": "One person", "review_status": "approved",
}
for field, value in POSITION_FIELD_MUTATIONS.items():
    MUTATIONS["position_guardrail_" + field] = lambda b, f=field, x=value: position(b).update({f:x})


class Batch16Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = v.load_bundle()

    def test_baseline_passes_and_is_not_mutated(self):
        b = copy.deepcopy(self.base)
        self.assertEqual([], v.validate_bundle(b))
        self.assertEqual(self.base, b)

    def test_exact_totals(self):
        d = self.base["catalog.json"]
        self.assertEqual((587, 268, 648, 214, 41, 480),
                         tuple(len(d[k]) for k in ("positions","bodies","sources","role_types","jurisdictions","coverage")))

    def test_parent_validation_failure_propagates(self):
        with patch.object(v.parent_validator, "validate_bundle", return_value=["deliberate-parent-failure"]):
            self.assertIn("parent15-validation:deliberate-parent-failure", v.validate_bundle(copy.deepcopy(self.base)))

    def test_actual_parent_bundle_is_passed_to_parent_validator(self):
        actual = v.parent_validator.load_bundle()
        with patch.object(v.parent_validator, "validate_bundle", return_value=[]) as mocked:
            self.assertEqual([], v.validate_bundle(copy.deepcopy(self.base)))
            mocked.assert_called_once()
            self.assertEqual(actual, mocked.call_args.args[0])
            self.assertEqual(504, len(mocked.call_args.args[0]["catalog"]["positions"]))

    def test_private_projection_does_not_rewrite_pdf_provenance(self):
        original = copy.deepcopy(self.base["catalog.json"])
        projected = v.legacy_projection(original)
        self.assertEqual(3, sum(s["access_state"]=="pdf_read" for s in original["sources"]))
        self.assertEqual(0, sum(s["access_state"]=="pdf_read" for s in projected["sources"]))
        self.assertEqual(self.base["catalog.json"], original)

    def test_parent_schema_and_eleven_indexes_are_byte_identical(self):
        self.assertEqual(12,len(v.HISTORICAL_FILES))
        for name in v.HISTORICAL_FILES:
            self.assertEqual((v.PARENT/name).read_bytes(),(v.HERE/name).read_bytes())

    def test_real_foundation_digest_mismatch_is_rejected(self):
        with patch.object(v,"FOUNDATION_DIGESTS",{**v.FOUNDATION_DIGESTS,"protocol.json":"0"*64}):
            self.assertTrue(any(e.startswith("seal:foundation-file-changed") for e in v.validate_bundle(copy.deepcopy(self.base))))

    def test_bad_input_is_reported(self):
        self.assertTrue(v.validate_bundle(None))
        self.assertTrue(v.validate_bundle({}))

    def test_research_seals_are_active_without_build_comparison(self):
        b=copy.deepcopy(self.base)
        b["research-ministry.json"]["identity_rules"][0]="Changed narrative"
        with patch.object(v,"check_reproduction",return_value=None):
            self.assertTrue(any(e.startswith("seal:") for e in v.validate_bundle(b)))

    def test_reproduction_detects_unapproved_document_extra_without_semantic_change(self):
        b=copy.deepcopy(self.base)
        b["context-scope.json"]["extra"]="Not allowed"
        errors=[]
        v.check_reproduction(b,errors)
        self.assertTrue(errors)

    def test_summary_preserves_unknown_national_completeness(self):
        s=v.summary(self.base)
        self.assertEqual("unknown; no denominator",s["national_completeness"])
        self.assertIn("not human approval",s["approval"])


def mutation_test(name, mutate, independent=False):
    def run(self):
        b=copy.deepcopy(self.base)
        mutate(b)
        if independent:
            seals={n:v.canonical_digest(b[n]) for n in v.RESEARCH_DIGESTS}
            with patch.object(v,"RESEARCH_DIGESTS",seals), patch.object(v,"check_reproduction",return_value=None):
                errors=v.validate_bundle(b)
        else:
            errors=v.validate_bundle(b)
        self.assertTrue(errors, name)
    return run


for name, mutate in MUTATIONS.items():
    setattr(Batch16Tests,"test_reject_"+name,mutation_test(name,mutate))

INDEPENDENT = [
    "new_position_title_shortened", "new_position_key_reused", "new_position_context_department",
    "new_position_source_extra_guide", "new_position_locator_wrong_row", "committee_context_swapped",
    "committee_secretary_as_office", "committee_evidence_wrong_chamber", "new_context_wrong_label",
    "ministry_assistant_treasurer_wrong_type", "ministry_parenthetical_wrong_parent", "ministry_pm_added_twice",
    "ministry_deferred_role_included", "ministry_observation_mapping_wrong", "ministry_deferred_id_assigned",
    "committee_deferral_absence_claim", "committee_counts_rounded_up", "context_parent_inferred",
    "time_future_event_completed", "time_source_update_into_validity", "time_asat_date_changed",
    "applicability_approved", "applicability_absence_inferred", "applicability_denominator_invented",
    "applicability_failed_evidence", "identity_proposal_approved", "identity_template_applied",
    "identity_source_future_completed", "manifest_parent_path_escape", "manifest_foundation_hash_wrong",
    "coverage_next_action_erased", "coverage_new_reference_missing", "failed_attempt_upgraded",
]
for name in INDEPENDENT:
    setattr(Batch16Tests,"test_independent_"+name,mutation_test(name,MUTATIONS[name],True))


if __name__ == "__main__":
    unittest.main()

