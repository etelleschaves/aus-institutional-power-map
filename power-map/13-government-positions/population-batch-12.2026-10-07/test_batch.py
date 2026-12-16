"""Adversarial rural scopes, governance models, local-authority pools and lineage checks."""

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


def new_rows(bundle, table):
    return bundle["catalog"][table][len(read_json(PARENT / "catalog.json")[table]):]


def position(bundle):
    return new_rows(bundle, "positions")[0]


def body(bundle):
    return new_rows(bundle, "bodies")[0]


def scope(bundle):
    return new_rows(bundle, "jurisdictions")[0]


def pool(bundle):
    return next(p for p in new_rows(bundle, "positions") if p["record_kind"] == "position_pool")


def disposition(bundle):
    return bundle["research"]["east"]["institution_dispositions"][0]


def authority_disposition(bundle):
    return next(d for d in bundle["research"]["territories"]["institution_dispositions"] if d["institution_key"] == "nt_milikapiti")


def sample_row(bundle):
    return bundle["rural_sample"]["rows"][0]


def authority_row(bundle):
    return next(r for r in bundle["rural_sample"]["rows"] if r["institution_key"] == "nt_milikapiti")


def coverage(bundle, jurisdiction="NSW-BOURKE", domain="local_government"):
    return next(c for c in bundle["catalog"]["coverage"] if c["jurisdiction_id"] == jurisdiction and c["domain"] == domain)


def change_source(bundle, sid=None, **changes):
    sid = sid or seed(bundle)["source_ids"][0]
    for rows in [bundle["catalog"]["sources"]] + [r["sources"] for r in bundle["research"].values()]:
        for source in rows:
            if source["id"] == sid:
                source.update(changes)


def stable_id_swap(bundle):
    left, right = new_rows(bundle, "positions")[:2]
    old_left, old_right = left["id"], right["id"]
    left["id"], right["id"] = old_right, old_left
    for row in bundle["rural_sample"]["rows"] + bundle["catalog"]["coverage"]:
        field = "position_ids" if "position_ids" in row else "record_ids"
        row[field] = [old_right if v == old_left else old_left if v == old_right else v for v in row[field]]
    bundle["manifest"]["added_position_ids"][:2] = [old_right, old_left]


def doc_seals_for(candidate):
    """Independently exercise semantic checks behind the documentary seals."""
    stack = ExitStack()
    stack.enter_context(patch.object(validator, "RESEARCH_DIGESTS", {
        k: canonical_digest(v) for k, v in candidate["research"].items()}))
    stack.enter_context(patch.object(validator, "MANIFEST_DIGEST", canonical_digest(candidate["manifest"])))
    stack.enter_context(patch.object(validator, "SAMPLE_DIGEST", canonical_digest(candidate["rural_sample"])))
    return stack


