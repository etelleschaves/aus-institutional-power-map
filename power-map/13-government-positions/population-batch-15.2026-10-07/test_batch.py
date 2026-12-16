"""Regression checks for scoped, label-preserving institutional job descriptions."""

import copy
import hashlib
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import validate_batch as validator


def new_rows(bundle, table):
    parent = validator.read_json(validator.PARENT / "catalog.json")
    return bundle["catalog"][table][len(parent[table]):]


def seed(bundle, index=0):
    return bundle["research"]["position_seeds"][index]


def position(bundle, index=0):
    return new_rows(bundle, "positions")[index]


def observation(bundle, index=0):
    return bundle["research"]["role_observations"][index]


def disposition(bundle, index=0):
    return bundle["research"]["institution_dispositions"][index]


def template(bundle):
    return new_rows(bundle, "role_types")[0]


def coverage(bundle, jurisdiction="ACT", domain="service_delivery"):
    return next(c for c in bundle["catalog"]["coverage"]
                if c["jurisdiction_id"] == jurisdiction and c["domain"] == domain)


def change_source(bundle, sid=None, **changes):
    sid = sid or seed(bundle)["source_ids"][0]
    for rows in (bundle["catalog"]["sources"], bundle["research"]["sources"]):
        for source in rows:
            if source["id"] == sid:
                source.update(changes)


def doc_seals_for(bundle):
    """Bypass documentary seals to exercise independent semantic checks."""
    return patch.object(validator, "DOCUMENT_DIGESTS", {
        key: validator.canonical_digest(bundle[key]) for key in validator.DOCUMENT_DIGESTS})


