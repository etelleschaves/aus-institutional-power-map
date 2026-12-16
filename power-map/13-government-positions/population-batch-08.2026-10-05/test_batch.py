"""Adversarial court/tribunal sampling, inherited-office and lineage tests."""

import copy
import hashlib
import unittest
from pathlib import Path
from unittest.mock import patch

import validate_batch as validator
from validate_batch import (CORE, HERE, PARENT, REPO, RESEARCH_KEYS, canonical_digest,
                            core, legacy_projection, load_bundle, parent_validator,
                            read_json, summary, validate_bundle)


def seed(bundle):
    return bundle["research"]["east"]["position_seeds"][0]


def position(bundle):
    return bundle["catalog"]["positions"][315]


def body(bundle):
    return bundle["catalog"]["bodies"][159]


def disposition(bundle):
    return bundle["research"]["east"]["institution_dispositions"][0]


def sample_row(bundle):
    return bundle["court_sample"]["rows"][0]


def observation(bundle):
    return bundle["research"]["east"]["parent_observations"][0]


def coverage(bundle, jurisdiction="WA", domain="courts"):
    return next(row for row in bundle["catalog"]["coverage"]
                if row["jurisdiction_id"] == jurisdiction and row["domain"] == domain)


def change_source(bundle, **changes):
    sid = seed(bundle)["source_ids"][0]
    for rows in (bundle["catalog"]["sources"], bundle["research"]["east"]["sources"]):
        next(row for row in rows if row["id"] == sid).update(changes)


def coordinated_title_change(bundle):
    seed(bundle)["title"] = position(bundle)["title"] = "Invented replacement office"


def coordinated_stable_id_swap(bundle):
    left, right = bundle["catalog"]["positions"][315:317]
    old_left, old_right = left["id"], right["id"]
    left["id"], right["id"] = old_right, old_left
    for row in bundle["court_sample"]["rows"] + bundle["catalog"]["coverage"]:
        field = "position_ids" if "position_ids" in row else "record_ids"
        row[field] = [old_right if value == old_left else old_left if value == old_right else value
                      for value in row[field]]
    bundle["manifest"]["added_position_ids"][:2] = [old_right, old_left]


