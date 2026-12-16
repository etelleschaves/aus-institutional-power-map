import copy
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from power_map.claim_corrections import (
    apply_claim_correction,
    build_claim_correction_manifest,
    claim_correction_decision_sha256,
    claim_state,
    validate_claim_correction_manifest,
)
from power_map.corpus_qa import audit_reform_corpus
from power_map.db import initialize
from power_map.export import canonical_snapshot
from power_map.obsidian_export import build_obsidian_export
from power_map.queries import get_actor_positions, trace_claim_evidence
from tests.test_corpus_qa import add_submission_relationships
from tests.test_queries import ACTOR_A_ID, CLAIM_A_ONE, REFORM_ID, TIMESTAMP, seed_query_fixture


REPLACEMENT_ID = "clm-11111111111111111111111111111111"
APPLIED_AT = "2026-09-17T16:00:00Z"


class ClaimCorrectionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(
            Path(self.directory.name) / "claim-correction.sqlite",
            timestamp=TIMESTAMP,
        )
        seed_query_fixture(self.connection)
        add_submission_relationships(self.connection)

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()

    def replacement(self):
        predecessor = claim_state(self.connection, CLAIM_A_ONE)["claim"]
        return {
            "claim_id": REPLACEMENT_ID,
            "claimant_id": predecessor["claimant_id"],
            "reform_id": predecessor["reform_id"],
            "component_id": predecessor["component_id"],
            "submission_event_id": predecessor["submission_event_id"],
            "claim_kind": predecessor["claim_kind"],
            "stance": "conditional",
            "statement": "Supports public reporting only with a defined implementation safeguard.",
            "reasons": ["Transparency", "Implementation safeguard"],
            "valid_from": predecessor["valid_from"],
            "valid_to": predecessor["valid_to"],
            "assertion_type": predecessor["assertion_type"],
            "confidence": predecessor["confidence"],
            "evidence": [
                {
                    "evidence_source_id": "src-query-submission",
                    "anchor_id": "anc-query-page-4",
                }
            ],
        }

    def approved_manifest(self):
        return build_claim_correction_manifest(
            self.connection,
            predecessor_claim_id=CLAIM_A_ONE,
            replacement=self.replacement(),
            reason_code="adjudication_correction",
            rationale="Independent coding identified a material condition in the cited passage.",
            generated_at="2026-09-17T15:55:00Z",
            approved=True,
            reviewer="test reviewer",
            authorization_note="Test owner approved the adjudicated successor.",
        )

    def test_applies_a_non_destructive_claim_successor(self):
        manifest = self.approved_manifest()
        validation = validate_claim_correction_manifest(self.connection, manifest)
        receipt = apply_claim_correction(self.connection, manifest, applied_at=APPLIED_AT)

        self.assertEqual(validation["status"], "valid")
        self.assertEqual(receipt["status"], "applied")
        predecessor = self.connection.execute(
            "SELECT review_status FROM claims WHERE claim_id = ?", (CLAIM_A_ONE,)
        ).fetchone()
        replacement = self.connection.execute(
            "SELECT review_status, stance FROM claims WHERE claim_id = ?", (REPLACEMENT_ID,)
        ).fetchone()
        self.assertEqual(predecessor["review_status"], "superseded")
        self.assertEqual(dict(replacement), {"review_status": "verified", "stance": "conditional"})
        self.assertEqual(
            self.connection.execute(
                "SELECT COUNT(*) FROM claim_evidence WHERE claim_id IN (?, ?)",
                (CLAIM_A_ONE, REPLACEMENT_ID),
            ).fetchone()[0],
            2,
        )
        self.assertEqual(
            self.connection.execute("SELECT COUNT(*) FROM claim_corrections").fetchone()[0],
            1,
        )
        active = get_actor_positions(self.connection, REFORM_ID, actor_id=ACTOR_A_ID)
        active_ids = {item["claim_id"] for item in active["positions"]}
        self.assertNotIn(CLAIM_A_ONE, active_ids)
        self.assertIn(REPLACEMENT_ID, active_ids)
        with self.assertRaisesRegex(ValueError, "Unknown verified claim_id"):
            trace_claim_evidence(self.connection, CLAIM_A_ONE)
        old_trace = trace_claim_evidence(
            self.connection, CLAIM_A_ONE, include_superseded=True
        )
        new_trace = trace_claim_evidence(self.connection, REPLACEMENT_ID)
        self.assertEqual(old_trace["correction_lineage"]["role"], "predecessor")
        self.assertEqual(new_trace["correction_lineage"]["role"], "replacement")
        self.assertEqual(old_trace["evidence_count"], 1)

        snapshot = canonical_snapshot(self.connection, snapshot_date="2026-09-17")
        self.assertEqual(len(snapshot["tables"]["claim_corrections"]), 1)
        self.assertEqual(
            sum(
                1
                for item in snapshot["tables"]["claims"]
                if item["claim_id"] in {CLAIM_A_ONE, REPLACEMENT_ID}
            ),
            2,
        )
        audit = audit_reform_corpus(self.connection, REFORM_ID)
        self.assertEqual(audit["automated_status"], "pass")
        self.assertEqual(audit["counts"]["claims"], 4)

        snapshot_path = Path(self.directory.name) / "corrected-snapshot.json"
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
        obsidian_root = Path(self.directory.name) / "obsidian"
        build_obsidian_export(snapshot_path, obsidian_root)
        predecessor_note = (
            obsidian_root / "generated" / "claims" / f"{CLAIM_A_ONE}.md"
        ).read_text(encoding="utf-8")
        replacement_note = (
            obsidian_root / "generated" / "claims" / f"{REPLACEMENT_ID}.md"
        ).read_text(encoding="utf-8")
        self.assertIn(f"Superseded by [[{REPLACEMENT_ID}|{REPLACEMENT_ID}]]", predecessor_note)
        self.assertIn(f"Replaces [[{CLAIM_A_ONE}|{CLAIM_A_ONE}]]", replacement_note)

    def test_rejects_predecessor_drift(self):
        manifest = self.approved_manifest()
        self.connection.execute(
            "UPDATE claims SET statement = ? WHERE claim_id = ?",
            ("Changed after preparation", CLAIM_A_ONE),
        )
        self.connection.commit()

        with self.assertRaisesRegex(ValueError, "changed after correction preparation"):
            apply_claim_correction(self.connection, manifest, applied_at=APPLIED_AT)
        self.assertEqual(
            self.connection.execute(
                "SELECT review_status FROM claims WHERE claim_id = ?", (CLAIM_A_ONE,)
            ).fetchone()[0],
            "verified",
        )
        self.assertIsNone(
            self.connection.execute(
                "SELECT 1 FROM claims WHERE claim_id = ?", (REPLACEMENT_ID,)
            ).fetchone()
        )

    def test_database_failure_rolls_back_predecessor_status(self):
        manifest = self.approved_manifest()
        broken = copy.deepcopy(manifest)
        broken["replacement"]["valid_from"] = "2026-03-02"
        broken["replacement"]["valid_to"] = "2026-03-01"
        broken["decision_sha256"] = claim_correction_decision_sha256(broken)

        with self.assertRaises(sqlite3.IntegrityError):
            apply_claim_correction(self.connection, broken, applied_at=APPLIED_AT)
        self.assertEqual(
            self.connection.execute(
                "SELECT review_status FROM claims WHERE claim_id = ?", (CLAIM_A_ONE,)
            ).fetchone()[0],
            "verified",
        )
        self.assertEqual(
            self.connection.execute("SELECT COUNT(*) FROM claim_corrections").fetchone()[0],
            0,
        )

    def test_rejects_a_replacement_changed_after_approval(self):
        manifest = self.approved_manifest()
        manifest["replacement"]["stance"] = "opposes"
        with self.assertRaisesRegex(ValueError, "decision changed after approval"):
            apply_claim_correction(self.connection, manifest, applied_at=APPLIED_AT)

    def test_refuses_a_draft_manifest(self):
        manifest = build_claim_correction_manifest(
            self.connection,
            predecessor_claim_id=CLAIM_A_ONE,
            replacement=self.replacement(),
            reason_code="interpretation_correction",
            rationale="Draft test correction.",
            generated_at="2026-09-17T15:55:00Z",
        )
        with self.assertRaisesRegex(ValueError, "approved status"):
            apply_claim_correction(self.connection, manifest, applied_at=APPLIED_AT)


if __name__ == "__main__":
    unittest.main()
