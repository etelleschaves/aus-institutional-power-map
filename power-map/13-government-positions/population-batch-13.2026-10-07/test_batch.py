"""Adversarial public-institution identity, deputy-pool and inherited-lineage checks."""

import copy
import hashlib
import unittest
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import validate_batch as validator
from validate_batch import (CORE, HERE, PARENT, REPO, canonical_digest, load_bundle,
                            parent_validator, read_json, summary, validate_bundle)


def new_rows(bundle, table):
    return bundle["catalog"][table][len(read_json(PARENT / "catalog.json")[table]):]


def pool_seed(bundle):
    return next(s for s in bundle["research"]["schools"]["position_seeds"] if s["role_kind"] == "school_deputy_pool")


def pool_position(bundle):
    return next(p for p in new_rows(bundle, "positions") if p["key"] == pool_seed(bundle)["key"])


def all_dispositions(bundle):
    return [d for r in bundle["research"].values() for d in r["institution_dispositions"]]


def seed(bundle):
    return bundle["research"]["health"]["position_seeds"][0]


def position(bundle):
    return bundle["catalog"]["positions"][len(read_json(PARENT / "catalog.json")["positions"])]


def body(bundle):
    return bundle["catalog"]["bodies"][len(read_json(PARENT / "catalog.json")["bodies"])]


def disposition(bundle):
    return bundle["research"]["health"]["institution_dispositions"][0]


def sample_row(bundle):
    return bundle["frontline_sample"]["rows"][0]


def deferred_row(bundle):
    row = next((r for r in bundle["frontline_sample"]["rows"] if r["disposition"] == "deferred"), None)
    if row is None:
        row = bundle["frontline_sample"]["rows"][0]
        row.update(disposition="deferred", context_ids=[], position_ids=[])
    return row


def coverage(bundle, jurisdiction="NSW", domain="service_delivery"):
    return next(r for r in bundle["catalog"]["coverage"]
                if r["jurisdiction_id"] == jurisdiction and r["domain"] == domain)


def change_source(bundle, sid=None, **changes):
    sid = sid or seed(bundle)["source_ids"][0]
    for rows in [bundle["catalog"]["sources"]] + [r["sources"] for r in bundle["research"].values()]:
        for source in rows:
            if source["id"] == sid:
                source.update(changes)


def coordinated_title_change(bundle):
    seed(bundle)["title"] = position(bundle)["title"] = "Invented service head"


def stable_id_swap(bundle):
    start = len(read_json(PARENT / "catalog.json")["positions"])
    left, right = bundle["catalog"]["positions"][start:start + 2]
    old_left, old_right = left["id"], right["id"]
    left["id"], right["id"] = old_right, old_left
    for row in bundle["frontline_sample"]["rows"] + bundle["catalog"]["coverage"]:
        field = "position_ids" if "position_ids" in row else "record_ids"
        row[field] = [old_right if v == old_left else old_left if v == old_right else v for v in row[field]]
    bundle["manifest"]["added_position_ids"][:2] = [old_right, old_left]


def doc_seals_for(candidate):
    """For semantic tests only: independently exercise checks behind the seals."""
    stack = ExitStack()
    stack.enter_context(patch.object(validator, "RESEARCH_DIGESTS", {
        k: canonical_digest(v) for k, v in candidate["research"].items()}))
    stack.enter_context(patch.object(validator, "MANIFEST_DIGEST", canonical_digest(candidate["manifest"])))
    stack.enter_context(patch.object(validator, "SAMPLE_DIGEST", canonical_digest(candidate["frontline_sample"])))
    return stack


