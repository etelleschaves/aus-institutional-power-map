"""Regression checks using the independently authored parent-null forward case."""
import importlib.util
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location(
    "forward_test_builder", HERE / "tools" / "build_reader.py"
)
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)
PACKET_PATH = (
    HERE
    / "forward-test"
    / "sydney-metro-opening-2024-08-19-forward-lens02.json"
)


class FreshCaseReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = BUILDER.lens.read_json(PACKET_PATH)
        cls.rendered = BUILDER.report(cls.packet)

    def test_real_fresh_case_validates_without_inheriting_review(self):
        self.assertIsNone(self.packet["parent"])
        self.assertEqual(BUILDER.lens.validate_packet(self.packet), [])
        self.assertEqual(self.packet["case"]["review"]["status"], "draft")
        self.assertEqual(self.packet["review"]["status"], "unreviewed")
        for key in ("reviewer", "reviewed_on", "content_sha256"):
            self.assertIsNone(self.packet["review"][key])
        self.assertFalse(self.packet["review"]["human_approved"])
        self.assertFalse(any(self.packet["controls"].values()))

    def test_fresh_report_does_not_claim_a_preserved_original_or_old_review(self):
        for migration_only_text in (
            "research derivative",
            "Original case bytes remain preserved",
            "## Derivative review",
            "## Frozen 0.1 case and historical review",
            "Its old review status",
            "## Preserved parent",
        ):
            with self.subTest(text=migration_only_text):
                self.assertNotIn(migration_only_text, self.rendered)
        self.assertIn("No parent packet is claimed.", self.rendered)
        self.assertIn("No inherited review is claimed.", self.rendered)
        self.assertIn("Status: unreviewed", self.rendered)

    def test_situation_and_selected_claims_precede_annotations(self):
        situation = self.rendered.index("## Situation")
        annotations = self.rendered.index("## Meaning, conditions and time")
        self.assertLess(situation, annotations)
        claim_by_id = {row["id"]: row for row in self.packet["case"]["claims"]}
        for claim_id in self.packet["case"]["report"][0]["claim_ids"]:
            claim = claim_by_id[claim_id]
            text = BUILDER.lens.legacy.md(claim["text"])
            with self.subTest(claim_id=claim_id):
                self.assertIn(text, self.rendered[situation:annotations])
                for evidence_id in claim["evidence_refs"]:
                    self.assertIn(
                        BUILDER.lens.legacy.md(evidence_id),
                        self.rendered[situation:annotations],
                    )


if __name__ == "__main__":
    unittest.main()
