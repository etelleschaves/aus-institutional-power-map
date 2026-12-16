"""Adversarial tests for the offices-first integrity sample and parent bridge."""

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
    return bundle["catalog"]["positions"][276]


def body(bundle):
    return bundle["catalog"]["bodies"][128]


def disposition(bundle):
    return bundle["research"]["east"]["institution_dispositions"][0]


def sample_row(bundle):
    return bundle["integrity_sample"]["rows"][0]


def deferred_row(bundle):
    return next(row for row in bundle["integrity_sample"]["rows"] if row["disposition"] == "deferred")


def coverage(bundle, jurisdiction="WA", domain="oversight"):
    return next(row for row in bundle["catalog"]["coverage"]
                if row["jurisdiction_id"] == jurisdiction and row["domain"] == domain)


def change_source(bundle, **changes):
    sid = seed(bundle)["source_ids"][0]
    for rows in (bundle["catalog"]["sources"], bundle["research"]["east"]["sources"]):
        next(row for row in rows if row["id"] == sid).update(changes)


def coordinated_title_change(bundle):
    seed(bundle)["title"] = position(bundle)["title"] = "Invented replacement office"


def coordinated_stable_id_swap(bundle):
    left, right = bundle["catalog"]["positions"][276:278]
    old_left, old_right = left["id"], right["id"]
    left["id"], right["id"] = old_right, old_left
    for row in bundle["integrity_sample"]["rows"] + bundle["catalog"]["coverage"]:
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
    "historical_sample_extra_link": lambda b: b["sample"]["rows"][0]["position_ids"].append("gpo-0277"),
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
    "sample_unknown_top_field": lambda b: b["integrity_sample"].update(approved=True),
    "sample_unknown_row_field": lambda b: sample_row(b).update(holder="Not allowed"),
    "sample_false_denominator": lambda b: b["integrity_sample"].update(national_completion_percentage=100),
    "sample_false_jurisdiction_completion": lambda b: b["integrity_sample"].update(jurisdiction_completeness="complete"),
    "sample_missing_category_row": lambda b: b["integrity_sample"]["rows"].pop(),
    "sample_wrong_category": lambda b: sample_row(b).update(category="electoral"),
    "sample_wrong_jurisdiction": lambda b: sample_row(b).update(jurisdiction_id="WA"),
    "sample_new_legal_equivalence": lambda b: sample_row(b).update(link_basis="Canonical legal entity verified"),
    "sample_deferred_context_minted": lambda b: deferred_row(b).update(context_ids=["gpb-0159"]),
    "sample_deferred_position_duplicated": lambda b: deferred_row(b).update(position_ids=["gpo-0315"]),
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
    "new_body_context_only_source": lambda b: body(b)["source_ids"].append("b7-east-nsw-audit-role-attempt"),
    "new_body_canonical_asserted": lambda b: body(b).update(canonical_entity_id="ent-invented"),
    "new_body_wrong_kind": lambda b: body(b).update(context_kind="arrangement"),
    "new_body_label_unprojected": lambda b: body(b).update(label="New label"),
    "coverage_false_completion": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_false_denominator": lambda b: coverage(b).update(denominator=7),
    "coverage_record_removed": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_context_only_source": lambda b: coverage(b)["source_ids"].append("b7-south-wa-electoral-head-route"),
    "coverage_unrelated_domain_changed": lambda b: coverage(b, "WA", "courts").update(next_action="Completed"),
    "coverage_next_action_rewritten": lambda b: coverage(b).update(next_action="No gaps remain"),
}


