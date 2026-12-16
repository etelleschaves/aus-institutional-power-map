"""Narrative source parity, reference integrity and non-promotion boundaries."""

from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest


SCRIPT = Path(__file__).absolute().parents[1] / "tools" / "build_data.py"
SPEC = importlib.util.spec_from_file_location("atlas_narrative_adapter", SCRIPT)
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)
PRE_NARRATIVE_NEIGHBORHOOD_SHA256 = "5fe8a08496b0db583ee556f25cd29f601937ab8babfdd41cb45983c1705e7d5d"


class AtlasNarrativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = adapter.load_inputs()
        cls.data = adapter.make_payload(cls.inputs)
        cls.case = cls.inputs["yfys_case"]
        cls.narrative = cls.data["narrative"]
        cls.neighborhood = cls.data["neighborhood"]

    def validate(self, narrative):
        adapter.validate_narrative(narrative, self.neighborhood, self.case)

    def test_entire_raw_case_is_unchanged(self):
        self.assertEqual(self.narrative["raw_case"], self.case)
        self.assertEqual(self.narrative["source_ref"], adapter.source_ref("yfys_case"))
        self.assertFalse(self.narrative["canonical_record"])
        self.assertEqual(self.narrative["title"], "What happened in 2021?")
        self.assertEqual(self.narrative["subtitle"], "The superannuation performance test")

    def test_neighborhood_is_byte_semantically_identical_to_prior_prototype(self):
        content = json.dumps(self.neighborhood, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(content).hexdigest(), PRE_NARRATIVE_NEIGHBORHOOD_SHA256)
        self.assertEqual(self.neighborhood["counts"], {"nodes": 11, "edges": 12, "events": 12})

    def test_all_paragraphs_and_players_have_resolvable_citations(self):
        self.validate(self.narrative)
        self.assertEqual(len(self.narrative["paragraphs"]), 5)
        self.assertEqual(len(self.narrative["players"]), 8)
        for row in [*self.narrative["paragraphs"], *self.narrative["players"]]:
            self.assertTrue(row["citations"])
            for citation in row["citations"]:
                self.assertEqual(set(citation), {"kind", "record_id", "evidence_index"})

    def test_no_case_local_actor_is_promoted_into_graph(self):
        graph_ids = {node["id"] for node in self.neighborhood["nodes"]}
        actors = {actor["id"]: actor for actor in self.narrative["raw_case"]["actors"]}
        self.assertFalse(graph_ids.intersection(actors))
        self.assertEqual({player["actor_id"] for player in self.narrative["players"]}, set(actors))
        self.assertIsNone(actors["asic"]["canonical_ref"])
        self.assertIsNone(actors["sca"]["canonical_ref"])
        self.assertIn(actors["apra"]["canonical_ref"], graph_ids)
        self.assertNotIn("canonical_ref", self.narrative["players"][0])

    def test_statutory_and_sample_trustees_remain_distinct(self):
        actors = {actor["id"]: actor for actor in self.narrative["raw_case"]["actors"]}
        self.assertNotEqual(actors["trustees"]["label"], actors["statutory_trustees"]["label"])
        self.assertEqual(actors["trustees"]["kind"], "collective")
        self.assertEqual(actors["statutory_trustees"]["kind"], "collective")
        self.assertIsNone(actors["trustees"]["canonical_ref"])
        self.assertIsNone(actors["statutory_trustees"]["canonical_ref"])

    def test_source_inspection_and_original_question_statuses_preserved(self):
        raw = self.narrative["raw_case"]
        sources = {source["id"]: source for source in raw["sources"]}
        self.assertFalse(sources["ASFA"]["metadata"]["visual_check_completed"])
        self.assertEqual(sources["ASFA"]["metadata"]["mode"], "reference_only")
        self.assertEqual(sources["ACT"]["metadata"]["pages_visually_checked"], [21, 24, 26, 32])
        self.assertEqual(sources["ASIC729"]["availability_at_decision_end"], "published_after_cutoff")
        q1 = next(question for question in raw["questions"] if question["id"] == "Q1")
        self.assertEqual(q1["status"], "partial")
        self.assertEqual(q1["original_status"], "supported_with_delegation_gaps")
        self.assertTrue(all("review_status" not in record for record in raw["records"]))

    def test_date_meanings_precision_and_nulls_preserved(self):
        records = {record["id"]: record for record in self.narrative["raw_case"]["records"]}
        self.assertEqual(records["Y1"]["dates"][0]["value"], "2021-05")
        self.assertEqual(records["Y1"]["dates"][0]["precision"], "month")
        self.assertEqual(records["Y1"]["dates"][0]["role"], "document_date")
        dates = {date["role"]: date for date in records["Y6"]["dates"]}
        self.assertIsNone(dates["action_date"]["value"])
        self.assertEqual(dates["action_date"]["precision"], "unknown")
        self.assertEqual(dates["publication_date"]["value"], "2022-06-24")
        self.assertEqual(dates["deadline"]["value"], "2021-09-27")
        self.assertFalse(records["Y6"]["metrics"]["universal_member_receipt_verified"])

    def test_profile_first_results_keep_exact_original_anchors(self):
        paragraph = next(row for row in self.narrative["paragraphs"] if row["id"] == "first-results")
        record_id = "evt-apra-first-performance-test-results-2021-08-31"
        self.assertEqual(paragraph["citations"], [
            {"kind": "profile", "record_id": record_id, "evidence_index": 0},
            {"kind": "profile", "record_id": record_id, "evidence_index": 1},
        ])
        record = next(row for row in self.neighborhood["records"] if row["id"] == record_id)
        self.assertEqual(record["event_date"], "2021-08-31")
        self.assertEqual(record["evidence"], record["raw"]["record"]["evidence"])

    def test_measure_explanation_and_two_contrasts_have_exact_record_support(self):
        paragraphs = {row["id"]: row for row in self.narrative["paragraphs"]}
        self.assertIn(
            {"kind": "case", "record_id": "Y4-rule", "evidence_index": 0},
            paragraphs["overview"]["citations"],
        )
        self.assertIn("administration-fee adjustment", paragraphs["overview"]["text"])
        comparison = paragraphs["selected-requests"]
        self.assertEqual(comparison["citations"], [
            {"kind": "case", "record_id": "Y1-comparison", "evidence_index": 0},
            {"kind": "case", "record_id": "Y1-comparison", "evidence_index": 1},
            {"kind": "case", "record_id": "Y2-comparison", "evidence_index": 0},
            {"kind": "case", "record_id": "Y2-comparison", "evidence_index": 1},
        ])
        self.assertIn("comparisons—not evidence", comparison["text"])
        self.assertIn("advocacy caused the outcome", comparison["text"])

    def test_deep_copy_and_input_nonmutation(self):
        case_before, graph_before = deepcopy(self.case), deepcopy(self.neighborhood)
        narrative = adapter.make_narrative(self.case, self.neighborhood)
        self.assertEqual(self.case, case_before)
        self.assertEqual(self.neighborhood, graph_before)
        narrative["raw_case"]["sources"][0]["metadata"]["mode"] = "changed"
        narrative["raw_case"]["records"][0]["evidence"].clear()
        self.assertEqual(self.case, case_before)
        self.assertEqual(self.neighborhood, graph_before)
        again = adapter.make_narrative(self.case, self.neighborhood)
        self.assertEqual(again, self.narrative)

    def test_invalid_citation_records_rejected(self):
        for kind, record_id in [
            ("case", "does-not-exist"),
            ("profile", "Y6"),
            ("case", "evt-apra-first-performance-test-results-2021-08-31"),
            ("profile", self.neighborhood["edges"][0]["id"]),
        ]:
            narrative = deepcopy(self.narrative)
            narrative["paragraphs"][0]["citations"][0] = {
                "kind": kind, "record_id": record_id, "evidence_index": 0,
            }
            with self.subTest(kind=kind, record=record_id), self.assertRaisesRegex(ValueError, "citation record"):
                self.validate(narrative)

    def test_invalid_citation_kinds_and_fields_rejected(self):
        narrative = deepcopy(self.narrative)
        narrative["paragraphs"][0]["citations"][0]["kind"] = "canonical"
        with self.assertRaisesRegex(ValueError, "citation kind"):
            self.validate(narrative)
        narrative = deepcopy(self.narrative)
        narrative["paragraphs"][0]["citations"][0]["url"] = "https://example.invalid"
        with self.assertRaisesRegex(ValueError, "citation fields"):
            self.validate(narrative)

    def test_invalid_evidence_indices_rejected(self):
        for number in [-1, 999, "0", None, True, 0.0]:
            narrative = deepcopy(self.narrative)
            narrative["paragraphs"][0]["citations"][0]["evidence_index"] = number
            with self.subTest(index=number), self.assertRaisesRegex(ValueError, "evidence index"):
                self.validate(narrative)

    def test_unknown_duplicate_and_missing_players_rejected(self):
        for operation in ["unknown", "duplicate", "missing"]:
            narrative = deepcopy(self.narrative)
            if operation == "unknown":
                narrative["players"][0]["actor_id"] = "new-actor"
            elif operation == "duplicate":
                narrative["players"][0]["actor_id"] = narrative["players"][1]["actor_id"]
            else:
                narrative["players"].pop()
            with self.subTest(operation=operation), self.assertRaisesRegex(ValueError, "player"):
                self.validate(narrative)

    def test_uncited_statement_and_duplicate_paragraph_rejected(self):
        narrative = deepcopy(self.narrative)
        narrative["paragraphs"][0]["citations"] = []
        with self.assertRaisesRegex(ValueError, "without citations"):
            self.validate(narrative)
        narrative = deepcopy(self.narrative)
        narrative["paragraphs"][0]["id"] = narrative["paragraphs"][1]["id"]
        with self.assertRaisesRegex(ValueError, "Duplicate narrative paragraph"):
            self.validate(narrative)

    def test_raw_case_mutation_rejected(self):
        narrative = deepcopy(self.narrative)
        narrative["raw_case"]["records"][0]["statement"] = "Changed source claim"
        with self.assertRaisesRegex(ValueError, "parity"):
            self.validate(narrative)

    def test_canonical_promotion_and_source_binding_mutation_rejected(self):
        narrative = deepcopy(self.narrative)
        narrative["canonical_record"] = True
        with self.assertRaisesRegex(ValueError, "cannot be canonical"):
            self.validate(narrative)
        narrative = deepcopy(self.narrative)
        narrative["source_ref"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "binding drift"):
            self.validate(narrative)

    def test_missing_source_locator_rejected(self):
        case = deepcopy(self.case)
        case["records"][0]["evidence"][0]["locators"] = []
        with self.assertRaisesRegex(ValueError, "locator missing"):
            adapter.make_narrative(case, self.neighborhood)

    def test_unknown_source_id_rejected(self):
        case = deepcopy(self.case)
        case["records"][0]["evidence"][0]["source_id"] = "not-in-source-register"
        with self.assertRaisesRegex(ValueError, "Unknown narrative source"):
            adapter.make_narrative(case, self.neighborhood)


if __name__ == "__main__":
    unittest.main()
