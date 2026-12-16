"""Read-only foundations contracts; success is not substantive identity approval."""
import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("government_coverage_foundations", HERE / "build_foundations.py")
BUILD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILD)

INPUT_HASHES = {
    "power-map/13-government-positions/population-batch-15.2026-10-07/catalog.json": "586eddf42d8aac35f02de8e2edd7622d2323504b816093156620ef1f013ecbb9",
    "power-map/13-government-positions/population-batch-15.2026-10-07/body-universe.json": "17198bce2d3090ee9caa192f0bf60a2a9ce18e8ae726a176103e1b4d160a7392",
    "power-map/13-government-positions/coverage-checkpoint.2026-10-07/coverage-audit.json": "910450769f2f7f95fc4619c8ebf7e4ad939f0b6a8fd9cb3fa0c545d1f1826268",
    "power-map/13-government-positions/coverage-checkpoint.2026-10-07/deferred-audit.json": "6fb5ba4cc19fb4d43d83afc9f25c3241132e09d294a560df87e606d81c28b55f",
}
KINDS = ["principal_institutions", "internal_units_or_sites", "office_or_membership_classes", "publicly_enumerated_positions"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_pointer(document, pointer):
    value = document
    for component in pointer.lstrip("/").split("/"):
        value = value[int(component)] if isinstance(value, list) else value[component]
    return value


class FoundationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = {name: load(HERE / name) for name in BUILD.FILES}
        cls.protocol = cls.saved["protocol.json"]
        cls.applicability = cls.saved["applicability-ledger.json"]
        cls.ledgers = cls.saved["universe-ledgers.json"]
        cls.triage = cls.saved["deferred-triage.json"]
        cls.catalogue = load(BUILD.PARENT / "catalog.json")
        cls.universe = load(BUILD.PARENT / "body-universe.json")
        cls.gaps = load(BUILD.CHECKPOINT / "deferred-audit.json")

    def assert_mutation_rejected(self, name, mutate):
        changed = copy.deepcopy(self.saved[name])
        mutate(changed)
        original_read = BUILD.read

        def substitute(path):
            if path == HERE / name:
                return changed
            return original_read(path)

        with mock.patch.object(BUILD, "read", side_effect=substitute):
            self.assertIn("saved-contract-mismatch:" + name, BUILD.validate_saved())

    def test_saved_files_match_deterministic_build(self):
        self.assertEqual(self.saved, BUILD.build())
        self.assertEqual([], BUILD.validate_saved())

    def test_build_is_repeatable(self):
        self.assertEqual(BUILD.build(), BUILD.build())

    def test_builder_does_not_write_files(self):
        with mock.patch.object(Path, "write_text", side_effect=AssertionError("unexpected write")), mock.patch.object(Path, "write_bytes", side_effect=AssertionError("unexpected write")):
            BUILD.build()
            self.assertEqual([], BUILD.validate_saved())

    def test_four_input_references_match_frozen_hashes(self):
        actual = {row["path"]: row["sha256"] for row in self.protocol["input_files"]}
        self.assertEqual(INPUT_HASHES, actual)
        self.assertEqual(4, len(self.protocol["input_files"]))

    def test_all_input_files_are_unchanged(self):
        for path, expected in INPUT_HASHES.items():
            with self.subTest(path=path):
                self.assertEqual(expected, hashlib.sha256((BUILD.ROOT / path).read_bytes()).hexdigest())

    def test_build_preserves_legacy_catalogue_object(self):
        before = copy.deepcopy(self.catalogue)
        original_read = BUILD.read
        with mock.patch.object(BUILD, "read", side_effect=lambda path: self.catalogue if path == BUILD.PARENT / "catalog.json" else original_read(path)):
            BUILD.build()
        self.assertEqual(before, self.catalogue)

    def test_safety_flags_apply_to_all_four_outputs(self):
        for name, document in self.saved.items():
            with self.subTest(name=name):
                self.assertIs(document["holders_included"], False)
                self.assertIs(document["canonical_import_authorized"], False)
                self.assertIs(document["national_completeness_claim"], False)
                self.assertEqual("prohibited", document["outreach"])
                self.assertEqual("local_research_protocol_not_canonical_release", document["status"])
                self.assertEqual("2026-10-07", document["created_on"])

    def test_480_applicability_rows_have_unique_ids_and_keys(self):
        rows = self.applicability["rows"]
        self.assertEqual(480, len(rows))
        self.assertEqual(480, len({row["id"] for row in rows}))
        self.assertEqual(480, len({(row["jurisdiction_id"], row["domain"]) for row in rows}))
        self.assertEqual([f"apl-{i:04d}" for i in range(1, 481)], [row["id"] for row in rows])

    def test_applicability_baseline_maps_legacy_cells_exactly(self):
        original = [(row["jurisdiction_id"], row["domain"], row["status"]) for row in self.catalogue["coverage"]]
        sidecar = [(row["jurisdiction_id"], row["domain"], row["legacy_research_status"]) for row in self.applicability["rows"]]
        self.assertEqual(original, sidecar)
        self.assertEqual({"sampled": 100, "not_surveyed": 372, "route_only": 8}, dict(Counter(row[2] for row in sidecar)))

    def test_all_applicability_states_remain_unassessed(self):
        for row in self.applicability["rows"]:
            with self.subTest(id=row["id"]):
                self.assertEqual("unassessed", row["applicability_status"])
                self.assertEqual("unreviewed", row["review_status"])
                self.assertEqual([], row["evidence"])
                self.assertIsNone(row["scope_boundary"])

    def test_applicability_has_no_denominator_or_percentage(self):
        self.assertTrue(all(row["denominator"] is None for row in self.applicability["rows"]))
        self.assertTrue(all(row["national_completion_percentage"] is None for row in self.applicability["rows"]))

    def test_applicability_baseline_source_reference_is_frozen(self):
        ref = self.applicability["base_catalogue"]
        self.assertEqual(INPUT_HASHES[ref["path"]], ref["sha256"])
        self.assertTrue(ref["path"].endswith("population-batch-15.2026-10-07/catalog.json"))

    def test_applicability_rule_does_not_infer_absence_or_approval(self):
        rule = self.protocol["applicability_rule"]
        self.assertIn("separate from sampled/route_only/not_surveyed", rule)
        self.assertIn("blank cell or source failure", rule)
        self.assertIn("rationale, read evidence and review status", rule)
        self.assertIn("No automatic last-observation-wins approval", self.applicability["meaning"])

    def test_four_disjointly_named_universe_ledger_kinds(self):
        self.assertEqual(KINDS, self.protocol["universe_kinds"])
        self.assertEqual(KINDS, [row["kind"] for row in self.ledgers["ledgers"]])
        self.assertEqual(4, len(set(KINDS)))

    def test_only_inherited_institution_universe_is_populated(self):
        self.assertEqual([1, 0, 0, 0], [len(row["universes"]) for row in self.ledgers["ledgers"]])
        for row in self.ledgers["ledgers"]:
            self.assertIn("Empty ledger means no eligible universe recorded here, not no", row["limits"])

    def test_commonwealth_197_label_rows_partition_47_150(self):
        record = self.ledgers["ledgers"][0]["universes"][0]
        self.assertEqual(197, record["source_row_count"])
        self.assertEqual(len(self.universe["rows"]), record["source_row_count"])
        self.assertEqual({"linked_to_sampled_descriptions": 47, "position_research_not_started": 150}, record["row_dispositions"])
        self.assertEqual(record["source_row_count"], sum(record["row_dispositions"].values()))
        self.assertEqual({"sampled": 47, "not_started": 150}, dict(Counter(row["position_coverage"] for row in self.universe["rows"])))

    def test_universe_is_source_edition_not_establishment_census(self):
        record = self.ledgers["ledgers"][0]["universes"][0]
        self.assertEqual("body label row in one inspected Directory index", record["count_unit"])
        self.assertEqual("complete_for_inspected_index_only", record["extraction_state"])
        self.assertEqual(self.universe["universe_definition"], record["description"])
        self.assertIsNone(record["position_completeness_denominator"])
        self.assertIn("not a complete establishment or national census", self.ledgers["ledger_rule"])

    def test_universe_source_is_resolvable_and_read(self):
        record = self.ledgers["ledgers"][0]["universes"][0]
        sources = {row["id"]: row for row in self.catalogue["sources"]}
        self.assertEqual(self.universe["source_id"], record["source_id"])
        self.assertEqual("html_read", sources[record["source_id"]]["access_state"])
        ref = record["source_snapshot"]
        self.assertEqual(INPUT_HASHES[ref["path"]], ref["sha256"])

    def test_universe_unknown_dates_are_not_observation_date(self):
        record = self.ledgers["ledgers"][0]["universes"][0]
        self.assertEqual("2026-10-05", record["observed_on"])
        for field in ("document_as_at", "publication_date", "effective_from", "effective_to"):
            self.assertIsNone(record[field], field)
        self.assertEqual("unreviewed", record["identity_review_status"])

    def test_triage_groups_are_19_6_20_not_missing_office_total(self):
        self.assertEqual(45, len(self.triage["rows"]))
        self.assertEqual({"explicit_open_selection": 19, "nested_sa_reconciliation": 6, "other_named_identity_or_freshness": 20}, dict(Counter(row["category"] for row in self.triage["rows"])))
        self.assertIn("overlap and are not an additive missing-office count", self.triage["unit_warning"])

    def test_triage_ids_and_pointers_are_unique(self):
        rows = self.triage["rows"]
        self.assertEqual(len(rows), len({row["id"] for row in rows}))
        self.assertEqual(len(rows), len({row["source_audit_pointer"] for row in rows}))

    def test_every_triage_row_resolves_to_exact_audit_item(self):
        groups = {
            "explicit_open_selection": "explicit_open_deferrals",
            "nested_sa_reconciliation": "nested_sa_row_reconciliations",
            "other_named_identity_or_freshness": "additional_named_identity_taxonomy_and_freshness_issues",
        }
        for category, key in groups.items():
            rows = [row for row in self.triage["rows"] if row["category"] == category]
            self.assertEqual(len(self.gaps[key]), len(rows))
            for i, row in enumerate(rows):
                self.assertEqual(f"/{key}/{i}", row["source_audit_pointer"])
                self.assertEqual(self.gaps[key][i], resolve_pointer(self.gaps, row["source_audit_pointer"]))
                if category == "explicit_open_selection":
                    self.assertEqual(self.gaps[key][i]["id"], row["id"])

    def test_triage_resolves_no_research_or_identity_question(self):
        for row in self.triage["rows"]:
            self.assertEqual("queued_not_researched_in_foundations", row["status"])
            self.assertEqual("unreviewed", row["substantive_review"])
            self.assertIsNone(row["resolution"])
            self.assertTrue(row["next_action"])

    def test_chart_triage_retains_visual_and_identity_distinction(self):
        for row in self.triage["rows"]:
            source = resolve_pointer(self.gaps, row["source_audit_pointer"])
            if source.get("kind") == "chart_investigation":
                self.assertIn("visually verified chart", row["next_action"])
                self.assertIn("inherited titles separately", row["next_action"])

    def test_triage_source_hash_is_immutable(self):
        ref = self.triage["source_audit"]
        self.assertEqual(INPUT_HASHES[ref["path"]], ref["sha256"])

    def test_twelve_identity_rules_have_stable_ids(self):
        rules = self.protocol["identity_rules"]
        self.assertEqual([f"IR{i}" for i in range(1, 13)], [row["id"] for row in rules])
        self.assertTrue(all(row["rule"] for row in rules))

    def test_identity_rules_preserve_critical_boundaries(self):
        rules = {row["id"]: row["rule"] for row in self.protocol["identity_rules"]}
        expected = {
            "IR1": "immutable local IDs", "IR2": "exact published role title", "IR3": "statutory capacity",
            "IR4": "compound title as one description", "IR5": "Do not create numbered seats",
            "IR6": "acting, interim, honorary, ex officio", "IR7": "separate substantive decision",
            "IR8": "position validity without reviewed support", "IR9": "function facets are analytical",
            "IR10": "directory inclusion alone is insufficient", "IR11": "unavailable source remains a lead",
            "IR12": "Do not infer reporting, appointment, control, delegation, employment or powers",
        }
        for rule_id, phrase in expected.items():
            with self.subTest(rule=rule_id):
                self.assertIn(phrase, rules[rule_id])

    def test_source_times_separate_unknowns_and_future_events(self):
        self.assertEqual({"observed_on", "document_as_at", "publication_date", "source_last_updated", "effective_from", "effective_to", "electoral_use_from", "position_validity"}, set(self.protocol["source_time_fields"]))
        self.assertIn("unknowns as null", self.protocol["source_time_rule"])
        self.assertIn("Do not use a future scheduled event as a completed event", self.protocol["source_time_rule"])
        self.assertIn("unknown until a reviewed", self.protocol["source_time_fields"]["position_validity"])

    def test_continuity_is_a_review_record_not_automatic_merge(self):
        self.assertEqual({"local_decision_id", "before_description_ids", "after_candidate_keys", "proposed_relation", "evidence", "temporal_scope", "alternatives", "status", "reviewer_decision"}, set(self.protocol["continuity_decision_fields"]))
        self.assertIn("unresolved", self.protocol["continuity_relations"])
        self.assertIn("grants no substantive approval", self.protocol["admission_rule"])
        self.assertNotIn("continuity_decisions", self.protocol)

    def test_pilot_scope_stays_bounded_and_taxonomy_pending(self):
        scope = self.protocol["new_pilot_scope"]
        for phrase in ("Commonwealth dated ministry title universe", "three selected parliamentary committees", "proposals only", "No state/territory expansion", "full electoral census, holders or authority edges"):
            self.assertIn(phrase, scope)

    def test_release_gates_separate_review_apply_and_deployment(self):
        self.assertEqual(5, len(self.protocol["release_gates"]))
        self.assertIn("Substantive identity", self.protocol["release_gates"][1])
        self.assertIn("Exact canonical apply authorisation", self.protocol["release_gates"][3])
        self.assertIn("separately authorised", self.protocol["release_gates"][4])

    def test_changed_applicability_verdict_is_detected(self):
        self.assert_mutation_rejected("applicability-ledger.json", lambda d: d["rows"][0].update(applicability_status="structurally_inapplicable"))

    def test_missing_or_duplicate_applicability_row_is_detected(self):
        self.assert_mutation_rejected("applicability-ledger.json", lambda d: d["rows"].pop())
        self.assert_mutation_rejected("applicability-ledger.json", lambda d: d["rows"].append(copy.deepcopy(d["rows"][0])))

    def test_changed_legacy_status_is_detected(self):
        self.assert_mutation_rejected("applicability-ledger.json", lambda d: d["rows"][0].update(legacy_research_status="not_surveyed"))

    def test_inferred_denominator_is_detected(self):
        self.assert_mutation_rejected("applicability-ledger.json", lambda d: d["rows"][0].update(denominator=1, national_completion_percentage=100))

    def test_incorrect_universe_disposition_is_detected(self):
        self.assert_mutation_rejected("universe-ledgers.json", lambda d: d["ledgers"][0]["universes"][0]["row_dispositions"].update(linked_to_sampled_descriptions=48))

    def test_inferred_validity_date_is_detected(self):
        self.assert_mutation_rejected("universe-ledgers.json", lambda d: d["ledgers"][0]["universes"][0].update(effective_from="2026-10-05"))

    def test_false_triage_resolution_is_detected(self):
        self.assert_mutation_rejected("deferred-triage.json", lambda d: d["rows"][0].update(resolution="resolved", substantive_review="approved"))

    def test_wrong_triage_pointer_is_detected(self):
        self.assert_mutation_rejected("deferred-triage.json", lambda d: d["rows"][0].update(source_audit_pointer="/explicit_open_deferrals/1"))

    def test_false_canonical_authority_is_detected(self):
        for name in BUILD.FILES:
            with self.subTest(name=name):
                self.assert_mutation_rejected(name, lambda d: d.update(canonical_import_authorized=True))

    def test_missing_identity_rule_is_detected(self):
        self.assert_mutation_rejected("protocol.json", lambda d: d["identity_rules"].pop())

    def test_missing_saved_file_is_reported(self):
        original_read = BUILD.read

        def substitute(path):
            if path == HERE / "protocol.json":
                raise FileNotFoundError("test missing file")
            return original_read(path)

        with mock.patch.object(BUILD, "read", side_effect=substitute):
            self.assertTrue(any(error.startswith("unreadable:protocol.json:") for error in BUILD.validate_saved()))

    def test_invalid_saved_json_is_reported(self):
        original_read = BUILD.read

        def substitute(path):
            if path == HERE / "deferred-triage.json":
                raise ValueError("test invalid JSON")
            return original_read(path)

        with mock.patch.object(BUILD, "read", side_effect=substitute):
            self.assertTrue(any(error.startswith("unreadable:deferred-triage.json:") for error in BUILD.validate_saved()))


if __name__ == "__main__":
    unittest.main()