class BatchSevenTests(unittest.TestCase):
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

    def test_summary_remains_unreviewed_and_unknown(self):
        result = summary(self.bundle)
        self.assertEqual(result["new_positions"], 39)
        self.assertEqual(result["new_contexts"], 31)
        self.assertEqual(result["deferred_category_rows"], 1)
        self.assertEqual(result["sources_by_access"]["pdf_read"], 3)
        self.assertIn("unknown", result["national_completeness"])
        self.assertIn("not human approval", result["approval"])

    def test_documentary_seals_are_canonical_and_object_key_order_independent(self):
        self.assertEqual(canonical_digest({"a": 1, "b": 2}), canonical_digest({"b": 2, "a": 1}))
        for group in RESEARCH_KEYS:
            self.assertEqual(canonical_digest(self.bundle["research"][group]), validator.RESEARCH_DIGESTS[group])
        self.assertEqual(canonical_digest(self.bundle["manifest"]), validator.MANIFEST_DIGEST)
        self.assertEqual(canonical_digest(self.bundle["integrity_sample"]), validator.SAMPLE_DIGEST)

    def test_legacy_projection_is_a_private_copy_preserving_stored_pdf_states(self):
        original = copy.deepcopy(self.bundle["catalog"])
        projected = legacy_projection(original)
        self.assertEqual(original, self.bundle["catalog"])
        self.assertEqual(original["schema_version"], "0.1.1")
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in original["sources"]), 3)
        self.assertFalse(any(s["access_state"] == "pdf_read" for s in projected["sources"]))
        projected["positions"][0]["title"] = "Mutation of a temporary copy"
        self.assertNotEqual(projected["positions"][0], original["positions"][0])

    def test_actual_parent_validated_before_combined_legacy_bridge(self):
        events = []
        actual_parent_validate = parent_validator.validate_bundle
        actual_core_validate = core.validate_catalog

        def validate_parent(candidate):
            events.append("parent")
            self.assertEqual(candidate["catalog"], read_json(PARENT / "catalog.json"))
            self.assertEqual(len(candidate["catalog"]["positions"]), 276)
            self.assertEqual(sum(len(r["document_inspections"]) for r in candidate["research"].values()), 3)
            return actual_parent_validate(candidate)

        def validate_combined(candidate, schema):
            events.append("combined")
            self.assertEqual(events, ["parent", "combined"])
            self.assertEqual(len(candidate["positions"]), 315)
            self.assertEqual(candidate["schema_version"], "0.1.0")
            self.assertFalse(any(s["access_state"] == "pdf_read" for s in candidate["sources"]))
            return actual_core_validate(candidate, schema)

        with patch.object(parent_validator, "validate_bundle", side_effect=validate_parent) as parent_call:
            with patch.object(core, "validate_catalog", side_effect=validate_combined) as combined_call:
                self.assertEqual(validate_bundle(copy.deepcopy(self.bundle)), [])
        parent_call.assert_called_once()
        combined_call.assert_called_once()
        self.assertEqual(events, ["parent", "combined"])

    def test_bad_parent_pdf_receipt_blocks_compatibility_projection(self):
        bad_parent = parent_validator.load_bundle()
        bad_parent["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent_validator, "load_bundle", return_value=bad_parent):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(copy.deepcopy(self.bundle))
        self.assertTrue(any(e.startswith("parent6-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_parent_load_failure_blocks_compatibility_projection(self):
        with patch.object(parent_validator, "load_bundle", side_effect=OSError("Parent unreadable")):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                self.assertTrue(validate_bundle(copy.deepcopy(self.bundle)))
        bridge.assert_not_called()

    def test_extended_schema_failure_precedes_parent_and_legacy_calls(self):
        candidate = copy.deepcopy(self.bundle)
        position(candidate)["capacity"] = 1
        with patch.object(parent_validator, "load_bundle", side_effect=AssertionError("Parent loaded")) as parent_call:
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(candidate)
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)
        parent_call.assert_not_called()
        bridge.assert_not_called()

    def test_historical_schema_and_indexes_are_byte_identical(self):
        for name in ("schema.json", "body-universe.json", "jurisdiction-sample.json"):
            with self.subTest(file=name):
                self.assertEqual((HERE / name).read_bytes(), (PARENT / name).read_bytes())

    def test_byte_only_copy_drift_is_rejected(self):
        original_read = Path.read_bytes
        for name in ("schema.json", "body-universe.json", "jurisdiction-sample.json"):
            target = HERE / name

            def changed_read(path):
                data = original_read(path)
                return data + b"\n" if path == target else data

            with self.subTest(file=name), patch.object(Path, "read_bytes", changed_read):
                self.assertTrue(any("historical-bytes-changed" in error for error in validate_bundle(self.bundle)))

    def test_every_manifest_parent_hash_is_verified(self):
        original_read = Path.read_bytes
        for entry in self.bundle["manifest"]["parent_files"]:
            target = REPO / entry["path"]
            self.assertEqual(hashlib.sha256(original_read(target)).hexdigest(), entry["sha256"])

            def changed_read(path):
                data = original_read(path)
                return data + b"\n" if path == target else data

            with self.subTest(file=entry["path"]), patch.object(Path, "read_bytes", changed_read):
                self.assertTrue(validate_bundle(self.bundle))

    def test_parent_and_json_files_untouched_by_validation(self):
        paths = {REPO / entry["path"] for entry in self.bundle["manifest"]["parent_files"]}
        paths.update(HERE.glob("*.json"))
        before = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
        self.assertEqual(validate_bundle(self.bundle), [])
        after = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
        self.assertEqual(before, after)

    def test_semantic_projection_rejects_invented_title_even_without_document_seals(self):
        candidate = copy.deepcopy(self.bundle)
        position(candidate)["title"] = "Undocumented title"
        self.assertTrue(any("position-projection-mismatch" in e for e in validate_bundle(candidate)))

    def test_semantic_body_projection_rejects_context_only_source(self):
        candidate = copy.deepcopy(self.bundle)
        body(candidate)["source_ids"].append("b7-east-nsw-audit-role-attempt")
        self.assertTrue(any("body-projection-mismatch" in e for e in validate_bundle(candidate)))

    def test_nt_transition_and_act_shared_arrangement_are_not_extra_offices(self):
        records = self.bundle["catalog"]["positions"][276:]
        nt_records = [p for p in records if p["jurisdiction_id"] == "NT"]
        self.assertEqual(len(nt_records), 3)
        self.assertEqual(sum(p["key"] == "nt_integrity_ethics_commissioner" for p in nt_records), 1)
        self.assertFalse(any("ombudsman" in p["key"] for p in nt_records))
        self.assertEqual(deferred_row(self.bundle)["context_ids"], [])
        self.assertEqual(deferred_row(self.bundle)["position_ids"], [])
        act_ombudsman = next(p for p in records if p["key"] == "act_ombudsman")
        self.assertIn("published shared arrangement", act_ombudsman["limitations"])
        self.assertIn("not an assertion of a separate employer or an extra incumbent", act_ombudsman["limitations"])
        self.assertIsNone(act_ombudsman["canonical_entity_id"])

    def test_schema_objects_are_strict_at_every_research_sample_manifest_level(self):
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

        for key in ("research", "integrity_sample", "manifest"):
            inspect(schema["properties"][key])

    def test_malformed_inputs_fail_as_error_lists(self):
        for candidate in (None, [], {}, "not a bundle", {"catalog": None}):
            with self.subTest(candidate=candidate):
                errors = validate_bundle(candidate)
                self.assertIsInstance(errors, list)
                self.assertTrue(errors)


def mutation_test(name, mutate):
    def test(self):
        candidate = copy.deepcopy(self.bundle)
        mutate(candidate)
        # Every failed candidate must stop before the compatibility projection.
        with patch.object(validator, "legacy_projection", side_effect=AssertionError("Invalid bundle reached bridge")) as bridge:
            errors = validate_bundle(candidate)
        self.assertTrue(errors, name)
        self.assertEqual(self.bundle, load_bundle(), "Validation or mutation helper changed the fixture")
        bridge.assert_not_called()
    return test


for mutation_name, mutation in MUTATIONS.items():
    setattr(BatchSevenTests, f"test_reject_{mutation_name}", mutation_test(mutation_name, mutation))


if __name__ == "__main__":
    unittest.main(verbosity=2)
