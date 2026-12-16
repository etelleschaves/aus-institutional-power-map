"""Adversarial tests for PDF provenance, reconciliation and append-only batch six."""

import copy
import unittest
from pathlib import Path
from unittest.mock import patch

from validate_batch import (HERE, PARENT, SELECTED, core, expected_catalog_schema,
                            legacy_projection, load_bundle, summary, validate_bundle)


def seed(bundle):
    return bundle["research"]["qld"]["position_seeds"][0]


def observation(bundle):
    return bundle["research"]["qld"]["observations"][0]


def unresolved(bundle):
    return next(o for o in bundle["research"]["south"]["observations"] if o["outcome"] == "unresolved")


def receipt(bundle):
    return bundle["research"]["qld"]["document_inspections"][0]


def disposition(bundle):
    return bundle["research"]["qld"]["institution_dispositions"][0]


def position(bundle):
    return next(p for p in bundle["catalog"]["positions"] if p["key"] == seed(bundle)["key"])


def source_pair(bundle, source_id=None):
    sid = source_id or receipt(bundle)["source_id"]
    return (next(s for s in bundle["catalog"]["sources"] if s["id"] == sid),
            next(s for r in bundle["research"].values() for s in r["sources"] if s["id"] == sid))


def change_source(bundle, **changes):
    for row in source_pair(bundle):
        row.update(changes)


def change_seed_and_position(bundle, value):
    seed(bundle)["title"] = value
    position(bundle)["title"] = value