MUTATIONS = {
    "parent_position_edited": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_positions_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_edited": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_body_removed": lambda b: b["catalog"]["bodies"].pop(0),
    "parent_provider_refreshed": lambda b: next(x for x in b["catalog"]["bodies"] if x["id"] == "gpb-0256")["source_ids"].append("b15-health-chs-about"),
    "parent_source_edited": lambda b: b["catalog"]["sources"][0].update(limits="Current verified evidence"),
    "parent_pdf_relabelled": lambda b: next(s for s in b["catalog"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "parent_template_changed": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_clinical_template_changed": lambda b: next(t for t in b["catalog"]["role_types"] if t["id"] == "health_clinical_director").update(label="Medical and nursing statutory office"),
    "parent_taxonomy_removed": lambda b: b["catalog"]["role_types"].pop(0),
    "parent_metadata_changed": lambda b: b["catalog"].update(created_on="2026-10-06"),
    "parent_jurisdiction_changed": lambda b: b["catalog"]["jurisdictions"][0].update(label="Changed"),
    "canonical_ontology_bumped": lambda b: b["catalog"].update(canonical_ontology_version="0.4.0"),
    "holder_scope_enabled": lambda b: b["catalog"]["scope"].update(holders_included=True),
    "outreach_enabled": lambda b: b["catalog"]["scope"].update(outreach="permitted"),
    "canonical_import_enabled": lambda b: b["catalog"]["scope"].update(canonical_import_authorized=True),
    "catalog_unknown_field": lambda b: b["catalog"].update(holders=[]),
    "schema_permissive": lambda b: b["schema"].update(additionalProperties=True),
    "schema_version_changed": lambda b: b["catalog"].update(schema_version="0.1.2"),
    "new_template_wrong_family": lambda b: template(b).update(family_id="judicial"),
    "new_template_generic_label": lambda b: template(b).update(label="All emergency positions"),
    "new_template_same_as_head": lambda b: template(b).update(id="emergency_commissioner"),
    "new_template_missing": lambda b: b["catalog"]["role_types"].pop(),
    "new_template_existence_universal": lambda b: template(b).update(existence_rule="Exists in every service."),
    "new_template_promoted": lambda b: template(b).update(status="canonical"),
    "new_template_authority_added": lambda b: template(b).update(seniority="legal_commander"),
    "new_position_missing": lambda b: b["catalog"]["positions"].pop(),
    "new_position_reordered": lambda b: b["catalog"]["positions"].append(b["catalog"]["positions"].pop(-2)),
    "new_position_title_changed": lambda b: position(b).update(title="Chief Executive Officer"),
    "new_position_context_swapped": lambda b: position(b).update(body_id="gpb-0256"),
    "new_position_jurisdiction_swapped": lambda b: position(b).update(jurisdiction_id="QLD"),
    "new_position_level_wrong": lambda b: position(b).update(government_level="commonwealth"),
    "new_position_capacity_inferred": lambda b: position(b).update(capacity=1),
    "new_position_identity_approved": lambda b: position(b).update(identity_status="verified"),
    "new_position_review_approved": lambda b: position(b).update(review_status="approved"),
    "new_position_validity_inferred": lambda b: position(b).update(valid_from="2026-09-23"),
    "new_position_vacancy_inferred": lambda b: position(b, 2).update(vacancy_status="vacant"),
    "new_position_currentness_inferred": lambda b: position(b).update(current_status="current"),
    "new_position_canonical_link": lambda b: position(b).update(canonical_entity_id="ent-invented"),
    "new_position_extra_role": lambda b: position(b)["role_type_ids"].append("hospital_ceo"),
    "new_position_ceo_mapping": lambda b: position(b).update(role_type_ids=["hospital_ceo"]),
    "new_position_unknown_field": lambda b: position(b).update(holder="A name"),
    "new_position_office_inference": lambda b: position(b).update(position_form="office"),
    "new_position_pool_inference": lambda b: position(b).update(record_kind="position_pool", position_form="aggregate", pool_boundary="All managers"),
    "new_position_facet_wrong": lambda b: position(b).update(function_facets=["administration"]),
    "new_position_evidence_empty": lambda b: position(b).update(evidence=[]),
    "new_position_evidence_legal": lambda b: position(b)["evidence"][0].update(claim_scope="legal_powers"),
    "new_position_locator_changed": lambda b: position(b)["evidence"][0].update(locator="Entire provider"),
    "new_position_limits_removed": lambda b: position(b).update(limitations="Complete current establishment"),
    "new_context_provider_merge": lambda b: new_rows(b, "bodies")[0].update(label="Canberra Health Services"),
    "new_context_canonical_link": lambda b: new_rows(b, "bodies")[0].update(canonical_entity_id="ent-canberra"),
    "new_context_read_evidence_removed": lambda b: new_rows(b, "bodies")[0].update(source_ids=["b15-health-canberra-location-attempt"]),
    "seed_wrong_body": lambda b: seed(b).update(body="North Canberra Hospital"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="defence_security"),
    "seed_pool": lambda b: seed(b).update(cardinality_kind="pool"),
    "seed_office_form": lambda b: seed(b).update(position_form="office"),
    "seed_unknown_field": lambda b: seed(b).update(holder="A name"),
    "source_future_date": lambda b: change_source(b, accessed_on="2027-01-01"),
    "source_unavailable": lambda b: change_source(b, access_state="unavailable"),
    "source_discovery": lambda b: change_source(b, access_state="discovery_only"),
    "source_pdf": lambda b: change_source(b, access_state="pdf_read"),
    "source_forged_url": lambda b: change_source(b, url="https://example.com/invented"),
    "source_scope_overclaimed": lambda b: change_source(b, scope="All legal powers established"),
    "source_holder_added": lambda b: change_source(b, holder="A name"),
    "source_missing": lambda b: b["catalog"]["sources"].pop(),
    "failed_route_promoted": lambda b: change_source(b, sid="b15-health-canberra-location-attempt", access_state="html_read"),
    "historical_frontline_falsely_completed": lambda b: b["frontline_sample"]["rows"][4].update(disposition="full_sample"),
    "historical_school_gap_changed": lambda b: b["school_sample"]["rows"][0].update(parent_deputy_gap_status="resolved"),
    "coverage_record_missing": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_source_missing": lambda b: coverage(b)["source_ids"].pop(),
    "coverage_next_action_changed": lambda b: coverage(b).update(next_action="Complete"),
    "coverage_status_changed": lambda b: coverage(b).update(status="route_only"),
    "coverage_denominator_inferred": lambda b: coverage(b).update(denominator=6),
    "coverage_percentage_inferred": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_unrelated_changed": lambda b: coverage(b, "TAS").update(next_action="New survey"),
    "manifest_unknown_field": lambda b: b["manifest"].update(approved=True),
    "manifest_human_approval": lambda b: b["manifest"].update(status="approved"),
    "manifest_import_authorized": lambda b: b["manifest"].update(canonical_import_authorized=True),
    "manifest_missing_parent_hash": lambda b: b["manifest"]["parent_files"].pop(),
    "manifest_parent_path_escape": lambda b: b["manifest"]["parent_files"][0].update(path="../../elsewhere"),
    "manifest_parent_hash_forged": lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64),
    "manifest_pdf_missing": lambda b: b["manifest"]["inherited_pdf_source_ids"].pop(),
    "taxonomy_unknown_field": lambda b: b["taxonomy"].update(approved=True),
    "taxonomy_canonical_bump": lambda b: b["taxonomy"].update(canonical_ontology_version="0.4.0"),
    "taxonomy_changed_schema_claim": lambda b: b["taxonomy"].update(schema_version="0.1.2"),
    "taxonomy_analytical_template_missing": lambda b: b["taxonomy"]["templates"].pop(),
    "taxonomy_decision_missing": lambda b: b["taxonomy"]["mapping_decisions"].pop(),
    "taxonomy_equivalence_asserted": lambda b: b["taxonomy"]["mapping_decisions"][0]["same_as_role_type_ids"].append("hospital_ceo"),
    "taxonomy_hierarchy_asserted": lambda b: b["taxonomy"]["mapping_decisions"][0].update(hierarchy_asserted=True),
    "taxonomy_universal_applicability": lambda b: b["taxonomy"]["mapping_decisions"][0].update(universal_applicability_asserted=True),
    "observation_seat_count_added": lambda b: observation(b).update(capacity=1),
    "observation_legal_edge": lambda b: observation(b).update(authority_edge_asserted=True),
    "observation_title_constructed": lambda b: observation(b, 4).update(display_title_constructed=True),
    "observation_portfolio_dropped": lambda b: observation(b, 4).update(portfolio=None),
    "observation_portfolio_changed": lambda b: observation(b, 4).update(portfolio="Emergency Management"),
    "observation_holder_added": lambda b: observation(b).update(holder="A name"),
    "observation_missing": lambda b: b["research"]["role_observations"].pop(),
    "sample_canonical_link": lambda b: b["clinical_sample"]["rows"][0].update(canonical_entity_id="ent-claim"),
    "sample_complete_percentage": lambda b: b["clinical_sample"].update(national_completion_percentage=100),
    "sample_missing_institution": lambda b: b["clinical_sample"]["rows"].pop(),
    "sample_role_missing": lambda b: b["clinical_sample"]["rows"][0]["position_ids"].pop(),
    "sample_related_provider_removed": lambda b: b["clinical_sample"]["rows"][0].update(related_provider_context_id=None),
}


class BatchFifteenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = validator.load_bundle()

    def semantic_errors(self, change):
        candidate = copy.deepcopy(self.bundle)
        change(candidate)
        with doc_seals_for(candidate), patch.object(
                validator, "legacy_projection", side_effect=AssertionError("Invalid data reached bridge")) as bridge:
            errors = validator.validate_bundle(candidate)
        self.assertTrue(errors)
        bridge.assert_not_called()
        return errors

    def test_valid_214_template_bundle(self):
        self.assertEqual(len(self.bundle["catalog"]["role_types"]), 214)
        self.assertEqual(validator.validate_bundle(copy.deepcopy(self.bundle)), [])

    def test_input_and_files_are_preserved(self):
        candidate = copy.deepcopy(self.bundle)
        original = copy.deepcopy(candidate)
        paths = {validator.REPO / e["path"] for e in candidate["manifest"]["parent_files"]}
        paths |= set(validator.HERE.glob("*.json"))
        hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        self.assertEqual(validator.validate_bundle(candidate), [])
        self.assertEqual(candidate, original)
        self.assertEqual(hashes, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})

    def test_actual_parent14_not_enlarged_catalogue_reaches_parent_validator(self):
        actual = validator.parent_validator.load_bundle()
        self.assertEqual(len(actual["catalog"]["role_types"]), 213)
        self.assertEqual(len(actual["catalog"]["positions"]), 498)
        with patch.object(validator.parent_validator, "validate_bundle",
                          wraps=validator.parent_validator.validate_bundle) as call:
            self.assertEqual(validator.validate_bundle(self.bundle), [])
        call.assert_called_once_with(actual)

    def test_bad_actual_parent_blocks_bridge(self):
        bad = validator.parent_validator.load_bundle()
        bad["research"]["position_seeds"][0]["title"] = "Invented parent title"
        with patch.object(validator.parent_validator, "load_bundle", return_value=bad), patch.object(
                validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
            errors = validator.validate_bundle(self.bundle)
        self.assertTrue(any(e.startswith("parent14-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_bad_original_pdf_receipt_blocks_descendant_bridges(self):
        chain = [validator, validator.parent_validator]
        while chain[-1].PARENT.name != "population-batch-06.2026-10-05":
            chain.append(chain[-1].parent_validator)
        parent6 = chain[-1].parent_validator
        bad = parent6.load_bundle()
        bad["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent6, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(
                module, "legacy_projection", side_effect=AssertionError("Bridge ran"))) for module in chain]
            errors = validator.validate_bundle(self.bundle)
        self.assertTrue(any("parent6-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_private_projection_does_not_change_templates_or_persist_pdf_states(self):
        original = copy.deepcopy(self.bundle["catalog"])
        projected = validator.legacy_projection(original)
        self.assertEqual(original, self.bundle["catalog"])
        self.assertEqual(len(projected["role_types"]), 214)
        self.assertEqual(projected["role_types"], original["role_types"])
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(original["schema_version"], "0.1.1")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in original["sources"]), 3)
        self.assertFalse(any(s["access_state"] == "pdf_read" for s in projected["sources"]))

    def test_generic_core_receives_enlarged_214_template_copy_only(self):
        with patch.object(validator.core, "validate_catalog", wraps=validator.core.validate_catalog) as call:
            self.assertEqual(validator.validate_bundle(self.bundle), [])
        call.assert_called_once()
        candidate, schema = call.call_args.args
        self.assertEqual(len(candidate["role_types"]), 214)
        self.assertEqual(len(candidate["positions"]), 504)
        self.assertEqual(candidate["schema_version"], "0.1.0")
        self.assertEqual(schema, validator.read_json(validator.CORE / "schema.json"))
        self.assertIsNot(candidate, self.bundle["catalog"])

    def test_all_inherited_records_metadata_and_jurisdictions_are_unchanged(self):
        parent = validator.read_json(validator.PARENT / "catalog.json")
        data = self.bundle["catalog"]
        for key in parent:
            if key in {"positions", "sources", "role_types", "bodies"}:
                self.assertEqual(data[key][:len(parent[key])], parent[key])
            elif key != "coverage":
                self.assertEqual(data[key], parent[key])
        self.assertEqual(len(data["positions"]), 504)
        self.assertEqual(len(data["bodies"]), 265)
        self.assertEqual(len(data["jurisdictions"]), 41)

    def test_schema_and_ten_historical_indexes_byte_identical(self):
        self.assertEqual(len(validator.HISTORICAL_FILES), 11)
        for name in validator.HISTORICAL_FILES:
            with self.subTest(file=name):
                self.assertEqual((validator.HERE / name).read_bytes(), (validator.PARENT / name).read_bytes())

    def test_six_jobs_are_uncounted_unreviewed_and_not_legal_offices(self):
        self.assertEqual(len(new_rows(self.bundle, "positions")), 6)
        for row in new_rows(self.bundle, "positions"):
            with self.subTest(id=row["id"]):
                self.assertEqual(row["record_kind"], "identifiable_position")
                self.assertEqual(row["position_form"], "organisational_job")
                for field in ("capacity", "valid_from", "valid_to", "pool_boundary", "canonical_entity_id"):
                    self.assertIsNone(row[field])
                self.assertEqual(row["current_status"], "not_assessed")
                self.assertEqual(row["vacancy_status"], "not_assessed")
                self.assertEqual(row["review_status"], "unreviewed")

    def test_only_five_coverage_reference_lists_extend(self):
        parent = validator.read_json(validator.PARENT / "catalog.json")
        new = self.bundle["catalog"]
        changed = []
        for old, cell in zip(parent["coverage"], new["coverage"]):
            if old != cell:
                changed.append((cell["jurisdiction_id"], cell["domain"]))
                for key in set(cell) - {"record_ids", "source_ids"}:
                    self.assertEqual(cell[key], old[key])
                self.assertEqual(cell["record_ids"][:len(old["record_ids"])], old["record_ids"])
                self.assertEqual(cell["source_ids"][:len(old["source_ids"])], old["source_ids"])
        self.assertEqual(set(changed), {("ACT", "service_delivery"), ("QLD", "service_delivery"),
            ("VIC", "service_delivery"), ("ACT", "defence_security"), ("QLD", "defence_security")})
        self.assertEqual(len(new["coverage"]) - len(changed), 475)

    def test_institution_site_and_provider_are_distinct_contexts(self):
        bodies = new_rows(self.bundle, "bodies")
        self.assertEqual(len(bodies), 1)
        self.assertEqual(bodies[0]["id"], "gpb-0265")
        self.assertEqual(bodies[0]["label"], "Canberra Hospital")
        for index in (0, 1):
            self.assertEqual(position(self.bundle, index)["body_id"], "gpb-0265")
            self.assertEqual(observation(self.bundle, index)["related_provider_context_id"], "gpb-0256")
            self.assertEqual(observation(self.bundle, index)["scope_level"], "hospital_site")
        self.assertEqual(position(self.bundle, 2)["body_id"], "gpb-0255")
        self.assertEqual(observation(self.bundle, 2)["scope_level"], "health_service_provider")

    def test_operational_title_and_portfolio_are_not_synthesized(self):
        self.assertEqual(position(self.bundle, 4)["title"], "Superintendent")
        self.assertEqual(observation(self.bundle, 4)["portfolio"], "Operations")
        self.assertEqual(observation(self.bundle, 4)["portfolio_presentation"], "separate_from_title")
        self.assertEqual(observation(self.bundle, 5)["portfolio_presentation"], "embedded_in_title")
        self.assertEqual(observation(self.bundle, 5)["portfolio"], "Operations, North, Rural and Remote")
        self.assertEqual(position(self.bundle, 5)["title"], "Deputy Commissioner Operations, North, Rural and Remote")

    def test_nursing_compound_heading_is_one_unsplit_description(self):
        rows = [p for p in new_rows(self.bundle, "positions") if p["body_id"] == "gpb-0254"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "Executive Director Nursing and Chief Nursing Officer")
        self.assertNotIn("Allied Health", rows[0]["title"])
        self.assertEqual(observation(self.bundle, 3)["portfolio_presentation"], "compound_title_preserved")

    def test_existing_templates_reused_without_aliases_or_legal_equivalence(self):
        decisions = self.bundle["taxonomy"]["mapping_decisions"]
        self.assertEqual([d["template_action"] for d in decisions], ["reuse"] * 4 + ["add"] * 2)
        self.assertEqual([p["role_type_ids"] for p in new_rows(self.bundle, "positions")],
            [["service_institution_manager"]] + [["health_clinical_director"]] * 3 + [["emergency_operational_leader"]] * 2)
        self.assertTrue(all(not d["same_as_role_type_ids"] and not d["hierarchy_asserted"] for d in decisions))

    def test_unavailable_routes_do_not_support_bodies_positions_or_coverage(self):
        failed = {s["id"] for s in self.bundle["research"]["sources"] if s["access_state"] == "unavailable"}
        self.assertEqual(len(failed), 2)
        self.assertFalse(any(e["source_id"] in failed for p in new_rows(self.bundle, "positions") for e in p["evidence"]))
        self.assertFalse(any(sid in failed for body in new_rows(self.bundle, "bodies") for sid in body["source_ids"]))
        self.assertFalse(any(sid in failed for c in self.bundle["catalog"]["coverage"] for sid in c["source_ids"]))

    def test_new_sources_are_ten_html_and_two_unavailable_without_pdf(self):
        states = [s["access_state"] for s in new_rows(self.bundle, "sources")]
        self.assertEqual(states.count("html_read"), 10)
        self.assertEqual(states.count("unavailable"), 2)
        self.assertEqual(states.count("pdf_read"), 0)
        self.assertEqual(states.count("discovery_only"), 0)

    def test_semantic_coordinated_site_cannot_be_merged_with_provider(self):
        def change(b):
            for index in (0, 1):
                position(b, index)["body_id"] = "gpb-0256"
                observation(b, index)["body_id"] = "gpb-0256"
            disposition(b)["context_id"] = "gpb-0256"
            b["clinical_sample"]["rows"][0]["context_id"] = "gpb-0256"
        errors = self.semantic_errors(change)
        self.assertTrue(any("position-projection" in e for e in errors), errors)

    def test_semantic_coordinated_act_title_cannot_absorb_portfolio(self):
        def change(b):
            seed(b, 4)["title"] = "Superintendent Operations"
            position(b, 4)["title"] = "Superintendent Operations"
            observation(b, 4)["exact_title"] = "Superintendent Operations"
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-role-scope-and-title" in e for e in errors), errors)

    def test_semantic_ops_template_cannot_be_equated_to_agency_head(self):
        def change(b):
            for index in (4, 5):
                seed(b, index)["role_type_ids"] = ["emergency_commissioner"]
                position(b, index)["role_type_ids"] = ["emergency_commissioner"]
        errors = self.semantic_errors(change)
        self.assertTrue(any(e.startswith("schema:") for e in errors), errors)

    def test_semantic_nursing_compound_cannot_be_replaced_by_historical_title(self):
        def change(b):
            title = "Executive Director Nursing, Allied Health and Chief Nursing Officer"
            seed(b, 3)["title"] = title
            position(b, 3)["title"] = title
            observation(b, 3)["exact_title"] = title
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-role-scope-and-title" in e for e in errors), errors)

    def test_semantic_northern_qas_title_cannot_inherit_southern_acting_prefix(self):
        def change(b):
            title = "A/ " + seed(b, 5)["title"]
            seed(b, 5)["title"] = title
            position(b, 5)["title"] = title
            observation(b, 5)["exact_title"] = title
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-role-scope-and-title" in e for e in errors), errors)

    def test_semantic_coordinated_template_rule_drift(self):
        def change(b):
            template(b)["existence_rule"] = "All services have this legal rank."
            b["taxonomy"]["templates"][0]["existence_rule"] = template(b)["existence_rule"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-operational-template" in e for e in errors), errors)

    def test_semantic_coordinated_source_access_demotion_is_rejected(self):
        errors = self.semantic_errors(lambda b: change_source(b, access_state="discovery_only"))
        self.assertTrue(any("required-source-not-read-html" in e for e in errors), errors)

    def test_semantic_unread_public_scope_source_is_rejected(self):
        errors = self.semantic_errors(lambda b: change_source(b, sid="b15-health-chs-about", access_state="unavailable"))
        self.assertTrue(any("required-source-not-read-html" in e for e in errors), errors)

    def test_semantic_forged_official_url_is_rejected(self):
        errors = self.semantic_errors(lambda b: change_source(b, url="https://example.com/official"))
        self.assertTrue(any("frozen-source-url-and-access" in e for e in errors), errors)

    def test_semantic_failed_route_cannot_be_promoted(self):
        errors = self.semantic_errors(lambda b: change_source(b, sid="b15-health-canberra-location-attempt", access_state="html_read"))
        self.assertTrue(any("frozen-source-url-and-access" in e for e in errors), errors)

    def test_semantic_role_source_cannot_replace_public_context(self):
        def change(b):
            disposition(b)["scope_source_ids"] = seed(b)["source_ids"]
            b["clinical_sample"]["rows"][0]["scope_source_ids"] = seed(b)["source_ids"]
            for index in (0, 1):
                observation(b, index)["scope_source_ids"] = seed(b)["source_ids"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-institution-disposition" in e for e in errors), errors)

    def test_semantic_qas_role_and_scope_may_share_one_read_source(self):
        self.assertEqual(disposition(self.bundle, 4)["scope_source_ids"], seed(self.bundle, 5)["source_ids"])
        self.assertEqual(len(disposition(self.bundle, 4)["source_ids"]), 1)
        self.assertEqual(validator.validate_bundle(self.bundle), [])

    def test_semantic_ids_cannot_be_coordinately_swapped(self):
        def change(b):
            position(b)["id"], position(b, 1)["id"] = "gpo-0500", "gpo-0499"
            b["manifest"]["added_position_ids"][:2] = ["gpo-0500", "gpo-0499"]
            b["clinical_sample"]["rows"][0]["position_ids"] = ["gpo-0500", "gpo-0499"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("position-id-map-or-order" in e for e in errors), errors)

    def test_semantic_context_cannot_be_relabelled_legal_entity(self):
        errors = self.semantic_errors(lambda b: new_rows(b, "bodies")[0].update(label="Canberra Hospital statutory corporation"))
        self.assertTrue(any("new-hospital-site-context-projection" in e for e in errors), errors)

    def test_semantic_decision_cannot_reference_another_role(self):
        errors = self.semantic_errors(lambda b: b["taxonomy"]["mapping_decisions"][0].update(observation_id="cro-0002"))
        self.assertTrue(any("decision-observation-projection" in e for e in errors), errors)

    def test_semantic_clinical_portfolio_presentation_is_frozen(self):
        errors = self.semantic_errors(lambda b: observation(b, 3).update(portfolio_presentation="not_separately_recorded"))
        self.assertTrue(any("frozen-title-portfolio-observation" in e for e in errors), errors)

    def test_semantic_qas_portfolio_is_not_a_separate_body(self):
        errors = self.semantic_errors(lambda b: disposition(b, 4).update(label="North, Rural and Remote"))
        self.assertTrue(any("frozen-institution-disposition" in e for e in errors), errors)

    def test_semantic_coverage_next_action_remains_untouched(self):
        errors = self.semantic_errors(lambda b: coverage(b).update(next_action="Complete clinical establishment"))
        self.assertTrue(any("only-five-reference-lists-may-extend" in e for e in errors), errors)

    def test_semantic_unavailable_route_cannot_be_added_to_coverage(self):
        errors = self.semantic_errors(lambda b: coverage(b)["source_ids"].append("b15-health-canberra-location-attempt"))
        self.assertTrue(any("only-five-reference-lists-may-extend" in e for e in errors), errors)

    def test_semantic_wrong_domain_scope_cannot_leak_into_coverage(self):
        errors = self.semantic_errors(lambda b: coverage(b, "ACT", "defence_security")["source_ids"].append("b15-health-chs-about"))
        self.assertTrue(any("only-five-reference-lists-may-extend" in e for e in errors), errors)

    def test_semantic_counts_are_computed_not_trusted(self):
        errors = self.semantic_errors(lambda b: b["manifest"]["expected_counts"].update(positions=505))
        self.assertTrue(any("computed-counts-mismatch" in e for e in errors), errors)

    def test_all_seventeen_parent_hashes_are_checked(self):
        original = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 17)
        for entry in self.bundle["manifest"]["parent_files"]:
            target = validator.REPO / entry["path"]
            self.assertEqual(hashlib.sha256(original(target)).hexdigest(), entry["sha256"])
            def changed(path):
                result = original(path)
                return result + b"\n" if path == target else result
            with self.subTest(path=entry["path"]), patch.object(Path, "read_bytes", changed):
                self.assertTrue(validator.validate_bundle(self.bundle))

    def test_byte_only_historical_drift_is_rejected(self):
        original = Path.read_bytes
        for name in validator.HISTORICAL_FILES:
            target = validator.HERE / name
            def changed(path):
                result = original(path)
                return result + b"\n" if path == target else result
            with self.subTest(file=name), patch.object(Path, "read_bytes", changed):
                errors = validator.validate_bundle(self.bundle)
                self.assertTrue(any("historical-bytes-changed" in e for e in errors), errors)

    def test_schema_failure_precedes_parent_and_bridge(self):
        bad = copy.deepcopy(self.bundle)
        position(bad)["capacity"] = 6
        with patch.object(validator.parent_validator, "load_bundle", side_effect=AssertionError("Parent loaded")) as parent, patch.object(
                validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
            errors = validator.validate_bundle(bad)
        self.assertTrue(any(e.startswith("schema:") for e in errors), errors)
        parent.assert_not_called()
        bridge.assert_not_called()

    def test_summary_does_not_assert_human_approval_or_completeness(self):
        result = validator.summary(self.bundle)
        self.assertEqual(result["role_templates"], 214)
        self.assertEqual(result["new_contexts"], 1)
        self.assertEqual(result["role_observations"], 6)
        self.assertTrue(result["coverage_status_and_next_action_unchanged"])
        self.assertIn("unknown", result["national_completeness"])
        self.assertIn("not human approval", result["approval"])


def mutation_test(change):
    def test(self):
        candidate = copy.deepcopy(self.bundle)
        change(candidate)
        self.assertNotEqual(candidate, self.bundle, "Mutation must change the actual candidate")
        self.assertTrue(validator.validate_bundle(candidate))
    return test


for name, change in MUTATIONS.items():
    setattr(BatchFifteenTests, "test_reject_" + name, mutation_test(change))


if __name__ == "__main__":
    unittest.main()
