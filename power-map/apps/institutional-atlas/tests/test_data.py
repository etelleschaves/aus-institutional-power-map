"""Read-only atlas projection and fail-closed boundary tests."""

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest


SCRIPT = Path(__file__).absolute().parents[1] / "tools" / "build_data.py"
SPEC = importlib.util.spec_from_file_location("atlas_build_data", SCRIPT)
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)


class AtlasDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = adapter.load_inputs()
        cls.data = adapter.make_payload(cls.inputs)
        cls.profile = cls.inputs["apra_profile"]

    def test_generated_bytes_are_deterministic(self):
        expected = adapter.encode(self.data)
        self.assertEqual(expected, adapter.build())
        self.assertEqual(expected, adapter.safe_path(adapter.ROOT, adapter.OUTPUT).read_bytes())

    def test_all_exact_predicates_and_nine_types(self):
        self.assertEqual(self.data["ontology"]["predicates"], self.inputs["vocabulary"]["predicates"])
        self.assertEqual([row["id"] for row in self.data["ontology"]["types"]],
                         self.inputs["vocabulary"]["entity_types"])
        self.assertEqual(len(self.data["ontology"]["types"]), 9)
        for row in self.data["ontology"]["types"]:
            self.assertIn(row["description"], self.inputs["glossary"])

    def test_release_and_vocabulary_versions_remain_distinct(self):
        meta = self.data["metadata"]
        self.assertEqual(meta["ontology_release_version"], "0.3.0")
        self.assertEqual(meta["vocabulary_version"], "0.2.0")
        self.assertEqual(meta["snapshot_date"], "2026-10-01")
        self.assertTrue(meta["local_only"])
        self.assertFalse(meta["canonical_record"])

    def test_full_raw_source_payloads_preserved(self):
        for key in ["apra_profile", "vocabulary", "release"]:
            self.assertEqual(self.data["raw"][key], self.inputs[key])

    def test_exact_graph_relationship_population(self):
        expected = {row["record"]["id"] for row in self.profile["historical_reform"]["relationships"]}
        expected.update(row["relationship_record"]["id"] for row in self.profile["procurement"]["notices"])
        self.assertEqual({row["id"] for row in self.data["neighborhood"]["edges"]}, expected)
        self.assertEqual(self.data["neighborhood"]["counts"], {"nodes": 11, "edges": 12, "events": 12})

    def test_no_unbacked_or_type_invalid_edges(self):
        nodes = {row["id"]: row for row in self.data["neighborhood"]["nodes"]}
        predicates = {row["name"]: row for row in self.data["ontology"]["predicates"]}
        for edge in self.data["neighborhood"]["edges"]:
            rule = predicates[edge["predicate"]]
            self.assertIn(nodes[edge["source"]]["type"], rule["subject_types"])
            self.assertIn(nodes[edge["target"]]["type"], rule["object_types"])
            self.assertTrue(edge["evidence"])

    def test_board_context_never_becomes_parent_or_member_graph(self):
        board = self.profile["board_review_context"]
        forbidden = {board["body"]["id"], *(row["person"]["id"] for row in board["rows"])}
        self.assertFalse(forbidden.intersection(row["id"] for row in self.data["neighborhood"]["nodes"]))
        self.assertEqual(self.data["neighborhood"]["context"]["board_review"]["raw"], board)
        self.assertFalse(self.data["neighborhood"]["context"]["board_review"]["canonical_relationship"])

    def test_edge_raw_and_evidence_parity(self):
        for edge in self.data["neighborhood"]["edges"]:
            raw = edge["raw"]
            record = raw["relationship_record"] if edge["predicate"] == "PROCURES_FROM" else raw["record"]
            self.assertEqual(edge["id"], record["id"])
            self.assertEqual(edge["evidence"], record["evidence"])
            self.assertEqual(edge["review_status"], record["review_status"])
            self.assertEqual(edge["confidence"], record["confidence"])

    def test_dates_are_not_converted_into_event_dates(self):
        for record in self.data["neighborhood"]["records"]:
            if "reported_dates" in record:
                self.assertIsNone(record["event_date"])
                self.assertIsNone(record["event_type"])
                self.assertEqual(record["reported_dates"]["publish_date"], record["raw"]["publish_date"])
                self.assertEqual(record["reported_dates"]["contract_start"], record["raw"]["start_date"])
            else:
                self.assertEqual(record["event_date"], record["raw"]["event_date"])
                self.assertEqual(record["relationship_ids"], [])

    def test_values_stay_reported_decimal_strings(self):
        for edge in self.data["neighborhood"]["edges"]:
            if edge["predicate"] == "PROCURES_FROM":
                self.assertIsInstance(edge["reported_value_aud"], str)
                self.assertEqual(edge["reported_value_aud"], edge["raw"]["reported_value_aud"])
                self.assertEqual(edge["value_semantics"], self.profile["procurement"]["value_semantics"])

    def test_unknown_claim_scope_and_historical_limits_preserved(self):
        neighborhood = self.data["neighborhood"]
        self.assertEqual(neighborhood["empty_sections"]["positions_2026"], self.profile["positions_2026"])
        self.assertEqual(neighborhood["boundaries"], self.profile["limits"])
        self.assertEqual(neighborhood["empty_sections"]["positions_2026"]["claims"], [])

    def test_research_counts_are_noncanonical_summary(self):
        research = self.data["research"]
        self.assertEqual(research["summary"]["position_descriptions"], 675)
        self.assertEqual(research["summary"]["identifiable_descriptions"], 617)
        self.assertEqual(research["summary"]["pools"], 58)
        self.assertEqual(research["summary"]["accepted_decisions"], 33)
        self.assertEqual(research["summary"]["canonical_ids_assigned"], 0)
        self.assertEqual(len(research["retained_hold_ids"]), 11)
        self.assertEqual(research["coverage"]["states"],
                         {"not_surveyed": 371, "route_only": 8, "sampled": 101})
        self.assertIsNone(research["coverage"]["national_completion_percentage"])
        self.assertNotIn("positions", research)

    def test_accepted_decision_ids_not_double_counted(self):
        rows = self.data["research"]["acceptance_summary"]
        decision_ids = [item for cohort in rows for item in cohort["decision_ids"]]
        self.assertEqual(len(decision_ids), len(set(decision_ids)))
        self.assertEqual([row["decision_count"] for row in rows], [20, 2, 4, 4, 3])

    def test_off_scope_agency_rejected(self):
        inputs = deepcopy(self.inputs)
        inputs["apra_profile"]["procurement"]["notices"][0]["agency_id"] = "ent-not-apra"
        with self.assertRaisesRegex(ValueError, "Off-scope"):
            adapter.make_payload(inputs)

    def test_conflicting_same_id_entity_rejected(self):
        inputs = deepcopy(self.inputs)
        notices = inputs["apra_profile"]["procurement"]["notices"]
        notices[1]["supplier"]["id"] = notices[0]["supplier"]["id"]
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            adapter.make_payload(inputs)

    def test_changed_acceptance_boundary_rejected(self):
        inputs = deepcopy(self.inputs)
        inputs["nt_acceptance"]["status"] = "canonical"
        with self.assertRaisesRegex(ValueError, "acceptance boundary"):
            adapter.make_payload(inputs)

    def test_missing_definition_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing glossary"):
            adapter.glossary_definition("# Nothing\n", "Office")

    def test_path_traversal_and_symlinks_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            with self.assertRaises(ValueError):
                adapter.safe_path(root, "../outside")
            (root / "outside").mkdir()
            (root / "link").symlink_to(root / "outside", target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                adapter.safe_path(root, "link/file.json")

    def test_input_hash_drift_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for relative, _ in adapter.INPUTS.values():
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(adapter.ROOT / relative, target)
            profile = root / adapter.INPUTS["apra_profile"][0]
            profile.write_bytes(profile.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Input drift"):
                adapter.load_inputs(root)

    def test_read_only_check_does_not_rewrite(self):
        path = adapter.safe_path(adapter.ROOT, adapter.OUTPUT)
        before = (path.stat().st_mtime_ns, path.read_bytes())
        adapter.check()
        self.assertEqual(before, (path.stat().st_mtime_ns, path.read_bytes()))

    def test_output_symlink_rejected_before_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for relative, _ in adapter.INPUTS.values():
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(adapter.ROOT / relative, target)
            target = root / adapter.OUTPUT
            target.parent.mkdir(parents=True)
            outside = root / "untouched.json"
            outside.write_text("untouched", encoding="utf-8")
            target.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                adapter.write(root)
            self.assertEqual(outside.read_text(), "untouched")


if __name__ == "__main__":
    unittest.main()
