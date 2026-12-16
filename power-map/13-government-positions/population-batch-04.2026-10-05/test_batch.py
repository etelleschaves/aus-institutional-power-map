"""Adversarial tests of batch-four provenance and additive population accounting."""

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

    def selected_row(self, bundle):
        return next(row for row in bundle["universe"]["rows"] if row["label"] in SELECTED)

    def new_position(self, bundle):
        ids = set(bundle["manifest"]["new_position_ids"])
        return next(row for row in bundle["catalog"]["positions"] if row["id"] in ids)

    def institution_position(self, bundle, label, predicate=lambda row: True):
        ids = {row["position_id"] for row in bundle["manifest"]["seed_dispositions"]
               if row["directory_label"] == label}
        return next(row for row in bundle["catalog"]["positions"] if row["id"] in ids and predicate(row))

    def first_seed(self, bundle):
        return bundle["research"]["regulators"]["position_seeds"][0]

    def test_bundle_passes(self):
        self.assertEqual(validate_bundle(self.bundle), [])

    def test_missing_body_index_row(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"].pop()))

    def test_directory_order_changed(self):
        self.assertTrue(self.mutate(lambda b: b["universe"]["rows"].reverse()))

    def test_directory_label_changed(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(label="Invented entity")))

    def test_unselected_body_index_row_changed(self):
        def action(b):
            next(row for row in b["universe"]["rows"] if row["label"] not in SELECTED).update(locator="Different anchor")
        self.assertTrue(self.mutate(action))

    def test_directory_source_identity_changed(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(locator="Different anchor")))

    def test_directory_metadata_changed(self):
        self.assertTrue(self.mutate(lambda b: b["universe"].update(universe_definition="A different universe")))

    def test_national_completion_claim(self):
        self.assertTrue(self.mutate(lambda b: b["universe"].update(national_completion_percentage=100)))

    def test_canonical_id_in_index(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(canonical_entity_id="ent-123")))

    def test_holder_in_index(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(holder="not permitted")))

    def test_missing_context_link(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(context_ids=[])))

    def test_nonexistent_context(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(context_ids=["gpb-9999"])))

    def test_missing_position_link(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(position_ids=[])))

    def test_false_position_completion(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(position_coverage="complete")))

    def test_missing_link_basis(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(link_basis=None)))

    def test_parent_position_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["positions"][0].update(title="Different inherited title")))

    def test_parent_body_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["bodies"][0].update(label="Different inherited body")))

    def test_parent_source_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["sources"][0].update(title="Different inherited source")))

    def test_parent_order_changed(self):
        self.assertTrue(self.mutate(lambda b: b["catalog"]["positions"].reverse()))

    def test_parent_file_hash_changed(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64)))

    def test_parent_file_path_escape(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["parent_files"][0].update(path="../../unrelated")))

    def test_parent_file_duplicate(self):
        def action(b):
            b["manifest"]["parent_files"][1] = copy.deepcopy(b["manifest"]["parent_files"][0])
        self.assertTrue(self.mutate(action))

    def test_manifest_inflated_count(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["counts"].update(new_position_records=999)))

    def test_manifest_missing_position(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_position_ids"].pop()))

    def test_manifest_duplicate_position(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_position_ids"].append(b["manifest"]["new_position_ids"][0])))

    def test_manifest_missing_context(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_body_ids"].pop()))

    def test_manifest_missing_source(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["new_source_ids"].pop()))

    def test_manifest_institution_scope_changed(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["selected_directory_labels"].pop()))

    def test_manifest_canonical_import_authorized(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(canonical_import_authorized=True)))

    def test_manifest_false_review_approval(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(status="approved")))

    def test_manifest_bad_date(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(created_on="2026-99-99")))

    def test_manifest_unknown_key(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(holder_count=0)))

    def test_research_unknown_key(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"].update(holders=[])))

    def test_seed_holder_field(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(holder="not permitted")))

    def test_seed_removed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["position_seeds"].pop()))

    def test_seed_duplicate(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["position_seeds"].append(copy.deepcopy(self.first_seed(b)))))

    def test_seed_title_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(title="Changed office")))

    def test_seed_locator_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(locator="Changed source anchor")))

    def test_seed_family_changed(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(family_key="judiciary")))

    def test_seed_foreign_jurisdiction(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(jurisdiction="AUS")))

    def test_seed_disposition_changed(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"]["seed_dispositions"][0].update(position_id="gpo-9999")))

    def test_institution_disposition_missing(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["institution_dispositions"].pop()))

    def test_institution_unaccounted_seed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["institution_dispositions"][0]["seed_keys"].append("missing-seed")))

    def test_institution_foreign_source(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["institution_dispositions"][0]["source_ids"].append("missing-source")))

    def test_institution_gaps_not_array(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["institution_dispositions"][0].update(gaps="Unknown")))

    def test_source_mapping_changed(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"]["sources"][0].update(title="Different title")))

    def test_unread_source_used_as_evidence(self):
        def action(b):
            sid = self.new_position(b)["evidence"][0]["source_id"]
            next(row for row in b["catalog"]["sources"] if row["id"] == sid).update(access_state="discovery_only")
        self.assertTrue(self.mutate(action))

    def test_advisory_role_missing_facet(self):
        def action(b):
            ids = set(b["manifest"]["new_position_ids"])
            next(row for row in b["catalog"]["positions"] if row["id"] in ids and any(
                role.startswith("advisory_") for role in row["role_type_ids"])).update(function_facets=["administration"])
        self.assertTrue(self.mutate(action))

    def change_role_and_seed(self, b, key, roles):
        row = next(p for p in b["catalog"]["positions"] if p["key"] == key)
        row["role_type_ids"] = roles
        for research in b["research"].values():
            for seed in research["position_seeds"]:
                if seed["key"] == key:
                    seed["role_type_ids"] = roles

    def test_naa_advisory_not_governing(self):
        self.assertTrue(self.mutate(lambda b: self.change_role_and_seed(
            b, "au_naa_advisory_chair", ["board_chair"])))

    def test_advisory_facet_does_not_imply_administration(self):
        self.assertTrue(self.mutate(lambda b: self.institution_position(
            b, "National Archives of Australia",
            lambda row: "advisory_chair" in row["role_type_ids"]
        ).update(function_facets=["advisory", "administration"])))

    def test_post_is_not_company_director(self):
        self.assertTrue(self.mutate(lambda b: self.change_role_and_seed(
            b, "au_australia_post_other_director_pool", ["public_company_director"])))

    def test_enterprise_company_director_mapping_preserved(self):
        self.assertTrue(self.mutate(lambda b: self.change_role_and_seed(
            b, "au_nbn_other_director_pool", ["board_member"])))

    def test_combined_job_does_not_lose_second_type(self):
        self.assertTrue(self.mutate(lambda b: self.change_role_and_seed(
            b, "au_nma_deputy_corporate", ["deputy_agency_head"])))

    def test_combined_cer_description_not_removed(self):
        def action(b):
            row = next(p for p in b["catalog"]["positions"] if p["key"] == "au_cer_chair_ceo")
            row.update(key="au_cer_ceo_separate")
            seed = self.first_seed(b)
            seed["key"] = row["key"]
        self.assertTrue(self.mutate(action))

    def test_deferred_deputy_not_silently_inside_pool(self):
        def action(b):
            key = "au_artc_other_director_pool"
            row = next(p for p in b["catalog"]["positions"] if p["key"] == key)
            row.update(limitations="Excludes Chair only.", pool_boundary="Excludes Chair only.")
            next(s for s in b["research"]["enterprises"]["position_seeds"] if s["key"] == key)["limit"] = row["limitations"]
        self.assertTrue(self.mutate(action))

    def test_wrong_position_form(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(position_form="organisational_job")))

    def test_non_advisory_role_cannot_acquire_unrelated_function(self):
        def action(b):
            row = next(p for p in b["catalog"]["positions"] if p["key"] == "au_australia_post_cfo")
            row.update(function_facets=["judicial"])
        self.assertTrue(self.mutate(action))

    def test_regulator_function_preserved(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(function_facets=["administration"])))

    def test_unsupported_office_validity_start(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(valid_from="2020-01-01")))

    def test_unsupported_office_validity_end(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(valid_to="2026-01-01")))

    def test_unsupported_office_validity_range(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(
            valid_from="2020-01-01", valid_to="2026-01-01")))

    def test_context_source_not_position_evidence(self):
        def action(b):
            row = next(body for body in b["catalog"]["bodies"] if body["id"] in b["manifest"]["new_body_ids"])
            row["source_ids"].append("root-agor")
        self.assertTrue(self.mutate(action))

    def test_unknown_context_source(self):
        def action(b):
            row = next(body for body in b["catalog"]["bodies"] if body["id"] in b["manifest"]["new_body_ids"])
            row["source_ids"] = ["does-not-exist"]
        self.assertTrue(self.mutate(action))

    def test_same_body_and_title_requires_identity_review(self):
        def action(b):
            ids = set(b["manifest"]["new_position_ids"])
            rows = [row for row in b["catalog"]["positions"] if row["id"] in ids]
            pair = next((left, right) for left in rows for right in rows
                        if left["id"] != right["id"] and left["body_id"] == right["body_id"])
            pair[1]["title"] = pair[0]["title"]
            for research in b["research"].values():
                for seed in research["position_seeds"]:
                    if seed["key"] == pair[1]["key"]:
                        seed["title"] = pair[0]["title"]
        self.assertTrue(self.mutate(action))

    def test_invented_capacity(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(capacity=1)))

    def test_false_current_occupancy(self):
        self.assertTrue(self.mutate(lambda b: self.new_position(b).update(current_status="current")))

    def test_empty_bundle_is_error_not_crash(self):
        self.assertTrue(validate_bundle({}))

    def test_null_bundle_is_error_not_crash(self):
        self.assertTrue(validate_bundle(None))

    def test_malformed_research_array_is_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["research"].update(regulators=[])))

    def test_malformed_seed_array_is_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["research"]["regulators"].update(position_seeds=[None])))

    def test_malformed_manifest_array_is_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: b["manifest"].update(seed_dispositions=[[]])))

    def test_malformed_context_ids_is_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: self.selected_row(b).update(context_ids=[{}])))

    def test_malformed_source_ids_is_error_not_crash(self):
        self.assertTrue(self.mutate(lambda b: self.first_seed(b).update(source_ids=[[]])))


if __name__ == "__main__":
    unittest.main()
