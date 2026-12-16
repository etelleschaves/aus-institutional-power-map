"""Regression checks for append-only, non-equivalent school title categories."""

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


def template(bundle, index=0):
    return new_rows(bundle, "role_types")[index]


def coverage(bundle, jurisdiction="WA", domain="service_delivery"):
    return next(c for c in bundle["catalog"]["coverage"]
                if c["jurisdiction_id"] == jurisdiction and c["domain"] == domain)


def change_source(bundle, sid=None, **changes):
    sid = sid or seed(bundle)["source_ids"][0]
    for rows in (bundle["catalog"]["sources"], bundle["research"]["sources"]):
        for source in rows:
            if source["id"] == sid:
                source.update(changes)


def doc_seals_for(bundle):
    """Bypass documentary seals only to exercise independent semantic checks."""
    stack = ExitStack()
    stack.enter_context(patch.object(validator, "DOCUMENT_DIGESTS", {
        key: validator.canonical_digest(bundle[key])
        for key in ("research", "taxonomy", "school_sample", "manifest")}))
    return stack


MUTATIONS = {
    "parent_position_edited": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_positions_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_edited": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_school_body_refreshed": lambda b: next(x for x in b["catalog"]["bodies"] if x["id"] == "gpb-0257")["source_ids"].append("b14-refresh"),
    "parent_source_edited": lambda b: b["catalog"]["sources"][0].update(limits="Current verified evidence"),
    "parent_pdf_relabelled": lambda b: next(s for s in b["catalog"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "parent_template_changed": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_deputy_template_changed": lambda b: next(t for t in b["catalog"]["role_types"] if t["id"] == "school_deputy").update(label="Deputy / Assistant / Associate Principal"),
    "parent_taxonomy_removed": lambda b: b["catalog"]["role_types"].pop(0),
    "parent_metadata_changed": lambda b: b["catalog"].update(created_on="2026-10-06"),
    "canonical_ontology_bumped": lambda b: b["catalog"].update(canonical_ontology_version="0.4.0"),
    "holder_scope_enabled": lambda b: b["catalog"]["scope"].update(holders_included=True),
    "outreach_enabled": lambda b: b["catalog"]["scope"].update(outreach="permitted"),
    "canonical_import_enabled": lambda b: b["catalog"]["scope"].update(canonical_import_authorized=True),
    "catalog_unknown_field": lambda b: b["catalog"].update(holders=[]),
    "schema_permissive": lambda b: b["schema"].update(additionalProperties=True),
    "schema_version_changed": lambda b: b["catalog"].update(schema_version="0.1.2"),
    "new_template_wrong_family": lambda b: template(b).update(family_id="judicial"),
    "new_template_generic_label": lambda b: template(b).update(label="All school leadership positions"),
    "new_template_same_as_deputy": lambda b: template(b).update(id="school_deputy"),
    "new_template_missing": lambda b: b["catalog"]["role_types"].pop(),
    "new_template_existence_universal": lambda b: template(b).update(existence_rule="Exists in every school."),
    "new_template_promoted": lambda b: template(b).update(status="canonical"),
    "new_template_alias_added": lambda b: template(b).update(aliases=["school_deputy"]),
    "new_template_authority_added": lambda b: template(b).update(seniority="below_deputy"),
    "new_position_missing": lambda b: b["catalog"]["positions"].pop(),
    "new_position_title_changed": lambda b: position(b).update(title="Deputy Principal roles"),
    "new_position_context_swapped": lambda b: position(b).update(body_id="gpb-0260"),
    "new_position_jurisdiction_swapped": lambda b: position(b).update(jurisdiction_id="NT"),
    "new_position_level_wrong": lambda b: position(b).update(government_level="commonwealth"),
    "new_position_capacity_inferred": lambda b: position(b).update(capacity=3),
    "new_position_count_from_name": lambda b: position(b).update(capacity=1),
    "new_position_identity_approved": lambda b: position(b).update(identity_status="verified"),
    "new_position_review_approved": lambda b: position(b).update(review_status="approved"),
    "new_position_validity_inferred": lambda b: position(b).update(valid_from="2026-10-07"),
    "new_position_vacancy_inferred": lambda b: position(b).update(vacancy_status="filled"),
    "new_position_currentness_inferred": lambda b: position(b).update(current_status="current"),
    "new_position_canonical_link": lambda b: position(b).update(canonical_entity_id="ent-invented"),
    "new_position_extra_role": lambda b: position(b)["role_type_ids"].append("school_deputy"),
    "new_position_deputy_mapping": lambda b: position(b).update(role_type_ids=["school_deputy"]),
    "new_position_principal_mapping": lambda b: position(b).update(role_type_ids=["school_principal"]),
    "new_position_unknown_field": lambda b: position(b).update(holder="A name"),
    "new_position_pool_boundary_missing": lambda b: position(b).update(pool_boundary=None),
    "new_position_facet_wrong": lambda b: position(b).update(function_facets=["administration"]),
    "new_position_evidence_empty": lambda b: position(b).update(evidence=[]),
    "new_position_evidence_legal": lambda b: position(b)["evidence"][0].update(claim_scope="legal_powers"),
    "new_position_locator_changed": lambda b: position(b)["evidence"][0].update(locator="Entire school system"),
    "new_position_limits_removed": lambda b: position(b).update(limitations="Complete current establishment"),
    "seed_wrong_body": lambda b: seed(b).update(body="Perth Modern School Council"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="judicial"),
    "seed_singleton": lambda b: seed(b).update(cardinality_kind="singleton"),
    "seed_office_form": lambda b: seed(b).update(position_form="office"),
    "seed_unknown_field": lambda b: seed(b).update(holder="A name"),
    "seed_future_source": lambda b: change_source(b, accessed_on="2027-01-01"),
    "seed_unavailable_source": lambda b: change_source(b, access_state="unavailable"),
    "seed_discovery_source": lambda b: change_source(b, access_state="discovery_only"),
    "seed_pdf_source": lambda b: change_source(b, access_state="pdf_read"),
    "source_forged_url": lambda b: change_source(b, url="https://example.com/invented"),
    "source_scope_overclaimed": lambda b: change_source(b, scope="All legal powers established"),
    "source_holder_added": lambda b: change_source(b, holder="A name"),
    "source_missing": lambda b: b["catalog"]["sources"].pop(),
    "historical_frontline_falsely_completed": lambda b: b["frontline_sample"]["rows"][4].update(disposition="full_sample"),
    "coverage_record_missing": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_source_missing": lambda b: coverage(b)["source_ids"].pop(),
    "coverage_next_action_changed": lambda b: coverage(b).update(next_action="Complete"),
    "coverage_status_changed": lambda b: coverage(b).update(status="route_only"),
    "coverage_denominator_inferred": lambda b: coverage(b).update(denominator=2),
    "coverage_percentage_inferred": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_unrelated_changed": lambda b: coverage(b, "TAS").update(next_action="New survey"),
    "manifest_unknown_field": lambda b: b["manifest"].update(approved=True),
    "manifest_human_approval": lambda b: b["manifest"].update(status="approved"),
    "manifest_import_authorized": lambda b: b["manifest"].update(canonical_import_authorized=True),
    "manifest_missing_parent_hash": lambda b: b["manifest"]["parent_files"].pop(),
    "manifest_parent_path_escape": lambda b: b["manifest"]["parent_files"][0].update(path="../../elsewhere"),
    "manifest_parent_hash_forged": lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64),
    "taxonomy_unknown_field": lambda b: b["taxonomy"].update(approved=True),
    "taxonomy_canonical_bump": lambda b: b["taxonomy"].update(canonical_ontology_version="0.4.0"),
    "taxonomy_changed_schema_claim": lambda b: b["taxonomy"].update(schema_version="0.1.2"),
    "taxonomy_deputy_claimed_resolved": lambda b: b["taxonomy"].update(inherited_deputy_gaps_resolved=True),
    "taxonomy_analytical_template_missing": lambda b: b["taxonomy"]["templates"].pop(),
    "taxonomy_decision_missing": lambda b: b["taxonomy"]["decisions"].pop(),
    "taxonomy_equivalence_asserted": lambda b: b["taxonomy"]["decisions"][0]["same_as_role_type_ids"].append("school_deputy"),
    "taxonomy_hierarchy_asserted": lambda b: b["taxonomy"]["decisions"][0].update(hierarchy_asserted=True),
    "taxonomy_universal_applicability": lambda b: b["taxonomy"]["decisions"][0].update(universal_applicability_asserted=True),
    "observation_seat_count_added": lambda b: b["research"]["title_observations"][0].update(capacity=2),
    "observation_unqualified_darwin_invented": lambda b: b["research"]["title_observations"][1].update(unqualified_label_observed=True),
    "observation_qualified_label_omitted": lambda b: b["research"]["title_observations"][1]["labels"].pop(),
    "observation_exact_label_reworded": lambda b: b["research"]["title_observations"][1]["labels"][0].update(exact_label="Assistant Principal Human Resources"),
    "observation_holder_added": lambda b: b["research"]["title_observations"][0].update(holder="A name"),
    "sample_gap_claimed_closed": lambda b: b["school_sample"]["rows"][0].update(parent_deputy_gap_status="resolved"),
    "sample_canonical_link": lambda b: b["school_sample"]["rows"][0].update(canonical_entity_id="ent-claim"),
    "sample_complete_percentage": lambda b: b["school_sample"].update(national_completion_percentage=100),
    "sample_missing_school": lambda b: b["school_sample"]["rows"].pop(),
}


class BatchFourteenTests(unittest.TestCase):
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

    def test_valid_213_template_bundle(self):
        self.assertEqual(len(self.bundle["catalog"]["role_types"]), 213)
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

    def test_actual_parent13_not_enlarged_catalogue_reaches_legacy_batch_validator(self):
        actual = validator.parent_validator.load_bundle()
        self.assertEqual(len(actual["catalog"]["role_types"]), 211)
        with patch.object(validator.parent_validator, "validate_bundle",
                          wraps=validator.parent_validator.validate_bundle) as call:
            self.assertEqual(validator.validate_bundle(self.bundle), [])
        call.assert_called_once_with(actual)

    def test_bad_actual_parent_blocks_bridge(self):
        bad = validator.parent_validator.load_bundle()
        bad["research"]["schools"]["position_seeds"][0]["title"] = "Invented parent title"
        with patch.object(validator.parent_validator, "load_bundle", return_value=bad), patch.object(
                validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
            errors = validator.validate_bundle(self.bundle)
        self.assertTrue(any(e.startswith("parent13-validation:") for e in errors), errors)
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
        self.assertEqual(len(projected["role_types"]), 213)
        self.assertEqual(projected["role_types"], original["role_types"])
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(original["schema_version"], "0.1.1")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in original["sources"]), 3)
        self.assertFalse(any(s["access_state"] == "pdf_read" for s in projected["sources"]))

    def test_generic_core_receives_enlarged_213_template_copy_only(self):
        with patch.object(validator.core, "validate_catalog", wraps=validator.core.validate_catalog) as call:
            self.assertEqual(validator.validate_bundle(self.bundle), [])
        call.assert_called_once()
        candidate, schema = call.call_args.args
        self.assertEqual(len(candidate["role_types"]), 213)
        self.assertEqual(len(candidate["positions"]), 498)
        self.assertEqual(candidate["schema_version"], "0.1.0")
        self.assertEqual(schema, validator.read_json(validator.CORE / "schema.json"))
        self.assertIsNot(candidate, self.bundle["catalog"])

    def test_all_inherited_records_metadata_and_bodies_are_unchanged(self):
        parent = validator.read_json(validator.PARENT / "catalog.json")
        data = self.bundle["catalog"]
        for key in parent:
            if key in {"positions", "sources", "role_types"}:
                self.assertEqual(data[key][:len(parent[key])], parent[key])
            elif key != "coverage":
                self.assertEqual(data[key], parent[key])
        self.assertEqual(len(data["positions"]), 498)
        self.assertEqual(len(data["bodies"]), 264)
        self.assertEqual(len(data["jurisdictions"]), 41)

    def test_schema_and_nine_historical_indexes_byte_identical(self):
        self.assertEqual(len(validator.HISTORICAL_FILES), 10)
        for name in validator.HISTORICAL_FILES:
            with self.subTest(file=name):
                self.assertEqual((validator.HERE / name).read_bytes(), (validator.PARENT / name).read_bytes())

    def test_both_new_pools_are_uncounted_and_unreviewed(self):
        for row in new_rows(self.bundle, "positions"):
            with self.subTest(id=row["id"]):
                self.assertEqual(row["record_kind"], "position_pool")
                self.assertEqual(row["position_form"], "aggregate")
                self.assertIsNone(row["capacity"])
                self.assertIsNone(row["valid_from"])
                self.assertIsNone(row["valid_to"])
                self.assertTrue(row["pool_boundary"])
                self.assertEqual(row["current_status"], "not_assessed")
                self.assertEqual(row["vacancy_status"], "not_assessed")
                self.assertEqual(row["review_status"], "unreviewed")

    def test_deputy_gap_in_historical_frontline_sample_is_not_closed(self):
        rows = self.bundle["frontline_sample"]["rows"]
        for key in validator.FROZEN_CONTEXT_IDS:
            row = next(r for r in rows if r["institution_key"] == key)
            self.assertEqual(row["disposition"], "partial_sample")
            self.assertEqual(len(row["position_ids"]), 1)
        deputies = [p for p in self.bundle["catalog"]["positions"] if p["role_type_ids"] == ["school_deputy"]]
        self.assertFalse(any(p["body_id"] in validator.FROZEN_CONTEXT_IDS.values() for p in deputies))

    def test_only_two_coverage_reference_lists_extend(self):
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
        self.assertEqual(changed, [("WA", "service_delivery"), ("NT", "service_delivery")])
        self.assertEqual(len(new["coverage"]) - len(changed), 478)

    def test_six_darwin_qualifiers_are_text_observations_not_six_posts(self):
        observations = self.bundle["research"]["title_observations"]
        self.assertTrue(observations[0]["unqualified_label_observed"])
        self.assertFalse(observations[1]["unqualified_label_observed"])
        self.assertEqual(len(observations[0]["labels"]), 1)
        self.assertEqual(len(observations[1]["labels"]), 6)
        self.assertTrue(all(o["counts_as_positions"] is False for o in observations))
        self.assertEqual(len(new_rows(self.bundle, "positions")), 2)

    def test_semantic_associate_cannot_be_coordinated_into_deputy(self):
        def change(b):
            seed(b)["title"] = "Deputy Principal roles — grouped description"
            position(b)["title"] = seed(b)["title"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-title-category" in e for e in errors), errors)

    def test_semantic_coordinated_template_rule_drift(self):
        def change(b):
            template(b)["existence_rule"] = "All schools have this office, below the deputy."
            b["taxonomy"]["templates"][0]["existence_rule"] = template(b)["existence_rule"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-label-preserving-templates" in e for e in errors), errors)

    def test_semantic_coordinated_source_access_demotion_is_rejected(self):
        errors = self.semantic_errors(lambda b: change_source(b, access_state="discovery_only"))
        self.assertTrue(any("required-source-not-read-html" in e for e in errors), errors)

    def test_semantic_unread_public_school_scope_source_is_rejected(self):
        sid = self.bundle["research"]["institution_dispositions"][0]["scope_source_ids"][0]
        errors = self.semantic_errors(lambda b: change_source(b, sid=sid, access_state="unavailable"))
        self.assertTrue(any("required-source-not-read-html" in e for e in errors), errors)

    def test_semantic_role_source_cannot_replace_public_school_context(self):
        def change(b):
            d = b["research"]["institution_dispositions"][0]
            d["scope_source_ids"] = seed(b)["source_ids"]
            b["school_sample"]["rows"][0]["scope_source_ids"] = d["scope_source_ids"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-institution-disposition" in e for e in errors), errors)

    def test_semantic_qualified_only_title_cannot_be_claimed_unqualified(self):
        errors = self.semantic_errors(lambda b: b["research"]["title_observations"][1].update(unqualified_label_observed=True))
        self.assertTrue(any("frozen-qualified-label-observation" in e for e in errors), errors)

    def test_semantic_qualifier_cannot_be_silently_dropped(self):
        errors = self.semantic_errors(lambda b: b["research"]["title_observations"][1]["labels"].pop())
        self.assertTrue(any("frozen-qualified-label-observation" in e for e in errors), errors)

    def test_semantic_qualifier_exact_wording_and_order_are_frozen(self):
        def change(b):
            b["research"]["title_observations"][1]["labels"][0]["exact_label"] = "Assistant Principal HR and staffing"
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-qualified-label-observation" in e for e in errors), errors)

    def test_semantic_sieu_cannot_be_expanded_without_evidence(self):
        def change(b):
            label = b["research"]["title_observations"][1]["labels"][4]
            label.update(qualifier="Year 12 and expanded abbreviation", exact_label="Assistant Principal Year 12 and expanded abbreviation")
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-qualified-label-observation" in e for e in errors), errors)

    def test_semantic_observations_cannot_be_counted_as_seats(self):
        errors = self.semantic_errors(lambda b: b["research"]["title_observations"][1].update(counts_as_positions=True))
        self.assertTrue(any(e.startswith("schema:research/title_observations/") for e in errors), errors)

    def test_semantic_swapped_position_ids_are_rejected(self):
        def change(b):
            left, right = new_rows(b, "positions")
            left["id"], right["id"] = right["id"], left["id"]
            b["manifest"]["added_position_ids"] = [left["id"], right["id"]]
            for row in b["school_sample"]["rows"]:
                row["position_id"] = left["id"] if row["institution_key"] == "wa_perth_modern" else right["id"]
            for cell in b["catalog"]["coverage"]:
                cell["record_ids"] = ["gpo-0498" if pid == "gpo-0497" else "gpo-0497" if pid == "gpo-0498" else pid for pid in cell["record_ids"]]
        errors = self.semantic_errors(change)
        self.assertTrue(any("position-id-map-or-order" in e for e in errors), errors)

    def test_semantic_sample_institution_cannot_be_swapped(self):
        errors = self.semantic_errors(lambda b: b["school_sample"]["rows"][0].update(context_id="gpb-0260"))
        self.assertTrue(any("sample:institution-projection" in e for e in errors), errors)

    def test_semantic_decision_cannot_reference_other_school(self):
        errors = self.semantic_errors(lambda b: b["taxonomy"]["decisions"][0].update(institution_key="nt_darwin_high"))
        self.assertTrue(any("decision-observation-projection" in e for e in errors), errors)

    def test_semantic_parent_selection_cannot_be_swapped(self):
        errors = self.semantic_errors(lambda b: b["research"]["institution_dispositions"][0].update(parent_selection_id="fls-0008"))
        self.assertTrue(any("frozen-institution-disposition" in e for e in errors), errors)

    def test_semantic_coverage_next_action_remains_untouched(self):
        errors = self.semantic_errors(lambda b: coverage(b).update(next_action="Counted school leadership establishment"))
        self.assertTrue(any("only-two-reference-lists-may-extend" in e for e in errors), errors)

    def test_semantic_counts_are_computed_not_trusted(self):
        errors = self.semantic_errors(lambda b: b["manifest"]["expected_counts"].update(positions=500))
        self.assertTrue(any("computed-counts-mismatch" in e for e in errors), errors)

    def test_all_sixteen_parent_hashes_are_checked(self):
        original = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 16)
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
        self.assertEqual(result["role_templates"], 213)
        self.assertEqual(result["new_contexts"], 0)
        self.assertEqual(result["label_observations_not_seats"], 7)
        self.assertFalse(result["school_deputy_gaps_resolved"])
        self.assertIn("unknown", result["national_completeness"])
        self.assertIn("not human approval", result["approval"])


def mutation_test(change):
    def test(self):
        candidate = copy.deepcopy(self.bundle)
        change(candidate)
        self.assertTrue(validator.validate_bundle(candidate))
    return test


for name, change in MUTATIONS.items():
    setattr(BatchFourteenTests, "test_reject_" + name, mutation_test(change))


if __name__ == "__main__":
    unittest.main()