MUTATIONS = {
    "parent_position_edited": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_position_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_edited": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_source_edited": lambda b: b["catalog"]["sources"][0].update(limits="Current and verified"),
    "parent_taxonomy_edited": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_metadata_edited": lambda b: b["catalog"].update(created_on="2026-10-06"),
    "parent_pdf_relabelled": lambda b: next(s for s in b["catalog"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "historical_universe_missing": lambda b: b["universe"]["rows"].pop(),
    "historical_jurisdiction_link_added": lambda b: b["sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_integrity_changed": lambda b: b["integrity_sample"]["rows"][0].update(disposition="deferred"),
    "historical_court_changed": lambda b: b["court_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_specialist_changed": lambda b: b["specialist_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_service_changed": lambda b: b["service_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_local_changed": lambda b: b["local_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_rural_changed": lambda b: b["rural_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "manifest_unknown_field": lambda b: b["manifest"].update(approved=True),
    "manifest_false_approval": lambda b: b["manifest"].update(status="approved"),
    "manifest_canonical_import": lambda b: b["manifest"].update(canonical_import_authorized=True),
    "manifest_holders": lambda b: b["manifest"].update(holders_included=True),
    "manifest_complete": lambda b: b["manifest"].update(national_completeness_claim=True),
    "manifest_missing_parent_hash": lambda b: b["manifest"]["parent_files"].pop(),
    "manifest_parent_path_escape": lambda b: b["manifest"]["parent_files"][0].update(path="../../outside"),
    "manifest_false_parent_hash": lambda b: b["manifest"]["parent_files"][0].update(sha256="0" * 64),
    "manifest_false_count": lambda b: b["manifest"]["expected_counts"].update(positions=999),
    "manifest_unknown_nested": lambda b: b["manifest"]["expected_counts"].update(holders=12),
    "manifest_missing_position": lambda b: b["manifest"]["added_position_ids"].pop(),
    "manifest_missing_context": lambda b: b["manifest"]["added_body_ids"].pop(),
    "manifest_fake_reuse": lambda b: b["manifest"]["reused_body_ids"].append("gpb-0001"),
    "manifest_observations_added": lambda b: b["manifest"].update(observed_parent_position_ids=[]),
    "schema_more_permissive": lambda b: b["schema"].update(additionalProperties=True),
    "schema_pdf_enum_removed": lambda b: b["schema"]["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].remove("pdf_read"),
    "catalog_unknown_field": lambda b: b["catalog"].update(holders=[]),
    "research_unknown_group": lambda b: b["research"].update(other=b["research"]["health"]),
    "research_observations_added": lambda b: b["research"]["health"].update(parent_observations=[]),
    "research_document_receipt_added": lambda b: b["research"]["health"].update(document_inspections=[]),
    "research_source_removed": lambda b: b["research"]["health"]["sources"].pop(),
    "source_url_forged_in_both": lambda b: change_source(b, url="https://example.com/invented"),
    "source_pdf_in_both": lambda b: change_source(b, access_state="pdf_read"),
    "source_discovery_as_evidence": lambda b: change_source(b, access_state="discovery_only"),
    "source_unavailable_as_evidence": lambda b: change_source(b, access_state="unavailable"),
    "source_currentness_expanded": lambda b: change_source(b, scope="All current legal powers verified"),
    "source_future_access": lambda b: change_source(b, accessed_on="2027-01-01"),
    "source_holder_added": lambda b: change_source(b, holder="Not allowed"),
    "seed_missing": lambda b: b["research"]["health"]["position_seeds"].pop(),
    "seed_holder_added": lambda b: seed(b).update(holder="Not allowed"),
    "seed_pool_invented": lambda b: seed(b).update(cardinality_kind="pool"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="judicial"),
    "seed_wrong_template": lambda b: seed(b).update(role_type_ids=["chief_judge"]),
    "seed_inherited_chief_justice": lambda b: seed(b).update(role_type_ids=["chief_justice"]),
    "seed_two_templates": lambda b: seed(b).update(role_type_ids=["hospital_ceo", "school_principal"]),
    "seed_missing_evidence": lambda b: seed(b).update(source_ids=[]),
    "seed_foreign_evidence": lambda b: seed(b).update(source_ids=["not-a-source"]),
    "seed_foreign_jurisdiction": lambda b: seed(b).update(jurisdiction="AU"),
    "seed_wrong_body": lambda b: seed(b).update(body="Merged institution"),
    "coordinated_seed_position_title": coordinated_title_change,
    "disposition_unknown_field": lambda b: disposition(b).update(approved=True),
    "disposition_parent_observation_added": lambda b: disposition(b).update(parent_position_ids=[]),
    "disposition_missing_sector": lambda b: disposition(b).pop("sector"),
    "disposition_missing_public_evidence": lambda b: disposition(b).update(scope_source_ids=[]),
    "disposition_unknown_scope": lambda b: disposition(b).update(scope_id="NSW-INVENTED"),
    "disposition_budget_expanded": lambda b: disposition(b)["role_budget"].append("school_head"),
    "disposition_missing_gaps": lambda b: disposition(b).update(gaps=[]),
    "disposition_false_complete": lambda b: disposition(b).update(status="complete"),
    "disposition_double_assign_seed": lambda b: b["research"]["health"]["institution_dispositions"][1]["seed_keys"].append(seed(b)["key"]),
    "sample_unknown_field": lambda b: b["frontline_sample"].update(approved=True),
    "sample_unknown_row_field": lambda b: sample_row(b).update(holder="Not allowed"),
    "sample_parent_position_ids_added": lambda b: sample_row(b).update(parent_position_ids=[]),
    "sample_false_percentage": lambda b: b["frontline_sample"].update(national_completion_percentage=100),
    "sample_false_completion": lambda b: b["frontline_sample"].update(jurisdiction_completeness="complete"),
    "sample_missing_category": lambda b: b["frontline_sample"]["rows"].pop(),
    "sample_wrong_sector": lambda b: sample_row(b).update(sector="courts"),
    "sample_wrong_kind": lambda b: sample_row(b).update(institution_kind="department"),
    "sample_missing_scope_evidence": lambda b: sample_row(b).update(scope_source_ids=[]),
    "sample_wrong_jurisdiction": lambda b: sample_row(b).update(jurisdiction_id="NT"),
    "sample_legal_identity_claim": lambda b: sample_row(b).update(link_basis="Canonical legal identity verified"),
    "sample_deferred_context_minted": lambda b: deferred_row(b)["context_ids"].append("gpb-0001"),
    "sample_deferred_position_minted": lambda b: deferred_row(b)["position_ids"].append("gpo-0001"),
    "sample_deferred_claimed_absent": lambda b: deferred_row(b).update(disposition="absent"),
    "new_position_unknown_field": lambda b: position(b).update(holder="Not allowed"),
    "new_position_title_unprojected": lambda b: position(b).update(title="Invented office"),
    "new_position_wrong_context": lambda b: position(b).update(body_id="gpb-0001"),
    "new_position_wrong_level": lambda b: position(b).update(government_level="commonwealth"),
    "new_position_wrong_facet": lambda b: position(b).update(function_facets=["administration"]),
    "new_position_from_inferred": lambda b: position(b).update(valid_from="2026-10-05"),
    "new_position_to_inferred": lambda b: position(b).update(valid_to="2027-10-05"),
    "new_position_capacity_inferred": lambda b: position(b).update(capacity=1),
    "new_position_current": lambda b: position(b).update(current_status="current"),
    "new_position_filled": lambda b: position(b).update(vacancy_status="filled"),
    "new_position_approved": lambda b: position(b).update(review_status="approved"),
    "new_position_existence_changed": lambda b: position(b).update(existence_basis="conditional_description"),
    "new_position_locator_changed": lambda b: position(b)["evidence"][0].update(locator="Entire internet"),
    "new_position_scope_expanded": lambda b: position(b)["evidence"][0].update(claim_scope="legal_powers"),
    "new_position_limits_removed": lambda b: position(b).update(limitations="All verified"),
    "coordinated_stable_id_swap": stable_id_swap,
    "new_context_verified": lambda b: body(b).update(identity_status="verified"),
    "new_context_canonical_id": lambda b: body(b).update(canonical_entity_id="ent-invented"),
    "new_context_kind_changed": lambda b: body(b).update(context_kind="arrangement"),
    "new_context_label_changed": lambda b: body(b).update(label="Invented autonomous institution"),
    "coverage_false_completion": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_false_denominator": lambda b: coverage(b).update(denominator=8),
    "coverage_missing_record": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_next_action_rewritten": lambda b: coverage(b).update(next_action="No gaps remain"),
    "coverage_unrelated_domain": lambda b: coverage(b, "NSW", "oversight").update(next_action="Completed"),
}


class BatchThirteenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

    def semantic_errors(self, change):
        candidate = copy.deepcopy(self.bundle)
        change(candidate)
        with doc_seals_for(candidate), patch.object(validator, "legacy_projection", side_effect=AssertionError("Invalid bundle reached bridge")) as bridge:
            errors = validate_bundle(candidate)
        self.assertTrue(errors)
        bridge.assert_not_called()
        return errors

    def test_valid_bundle(self):
        self.assertEqual(validate_bundle(copy.deepcopy(self.bundle)), [])

    def test_validator_preserves_input_and_files(self):
        candidate = copy.deepcopy(self.bundle)
        before = copy.deepcopy(candidate)
        paths = {REPO / e["path"] for e in candidate["manifest"]["parent_files"]} | set(HERE.glob("*.json"))
        hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        self.assertEqual(validate_bundle(candidate), [])
        self.assertEqual(candidate, before)
        self.assertEqual(hashes, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})

    def test_summary_is_not_human_approval_or_completeness(self):
        result = summary(self.bundle)
        self.assertEqual(result["frontline_selection_rows"], 12)
        self.assertGreaterEqual(result["deferred_rows"], 0)
        self.assertEqual(result["sources_by_access"]["pdf_read"], 3)
        self.assertIn("unknown", result["national_completeness"])
        self.assertIn("not human approval", result["approval"])

    def test_seals_are_canonical(self):
        self.assertEqual(canonical_digest({"a": 1, "b": 2}), canonical_digest({"b": 2, "a": 1}))

    def test_private_legacy_projection_is_only_a_deep_copy(self):
        original = copy.deepcopy(self.bundle["catalog"])
        projected = validator.legacy_projection(original)
        self.assertEqual(original, self.bundle["catalog"])
        self.assertEqual(original["schema_version"], "0.1.1")
        self.assertEqual(projected["schema_version"], "0.1.0")
        self.assertEqual(sum(s["access_state"] == "pdf_read" for s in original["sources"]), 3)
        self.assertFalse(any(s["access_state"] == "pdf_read" for s in projected["sources"]))
        projected["positions"][0]["title"] = "Private copy only"
        self.assertNotEqual(projected["positions"][0], original["positions"][0])

    def test_only_selected_family_domain_cells_extend(self):
        old = read_json(PARENT / "catalog.json")
        new = self.bundle["catalog"]
        self.assertEqual(len(new["coverage"]), 480)
        self.assertEqual(new["jurisdictions"], old["jurisdictions"])
        changed = {(a["jurisdiction_id"], a["domain"]) for a, b in zip(old["coverage"], new["coverage"]) if a != b}
        dispositions = [d for r in self.bundle["research"].values() for d in r["institution_dispositions"]]
        expected = {(d["jurisdiction"], validator.DOMAINS[validator.SELECTIONS[d["institution_key"]][3]])
                    for d in dispositions if d["seed_keys"]}
        self.assertEqual(changed, expected)
        self.assertEqual(len(changed), 12)
        self.assertEqual(new["coverage"], validator.expected_coverage(
            old, new_rows(self.bundle, "positions"), dispositions))
        for cell in new["coverage"]:
            self.assertIsNone(cell["denominator"])
            self.assertIsNone(cell["completion_percentage"])

    def test_actual_parent12_receives_actual_frozen_bundle(self):
        actual = parent_validator.load_bundle()
        with patch.object(parent_validator, "validate_bundle", wraps=parent_validator.validate_bundle) as call:
            self.assertEqual(validate_bundle(self.bundle), [])
        call.assert_called_once_with(actual)
        self.assertNotEqual(len(actual["catalog"]["positions"]), len(self.bundle["catalog"]["positions"]))

    def test_bad_parent12_blocks_legacy_bridge(self):
        bad = parent_validator.load_bundle()
        bad["research"]["east"]["position_seeds"][0]["title"] = "Invented parent"
        with patch.object(parent_validator, "load_bundle", return_value=bad):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(self.bundle)
        self.assertTrue(any(e.startswith("parent12-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_bad_parent11_blocks_descendant_bridges(self):
        parent11 = parent_validator.parent_validator
        bad = parent11.load_bundle()
        bad["research"]["east"]["position_seeds"][0]["title"] = "Invented grandparent"
        with patch.object(parent11, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran")))
                       for v in (validator, parent_validator)]
            errors = validate_bundle(self.bundle)
        self.assertTrue(any("parent11-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_bad_parent6_pdf_receipt_blocks_all_descendant_bridges(self):
        chain = [validator, parent_validator]
        while chain[-1].PARENT.name != "population-batch-06.2026-10-05":
            chain.append(chain[-1].parent_validator)
        parent6 = chain[-1].parent_validator
        bad = parent6.load_bundle()
        bad["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent6, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran")))
                       for v in chain]
            errors = validate_bundle(self.bundle)
        self.assertTrue(any("parent6-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_schema_failure_precedes_parent_and_projection(self):
        bad = copy.deepcopy(self.bundle)
        position(bad)["capacity"] = 1
        with patch.object(parent_validator, "load_bundle", side_effect=AssertionError("Parent loaded")) as parent:
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(bad)
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)
        parent.assert_not_called()
        bridge.assert_not_called()

    def test_historical_indexes_and_schema_byte_identical(self):
        for name in validator.HISTORICAL_FILES:
            with self.subTest(file=name):
                self.assertEqual((HERE / name).read_bytes(), (PARENT / name).read_bytes())

    def test_byte_only_historical_copy_drift(self):
        original = Path.read_bytes
        for name in validator.HISTORICAL_FILES:
            target = HERE / name
            def changed(path):
                data = original(path)
                return data + b"\n" if path == target else data
            with self.subTest(file=name), patch.object(Path, "read_bytes", changed):
                self.assertTrue(any("historical-bytes-changed" in e for e in validate_bundle(self.bundle)))

    def test_all_fifteen_parent_hashes_checked(self):
        original = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 15)
        for entry in self.bundle["manifest"]["parent_files"]:
            target = REPO / entry["path"]
            self.assertEqual(hashlib.sha256(original(target)).hexdigest(), entry["sha256"])
            def changed(path):
                data = original(path)
                return data + b"\n" if path == target else data
            with self.subTest(file=entry["path"]), patch.object(Path, "read_bytes", changed):
                self.assertTrue(validate_bundle(self.bundle))

    def test_semantic_position_projection_beyond_seals(self):
        bad = copy.deepcopy(self.bundle)
        position(bad)["title"] = "Unprojected label"
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("position-projection-mismatch" in e for e in errors), errors)

    def test_semantic_body_projection_beyond_seals(self):
        bad = copy.deepcopy(self.bundle)
        body(bad)["source_ids"].append(bad["research"]["emergency"]["sources"][0]["id"])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("body-projection-mismatch" in e for e in errors), errors)

    def test_semantic_coordinated_department_substitution_is_rejected(self):
        bad = copy.deepcopy(self.bundle)
        seed(bad)["body"] = "Department of Health (substituted)"
        disposition(bad)["label"] = seed(bad)["body"]
        body(bad)["label"] = seed(bad)["body"]
        sample_row(bad)["label"] = seed(bad)["body"]
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("frozen-public-institution-context" in e for e in errors), errors)

    def test_semantic_stable_ids_beyond_documentary_seals(self):
        bad = copy.deepcopy(self.bundle)
        stable_id_swap(bad)
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("position-id-map-drift" in e for e in errors), errors)

    def test_semantic_stable_sample_row_ids_beyond_documentary_seals(self):
        bad = copy.deepcopy(self.bundle)
        sample_row(bad)["row_id"] = "fls-9999"
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("stable-row-identity-or-order" in e for e in errors), errors)

    def test_semantic_source_access_beyond_documentary_seals(self):
        bad = copy.deepcopy(self.bundle)
        change_source(bad, access_state="discovery_only")
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("role-source-not-read-html" in e for e in errors), errors)

    def test_semantic_deferred_rows_must_stay_unlinked(self):
        bad = copy.deepcopy(self.bundle)
        deferred_row(bad)["context_ids"] = ["gpb-0001"]
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("disposition-projection-mismatch" in e for e in errors), errors)

    def test_semantic_source_ownership_and_seed_accounting(self):
        bad = copy.deepcopy(self.bundle)
        disposition(bad)["source_ids"].append(bad["research"]["emergency"]["sources"][0]["id"])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("foreign-source" in e for e in errors), errors)

    def test_semantic_budget_rejects_two_heads_in_one_sector(self):
        bad = copy.deepcopy(self.bundle)
        keys = [s["key"] for s in bad["research"]["health"]["position_seeds"]]
        disposition(bad)["seed_keys"] = keys[:2]
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("bounded-sampling-disposition" in e or "maxItems" in e for e in errors), errors)

    def test_all_twelve_selections_have_explicit_dispositions(self):
        rows = self.bundle["frontline_sample"]["rows"]
        self.assertEqual(Counter(r["institution_key"] for r in rows), Counter(validator.SELECTIONS.keys()))
        for row in rows:
            with self.subTest(key=row["institution_key"]):
                self.assertTrue(row["gaps"])
                self.assertIsNone(row["canonical_entity_id"])
                if row["disposition"] == "deferred":
                    self.assertEqual(row["context_ids"], [])
                    self.assertEqual(row["position_ids"], [])









    def test_semantic_every_unique_seed_must_have_an_institution(self):
        bad = copy.deepcopy(self.bundle)
        key = seed(bad)["key"]
        for d in bad["research"]["health"]["institution_dispositions"]:
            if key in d["seed_keys"]:
                d.update(seed_keys=[], status="deferred")
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("research:seed-accounting" in e for e in errors), errors)





    def test_all_metadata_and_jurisdictions_remain_exact(self):
        old = read_json(PARENT / "catalog.json")
        new = self.bundle["catalog"]
        for key in old:
            if key in {"positions", "bodies", "sources"}:
                self.assertEqual(new[key][:len(old[key])], old[key])
            elif key != "coverage":
                self.assertEqual(new[key], old[key])
        self.assertEqual(len(new["jurisdictions"]), 41)
        self.assertEqual(len(new["coverage"]), 480)

    def test_scope_proof_is_read_and_frozen_for_every_institution(self):
        sources = {s["id"]: s for s in self.bundle["catalog"]["sources"]}
        for d in all_dispositions(self.bundle):
            with self.subTest(institution=d["institution_key"]):
                self.assertTrue(d["scope_source_ids"])
                self.assertTrue(all(sources[sid]["access_state"] == "html_read" for sid in d["scope_source_ids"]))
                self.assertEqual({"label": d["label"], "scope_source_ids": d["scope_source_ids"]},
                                 validator.FROZEN_CONTEXT_FACTS[d["institution_key"]])

    def test_semantic_public_status_cannot_be_inferred_from_name(self):
        errors = self.semantic_errors(lambda b: disposition(b).update(scope_source_ids=[]))
        self.assertTrue(any("minItems" in e for e in errors), errors)

    def test_semantic_public_status_cannot_use_unread_scope_evidence(self):
        errors = self.semantic_errors(lambda b: change_source(b, sid=disposition(b)["scope_source_ids"][0], access_state="unavailable"))
        self.assertTrue(any("scope-source-not-read-html" in e for e in errors), errors)

    def test_semantic_scope_proof_cannot_be_replaced_by_generic_role_evidence(self):
        def change(b):
            disposition(b)["scope_source_ids"] = seed(b)["source_ids"]
            sample_row(b)["scope_source_ids"] = seed(b)["source_ids"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-public-institution-context" in e for e in errors), errors)

    def test_semantic_service_provider_cannot_be_renamed_as_a_single_site(self):
        def change(b):
            label = "Sydney Hospital (site substitution)"
            seed(b)["body"] = disposition(b)["label"] = body(b)["label"] = sample_row(b)["label"] = label
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-public-institution-context" in e for e in errors), errors)

    def test_semantic_hospital_kind_does_not_collapse_to_provider_kind(self):
        def change(b):
            d = next(d for d in b["research"]["health"]["institution_dispositions"] if d["institution_key"] == "vic_rch")
            d["institution_kind"] = "health_service_provider"
        errors = self.semantic_errors(change)
        self.assertTrue(any("institution-jurisdiction-sector-kind" in e for e in errors), errors)

    def test_semantic_sample_cannot_link_to_a_different_operator_context(self):
        errors = self.semantic_errors(lambda b: sample_row(b).update(context_ids=[new_rows(b, "bodies")[1]["id"]]))
        self.assertTrue(any("disposition-projection-mismatch" in e for e in errors), errors)

    def test_semantic_inherited_department_context_cannot_replace_new_provider(self):
        errors = self.semantic_errors(lambda b: position(b).update(body_id="gpb-0001"))
        self.assertTrue(any("position-projection-mismatch" in e for e in errors), errors)

    def test_school_pool_is_aggregate_not_counted_seats(self):
        p = pool_position(self.bundle)
        self.assertEqual(p["record_kind"], "position_pool")
        self.assertEqual(p["position_form"], "aggregate")
        self.assertEqual(p["role_type_ids"], ["school_deputy"])
        self.assertIsNone(p["capacity"])
        self.assertTrue(p["pool_boundary"])
        self.assertIsNone(p["valid_from"])
        self.assertEqual(p["current_status"], "not_assessed")

    def test_semantic_assistant_and_associate_are_not_stripped_into_deputies(self):
        for label in ("Assistant Principal roles", "Associate Principal roles", "Deputy Associate Principal roles"):
            with self.subTest(label=label):
                def change(b):
                    s, p = pool_seed(b), pool_position(b)
                    s["title"] = label
                    p.update(validator.expected_position(s, p["body_id"]))
                errors = self.semantic_errors(change)
                self.assertTrue(any("school-deputy-category-not-exact" in e for e in errors), errors)

    def test_semantic_deputy_pool_cannot_become_permanent_seat(self):
        def change(b):
            s, p = pool_seed(b), pool_position(b)
            s.update(cardinality_kind="singleton", position_form="organisational_job", pool_boundary=None)
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_deputy_capacity_is_never_inferred(self):
        errors = self.semantic_errors(lambda b: pool_position(b).update(capacity=2))
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)

    def test_semantic_deputy_boundary_is_required(self):
        errors = self.semantic_errors(lambda b: pool_position(b).update(pool_boundary=None))
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)

    def test_semantic_hospital_head_form_is_not_promoted_to_office(self):
        def change(b):
            s, p = seed(b), position(b)
            s["position_form"] = "office"
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_emergency_head_form_and_family_are_scoped(self):
        def change(b):
            s = b["research"]["emergency"]["position_seeds"][0]
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s["position_form"] = "organisational_job"
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_school_budget_cannot_hide_missing_deputy(self):
        def change(b):
            d = next(d for d in b["research"]["schools"]["institution_dispositions"] if d["status"] == "partial_sample")
            d.update(role_budget=["school_head"], status="full_sample")
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-role-budget" in e for e in errors), errors)

    def test_semantic_school_pool_cannot_be_added_to_health_budget(self):
        errors = self.semantic_errors(lambda b: disposition(b)["role_budget"].append("school_deputy_pool"))
        self.assertTrue(any("frozen-role-budget" in e for e in errors), errors)

    def test_semantic_foreign_family_for_public_institution_is_rejected(self):
        errors = self.semantic_errors(lambda b: seed(b).update(family_key="defence_security"))
        self.assertTrue(any("seed-institution" in e or "template-family-mismatch" in e for e in errors), errors)

    def test_coverage_helper_retains_existing_reference_order(self):
        parent = read_json(PARENT / "catalog.json")
        cell = next(c for c in parent["coverage"] if c["jurisdiction_id"] == "NSW" and c["domain"] == "service_delivery")
        cell["record_ids"] = ["existing-record-sentinel"]
        cell["source_ids"] = ["existing-source-sentinel"]
        result = validator.expected_coverage(parent, new_rows(self.bundle, "positions"), all_dispositions(self.bundle))
        got = next(c for c in result if c["jurisdiction_id"] == "NSW" and c["domain"] == "service_delivery")
        self.assertEqual(got["record_ids"][0], "existing-record-sentinel")
        self.assertEqual(got["source_ids"][0], "existing-source-sentinel")
        self.assertEqual(cell["record_ids"], ["existing-record-sentinel"])

    def test_coverage_helper_does_not_promote_fully_deferred_scope_evidence(self):
        parent = read_json(PARENT / "catalog.json")
        dispositions = copy.deepcopy(all_dispositions(self.bundle))
        extra = copy.deepcopy(dispositions[0])
        extra.update(seed_keys=[], status="deferred", scope_source_ids=["deferred-proof-sentinel"])
        positions = new_rows(self.bundle, "positions")
        self.assertEqual(validator.expected_coverage(parent, positions, dispositions),
                         validator.expected_coverage(parent, positions, dispositions + [extra]))

    def test_semantic_health_head_does_not_extend_public_administration(self):
        def change(b):
            cell = coverage(b, domain="public_administration")
            cell["record_ids"].append(position(b)["id"])
            cell["status"] = "sampled"
        errors = self.semantic_errors(change)
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_semantic_scope_proof_cannot_drop_out_of_touched_coverage(self):
        errors = self.semantic_errors(lambda b: coverage(b).update(source_ids=[]))
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_semantic_jurisdiction_and_matrix_cannot_expand(self):
        def change(b):
            j = copy.deepcopy(b["catalog"]["jurisdictions"][-1])
            j["id"] = "NSW-HOSPITAL-SITE"
            b["catalog"]["jurisdictions"].append(j)
        errors = self.semantic_errors(change)
        self.assertTrue(any("metadata-or-taxonomy-changed:jurisdictions" in e for e in errors), errors)

    def test_strict_research_sample_and_manifest_objects(self):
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
        for key in ("research", "frontline_sample", "manifest"):
            inspect(schema["properties"][key])

    def test_malformed_input_returns_error_list(self):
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


for name, mutate in MUTATIONS.items():
    setattr(BatchThirteenTests, f"test_reject_{name}", mutation_test(name, mutate))


if __name__ == "__main__":
    unittest.main(verbosity=2)
