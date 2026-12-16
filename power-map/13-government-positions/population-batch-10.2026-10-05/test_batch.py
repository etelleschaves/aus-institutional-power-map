"""Adversarial shared service-head sampling and inherited-lineage checks."""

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


def seed(bundle):
    return bundle["research"]["east"]["position_seeds"][0]


def position(bundle):
    return bundle["catalog"]["positions"][len(read_json(PARENT / "catalog.json")["positions"])]


def body(bundle):
    return bundle["catalog"]["bodies"][len(read_json(PARENT / "catalog.json")["bodies"])]


def disposition(bundle):
    return bundle["research"]["east"]["institution_dispositions"][0]


def sample_row(bundle):
    return bundle["service_sample"]["rows"][0]


def deferred_row(bundle):
    row = next((r for r in bundle["service_sample"]["rows"] if r["disposition"] == "deferred"), None)
    if row is None:
        row = bundle["service_sample"]["rows"][0]
        row.update(disposition="deferred", context_ids=[], position_ids=[])
    return row


def coverage(bundle, jurisdiction="NSW", domain="public_administration"):
    return next(r for r in bundle["catalog"]["coverage"]
                if r["jurisdiction_id"] == jurisdiction and r["domain"] == domain)


def change_source(bundle, **changes):
    sid = seed(bundle)["source_ids"][0]
    for rows in (bundle["catalog"]["sources"], bundle["research"]["east"]["sources"]):
        next(r for r in rows if r["id"] == sid).update(changes)


def coordinated_title_change(bundle):
    seed(bundle)["title"] = position(bundle)["title"] = "Invented service head"


def stable_id_swap(bundle):
    start = len(read_json(PARENT / "catalog.json")["positions"])
    left, right = bundle["catalog"]["positions"][start:start + 2]
    old_left, old_right = left["id"], right["id"]
    left["id"], right["id"] = old_right, old_left
    for row in bundle["service_sample"]["rows"] + bundle["catalog"]["coverage"]:
        field = "position_ids" if "position_ids" in row else "record_ids"
        row[field] = [old_right if v == old_left else old_left if v == old_right else v for v in row[field]]
    bundle["manifest"]["added_position_ids"][:2] = [old_right, old_left]


