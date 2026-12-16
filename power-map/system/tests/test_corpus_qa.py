import json
import tempfile
import unittest
from pathlib import Path

from power_map.corpus_qa import audit_reform_corpus, write_corpus_qa
from power_map.db import initialize
from tests.test_queries import ACTOR_A_ID, ACTOR_B_ID, REFORM_ID, TIMESTAMP, seed_query_fixture


def add_submission_relationships(connection):
    for relationship_id, actor_id in (
        ("rel-11111111111111111111111111111111", ACTOR_A_ID),
        ("rel-22222222222222222222222222222222", ACTOR_B_ID),
    ):
        connection.execute(
            """
            INSERT INTO relationships(
                relationship_id, subject_id, predicate, object_id, valid_from,
                valid_to, recorded_at, superseded_at, jurisdictions, reform_id,
                assertion_type, review_status, confidence, resistance_channels,
                decision_stages, qualifiers, derivation_rule, input_record_ids,
                hypothesis_text, falsification_condition, alternative_explanations,
                created_at, updated_at, notes
            ) VALUES (?, ?, 'SUBMITS_TO', ?, ?, NULL, ?, NULL, ?, ?, 'declared',
                      'verified', 'high', ?, ?, ?, NULL, ?, NULL, NULL, ?, ?, ?, NULL)
            """,
            (
                relationship_id,
                actor_id,
                REFORM_ID,
                "2026-03-01",
                TIMESTAMP,
                connection.json(["AU"]),
                REFORM_ID,
                connection.json(["public_advocacy"]),
                connection.json(["consultation"]),
                connection.json({"scope": "submission"}),
                connection.json([]),
                connection.json([]),
                TIMESTAMP,
                TIMESTAMP,
            ),
        )
        connection.execute(
            "INSERT INTO relationship_events(relationship_id, event_id) VALUES (?, ?)",
            (relationship_id, "evt-query-submission"),
        )
    connection.commit()


class CorpusQaTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(
            Path(self.directory.name) / "corpus-qa.sqlite",
            timestamp=TIMESTAMP,
        )
        seed_query_fixture(self.connection)
        add_submission_relationships(self.connection)

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()

    def test_audit_passes_and_preserves_missingness(self):
        report = audit_reform_corpus(self.connection, REFORM_ID)

        self.assertEqual(report["automated_status"], "pass")
        self.assertEqual(report["human_review_status"], "pending")
        self.assertEqual(
            report["counts"],
            {
                "components": 3,
                "actors": 2,
                "claims": 4,
                "claim_evidence_links": 4,
                "missing_actor_component_cells": 2,
                "automated_checks": 15,
                "failed_checks": 0,
            },
        )
        self.assertTrue(
            all("not opposition or neutrality" in item["meaning"] for item in report["missing_cells"])
        )

    def test_missing_claim_evidence_is_a_failure(self):
        self.connection.execute(
            "DELETE FROM claim_evidence WHERE claim_id = ?",
            ("clm-dddddddddddddddddddddddddddddddd",),
        )
        self.connection.commit()

        report = audit_reform_corpus(self.connection, REFORM_ID)
        evidence_check = next(
            check for check in report["checks"] if check["check_id"] == "claim_evidence"
        )
        self.assertEqual(report["automated_status"], "fail")
        self.assertEqual(evidence_check["failure_count"], 1)

    def test_joint_submission_arrangement_uses_event_role_without_redundant_edge(self):
        self.connection.execute(
            "UPDATE entities SET entity_type = ?, entity_subtypes = ? WHERE entity_id = ?",
            ("arrangement", self.connection.json(["joint_policy_submission"]), ACTOR_B_ID),
        )
        self.connection.execute(
            "UPDATE event_participants SET role = 'joint_submitter' WHERE event_id = ? AND entity_id = ?",
            ("evt-query-submission", ACTOR_B_ID),
        )
        self.connection.execute(
            "DELETE FROM relationship_events WHERE relationship_id = ?",
            ("rel-22222222222222222222222222222222",),
        )
        self.connection.execute(
            "DELETE FROM relationships WHERE relationship_id = ?",
            ("rel-22222222222222222222222222222222",),
        )
        self.connection.commit()

        report = audit_reform_corpus(self.connection, REFORM_ID)

        self.assertEqual(report["automated_status"], "pass")
        self.assertIn("not a persistent institution", report["controls"]["joint_submissions"])

    def test_writer_emits_matching_json_and_markdown(self):
        report = audit_reform_corpus(self.connection, REFORM_ID)
        output = Path(self.directory.name) / "reports"
        written = write_corpus_qa(
            report,
            output_dir=output,
            generated_at=TIMESTAMP,
            basename="fixture-audit",
        )

        saved = json.loads(written["json_path"].read_text(encoding="utf-8"))
        markdown = written["markdown_path"].read_text(encoding="utf-8")
        self.assertEqual(saved, report)
        self.assertIn("**Automated status:** PASS", markdown)
        self.assertIn("## Remaining human gates", markdown)


if __name__ == "__main__":
    unittest.main()
