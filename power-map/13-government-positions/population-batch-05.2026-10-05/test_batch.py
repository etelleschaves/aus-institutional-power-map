"""Adversarial regression checks for cross-jurisdiction office population."""

import copy
import unittest

from validate_batch import SELECTED, load_bundle, validate_bundle


class PopulationBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

    def mutate(self, action):
        bundle = copy.deepcopy(self.bundle)
        action(bundle)
        errors = validate_bundle(bundle)
        self.assertIsInstance(errors, list)
        return errors

    def first_seed(self, b):
        return b["research"]["east"]["position_seeds"][0]

    def new_position(self, b):
        ids = set(b["manifest"]["new_position_ids"])
        return next(p for p in b["catalog"]["positions"] if p["id"] in ids)

    def by_key(self, b, key):
        return next(p for p in b["catalog"]["positions"] if p["key"] == key)

    def new_body(self, b):
        ids = set(b["manifest"]["new_body_ids"])
        return next(row for row in b["catalog"]["bodies"] if row["id"] in ids)

    def first_disposition(self, b):
        return b["research"]["east"]["institution_dispositions"][0]

    def test_bundle_passes(self):
        self.assertEqual(validate_bundle(self.bundle), [])

    def test_all_eight_jurisdictions_have_new_records(self):
        ids = set(self.bundle["manifest"]["new_position_ids"])
        self.assertEqual({p["jurisdiction_id"] for p in self.bundle["catalog"]["positions"] if p["id"] in ids},
                         {"NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT"})

    def test_same_name_departments_are_distinct_jurisdiction_contexts(self):
        rows = [b for b in self.bundle["catalog"]["bodies"]
                if b["label"] == "Department of Treasury and Finance"]
        self.assertEqual({b["jurisdiction_id"] for b in rows}, {"VIC", "WA", "SA", "TAS", "NT"})
        self.assertEqual(len(rows), 5)
        self.assertEqual(len({b["id"] for b in rows}), 5)

    def test_act_combined_department_only_once(self):
        rows = [r for r in self.bundle["sample"]["rows"] if r["jurisdiction_id"] == "ACT"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0]["context_ids"]), 1)
        self.assertEqual(len(rows[0]["position_ids"]), 3)

    def test_unavailable_routes_do_not_support_positions(self):
        sources = {s["id"]: s for s in self.bundle["catalog"]["sources"]}
        ids = set(self.bundle["manifest"]["new_position_ids"])
        for p in self.bundle["catalog"]["positions"]:
            if p["id"] in ids:
                self.assertTrue(all(sources[e["source_id"]]["access_state"] == "html_read" for e in p["evidence"]))

    def test_parent_position_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["positions"][0].update(title="Altered")))

    def test_parent_body_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["bodies"][0].update(label="Altered")))

    def test_parent_source_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["sources"][0].update(title="Altered")))

    def test_parent_table_reordered(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["positions"].reverse()))

    def test_taxonomy_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["role_types"][0].update(label="Altered")))

    def test_jurisdiction_hierarchy_changed(self):
        self.assertTrue(self.mutate(lambda b: next(j for j in b["catalog"]["jurisdictions"] if j["id"] == "NSW").update(parent_id="AU")))

    def test_parent_hash_changed(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64)))

    def test_parent_hash_path_escape(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(path="../../other")))

    def test_parent_hash_duplicate(self):
        def action(b):
            b["manifest"]["parent_files"][1] = copy.deepcopy(b["manifest"]["parent_files"][0])
        self.assertTrue(self.mutate(action))

    def test_commonwealth_universe_row_removed(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"].pop()))

    def test_commonwealth_universe_reordered(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"].reverse()))

    def test_commonwealth_universe_metadata_changed(self):
        self.assertTrue(self.mutate(lambda b: b["universe"].update(universe_definition="Changed")))

    def test_commonwealth_universe_link_changed(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"][0].update(context_ids=["gpb-0001"])))

    def test_sample_row_removed(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"].pop()))

    def test_sample_row_duplicated(self):
        def action(b):
            b["sample"]["rows"][1] = copy.deepcopy(b["sample"]["rows"][0])
        self.assertTrue(self.mutate(action))

    def test_sample_unknown_institution(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(institution_key="invented")))

    def test_sample_duplicate_row_id(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][1].update(row_id=b["sample"]["rows"][0]["row_id"])))

    def test_sample_body_label_changed(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(label="Merged department")))

    def test_sample_wrong_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(jurisdiction_id="VIC")))

    def test_sample_canonical_identity(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(canonical_entity_id="ent-1")))

    def test_sample_holder_field(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(holder="not permitted")))

    def test_sample_no_link_basis(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(link_basis="")))

    def test_sample_missing_position_link(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(position_ids=[])))

    def test_sample_missing_context_link(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(context_ids=[])))

    def test_sample_gaps_removed(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(gaps=[])))

    def test_sample_false_complete_status(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(disposition="complete")))

    def test_sample_false_deferred_status(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(disposition="deferred")))

    def test_sample_selection_basis_changed(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(selection_basis="Different")))

    def test_sample_missing_source(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0]["source_ids"].pop()))

    def test_sample_full_universe_claim(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(universe_status="complete")))

    def test_sample_percentage_claim(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(national_completion_percentage=100)))

    def test_sample_jurisdiction_completion_claim(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(jurisdiction_completeness="complete")))

    def test_sample_jurisdiction_removed(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["jurisdiction_ids"].pop()))

    def test_sample_bad_date(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(observed_on="2026-13-01")))

    def test_manifest_inflated_count(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["counts"].update(new_position_records=999)))

    def test_manifest_missing_position(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_position_ids"].pop()))

    def test_manifest_duplicate_position(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_position_ids"].append(b["manifest"]["new_position_ids"][0])))

    def test_manifest_missing_body(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_body_ids"].pop()))

    def test_manifest_missing_source(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_source_ids"].pop()))

    def test_manifest_missing_institution(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["selected_institution_keys"].pop()))

    def test_manifest_wrong_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["selected_jurisdiction_ids"].append("AU")))

    def test_manifest_import_authorized(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(canonical_import_authorized=True)))

    def test_manifest_human_approval(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(status="approved")))

    def test_manifest_bad_date(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(created_on="2026-99-99")))

    def test_manifest_unknown_field(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(holders=[])))

    def test_manifest_seed_disposition_changed(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["seed_dispositions"][0].update(position_id="gpo-9999")))

    def test_research_unknown_field(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"].update(holders=[])))

    def test_seed_holder_field(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(holder="not permitted")))

    def test_seed_removed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"]["position_seeds"].pop()))

    def test_seed_duplicate(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"]["position_seeds"].append(copy.deepcopy(self.first_seed(b)))))

    def test_seed_title_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(title="Invented")))

    def test_seed_locator_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(locator="Other")))

    def test_seed_family_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(family_key="judicial")))

    def test_seed_commonwealth_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(jurisdiction="AU")))

    def test_seed_other_selected_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(jurisdiction="VIC")))

    def test_seed_unread_source(self):
        def action(b):
            sid = self.first_seed(b)["source_ids"][0]
            next(s for s in b["catalog"]["sources"] if s["id"] == sid)["access_state"] = "unavailable"
        self.assertTrue(self.mutate(action))

    def test_seed_inherited_source(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(source_ids=["root-agor"])))

    def test_disposition_removed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"]["institution_dispositions"].pop()))

    def test_disposition_wrong_label(self):
        self.assertTrue(self.mutate(lambda b: self.first_disposition(b).update(label="Invented")))

    def test_disposition_wrong_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: self.first_disposition(b).update(jurisdiction="WA")))

    def test_disposition_unaccounted_seed(self):
        self.assertTrue(self.mutate(lambda b: self.first_disposition(b)["seed_keys"].append("missing")))

    def test_disposition_foreign_source(self):
        self.assertTrue(self.mutate(lambda b: self.first_disposition(b)["source_ids"].append("missing")))

    def test_disposition_gaps_not_array(self):
        self.assertTrue(self.mutate(lambda b: self.first_disposition(b).update(gaps="Unknown")))

    def test_source_mapping_changed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"]["sources"][0].update(title="Changed")))

    def test_unaccounted_source(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"]["sources"].pop()))

    def test_state_not_commonwealth_level(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(government_level="commonwealth")))

    def test_territory_not_state_level(self):
        self.assertTrue(self.mutate(lambda b: self.by_key(b, "act_cmtedd_head_service_dg").update(government_level="state")))

    def test_nt_not_commonwealth_level(self):
        self.assertTrue(self.mutate(lambda b: self.by_key(b, "nt_cmc_chief_executive").update(government_level="commonwealth")))

    def test_cross_jurisdiction_same_label_context_rejected(self):
        def action(b):
            wrong = next(x for x in b["catalog"]["bodies"] if x["label"] == "Department of Treasury and Finance" and x["jurisdiction_id"] == "VIC")
            self.by_key(b, "wa_dtf_under_treasurer")["body_id"] = wrong["id"]
        self.assertTrue(self.mutate(action))

    def test_unrelated_function_facet(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(function_facets=["judicial"])))

    def test_unsupported_start_date(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(valid_from="2020-01-01")))

    def test_unsupported_end_date(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(valid_to="2026-01-01")))

    def test_unsupported_interval(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(valid_from="2020-01-01", valid_to="2026-01-01")))

    def test_wrong_position_form(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(position_form="office")))

    def test_invented_capacity(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(capacity=1)))

    def test_false_current_status(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(current_status="current")))

    def test_false_vacancy_status(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(vacancy_status="vacant")))

    def test_canonical_position_id(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(canonical_entity_id="ent-1")))

    def test_combined_role_loses_type_in_seed_and_record(self):
        def action(b):
            key = "tas_dpac_associate_secretary_coo"
            self.by_key(b, key)["role_type_ids"] = ["associate_agency_head"]
            next(s for s in b["research"]["southwest"]["position_seeds"] if s["key"] == key)["role_type_ids"] = ["associate_agency_head"]
        self.assertTrue(self.mutate(action))

    def test_act_stream_head_not_department_head(self):
        def action(b):
            key = "act_cmtedd_under_treasurer"
            self.by_key(b, key)["role_type_ids"] = ["agency_head"]
            next(s for s in b["research"]["territories"]["position_seeds"] if s["key"] == key)["role_type_ids"] = ["agency_head"]
        self.assertTrue(self.mutate(action))

    def test_context_source_drift(self):
        self.assertTrue(self.mutate(lambda b: self.new_body(b)["source_ids"].append("root-agor")))

    def test_context_wrong_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: self.new_body(b).update(jurisdiction_id="AU")))

    def test_coordinated_singleton_to_pool_mutation(self):
        def action(b):
            self.first_seed(b)["cardinality_kind"] = "pool"
            p = self.new_position(b)
            p.update(record_kind="position_pool", position_form="aggregate", pool_boundary=p["limitations"])
        self.assertTrue(self.mutate(action))

    def test_institution_not_arrangement(self):
        self.assertTrue(self.mutate(lambda b: self.new_body(b).update(context_kind="arrangement")))

    def test_public_source_not_conditional_description(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(existence_basis="conditional_description")))

    def test_link_basis_not_authority_claim(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(
            link_basis="Verified canonical identity and control authority.")))

    def test_selection_rule_not_census_claim(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(
            selection_rule="An exhaustive census of all Australian positions.")))

    def test_stable_sample_row_id(self):
        self.assertTrue(self.mutate(lambda b: b["sample"]["rows"][0].update(row_id="sts-9999")))

    def test_coverage_extra_source(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["coverage"][0]["source_ids"].append("root-agor")))

    def test_coverage_metadata_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["coverage"][0].update(next_action="Complete")))

    def test_same_context_title_collision(self):
        def action(b):
            p = self.by_key(b, "nsw_treasury_deputy_economic_strategy")
            p["title"] = self.by_key(b, "nsw_treasury_secretary")["title"]
            next(s for s in b["research"]["east"]["position_seeds"] if s["key"] == p["key"])["title"] = p["title"]
        self.assertTrue(self.mutate(action))

    def test_empty_bundle_error_not_crash(self):
        self.assertTrue(validate_bundle({}))

    def test_null_bundle_error_not_crash(self):
        self.assertTrue(validate_bundle(None))

    def test_malformed_research_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["research"].update(east=[])))

    def test_malformed_seed_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["east"].update(position_seeds=[None])))

    def test_malformed_sample_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["sample"].update(rows=[None])))

    def test_malformed_source_ids_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(source_ids=[{}])))

    def test_malformed_manifest_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(seed_dispositions=[[]])))


if __name__ == "__main__":
    unittest.main()