def doc_seals_for(candidate):
    """For semantic tests only: independently exercise checks behind the seals."""
    stack = ExitStack()
    stack.enter_context(patch.object(validator, "RESEARCH_DIGESTS", {
        k: canonical_digest(v) for k, v in candidate["research"].items()}))
    stack.enter_context(patch.object(validator, "MANIFEST_DIGEST", canonical_digest(candidate["manifest"])))
    stack.enter_context(patch.object(validator, "SAMPLE_DIGEST", canonical_digest(candidate["service_sample"])))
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
    "research_unknown_group": lambda b: b["research"].update(other=b["research"]["east"]),
    "research_observations_added": lambda b: b["research"]["east"].update(parent_observations=[]),
    "research_document_receipt_added": lambda b: b["research"]["east"].update(document_inspections=[]),
    "research_source_removed": lambda b: b["research"]["east"]["sources"].pop(),
    "source_url_forged_in_both": lambda b: change_source(b, url="https://example.com/invented"),
    "source_pdf_in_both": lambda b: change_source(b, access_state="pdf_read"),
    "source_discovery_as_evidence": lambda b: change_source(b, access_state="discovery_only"),
    "source_unavailable_as_evidence": lambda b: change_source(b, access_state="unavailable"),
    "source_currentness_expanded": lambda b: change_source(b, scope="All current legal powers verified"),
    "source_future_access": lambda b: change_source(b, accessed_on="2027-01-01"),
    "source_holder_added": lambda b: change_source(b, holder="Not allowed"),
    "seed_missing": lambda b: b["research"]["east"]["position_seeds"].pop(),
    "seed_holder_added": lambda b: seed(b).update(holder="Not allowed"),
    "seed_pool_invented": lambda b: seed(b).update(cardinality_kind="pool"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="judicial"),
    "seed_wrong_template": lambda b: seed(b).update(role_type_ids=["chief_judge"]),
    "seed_inherited_chief_justice": lambda b: seed(b).update(role_type_ids=["chief_justice"]),
    "seed_two_templates": lambda b: seed(b).update(role_type_ids=["department_secretary", "agency_head"]),
    "seed_missing_evidence": lambda b: seed(b).update(source_ids=[]),
    "seed_foreign_evidence": lambda b: seed(b).update(source_ids=["not-a-source"]),
    "seed_foreign_jurisdiction": lambda b: seed(b).update(jurisdiction="AU"),
    "seed_wrong_body": lambda b: seed(b).update(body="Merged institution"),
    "coordinated_seed_position_title": coordinated_title_change,
    "disposition_unknown_field": lambda b: disposition(b).update(approved=True),
    "disposition_parent_observation_added": lambda b: disposition(b).update(parent_position_ids=[]),
    "disposition_missing_category": lambda b: disposition(b).pop("category"),
    "disposition_missing_gaps": lambda b: disposition(b).update(gaps=[]),
    "disposition_false_complete": lambda b: disposition(b).update(status="complete"),
    "disposition_double_assign_seed": lambda b: b["research"]["east"]["institution_dispositions"][1]["seed_keys"].append(seed(b)["key"]),
    "sample_unknown_field": lambda b: b["service_sample"].update(approved=True),
    "sample_unknown_row_field": lambda b: sample_row(b).update(holder="Not allowed"),
    "sample_parent_position_ids_added": lambda b: sample_row(b).update(parent_position_ids=[]),
    "sample_false_percentage": lambda b: b["service_sample"].update(national_completion_percentage=100),
    "sample_false_completion": lambda b: b["service_sample"].update(jurisdiction_completeness="complete"),
    "sample_missing_category": lambda b: b["service_sample"]["rows"].pop(),
    "sample_wrong_category": lambda b: sample_row(b).update(category="supreme_court"),
    "sample_wrong_jurisdiction": lambda b: sample_row(b).update(jurisdiction_id="NT"),
    "sample_legal_identity_claim": lambda b: sample_row(b).update(link_basis="Canonical legal identity verified"),
    "sample_deferred_context_minted": lambda b: deferred_row(b)["context_ids"].append("gpb-0001"),
    "sample_deferred_position_minted": lambda b: deferred_row(b)["position_ids"].append("gpo-0001"),
    "sample_deferred_claimed_absent": lambda b: deferred_row(b).update(disposition="absent"),
    "new_position_unknown_field": lambda b: position(b).update(holder="Not allowed"),
    "new_position_title_unprojected": lambda b: position(b).update(title="Invented office"),
    "new_position_wrong_context": lambda b: position(b).update(body_id="gpb-0001"),
    "new_position_wrong_level": lambda b: position(b).update(government_level="commonwealth"),
    "new_position_wrong_facet": lambda b: position(b).update(function_facets=["service_delivery"]),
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


class BatchTenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle()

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
        self.assertEqual(result["service_category_rows"], 32)
        self.assertGreaterEqual(result["deferred_category_rows"], 0)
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

    def test_exactly_eight_administration_cells_extend_without_completeness_claim(self):
        old = read_json(PARENT / "catalog.json")["coverage"]
        new = self.bundle["catalog"]["coverage"]
        changed = [(a["jurisdiction_id"], a["domain"]) for a, b in zip(old, new) if a != b]
        self.assertEqual(set(changed), {(j, "public_administration") for j in validator.JURISDICTIONS})
        self.assertEqual(len(changed), 8)
        self.assertEqual(Counter(c["status"] for c in old), Counter(c["status"] for c in new))
        for cell in new:
            self.assertIsNone(cell["denominator"])
            self.assertIsNone(cell["completion_percentage"])

    def test_actual_parent9_receives_actual_frozen_bundle(self):
        actual = parent_validator.load_bundle()
        with patch.object(parent_validator, "validate_bundle", wraps=parent_validator.validate_bundle) as call:
            self.assertEqual(validate_bundle(self.bundle), [])
        call.assert_called_once_with(actual)
        self.assertNotEqual(len(actual["catalog"]["positions"]), len(self.bundle["catalog"]["positions"]))

    def test_bad_parent9_blocks_legacy_bridge(self):
        bad = parent_validator.load_bundle()
        bad["research"]["east"]["position_seeds"][0]["title"] = "Invented parent"
        with patch.object(parent_validator, "load_bundle", return_value=bad):
            with patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
                errors = validate_bundle(self.bundle)
        self.assertTrue(any(e.startswith("parent9-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_bad_parent8_blocks_descendant_bridges(self):
        parent8 = parent_validator.parent_validator
        bad = parent8.load_bundle()
        bad["research"]["territories"]["position_seeds"][0]["title"] = "Invented grandparent"
        with patch.object(parent8, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran")))
                       for v in (validator, parent_validator)]
            errors = validate_bundle(self.bundle)
        self.assertTrue(any("parent8-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_bad_parent6_pdf_receipt_blocks_all_descendant_bridges(self):
        parent8 = parent_validator.parent_validator
        parent7 = parent8.parent_validator
        parent6 = parent7.parent_validator
        bad = parent6.load_bundle()
        bad["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent6, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran")))
                       for v in (validator, parent_validator, parent8, parent7)]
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

    def test_all_twelve_parent_hashes_checked(self):
        original = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 12)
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
        body(bad)["source_ids"].append(bad["research"]["territories"]["sources"][0]["id"])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("body-projection-mismatch" in e for e in errors), errors)

    def test_semantic_duplicate_department_context_is_not_a_second_head(self):
        bad = copy.deepcopy(self.bundle)
        left, right = bad["research"]["east"]["position_seeds"][:2]
        left["body"] = right["body"]
        for d in bad["research"]["east"]["institution_dispositions"]:
            if left["key"] in d["seed_keys"]:
                d["label"] = right["body"]
        body(bad)["label"] = right["body"]
        for row in bad["service_sample"]["rows"]:
            if position(bad)["id"] in row["position_ids"]:
                row["label"] = right["body"]
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("shared-department-context-duplicated" in e for e in errors), errors)

    def test_semantic_stable_ids_beyond_documentary_seals(self):
        bad = copy.deepcopy(self.bundle)
        stable_id_swap(bad)
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("position-id-map-drift" in e for e in errors), errors)

    def test_semantic_stable_sample_row_ids_beyond_documentary_seals(self):
        bad = copy.deepcopy(self.bundle)
        sample_row(bad)["row_id"] = "svc-9999"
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
        disposition(bad)["source_ids"].append(bad["research"]["territories"]["sources"][0]["id"])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("foreign-source" in e for e in errors), errors)

    def test_semantic_budget_rejects_two_heads_in_one_sector(self):
        bad = copy.deepcopy(self.bundle)
        keys = [s["key"] for s in bad["research"]["east"]["position_seeds"]]
        disposition(bad)["seed_keys"] = keys[:2]
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("bounded-sampling-disposition" in e or "maxItems" in e for e in errors), errors)

    def test_all_thirty_two_selections_have_explicit_dispositions(self):
        rows = self.bundle["service_sample"]["rows"]
        self.assertEqual(Counter(r["institution_key"] for r in rows), Counter(validator.SELECTED))
        for row in rows:
            with self.subTest(key=row["institution_key"]):
                self.assertTrue(row["gaps"])
                self.assertIsNone(row["canonical_entity_id"])
                if row["disposition"] == "deferred":
                    self.assertEqual(row["context_ids"], [])
                    self.assertEqual(row["position_ids"], [])

    def test_shared_heads_are_linked_without_duplicate_records(self):
        rows = self.bundle["service_sample"]["rows"]
        links = Counter(pid for row in rows for pid in row["position_ids"])
        shared = [pid for pid, count in links.items() if count > 1]
        self.assertTrue(shared, "Expected documented cross-sector sharing in this batch")
        for pid in shared:
            with self.subTest(position=pid):
                linked = [r for r in rows if pid in r["position_ids"]]
                self.assertEqual(sum(p["id"] == pid for p in self.bundle["catalog"]["positions"]), 1)
                self.assertEqual(len({tuple(r["context_ids"]) for r in linked}), 1)
                self.assertEqual(len({r["jurisdiction_id"] for r in linked}), 1)
                jur = linked[0]["jurisdiction_id"]
                self.assertEqual(coverage(self.bundle, jur)["record_ids"].count(pid), 1)

    def test_service_delivery_cells_are_not_populated_by_sector_topic(self):
        parent = read_json(PARENT / "catalog.json")
        old = [c for c in parent["coverage"] if c["domain"] == "service_delivery"]
        new = [c for c in self.bundle["catalog"]["coverage"] if c["domain"] == "service_delivery"]
        self.assertEqual(old, new)
        self.assertEqual(len(old), 18)
        self.assertTrue(all(p["function_facets"] == ["administration"]
                            for p in self.bundle["catalog"]["positions"][len(parent["positions"]):]))

    def test_semantic_duplicate_shared_head_in_coverage_rejected(self):
        bad = copy.deepcopy(self.bundle)
        links = Counter(pid for row in bad["service_sample"]["rows"] for pid in row["position_ids"])
        pid = next(pid for pid, count in links.items() if count > 1)
        record = next(p for p in bad["catalog"]["positions"] if p["id"] == pid)
        coverage(bad, record["jurisdiction_id"])["record_ids"].append(pid)
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("coverage" in e for e in errors), errors)

    def test_semantic_missing_one_shared_sector_link_rejected(self):
        bad = copy.deepcopy(self.bundle)
        links = Counter(pid for row in bad["service_sample"]["rows"] for pid in row["position_ids"])
        pid = next(pid for pid, count in links.items() if count > 1)
        row = next(r for r in bad["service_sample"]["rows"] if pid in r["position_ids"])
        row["position_ids"] = []
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("disposition-projection-mismatch" in e for e in errors), errors)

    def test_semantic_every_unique_seed_must_have_a_sector(self):
        bad = copy.deepcopy(self.bundle)
        key = seed(bad)["key"]
        for d in bad["research"]["east"]["institution_dispositions"]:
            if key in d["seed_keys"]:
                d.update(seed_keys=[], status="deferred")
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("research:seed-accounting" in e for e in errors), errors)

    def test_semantic_missing_one_shared_sector_seed_cannot_hide_as_deferral(self):
        bad = copy.deepcopy(self.bundle)
        research = bad["research"]["territories"]
        counts = Counter(key for d in research["institution_dispositions"] for key in d["seed_keys"])
        key = next(key for key, count in counts.items() if count > 1)
        d = next(d for d in research["institution_dispositions"] if key in d["seed_keys"])
        d.update(seed_keys=[], status="deferred")
        row = next(r for r in bad["service_sample"]["rows"] if r["institution_key"] == d["institution_key"])
        row.update(disposition="deferred", context_ids=[], position_ids=[])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("deferred-context-minted" in e or "sampled-context-map" in e for e in errors), errors)

    def test_semantic_service_topic_cannot_reclassify_coverage(self):
        bad = copy.deepcopy(self.bundle)
        cell = coverage(bad, "NSW", "service_delivery")
        cell["status"] = "sampled"
        cell["record_ids"].append(position(bad)["id"])
        with doc_seals_for(bad):
            errors = validate_bundle(bad)
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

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
        for key in ("research", "service_sample", "manifest"):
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
    setattr(BatchTenTests, f"test_reject_{name}", mutation_test(name, mutate))


if __name__ == "__main__":
    unittest.main(verbosity=2)