# These cases deliberately include coordinated changes: equality between two
# forged projections is not a substitute for the inspected documentary seal.
MUTATIONS = {
    "parent_position_edited": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_position_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_edited": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_source_edited": lambda b: b["catalog"]["sources"][0].update(limits="Verified current"),
    "parent_pdf_relabelled_html": lambda b: next(s for s in b["catalog"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "parent_taxonomy_edited": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_metadata_edited": lambda b: b["catalog"].update(created_on="2026-10-06"),
    "historical_universe_row_removed": lambda b: b["universe"]["rows"].pop(),
    "historical_sample_extra_link": lambda b: b["sample"]["rows"][0]["position_ids"].append("gpo-0316"),
    "manifest_unknown_field": lambda b: b["manifest"].update(approved=True),
    "manifest_false_approval": lambda b: b["manifest"].update(status="approved"),
    "manifest_import_authorized": lambda b: b["manifest"].update(canonical_import_authorized=True),
    "manifest_false_completeness": lambda b: b["manifest"].update(national_completeness_claim=True),
    "manifest_missing_parent_hash": lambda b: b["manifest"]["parent_files"].pop(),
    "manifest_parent_path_escape": lambda b: b["manifest"]["parent_files"][0].update(path="../../outside"),
    "manifest_false_parent_hash": lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64),
    "manifest_false_counts": lambda b: b["manifest"]["expected_counts"].update(positions=999),
    "manifest_nested_unknown_field": lambda b: b["manifest"]["expected_counts"].update(holders=39),
    "manifest_missing_position_id": lambda b: b["manifest"]["added_position_ids"].pop(),
    "manifest_missing_body_id": lambda b: b["manifest"]["added_body_ids"].pop(),
    "schema_pdf_enum_removed": lambda b: b["schema"]["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].remove("pdf_read"),
    "schema_permissive_extra_fields": lambda b: b["schema"].update(additionalProperties=True),
    "catalog_unknown_holder_field": lambda b: b["catalog"].update(holders=[]),
    "research_unknown_group": lambda b: b["research"].update(other=b["research"]["east"]),
    "research_unknown_document_field": lambda b: b["research"]["east"].update(document_inspections=[]),
    "research_missing_source": lambda b: b["research"]["east"]["sources"].pop(),
    "source_fake_url_in_both": lambda b: change_source(b, url="https://example.com/invented"),
    "source_new_pdf_in_both": lambda b: change_source(b, access_state="pdf_read"),
    "source_discovery_as_evidence": lambda b: change_source(b, access_state="discovery_only"),
    "source_unavailable_as_evidence": lambda b: change_source(b, access_state="unavailable"),
    "source_currentness_in_both": lambda b: change_source(b, scope="Current holder and powers verified"),
    "source_future_access_date": lambda b: change_source(b, accessed_on="2027-01-01"),
    "source_hidden_holder_field": lambda b: change_source(b, holder="Not allowed"),
    "seed_missing": lambda b: b["research"]["east"]["position_seeds"].pop(),
    "seed_unknown_holder": lambda b: seed(b).update(holder="Not allowed"),
    "seed_pool_invented": lambda b: seed(b).update(cardinality_kind="pool"),
    "seed_job_instead_of_office": lambda b: seed(b).update(position_form="organisational_job"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="administration"),
    "seed_wrong_template": lambda b: seed(b).update(role_type_ids=["department_secretary"]),
    "seed_multiple_templates": lambda b: seed(b).update(role_type_ids=["auditor_general", "integrity_deputy"]),
    "seed_missing_evidence": lambda b: seed(b).update(source_ids=[]),
    "seed_unknown_evidence": lambda b: seed(b).update(source_ids=["missing"]),
    "seed_foreign_jurisdiction": lambda b: seed(b).update(jurisdiction="AU"),
    "seed_wrong_institution": lambda b: seed(b).update(body="Merged institution"),
    "coordinated_seed_position_title": coordinated_title_change,
    "disposition_unknown_field": lambda b: disposition(b).update(approved=True),
    "disposition_missing_category": lambda b: disposition(b).pop("category"),
    "disposition_empty_gaps": lambda b: disposition(b).update(gaps=[]),
    "disposition_false_complete": lambda b: disposition(b).update(status="complete"),
    "disposition_seed_double_assigned": lambda b: b["research"]["east"]["institution_dispositions"][1]["seed_keys"].append(seed(b)["key"]),
    "sample_unknown_top_field": lambda b: b["court_sample"].update(approved=True),
    "sample_unknown_row_field": lambda b: sample_row(b).update(holder="Not allowed"),
    "sample_false_denominator": lambda b: b["court_sample"].update(national_completion_percentage=100),
    "sample_false_jurisdiction_completion": lambda b: b["court_sample"].update(jurisdiction_completeness="complete"),
    "sample_missing_category_row": lambda b: b["court_sample"]["rows"].pop(),
    "sample_wrong_category": lambda b: sample_row(b).update(category="electoral"),
    "sample_wrong_jurisdiction": lambda b: sample_row(b).update(jurisdiction_id="WA"),
    "sample_new_legal_equivalence": lambda b: sample_row(b).update(link_basis="Canonical legal entity verified"),
    "new_position_unknown_field": lambda b: position(b).update(holder="Not allowed"),
    "new_position_label_unprojected": lambda b: position(b).update(title="Auditor-General and CEO"),
    "new_position_wrong_body": lambda b: position(b).update(body_id="gpb-0001"),
    "new_position_wrong_level": lambda b: position(b).update(government_level="commonwealth"),
    "new_position_wrong_facet": lambda b: position(b).update(function_facets=["administration"]),
    "new_position_valid_from_inferred": lambda b: position(b).update(valid_from="2026-10-05"),
    "new_position_valid_to_inferred": lambda b: position(b).update(valid_to="2027-10-05"),
    "new_position_capacity_inferred": lambda b: position(b).update(capacity=1),
    "new_position_false_currentness": lambda b: position(b).update(current_status="current"),
    "new_position_false_occupancy": lambda b: position(b).update(vacancy_status="filled"),
    "new_position_false_approval": lambda b: position(b).update(review_status="approved"),
    "new_position_conditional_existence": lambda b: position(b).update(existence_basis="conditional_description"),
    "new_position_source_locator_drift": lambda b: position(b)["evidence"][0].update(locator="Whole website"),
    "new_position_source_scope_expansion": lambda b: position(b)["evidence"][0].update(claim_scope="legal_powers"),
    "new_position_limits_removed": lambda b: position(b).update(limitations="All verified"),
    "coordinated_stable_id_swap": coordinated_stable_id_swap,
    "new_body_wrong_identity_status": lambda b: body(b).update(identity_status="verified"),
    "new_body_context_only_source": lambda b: body(b)["source_ids"].append("b8-east-nsw-local-about"),
    "new_body_canonical_asserted": lambda b: body(b).update(canonical_entity_id="ent-invented"),
    "new_body_wrong_kind": lambda b: body(b).update(context_kind="arrangement"),
    "new_body_label_unprojected": lambda b: body(b).update(label="New label"),
    "coverage_false_completion": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_false_denominator": lambda b: coverage(b).update(denominator=7),
    "coverage_record_removed": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_context_only_source": lambda b: coverage(b)["source_ids"].append("b8-south-wa-lower-almanac"),
    "coverage_unrelated_domain_changed": lambda b: coverage(b, "WA", "oversight").update(next_action="Completed"),
    "coverage_next_action_rewritten": lambda b: coverage(b).update(next_action="No gaps remain"),
}



MUTATIONS.update({
    "historical_integrity_index_changed": lambda b: b["integrity_sample"]["rows"][0]["position_ids"].append("gpo-0316"),
    "historical_nt_ombudsman_deferral_resolved": lambda b: b["integrity_sample"]["rows"][-3].update(disposition="sampled"),
    "manifest_missing_reused_body": lambda b: b["manifest"]["reused_body_ids"].pop(),
    "manifest_missing_parent_observation": lambda b: b["manifest"]["observed_parent_position_ids"].pop(),
    "research_observation_missing": lambda b: b["research"]["east"]["parent_observations"].pop(),
    "research_observation_unknown_field": lambda b: observation(b).update(approved=True),
    "research_observation_unresolved": lambda b: observation(b).update(result="unresolved"),
    "research_observation_false_current": lambda b: observation(b).update(result="current"),
    "research_observation_new_position": lambda b: observation(b).update(position_id="gpo-0316"),
    "research_observation_foreign_source": lambda b: observation(b).update(source_ids=["b8-south-wa-sc-judges"]),
    "research_observation_unread_source": lambda b: observation(b).update(source_ids=["b8-east-vic-mcv-about-failed"]),
    "research_observation_parent_evidence_replaced": lambda b: next(p for p in b["catalog"]["positions"] if p["id"]=="gpo-0021").update(evidence=position(b)["evidence"]),
    "research_observation_limits_rewritten": lambda b: observation(b).update(limits="P approved; independent current verification"),
    "disposition_missing_parent_ids": lambda b: disposition(b).update(parent_position_ids=[]),
    "sample_parent_reference_missing": lambda b: sample_row(b).update(parent_position_ids=[]),
    "sample_old_head_in_new_position_ids": lambda b: sample_row(b)["position_ids"].append("gpo-0021"),
    "sample_supreme_reuse_lost": lambda b: sample_row(b).update(context_ids=["gpb-0160"]),
    "reused_supreme_body_source_mutated": lambda b: next(r for r in b["catalog"]["bodies"] if r["id"]=="gpb-0014")["source_ids"].append("b8-east-nsw-sc-judges"),
    "new_chief_justice_invented": lambda b: seed(b).update(role_type_ids=["chief_justice"]),
    "tribunal_reclassified_judicial": lambda b: next(p for p in b["catalog"]["positions"] if p["key"]=="nsw-ncat-president").update(function_facets=["judicial"]),
    "generic_registrar_upgraded": lambda b: next(p for p in b["catalog"]["positions"] if p["key"]=="act_sc_registrar").update(role_type_ids=["principal_registrar"]),
    "regional_qualifier_dropped": lambda b: next(p for p in b["catalog"]["positions"] if p["key"]=="nt_sc_darwin_registrar").update(title="Principal Registrar"),
    "observation_only_coverage_source_removed": lambda b: coverage(b,"ACT")["source_ids"].remove("b8-territories-act-supreme-judiciary"),
    "old_head_duplicated_in_coverage": lambda b: coverage(b,"ACT")["record_ids"].append("gpo-0039"),
})

class BatchEightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

    def test_valid_bundle(self):
        self.assertEqual(validate_bundle(copy.deepcopy(self.bundle)), [])

    def test_validation_does_not_mutate_input(self):
        candidate = copy.deepcopy(self.bundle)
        before = copy.deepcopy(candidate)
        self.assertEqual(validate_bundle(candidate), [])
        self.assertEqual(candidate, before)

    def test_summary_retains_unknown_completeness_and_no_approval(self):
        result = summary(self.bundle)
        self.assertEqual(result["new_positions"], 42)
        self.assertEqual(result["new_contexts"], 16)
        self.assertEqual(result["court_category_rows"], 24)
        self.assertEqual(result["inherited_chief_justice_observations"], 8)
        self.assertEqual(result["sources_by_access"]["pdf_read"], 3)
        self.assertIn("unknown", result["national_completeness"])
        self.assertIn("not human approval", result["approval"])

    def test_documentary_seals_are_canonical_and_key_order_independent(self):
        self.assertEqual(canonical_digest({"a": 1, "b": 2}), canonical_digest({"b": 2, "a": 1}))
        for group in RESEARCH_KEYS:
            self.assertEqual(canonical_digest(self.bundle["research"][group]), validator.RESEARCH_DIGESTS[group])
        self.assertEqual(canonical_digest(self.bundle["manifest"]), validator.MANIFEST_DIGEST)
        self.assertEqual(canonical_digest(self.bundle["court_sample"]), validator.SAMPLE_DIGEST)

    def test_projection_copies_every_object_and_preserves_stored_pdf_states(self):
        original = copy.deepcopy(self.bundle["catalog"])
        projected = legacy_projection(original)
        self.assertEqual(original, self.bundle["catalog"])
        self.assertEqual(original["schema_version"], "0.1.1")
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in original["sources"]), 3)
        self.assertFalse(any(s["access_state"] == "pdf_read" for s in projected["sources"]))
        projected["positions"][0]["title"] = "Temporary mutation"
        self.assertNotEqual(projected["positions"][0], original["positions"][0])

    def test_actual_parent7_then_parent6_before_combined_legacy_bridge(self):
        events = []
        actual_parent7 = parent_validator.validate_bundle
        parent6 = parent_validator.parent_validator
        actual_parent6 = parent6.validate_bundle
        actual_core = core.validate_catalog

        def check_parent7(candidate):
            events.append("parent7")
            self.assertEqual(candidate["catalog"], read_json(PARENT / "catalog.json"))
            self.assertEqual(len(candidate["catalog"]["positions"]), 315)
            return actual_parent7(candidate)

        def check_parent6(candidate):
            events.append("parent6")
            self.assertEqual(len(candidate["catalog"]["positions"]), 276)
            self.assertEqual(sum(len(r["document_inspections"]) for r in candidate["research"].values()), 3)
            return actual_parent6(candidate)

        def check_combined(candidate, schema):
            events.append("combined")
            self.assertEqual(events, ["parent7", "parent6", "combined"])
            self.assertEqual(len(candidate["positions"]), 357)
            self.assertEqual(candidate["schema_version"], "0.1.0")
            self.assertFalse(any(s["access_state"] == "pdf_read" for s in candidate["sources"]))
            return actual_core(candidate, schema)

        with patch.object(parent_validator, "validate_bundle", side_effect=check_parent7) as parent7_call:
            with patch.object(parent6, "validate_bundle", side_effect=check_parent6) as parent6_call:
                with patch.object(core, "validate_catalog", side_effect=check_combined) as bridge_call:
                    self.assertEqual(validate_bundle(copy.deepcopy(self.bundle)), [])
        parent7_call.assert_called_once()
        parent6_call.assert_called_once()
        bridge_call.assert_called_once()

    def test_bad_actual_parent7_blocks_compatibility_projection(self):
        bad_parent = parent_validator.load_bundle()
        bad_parent["research"]["territories"]["position_seeds"][0]["title"] = "Invented"
        with patch.object(parent_validator, "load_bundle", return_value=bad_parent):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(copy.deepcopy(self.bundle))
        self.assertTrue(any(e.startswith("parent7-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_bad_parent6_pdf_receipt_blocks_both_legacy_bridges(self):
        parent6 = parent_validator.parent_validator
        bad_parent6 = parent6.load_bundle()
        bad_parent6["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent6, "load_bundle", return_value=bad_parent6):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Batch8 bridge ran")) as bridge8:
                with patch.object(parent_validator, "legacy_projection", side_effect=AssertionError("Batch7 bridge ran")) as bridge7:
                    errors = validate_bundle(copy.deepcopy(self.bundle))
        self.assertTrue(any("parent6-validation:" in e for e in errors), errors)
        bridge8.assert_not_called()
        bridge7.assert_not_called()

    def test_extended_schema_fails_before_parent_or_projection(self):
        candidate = copy.deepcopy(self.bundle)
        position(candidate)["capacity"] = 1
        with patch.object(parent_validator, "load_bundle", side_effect=AssertionError("Parent loaded")) as parent_call:
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(candidate)
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)
        parent_call.assert_not_called()
        bridge.assert_not_called()

    def test_schema_and_all_three_historical_indexes_are_byte_identical(self):
        for name in ("schema.json", "body-universe.json", "jurisdiction-sample.json", "integrity-sample.json"):
            with self.subTest(file=name):
                self.assertEqual((HERE / name).read_bytes(), (PARENT / name).read_bytes())

    def test_byte_only_historical_copy_drift_rejected(self):
        original_read = Path.read_bytes
        for name in ("schema.json", "body-universe.json", "jurisdiction-sample.json", "integrity-sample.json"):
            target = HERE / name

            def changed_read(path):
                data = original_read(path)
                return data + b"\n" if path == target else data

            with self.subTest(file=name), patch.object(Path, "read_bytes", changed_read):
                self.assertTrue(any("historical-bytes-changed" in e for e in validate_bundle(self.bundle)))

    def test_all_ten_manifest_parent_hashes_are_checked(self):
        original_read = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 10)
        for entry in self.bundle["manifest"]["parent_files"]:
            target = REPO / entry["path"]
            self.assertEqual(hashlib.sha256(original_read(target)).hexdigest(), entry["sha256"])

            def changed_read(path):
                data = original_read(path)
                return data + b"\n" if path == target else data

            with self.subTest(file=entry["path"]), patch.object(Path, "read_bytes", changed_read):
                self.assertTrue(validate_bundle(self.bundle))

    def test_files_and_parent_objects_untouched(self):
        paths = {REPO / entry["path"] for entry in self.bundle["manifest"]["parent_files"]}
        paths.update(HERE.glob("*.json"))
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        self.assertEqual(validate_bundle(self.bundle), [])
        self.assertEqual(before, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
        parent = read_json(PARENT / "catalog.json")
        for table in ("positions", "bodies", "sources"):
            self.assertEqual(self.bundle["catalog"][table][:len(parent[table])], parent[table])

    def test_semantic_position_projection_is_not_just_a_seal(self):
        candidate = copy.deepcopy(self.bundle)
        position(candidate)["title"] = "Undocumented title"
        self.assertTrue(any("position-projection-mismatch" in e for e in validate_bundle(candidate)))

    def test_semantic_body_projection_rejects_context_only_source(self):
        candidate = copy.deepcopy(self.bundle)
        body(candidate)["source_ids"].append("b8-east-nsw-local-about")
        self.assertTrue(any("body-projection-mismatch" in e for e in validate_bundle(candidate)))

    def test_eight_supreme_contexts_reused_and_heads_never_added_again(self):
        parent = read_json(PARENT / "catalog.json")
        parent_by_id = {p["id"]: p for p in parent["positions"]}
        sample_rows = self.bundle["court_sample"]["rows"]
        for row in sample_rows:
            if row["category"] == "supreme_court":
                head_id = validator.PARENT_CHIEF_IDS[row["jurisdiction_id"]]
                self.assertEqual(row["parent_position_ids"], [head_id])
                self.assertEqual(row["context_ids"], [parent_by_id[head_id]["body_id"]])
                self.assertNotIn(head_id, row["position_ids"])
            else:
                self.assertEqual(row["parent_position_ids"], [])
        additions = self.bundle["catalog"]["positions"][315:]
        self.assertFalse(any("chief_justice" in p["role_type_ids"] for p in additions))
        self.assertEqual(len(set(self.bundle["manifest"]["reused_body_ids"])), 8)
        self.assertEqual(len(set(self.bundle["manifest"]["added_body_ids"])), 16)

    def test_only_sixteen_court_and_tribunal_coverage_cells_change(self):
        parent = read_json(PARENT / "catalog.json")
        changed = [(old["jurisdiction_id"], old["domain"])
                   for old, new in zip(parent["coverage"], self.bundle["catalog"]["coverage"]) if old != new]
        self.assertEqual(set(changed), {(jur, domain) for jur in validator.JURISDICTIONS
                                       for domain in ("courts", "tribunals")})
        self.assertEqual(len(changed), 16)
        for cell in self.bundle["catalog"]["coverage"]:
            self.assertIsNone(cell["denominator"])
            self.assertIsNone(cell["completion_percentage"])

    def test_shared_registry_source_does_not_duplicate_the_central_ceo(self):
        additions = self.bundle["catalog"]["positions"][315:]
        act = [p for p in additions if p["jurisdiction_id"] == "ACT"]
        self.assertEqual(len(act), 5)
        self.assertFalse(any("ceo" in p["key"] or "chief executive" in p["title"].lower() for p in act))
        registrars = [p for p in act if p["key"] in {"act_sc_registrar", "act_mc_registrar"}]
        self.assertEqual(len(registrars), 2)
        self.assertEqual(len({p["body_id"] for p in registrars}), 2)
        self.assertEqual({p["evidence"][0]["source_id"] for p in registrars}, {"b8-territories-act-registry"})

    def test_registry_titles_remain_distinct_from_rank_and_tribunal_judicial_status(self):
        records = {p["key"]: p for p in self.bundle["catalog"]["positions"][315:]}
        for key in ("act_sc_registrar", "sa_sc_court_registrar", "tas_sc_registrar", "vic-sc-prothonotary"):
            self.assertEqual(records[key]["role_type_ids"], ["court_support_officer"])
            self.assertEqual(records[key]["function_facets"], ["court_administration"])
        self.assertEqual(records["nt_lc_principal_registrar_director"]["title"], "Principal Registrar and Director")
        self.assertEqual(records["nt_sc_associate_judge"]["title"], "Associate Judge")
        self.assertEqual(records["tas_magistrates_administrator"]["title"], "Administrator of Courts")
        self.assertEqual(sum(p["function_facets"] == ["tribunal"] for p in records.values()), 16)

    def test_strict_research_sample_manifest_objects(self):
        schema = validator.contract_schema(validator.expected_catalog_schema())

        def inspect(node):
            if isinstance(node, dict):
                if node.get("type") == "object":
                    self.assertIs(node.get("additionalProperties"), False)
                    self.assertEqual(set(node.get("required", [])), set(node.get("properties", {})))
                for value in node.values():
                    inspect(value)
            elif isinstance(node, list):
                for value in node:
                    inspect(value)

        for key in ("research", "court_sample", "manifest"):
            inspect(schema["properties"][key])

    def test_malformed_input_is_an_error_list(self):
        for candidate in (None, [], {}, "not a bundle", {"catalog": None}):
            with self.subTest(candidate=candidate):
                errors = validate_bundle(candidate)
                self.assertIsInstance(errors, list)
                self.assertTrue(errors)


def mutation_test(name, mutate):
    def test(self):
        candidate = copy.deepcopy(self.bundle)
        mutate(candidate)
        with patch.object(validator, "legacy_projection", side_effect=AssertionError("Invalid bundle reached bridge")) as bridge:
            errors = validate_bundle(candidate)
        self.assertTrue(errors, name)
        self.assertEqual(self.bundle, load_bundle(), "Mutation or validation changed the fixture")
        bridge.assert_not_called()
    return test


for mutation_name, mutation in MUTATIONS.items():
    setattr(BatchEightTests, f"test_reject_{mutation_name}", mutation_test(mutation_name, mutation))


if __name__ == "__main__":
    unittest.main(verbosity=2)