MUTATIONS = {
    "parent_position_edited": lambda b: b["catalog"]["positions"][0].update(title="Changed"),
    "parent_position_removed": lambda b: b["catalog"]["positions"].pop(0),
    "parent_positions_reordered": lambda b: b["catalog"]["positions"].reverse(),
    "parent_body_edited": lambda b: b["catalog"]["bodies"][0].update(label="Changed"),
    "parent_source_edited": lambda b: b["catalog"]["sources"][0].update(limits="Verified current"),
    "parent_jurisdiction_edited": lambda b: b["catalog"]["jurisdictions"][0].update(label="Changed"),
    "parent_coverage_edited": lambda b: b["catalog"]["coverage"][0].update(next_action="Complete"),
    "parent_albury_rewritten": lambda b: next(p for p in b["catalog"]["positions"] if p["key"] == "albury-general-manager").update(position_form="organisational_job"),
    "parent_taxonomy_edited": lambda b: b["catalog"]["role_types"][0].update(label="Changed"),
    "parent_metadata_scope_edited": lambda b: b["catalog"]["scope"].update(description="National census"),
    "snapshot_backdated": lambda b: b["catalog"].update(created_on="2026-10-05"),
    "snapshot_advanced_too_far": lambda b: b["catalog"].update(created_on="2026-10-08"),
    "parent_pdf_relabelled": lambda b: next(s for s in b["catalog"]["sources"] if s["access_state"] == "pdf_read").update(access_state="html_read"),
    "historical_universe_missing": lambda b: b["universe"]["rows"].pop(),
    "historical_jurisdiction_link_added": lambda b: b["sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_integrity_changed": lambda b: b["integrity_sample"]["rows"][0].update(disposition="deferred"),
    "historical_court_changed": lambda b: b["court_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_specialist_changed": lambda b: b["specialist_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_service_changed": lambda b: b["service_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
    "historical_local_changed": lambda b: b["local_sample"]["rows"][0]["position_ids"].append(position(b)["id"]),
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
    "manifest_missing_scope": lambda b: b["manifest"]["added_jurisdiction_ids"].pop(),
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
    "source_discovery_as_role_evidence": lambda b: change_source(b, access_state="discovery_only"),
    "source_unavailable_as_role_evidence": lambda b: change_source(b, access_state="unavailable"),
    "source_currentness_expanded": lambda b: change_source(b, scope="All legal powers verified"),
    "source_future_access": lambda b: change_source(b, accessed_on="2027-01-01"),
    "source_holder_added": lambda b: change_source(b, holder="Not allowed"),
    "seed_missing": lambda b: b["research"]["east"]["position_seeds"].pop(),
    "seed_holder_added": lambda b: seed(b).update(holder="Not allowed"),
    "seed_wrong_family": lambda b: seed(b).update(family_key="administration"),
    "seed_wrong_template": lambda b: seed(b).update(role_type_ids=["department_secretary"]),
    "seed_deputy_invented": lambda b: seed(b).update(role_type_ids=["deputy_mayor"]),
    "seed_two_templates": lambda b: seed(b).update(role_type_ids=["mayor", "councillor"]),
    "seed_missing_evidence": lambda b: seed(b).update(source_ids=[]),
    "seed_foreign_evidence": lambda b: seed(b).update(source_ids=["not-a-source"]),
    "seed_parent_scope_instead_of_local": lambda b: seed(b).update(jurisdiction="NSW"),
    "seed_act_council_invented": lambda b: seed(b).update(jurisdiction="ACT-CANBERRA"),
    "seed_wrong_body": lambda b: seed(b).update(body="Merged council"),
    "seed_capacity_added": lambda b: seed(b).update(capacity=10),
    "seed_role_kind_missing": lambda b: seed(b).pop("role_kind"),
    "disposition_unknown_field": lambda b: disposition(b).update(approved=True),
    "disposition_parent_observation_added": lambda b: disposition(b).update(parent_position_ids=[]),
    "disposition_missing_scope": lambda b: disposition(b).pop("scope_id"),
    "disposition_missing_gaps": lambda b: disposition(b).update(gaps=[]),
    "disposition_false_complete": lambda b: disposition(b).update(status="complete"),
    "disposition_double_assign_seed": lambda b: b["research"]["east"]["institution_dispositions"][1]["seed_keys"].append(seed(b)["key"]),
    "sample_unknown_field": lambda b: b["rural_sample"].update(approved=True),
    "sample_unknown_row_field": lambda b: sample_row(b).update(holder="Not allowed"),
    "sample_parent_position_ids_added": lambda b: sample_row(b).update(parent_position_ids=[]),
    "sample_false_percentage": lambda b: b["rural_sample"].update(national_completion_percentage=100),
    "sample_false_completion": lambda b: b["rural_sample"].update(jurisdiction_completeness="complete"),
    "sample_missing_council": lambda b: b["rural_sample"]["rows"].pop(),
    "sample_wrong_kind": lambda b: sample_row(b).update(selection_kind="nationally_representative"),
    "sample_old_class_added": lambda b: sample_row(b).update(selection_class="capital_city"),
    "sample_owner_missing": lambda b: sample_row(b).pop("scope_owner_key"),
    "sample_budget_missing": lambda b: sample_row(b).pop("role_budget"),
    "disposition_budget_expanded": lambda b: disposition(b)["role_budget"].append("administrator_pool"),
    "sample_wrong_parent": lambda b: sample_row(b).update(parent_jurisdiction_id="NT"),
    "sample_legal_identity_claim": lambda b: sample_row(b).update(link_basis="Canonical legal identity verified"),
    "sample_authority_extra_context_minted": lambda b: authority_row(b)["context_ids"].append(body(b)["id"]),
    "sample_authority_council_position_linked": lambda b: authority_row(b)["position_ids"].append(position(b)["id"]),
    "sample_authority_claimed_absent": lambda b: authority_row(b).update(disposition="absent"),
    "new_position_unknown_field": lambda b: position(b).update(holder="Not allowed"),
    "new_position_title_unprojected": lambda b: position(b).update(title="Invented office"),
    "new_position_wrong_context": lambda b: position(b).update(body_id="gpb-0001"),
    "new_position_wrong_level": lambda b: position(b).update(government_level="state"),
    "new_position_wrong_facet": lambda b: position(b).update(function_facets=["administration"]),
    "new_position_from_inferred": lambda b: position(b).update(valid_from="2026-10-07"),
    "new_position_to_inferred": lambda b: position(b).update(valid_to="2027-10-07"),
    "new_position_capacity_inferred": lambda b: position(b).update(capacity=1),
    "new_position_current": lambda b: position(b).update(current_status="current"),
    "new_position_filled": lambda b: position(b).update(vacancy_status="filled"),
    "new_position_approved": lambda b: position(b).update(review_status="approved"),
    "new_position_locator_changed": lambda b: position(b)["evidence"][0].update(locator="Entire internet"),
    "new_position_scope_expanded": lambda b: position(b)["evidence"][0].update(claim_scope="legal_powers"),
    "new_position_limits_removed": lambda b: position(b).update(limitations="All verified"),
    "coordinated_stable_id_swap": stable_id_swap,
    "new_pool_capacity_inferred": lambda b: pool(b).update(capacity=12),
    "new_pool_boundary_removed": lambda b: pool(b).update(pool_boundary=None),
    "new_pool_recast_as_seat": lambda b: pool(b).update(record_kind="identifiable_position", position_form="office", pool_boundary=None),
    "new_context_verified": lambda b: body(b).update(identity_status="verified"),
    "new_context_canonical_id": lambda b: body(b).update(canonical_entity_id="ent-invented"),
    "new_context_kind_changed": lambda b: body(b).update(context_kind="arrangement"),
    "new_context_label_changed": lambda b: body(b).update(label="Invented autonomous institution"),
    "new_scope_parent_changed": lambda b: scope(b).update(parent_id="AU"),
    "new_scope_level_changed": lambda b: scope(b).update(level="state"),
    "new_scope_notes_invent_legal_status": lambda b: scope(b).update(notes="Gazetted boundary verified"),
    "new_scope_authority_relation_invented": lambda b: scope(b).update(parent_relation="subject_to_authority"),
    "new_scope_evidence_removed": lambda b: scope(b).update(source_ids=[]),
    "coverage_false_completion": lambda b: coverage(b).update(completion_percentage=100),
    "coverage_false_denominator": lambda b: coverage(b).update(denominator=3),
    "coverage_missing_record": lambda b: coverage(b)["record_ids"].pop(),
    "coverage_cell_missing": lambda b: b["catalog"]["coverage"].pop(),
    "coverage_next_action_rewritten": lambda b: coverage(b).update(next_action="No gaps remain"),
    "coverage_unrelated_domain": lambda b: coverage(b, domain="public_administration").update(status="sampled"),
}


class BatchTwelveTests(unittest.TestCase):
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
        self.assertEqual(result["rural_selection_rows"], 10)
        self.assertEqual(result["new_local_scopes"], 8)
        self.assertEqual(result["local_authority_rows"], 2)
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

    def test_only_five_append_arrays_change(self):
        old = read_json(PARENT / "catalog.json")
        new = self.bundle["catalog"]
        self.assertEqual(new["created_on"], "2026-10-07")
        self.assertEqual(old["created_on"], "2026-10-07")
        for key in old:
            if key in {"positions", "bodies", "sources", "jurisdictions", "coverage"}:
                self.assertEqual(new[key][:len(old[key])], old[key])
            else:
                self.assertEqual(new[key], old[key])

    def test_eight_scopes_expand_96_cells_and_preserve_384_inherited_cells(self):
        old = read_json(PARENT / "catalog.json")
        new = self.bundle["catalog"]
        self.assertEqual(len(old["coverage"]), 384)
        self.assertEqual(len(new["coverage"]), 480)
        self.assertEqual(new["coverage"][:384], old["coverage"])
        scopes = new["jurisdictions"][len(old["jurisdictions"]):]
        self.assertEqual(len(scopes), 8)
        self.assertTrue(all(s["level"] == "local" and s["parent_relation"] == "scope_containment_not_authority" for s in scopes))
        for local in scopes:
            cells = [c for c in new["coverage"] if c["jurisdiction_id"] == local["id"]]
            self.assertEqual([c["domain"] for c in cells], new["domains"])
            for cell in cells:
                self.assertIsNone(cell["denominator"])
                self.assertIsNone(cell["completion_percentage"])
                if cell["domain"] != "local_government":
                    self.assertEqual((cell["status"], cell["record_ids"], cell["source_ids"]), ("not_surveyed", [], []))

    def test_local_authorities_reuse_geographic_scope_not_institutional_context(self):
        rows = self.bundle["rural_sample"]["rows"]
        councils = {r["institution_key"]: r for r in rows if r["selection_kind"] == "council"}
        authorities = [r for r in rows if r["selection_kind"] == "local_authority"]
        self.assertEqual(len(councils), 8)
        self.assertEqual(len(authorities), 2)
        for authority in authorities:
            owner = councils[authority["scope_owner_key"]]
            self.assertEqual(authority["scope_id"], owner["scope_id"])
            self.assertEqual(authority["role_budget"], ["local_authority_pool"])
            if authority["context_ids"] and owner["context_ids"]:
                self.assertNotEqual(authority["context_ids"], owner["context_ids"])
            local = coverage(self.bundle, authority["scope_id"])
            self.assertTrue(set(authority["position_ids"]).issubset(local["record_ids"]))
        self.assertEqual(len({r["scope_id"] for r in rows}), 8)
        self.assertEqual(len(new_rows(self.bundle, "jurisdictions")), 8)

    def test_pool_rows_are_not_individual_seats_or_holder_counts(self):
        pools = [p for p in new_rows(self.bundle, "positions") if p["record_kind"] == "position_pool"]
        self.assertTrue(pools)
        for p in pools:
            self.assertEqual(p["position_form"], "aggregate")
            self.assertIn(p["role_type_ids"], [["councillor"], ["local_administrator"], ["local_authority_member"]])
            self.assertIsNone(p["capacity"])
            self.assertTrue(p["pool_boundary"])
            self.assertEqual(p["current_status"], "not_assessed")
            self.assertIsNone(p["valid_from"])

    def test_actual_parent11_receives_actual_frozen_bundle(self):
        actual = parent_validator.load_bundle()
        with patch.object(parent_validator, "validate_bundle", wraps=parent_validator.validate_bundle) as call:
            self.assertEqual(validate_bundle(self.bundle), [])
        call.assert_called_once_with(actual)
        self.assertEqual(actual["catalog"]["created_on"], "2026-10-07")

    def test_bad_parent11_blocks_legacy_bridge(self):
        bad = parent_validator.load_bundle()
        bad["research"]["east"]["position_seeds"][0]["title"] = "Invented parent"
        with patch.object(parent_validator, "load_bundle", return_value=bad), patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
            errors = validate_bundle(self.bundle)
        self.assertTrue(any(e.startswith("parent11-validation:") for e in errors), errors)
        bridge.assert_not_called()

    def test_bad_parent10_blocks_descendant_bridges(self):
        parent10 = parent_validator.parent_validator
        bad = parent10.load_bundle()
        bad["research"]["east"]["position_seeds"][0]["title"] = "Invented grandparent"
        with patch.object(parent10, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran"))) for v in (validator, parent_validator)]
            errors = validate_bundle(self.bundle)
        self.assertTrue(any("parent10-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_bad_parent6_pdf_receipt_blocks_all_descendant_bridges(self):
        parent10 = parent_validator.parent_validator
        parent9 = parent10.parent_validator
        parent8 = parent9.parent_validator
        parent7 = parent8.parent_validator
        parent6 = parent7.parent_validator
        bad = parent6.load_bundle()
        bad["research"]["qld"]["document_inspections"][0]["visual_checked"] = False
        with patch.object(parent6, "load_bundle", return_value=bad), ExitStack() as stack:
            bridges = [stack.enter_context(patch.object(v, "legacy_projection", side_effect=AssertionError("Bridge ran"))) for v in (validator, parent_validator, parent10, parent9, parent8, parent7)]
            errors = validate_bundle(self.bundle)
        self.assertTrue(any("parent6-validation:" in e for e in errors), errors)
        for bridge in bridges:
            bridge.assert_not_called()

    def test_schema_failure_precedes_parent_and_projection(self):
        bad = copy.deepcopy(self.bundle)
        position(bad)["capacity"] = 1
        with patch.object(parent_validator, "load_bundle", side_effect=AssertionError("Parent loaded")) as parent, patch.object(validator, "legacy_projection", side_effect=AssertionError("Bridge ran")) as bridge:
            errors = validate_bundle(bad)
        self.assertTrue(any(e.startswith("schema:catalog/positions/") for e in errors), errors)
        parent.assert_not_called()
        bridge.assert_not_called()

    def test_eight_historical_files_byte_identical(self):
        self.assertEqual(len(validator.HISTORICAL_FILES), 8)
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

    def test_all_fourteen_parent_hashes_checked(self):
        original = Path.read_bytes
        self.assertEqual(len(self.bundle["manifest"]["parent_files"]), 14)
        for entry in self.bundle["manifest"]["parent_files"]:
            target = REPO / entry["path"]
            self.assertEqual(hashlib.sha256(original(target)).hexdigest(), entry["sha256"])
            def changed(path):
                data = original(path)
                return data + b"\n" if path == target else data
            with self.subTest(file=entry["path"]), patch.object(Path, "read_bytes", changed):
                self.assertTrue(validate_bundle(self.bundle))

    def test_semantic_position_projection(self):
        errors = self.semantic_errors(lambda b: position(b).update(title="Unprojected label"))
        self.assertTrue(any("position-projection-mismatch" in e for e in errors), errors)

    def test_semantic_body_projection(self):
        errors = self.semantic_errors(lambda b: body(b)["source_ids"].append(b["research"]["territories"]["sources"][0]["id"]))
        self.assertTrue(any("body-projection-mismatch" in e for e in errors), errors)

    def test_semantic_scope_parent_projection(self):
        errors = self.semantic_errors(lambda b: scope(b).update(parent_id="VIC"))
        self.assertTrue(any("scope-projection-mismatch" in e for e in errors), errors)

    def test_semantic_scope_identity_projection(self):
        errors = self.semantic_errors(lambda b: scope(b).update(id="NSW-INVENTED"))
        self.assertTrue(any("scope-projection-mismatch" in e for e in errors), errors)

    def test_semantic_scope_unread_evidence(self):
        errors = self.semantic_errors(lambda b: change_source(b, sid=disposition(b)["scope_source_ids"][0], access_state="discovery_only"))
        self.assertTrue(any("scope-source-not-read-html" in e for e in errors), errors)

    def test_semantic_role_unread_evidence(self):
        errors = self.semantic_errors(lambda b: change_source(b, access_state="unavailable"))
        self.assertTrue(any("role-source-not-read-html" in e for e in errors), errors)

    def test_semantic_stable_position_ids(self):
        errors = self.semantic_errors(stable_id_swap)
        self.assertTrue(any("position-id-map-drift" in e for e in errors), errors)

    def test_semantic_stable_sample_row_ids(self):
        errors = self.semantic_errors(lambda b: sample_row(b).update(row_id="rgs-9999"))
        self.assertTrue(any("stable-row-identity-or-order" in e for e in errors), errors)

    def test_semantic_cross_council_seed_assignment(self):
        def change(b):
            b["research"]["east"]["institution_dispositions"][1]["seed_keys"][0] = seed(b)["key"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("seed-accounting" in e or "seed-institution" in e for e in errors), errors)

    def test_semantic_duplicate_role_kind(self):
        def change(b):
            rows = b["research"]["east"]["position_seeds"]
            rows[1]["role_kind"] = rows[0]["role_kind"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("duplicate-role-kind" in e for e in errors), errors)

    def test_semantic_councillor_pool_cannot_become_singleton(self):
        def change(b):
            s = next(s for s in b["research"]["east"]["position_seeds"] if s["role_kind"] == "councillor_pool")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s.update(cardinality_kind="singleton", position_form="office", pool_boundary=None)
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_administrative_head_form(self):
        def change(b):
            s = next(s for s in b["research"]["east"]["position_seeds"] if s["role_kind"] == "administrative_head")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s["position_form"] = "office"
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_governance_head_template(self):
        def change(b):
            s = seed(b)
            s["role_type_ids"] = ["local_ceo"]
            p = position(b)
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_four_roles_exceed_council_budget(self):
        errors = self.semantic_errors(lambda b: disposition(b)["seed_keys"].append(b["research"]["east"]["position_seeds"][3]["key"]))
        self.assertTrue(any("maxItems" in e for e in errors), errors)

    def test_semantic_full_sample_requires_three_role_kinds(self):
        def change(b):
            disposition(b)["seed_keys"].pop()
        errors = self.semantic_errors(change)
        self.assertTrue(any("bounded-sampling-disposition" in e for e in errors), errors)

    def test_semantic_authority_cannot_collapse_into_council_context(self):
        def change(b):
            owner = next(r for r in b["rural_sample"]["rows"] if r["institution_key"] == authority_row(b)["scope_owner_key"])
            authority_row(b)["context_ids"] = owner["context_ids"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("disposition-projection-mismatch" in e for e in errors), errors)

    def test_semantic_authority_cannot_reuse_council_seed(self):
        def change(b):
            authority_disposition(b)["seed_keys"] = [b["research"]["territories"]["position_seeds"][0]["key"]]
        errors = self.semantic_errors(change)
        self.assertTrue(any("seed-institution" in e or "seed-accounting" in e for e in errors), errors)

    def test_semantic_authority_cannot_become_council_scope_owner(self):
        errors = self.semantic_errors(lambda b: authority_disposition(b).update(selection_kind="council", scope_owner_key="nt_central_desert"))
        self.assertTrue(any("institution-scope-parent-selection" in e for e in errors), errors)

    def test_semantic_authority_scope_membership_must_be_read(self):
        errors = self.semantic_errors(lambda b: change_source(b, sid=authority_disposition(b)["scope_source_ids"][0], access_state="unavailable"))
        self.assertTrue(any("scope-source-not-read-html" in e for e in errors), errors)

    def test_semantic_authority_budget_cannot_gain_a_council_head(self):
        errors = self.semantic_errors(lambda b: authority_disposition(b)["role_budget"].append("governance_head"))
        self.assertTrue(any("frozen-role-budget" in e for e in errors), errors)

    def test_semantic_coober_pedy_does_not_infer_elected_councillor_pool(self):
        def change(b):
            d = next(d for d in b["research"]["south"]["institution_dispositions"] if d["institution_key"] == "sa_coober_pedy")
            d["role_budget"] = ["governance_head", "councillor_pool", "administrative_head"]
        errors = self.semantic_errors(change)
        self.assertTrue(any("frozen-role-budget" in e for e in errors), errors)

    def test_semantic_administrator_pool_is_not_a_single_administrator(self):
        def change(b):
            s = next(s for s in b["research"]["south"]["position_seeds"] if s["role_kind"] == "administrator_pool")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s.update(cardinality_kind="singleton", position_form="office", pool_boundary=None)
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_coober_pedy_roles_cannot_be_recast_as_elected_governance(self):
        def change(b):
            s = next(s for s in b["research"]["south"]["position_seeds"] if s["role_kind"] == "administrator_pool")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s.update(role_kind="councillor_pool", role_type_ids=["councillor"])
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-outside-institution-budget" in e for e in errors), errors)

    def test_semantic_authority_pool_cannot_become_a_numbered_seat(self):
        def change(b):
            s = next(s for s in b["research"]["territories"]["position_seeds"] if s["role_kind"] == "local_authority_pool")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s.update(cardinality_kind="singleton", position_form="office", pool_boundary=None)
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-kind-cardinality-form" in e for e in errors), errors)

    def test_semantic_authority_role_kind_cannot_be_councillor(self):
        def change(b):
            s = next(s for s in b["research"]["territories"]["position_seeds"] if s["role_kind"] == "local_authority_pool")
            p = next(p for p in new_rows(b, "positions") if p["key"] == s["key"])
            s.update(role_kind="councillor_pool", role_type_ids=["councillor"])
            p.update(validator.expected_position(s, p["body_id"]))
        errors = self.semantic_errors(change)
        self.assertTrue(any("role-outside-institution-budget" in e for e in errors), errors)

    def test_scope_coverage_unions_council_and_authority_evidence(self):
        dispositions = [d for r in self.bundle["research"].values() for d in r["institution_dispositions"]]
        for owner_key in ("nt_tiwi", "nt_central_desert"):
            d = next(d for d in dispositions if d["institution_key"] == owner_key)
            actual = coverage(self.bundle, d["scope_id"])
            cells = validator.expected_cells(d, new_rows(self.bundle, "positions"), self.bundle["catalog"]["domains"], dispositions)
            expected = next(c for c in cells if c["domain"] == "local_government")
            self.assertEqual(actual, expected)
            la = next(x for x in dispositions if x["selection_kind"] == "local_authority" and x["scope_owner_key"] == owner_key)
            self.assertTrue(set(la["scope_source_ids"]).issubset(actual["source_ids"]))

    def test_semantic_authority_records_cannot_drop_from_scope_coverage(self):
        def change(b):
            row = authority_row(b)
            cell = coverage(b, row["scope_id"])
            cell["record_ids"] = [pid for pid in cell["record_ids"] if pid not in row["position_ids"]]
        errors = self.semantic_errors(change)
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_semantic_all_twelve_domains_needed_for_each_scope(self):
        errors = self.semantic_errors(lambda b: b["catalog"]["coverage"].pop())
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_semantic_local_ceo_does_not_populate_public_administration(self):
        def change(b):
            cell = coverage(b, domain="public_administration")
            cell.update(status="sampled", record_ids=[position(b)["id"]])
        errors = self.semantic_errors(change)
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_semantic_scope_and_role_evidence_required_in_local_coverage(self):
        errors = self.semantic_errors(lambda b: coverage(b).update(source_ids=[]))
        self.assertTrue(any("coverage:non-additive-or-unexpected-change" in e for e in errors), errors)

    def test_unseeded_scope_coverage_helper_is_route_not_absence(self):
        d = copy.deepcopy(disposition(self.bundle))
        d["seed_keys"] = []
        cells = validator.expected_cells(d, [], self.bundle["catalog"]["domains"], [d])
        local = next(c for c in cells if c["domain"] == "local_government")
        self.assertEqual(local["status"], "route_only")
        self.assertEqual(local["source_ids"], d["scope_source_ids"])
        self.assertEqual(local["record_ids"], [])
        self.assertIsNone(local["completion_percentage"])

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
        for key in ("research", "rural_sample", "manifest"):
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
    setattr(BatchTwelveTests, f"test_reject_{name}", mutation_test(name, mutate))


if __name__ == "__main__":
    unittest.main(verbosity=2)