MUTATIONS = {
    "parent_position_changed": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_position_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_changed": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_body_added": lambda b: b["catalog"]["bodies"].append(copy.deepcopy(b["catalog"]["bodies"][0])),
    "parent_source_changed": lambda b: b["catalog"]["sources"][0].update(scope="Current power verified"),
    "parent_taxonomy_changed": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_jurisdiction_changed": lambda b: b["catalog"]["jurisdictions"][0].update(label="Changed"),
    "parent_metadata_changed": lambda b: b["catalog"].update(created_on="2026-10-06"),
    "parent_hash_changed": lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64),
    "parent_hash_path_escape": lambda b: b["manifest"]["parent_files"][0].update(path="../../outside"),
    "parent_hash_record_removed": lambda b: b["manifest"]["parent_files"].pop(),
    "universe_row_removed": lambda b: b["universe"]["rows"].pop(),
    "universe_reordered": lambda b: b["universe"]["rows"].reverse(),
    "universe_new_coverage_claim": lambda b: b["universe"].update(complete=True),
    "historical_sample_row_removed": lambda b: b["sample"]["rows"].pop(),
    "historical_sample_new_link": lambda b: b["sample"]["rows"][0]["position_ids"].append("gpo-0260"),
    "historical_sample_current_claim": lambda b: b["sample"].update(jurisdiction_completeness="complete"),
    "manifest_unknown_field": lambda b: b["manifest"].update(approved=True),
    "manifest_fake_approval": lambda b: b["manifest"].update(status="approved"),
    "manifest_import_authorized": lambda b: b["manifest"].update(canonical_import_authorized=True),
    "manifest_holders_enabled": lambda b: b["manifest"].update(holders_included=True),
    "manifest_complete_claim": lambda b: b["manifest"].update(national_completeness_claim=True),
    "manifest_inflated_counts": lambda b: b["manifest"]["expected_counts"].update(positions=999),
    "manifest_missing_position": lambda b: b["manifest"]["added_position_ids"].pop(),
    "manifest_missing_source": lambda b: b["manifest"]["added_source_ids"].pop(),
    "manifest_missing_observation": lambda b: b["manifest"]["observed_parent_position_ids"].pop(),
    "manifest_missing_pdf": lambda b: b["manifest"]["pdf_source_ids"].pop(),
    "manifest_missing_institution": lambda b: b["manifest"]["selected_institution_keys"].pop(),
    "manifest_bridge_changes_storage": lambda b: b["manifest"]["schema_extension"].update(validation_bridge="Store PDFs as HTML"),
    "schema_wrong_version": lambda b: b["schema"]["properties"]["schema_version"].update(const="0.2.0"),
    "schema_missing_pdf_enum": lambda b: b["schema"]["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].remove("pdf_read"),
    "schema_extra_access_state": lambda b: b["schema"]["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].append("assumed_read"),
    "schema_unknown_field": lambda b: b["schema"].update(unchecked=True),
    "schema_permissive_fields": lambda b: b["schema"].update(additionalProperties=True),
    "schema_other_const_changed": lambda b: b["schema"]["properties"]["positions"]["items"]["properties"]["review_status"].update(const="approved"),
    "catalog_old_schema_version": lambda b: b["catalog"].update(schema_version="0.1.0"),
    "catalog_unknown_field": lambda b: b["catalog"].update(holders=[]),
    "research_unknown_field": lambda b: b["research"]["qld"].update(approved=True),
    "research_group_missing": lambda b: b["research"].pop("nt"),
    "research_source_removed": lambda b: b["research"]["qld"]["sources"].pop(),
    "research_source_duplicated": lambda b: b["research"]["qld"]["sources"].append(copy.deepcopy(b["research"]["qld"]["sources"][0])),
    "source_url_changed_in_both": lambda b: change_source(b, url="https://example.com/invented.pdf"),
    "source_access_changed_in_both": lambda b: change_source(b, access_state="html_read"),
    "source_claim_scope_changed_in_both": lambda b: change_source(b, scope="Powers and current holders verified"),
    "source_date_changed_in_both": lambda b: change_source(b, accessed_on="2026-10-04"),
    "source_missing_limits_in_both": lambda b: change_source(b, limits="No limits"),
    "seed_unknown_holder_field": lambda b: seed(b).update(holder="Not permitted"),
    "seed_removed": lambda b: b["research"]["qld"]["position_seeds"].pop(),
    "seed_duplicated": lambda b: b["research"]["qld"]["position_seeds"].append(copy.deepcopy(seed(b))),
    "seed_wrong_title": lambda b: seed(b).update(title="Invented"),
    "coordinated_title_change": lambda b: change_seed_and_position(b, "Invented position"),
    "seed_wrong_body": lambda b: seed(b).update(body="Queensland Treasury"),
    "seed_wrong_jurisdiction": lambda b: seed(b).update(jurisdiction="TAS"),
    "seed_foreign_jurisdiction": lambda b: seed(b).update(jurisdiction="NT"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="judicial"),
    "seed_pool_invention": lambda b: seed(b).update(cardinality_kind="pool"),
    "seed_wrong_template": lambda b: seed(b).update(role_type_ids=["chief_justice"]),
    "seed_missing_source": lambda b: seed(b).update(source_ids=[]),
    "seed_unknown_source": lambda b: seed(b).update(source_ids=["missing"]),
    "seed_html_context_substitution": lambda b: seed(b).update(source_ids=["b6-qld-dpc-report-landing"], source_pages={}),
    "seed_limit_changed": lambda b: seed(b).update(limit="Current legal authority confirmed"),
    "seed_page_map_missing": lambda b: seed(b).pop("source_pages"),
    "seed_pdf_pages_missing": lambda b: seed(b).update(source_pages={}),
    "seed_pdf_page_uninspected": lambda b: seed(b).update(source_pages={"b6-qld-dpc-report": [10]}),
    "seed_pdf_page_zero": lambda b: seed(b).update(source_pages={"b6-qld-dpc-report": [0]}),
    "seed_pdf_page_float": lambda b: seed(b).update(source_pages={"b6-qld-dpc-report": [9.5]}),
    "seed_pdf_page_empty": lambda b: seed(b).update(source_pages={"b6-qld-dpc-report": []}),
    "seed_wrong_but_inspected_page": lambda b: seed(b).update(source_pages={"b6-qld-dpc-report": [9]}),
    "seed_foreign_pdf_page_map": lambda b: seed(b).update(source_pages={"b6-south-tas-chart-pdf": [1]}),
    "seed_extra_html_page_map": lambda b: seed(b)["source_pages"].update({"b6-qld-dpc-report-landing": [1]}),
    "disposition_missing": lambda b: b["research"]["qld"]["institution_dispositions"].pop(),
    "disposition_wrong_label": lambda b: disposition(b).update(label="Merged institution"),
    "disposition_wrong_jurisdiction": lambda b: disposition(b).update(jurisdiction="TAS"),
    "disposition_complete_status": lambda b: disposition(b).update(status="complete"),
    "disposition_false_deferred": lambda b: disposition(b).update(status="deferred"),
    "disposition_missing_source": lambda b: disposition(b)["source_ids"].pop(),
    "disposition_extra_seed": lambda b: disposition(b)["seed_keys"].append("invented"),
    "disposition_scope_expansion": lambda b: disposition(b).update(selection_basis="Full national census"),
    "disposition_removed_gaps": lambda b: disposition(b).update(gaps=[]),
    "disposition_false_currentness": lambda b: disposition(b).update(gaps=["All current jobs verified"]),
    "receipt_removed": lambda b: b["research"]["qld"]["document_inspections"].pop(),
    "receipt_duplicated": lambda b: b["research"]["qld"]["document_inspections"].append(copy.deepcopy(receipt(b))),
    "receipt_unchecked": lambda b: receipt(b).update(visual_checked=False),
    "receipt_text_only_method": lambda b: receipt(b).update(visual_method="pdftotext"),
    "receipt_missing_sha": lambda b: receipt(b).pop("sha256"),
    "receipt_malformed_sha": lambda b: receipt(b).update(sha256="not-a-sha"),
    "receipt_changed_sha": lambda b: receipt(b).update(sha256="0" * 64),
    "receipt_wrong_page_count": lambda b: receipt(b).update(page_count=9),
    "receipt_pages_empty": lambda b: receipt(b).update(inspected_pages=[]),
    "receipt_page_out_of_bounds": lambda b: receipt(b)["inspected_pages"].append(104),
    "receipt_page_zero": lambda b: receipt(b)["inspected_pages"].append(0),
    "receipt_duplicate_page": lambda b: receipt(b)["inspected_pages"].append(9),
    "receipt_extra_uninspected_page": lambda b: receipt(b)["inspected_pages"].append(10),
    "receipt_changed_date": lambda b: receipt(b).update(document_date="2026-07-01"),
    "receipt_future_date": lambda b: receipt(b).update(document_date="2027-01-01"),
    "receipt_bad_calendar_date": lambda b: receipt(b).update(document_date="2026-02-30"),
    "receipt_missing_date_basis": lambda b: receipt(b).update(date_basis=""),
    "receipt_false_date_basis": lambda b: receipt(b).update(date_basis="Current at retrieval"),
    "receipt_unknown_source": lambda b: receipt(b).update(source_id="missing"),
    "receipt_missing_landing": lambda b: receipt(b).update(landing_source_id="missing"),
    "receipt_foreign_landing": lambda b: receipt(b).update(landing_source_id="b6-south-tas-chart-landing"),
    "receipt_landing_is_pdf": lambda b: receipt(b).update(landing_source_id="b6-qld-dpc-report"),
    "receipt_temp_file_dependency": lambda b: receipt(b).update(local_path="/private/tmp/example.pdf"),
    "receipt_fake_approval": lambda b: receipt(b).update(approved=True),
    "receipt_claims_whole_document": lambda b: receipt(b).update(notes="Every page checked and approved"),
    "observation_removed": lambda b: b["research"]["qld"]["observations"].pop(),
    "observation_duplicated": lambda b: b["research"]["qld"]["observations"].append(copy.deepcopy(observation(b))),
    "observation_new_position": lambda b: observation(b).update(position_id="gpo-0260"),
    "observation_unselected_parent": lambda b: observation(b).update(position_id="gpo-0001"),
    "observation_unknown_field": lambda b: observation(b).update(holder="Not permitted"),
    "observation_currentness_outcome": lambda b: observation(b).update(outcome="current"),
    "observation_fake_approval_outcome": lambda b: observation(b).update(outcome="approved"),
    "observation_missing_pages": lambda b: observation(b).update(source_pages={}),
    "observation_uninspected_page": lambda b: observation(b).update(source_pages={"b6-qld-dpc-report": [10]}),
    "observation_corroborated_wrong_title": lambda b: observation(b).update(observed_title="Secretary"),
    "observation_corroborated_null_title": lambda b: observation(b).update(observed_title=None),
    "observation_false_variant": lambda b: observation(b).update(outcome="label_variant"),
    "observation_false_vacancy_note": lambda b: observation(b).update(notes="Office is vacant"),
    "observation_unresolved_title": lambda b: unresolved(b).update(observed_title="Claimed label"),
    "observation_unresolved_promoted": lambda b: unresolved(b).update(outcome="corroborated_label", observed_title="Deputy Chief Executive"),
    "observation_foreign_evidence": lambda b: observation(b).update(source_ids=["b6-qld-treasury-report"], source_pages={"b6-qld-treasury-report": [29]}),
    "observation_unread_evidence": lambda b: observation(b).update(source_ids=["b6-south-sa-dpc-pdf"], source_pages={}),
    "position_wrong_context": lambda b: position(b).update(body_id="gpb-0119"),
    "position_wrong_facet": lambda b: position(b).update(function_facets=["judicial"]),
    "position_wrong_level": lambda b: position(b).update(government_level="commonwealth"),
    "position_false_approval": lambda b: position(b).update(review_status="approved"),
    "position_false_identity": lambda b: position(b).update(identity_status="confirmed"),
    "position_canonical_link": lambda b: position(b).update(canonical_entity_id="ent-123"),
    "position_false_current": lambda b: position(b).update(current_status="current"),
    "position_false_vacancy": lambda b: position(b).update(vacancy_status="vacant"),
    "position_valid_start": lambda b: position(b).update(valid_from="2026-01-01"),
    "position_valid_end": lambda b: position(b).update(valid_to="2026-06-30"),
    "position_invented_capacity": lambda b: position(b).update(capacity=1),
    "position_office_not_job": lambda b: position(b).update(position_form="office"),
    "position_conditional_existence": lambda b: position(b).update(existence_basis="conditional_description"),
    "position_evidence_power_claim": lambda b: position(b)["evidence"][0].update(claim_scope="powers"),
    "position_new_holder_field": lambda b: position(b).update(holder="Not permitted"),
    "coverage_metadata_changed": lambda b: b["catalog"]["coverage"][0].update(next_action="Complete"),
    "coverage_percentage_claim": lambda b: b["catalog"]["coverage"][0].update(completion_percentage=100),
    "coverage_unrelated_source_added": lambda b: b["catalog"]["coverage"][0]["source_ids"].append("b6-qld-dpc-report"),
    "coverage_matrix_reordered": lambda b: b["catalog"]["coverage"].reverse(),
    "empty_bundle": lambda b: b.clear(),
    "malformed_research": lambda b: b["research"].update(qld=[]),
    "malformed_seed": lambda b: b["research"]["qld"].update(position_seeds=[None]),
    "malformed_receipt": lambda b: b["research"]["qld"].update(document_inspections=[None]),
    "malformed_observation": lambda b: b["research"]["qld"].update(observations=[None]),
    "malformed_source_ids": lambda b: seed(b).update(source_ids=[{}]),
}


class BatchSixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

    def test_valid_bundle_passes(self):
        self.assertEqual(validate_bundle(self.bundle), [])

    def test_validation_does_not_mutate_input(self):
        before = copy.deepcopy(self.bundle)
        self.assertEqual(validate_bundle(self.bundle), [])
        self.assertEqual(self.bundle, before)

    def test_projection_is_private_copy_and_source_summary_stays_pdf(self):
        before = copy.deepcopy(self.bundle["catalog"])
        projected = legacy_projection(before)
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(self.bundle["catalog"]["schema_version"], "0.1.1")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in before["sources"]), 3)
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in projected["sources"]), 0)
        self.assertEqual(summary(self.bundle)["sources_by_access"]["pdf_read"], 3)
        projected["positions"][0]["title"] = "Not persisted"
        self.assertEqual(self.bundle["catalog"], before)

    def test_schema_extension_has_exactly_two_changes(self):
        expected = expected_catalog_schema()
        self.assertEqual(self.bundle["schema"], expected)
        expected["properties"]["schema_version"]["const"] = "0.1.0"
        expected["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].remove("pdf_read")
        from validate_batch import CORE, read_json
        self.assertEqual(expected, read_json(CORE / "schema.json"))

    def test_receipt_failure_stops_legacy_core(self):
        bundle = copy.deepcopy(self.bundle)
        bundle["research"]["qld"]["document_inspections"].clear()
        with patch.object(core, "validate_catalog", side_effect=AssertionError("must not run")):
            self.assertTrue(validate_bundle(bundle))

    def test_page_failure_stops_legacy_core(self):
        bundle = copy.deepcopy(self.bundle)
        seed(bundle)["source_pages"] = {"b6-qld-dpc-report": [10]}
        with patch.object(core, "validate_catalog", side_effect=AssertionError("must not run")):
            self.assertTrue(validate_bundle(bundle))

    def test_schema_failure_stops_legacy_core(self):
        bundle = copy.deepcopy(self.bundle)
        bundle["schema"]["additionalProperties"] = True
        with patch.object(core, "validate_catalog", side_effect=AssertionError("must not run")):
            self.assertTrue(validate_bundle(bundle))

    def test_historical_index_files_are_byte_identical(self):
        for filename in ("body-universe.json", "jurisdiction-sample.json"):
            self.assertEqual((HERE / filename).read_bytes(), (PARENT / filename).read_bytes())

    def test_byte_only_historical_drift_is_rejected(self):
        original = Path.read_bytes
        def changed(path):
            value = original(path)
            return value + b"\n" if path == HERE / "body-universe.json" else value
        with patch.object(Path, "read_bytes", changed):
            self.assertTrue(validate_bundle(self.bundle))

    def test_pdf_inspections_need_no_local_temp_files(self):
        for research in self.bundle["research"].values():
            for item in research["document_inspections"]:
                self.assertNotIn("local_path", item)
        self.assertEqual(validate_bundle(self.bundle), [])

    def test_selected_parent_positions_each_observed_once(self):
        rows = [o for r in self.bundle["research"].values() for o in r["observations"]]
        self.assertEqual(len(rows), 13)
        self.assertEqual(len({o["position_id"] for o in rows}), 13)
        self.assertEqual(sum(o["outcome"] == "corroborated_label" for o in rows), 7)
        self.assertEqual(sum(o["outcome"] == "unresolved" for o in rows), 6)
        self.assertEqual(len(SELECTED), 7)

    def test_only_qld_and_tas_have_new_positions(self):
        ids = set(self.bundle["manifest"]["added_position_ids"])
        rows = [p for p in self.bundle["catalog"]["positions"] if p["id"] in ids]
        self.assertEqual(len(rows), 17)
        self.assertEqual({p["jurisdiction_id"] for p in rows}, {"QLD", "TAS"})

    def test_null_bundle_returns_error(self):
        self.assertTrue(validate_bundle(None))

    def test_reordered_new_positions_rejected(self):
        bundle = copy.deepcopy(self.bundle)
        bundle["catalog"]["positions"][-17:] = list(reversed(bundle["catalog"]["positions"][-17:]))
        self.assertTrue(validate_bundle(bundle))

    def test_reordered_new_sources_rejected(self):
        bundle = copy.deepcopy(self.bundle)
        bundle["catalog"]["sources"][-25:] = list(reversed(bundle["catalog"]["sources"][-25:]))
        self.assertTrue(validate_bundle(bundle))

    def test_coordinated_stable_id_swap_rejected(self):
        bundle = copy.deepcopy(self.bundle)
        first, second = bundle["catalog"]["positions"][-17:-15]
        first_id, second_id = first["id"], second["id"]
        first["id"], second["id"] = second_id, first_id
        for cell in bundle["catalog"]["coverage"]:
            cell["record_ids"] = [second_id if x == first_id else first_id if x == second_id else x
                                  for x in cell["record_ids"]]
        self.assertTrue(validate_bundle(bundle))


def mutation_test(action):
    def test(self):
        bundle = copy.deepcopy(self.bundle)
        action(bundle)
        errors = validate_bundle(bundle)
        self.assertIsInstance(errors, list)
        self.assertTrue(errors)
    return test


for test_name, action in MUTATIONS.items():
    setattr(BatchSixTests, "test_reject_" + test_name, mutation_test(action))


if __name__ == "__main__":
    unittest.main()
