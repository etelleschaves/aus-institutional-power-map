"""Exact-authority, atomicity and recovery tests; never use the live corpus."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
import uuid
from unittest.mock import patch

from power_map import appointments_apply as app
from power_map.appointments_ingest import build_manifest, prepare_bundle, stage_bundle, stage_state, table_state
from power_map.db import initialize
from test_appointments_ingest import seed_identity_baseline

POSTGRES_URL = os.environ.get("POWER_MAP_TEST_DATABASE_URL")
PREPARED = "2026-10-01T18:50:00Z"
APPROVED = "2026-10-01T19:00:00Z"
APPLIED = "2026-10-01T19:01:00Z"


class ApplicationCases:
    @classmethod
    def setUpClass(cls):
        cls.bundle = prepare_bundle(PREPARED)

    def prepare(self):
        seed_identity_baseline(self.connection)
        stage_bundle(self.connection, self.bundle)
        self.review = app.review_ready(build_manifest(self.connection, self.bundle))
        self.approved = app.approve(self.review, reviewer="P", approved_at=APPROVED,
            authorization_note="TEST ONLY: synthetic explicit authorization in an isolated test schema",
            authorization_reference="unittest fixture, not a real human signoff")
        self.connection.rollback()

    def apply(self, **kwargs):
        self.connection.rollback()
        return app.apply_manifest(self.connection, self.bundle, self.approved,
            confirmation=app.confirmation_token(self.approved), applied_at=APPLIED, **kwargs)

    def test_designating_p_and_policy_approval_do_not_approve_manifest(self):
        result = app.preflight(self.connection, self.bundle, self.review)
        self.assertTrue(result["endpoint_policy_approved"])
        self.assertFalse(result["named_exact_manifest_approved"])
        self.assertFalse(result["application_ready"])
        self.assertEqual(result["reviewer_codename"], "P")
        with self.assertRaisesRegex(ValueError, "named approval"):
            app.apply_manifest(self.connection, self.bundle, self.review, confirmation="Approved")

    def test_review_report_covers_all_targets_and_held_rows(self):
        check = app.preflight(self.connection, self.bundle, self.review)
        report = app.review_markdown(self.review, self.bundle, check)
        self.assertEqual(report, app.review_markdown(self.review, self.bundle, check))
        for action in self.review["draft"]["actions"]:
            self.assertIn(action["target_id"], report)
        for excluded in self.review["draft"]["excluded"]:
            self.assertIn(excluded["row_id"], report)
        self.assertIn("no completed review or independent human signoff", report)
        self.assertIn("0007", report)

    def test_named_approval_and_exact_confirmation_are_both_required(self):
        before = table_state(self.connection, app.TABLES)
        self.connection.rollback()
        for token in (None, "Approved", "APPLY wrong hash", f"APPLY {self.approved['manifest_id']} {'0' * 64}"):
            with self.assertRaisesRegex(ValueError, "confirmation"):
                app.apply_manifest(self.connection, self.bundle, self.approved, confirmation=token)
        self.assertEqual(table_state(self.connection, app.TABLES), before)
        for reviewer, origin in (("M", "explicit_user_authorization"), ("P", "agent_assisted_review")):
            with self.assertRaisesRegex(ValueError, "explicit user"):
                app.approve(self.review, reviewer=reviewer, approved_at=APPROVED, authorization_note="test", authorization_reference="test", approval_origin=origin)

    def test_atomic_projection_provenance_holds_and_idempotent_receipt(self):
        before = stage_state(self.connection, self.bundle)
        self.connection.rollback()
        receipt = self.apply()
        self.assertEqual(receipt["insert_counts"]["entities"], 38)
        self.assertEqual(receipt["insert_counts"]["events"], 36)
        self.assertEqual(receipt["insert_counts"]["relationships"], 36)
        self.assertEqual(receipt["insert_counts"]["identity_resolutions"], 41)
        self.assertEqual(receipt["insert_counts"]["event_participants"], 72)
        self.assertEqual(receipt["insert_counts"]["relationship_events"], 36)
        self.assertEqual(receipt["resolved_source_records"], 113)
        after = stage_state(self.connection, self.bundle)
        self.assertEqual(sum(r["status"] == "accepted" for r in after["review_queue"]), 113)
        self.assertEqual(sum(r["status"] == "open" for r in after["review_queue"]), 18)
        self.assertEqual(sum(r["resolution_status"] == "matched" for r in after["source_records"]), 3)
        for table in ("ingest_runs", "evidence_sources", "evidence_anchors", "source_snapshots"):
            self.assertEqual(before[table], after[table])
        held = {r["source_record_id"] for r in self.bundle["records"] if r["payload"]["hold"]}
        for table in ("source_records", "review_queue"):
            self.assertEqual([r for r in before[table] if r["source_record_id"] in held], [r for r in after[table] if r["source_record_id"] in held])
        corrected = next(a for a in self.approved["draft"]["actions"] if a["record_type"] == "event" and "Fry-McKibbin" in a["record"]["name"])
        row = app.normalized(self.connection.execute("SELECT * FROM events WHERE event_id=?", (corrected["target_id"],)).fetchone())
        self.assertEqual(row["event_end_date"], "2030-02-28")
        self.assertEqual(row["attributes"]["original_interval"]["to"], "2028-02-28")
        self.assertEqual(row["created_at"], APPLIED)
        self.assertEqual(app.verify_receipt(self.connection, self.bundle, self.approved), receipt)
        self.assertEqual(self.apply(), receipt)
        self.assertEqual(self.connection.execute("SELECT count(*) AS n FROM canonical_manifest_receipts").fetchone()["n"], 1)

    def test_midwrite_error_rolls_back_canonical_links_audit_and_receipt(self):
        before = table_state(self.connection, app.TABLES)
        self.connection.rollback()
        original = self.connection.execute
        def fail(statement, parameters=()):
            if statement.startswith("UPDATE review_queue"):
                raise RuntimeError("injected queue resolution failure")
            return original(statement, parameters)
        with patch.object(self.connection, "execute", side_effect=fail):
            with self.assertRaisesRegex(RuntimeError, "injected"):
                self.apply()
        self.assertEqual(table_state(self.connection, app.TABLES), before)
        self.assertEqual(self.connection.execute("SELECT count(*) AS n FROM canonical_manifest_receipts").fetchone()["n"], 0)

    def test_receipt_insert_failure_rolls_back_everything(self):
        before = table_state(self.connection, app.TABLES)
        self.connection.rollback()
        original = self.connection.execute
        def fail(statement, parameters=()):
            if statement.startswith("INSERT INTO canonical_manifest_receipts"):
                raise RuntimeError("injected receipt failure")
            return original(statement, parameters)
        with patch.object(self.connection, "execute", side_effect=fail):
            with self.assertRaisesRegex(RuntimeError, "receipt failure"):
                self.apply()
        self.assertEqual(table_state(self.connection, app.TABLES), before)

    def test_missing_receipt_migration_is_atomic_and_recoverable(self):
        # Remove only this fresh test schema's empty receipt table/version.
        self.connection.execute("DROP TABLE canonical_manifest_receipts")
        self.connection.execute("DELETE FROM schema_migrations WHERE version=?", (app.MIGRATION,))
        self.connection.commit()
        self.assertFalse(app.schema_ready(self.connection))
        self.connection.rollback()
        with patch.object(app, "insert_rows", side_effect=RuntimeError("after migration")):
            with self.assertRaisesRegex(RuntimeError, "after migration"):
                self.apply()
        self.assertFalse(app.schema_ready(self.connection))
        self.connection.rollback()
        receipt = self.apply()
        self.assertTrue(receipt["receipt_migration_applied"])
        self.assertTrue(app.schema_ready(self.connection))

    def test_file_export_failure_recovers_committed_receipt_without_reapply(self):
        path = Path(self.directory.name) / "receipt.json"
        with patch.object(app, "write_once", side_effect=OSError("disk unavailable")):
            with self.assertRaisesRegex(OSError, "disk unavailable"):
                app.apply_and_export(self.connection, self.bundle, self.approved,
                    confirmation=app.confirmation_token(self.approved), applied_at=APPLIED, receipt_path=path)
        self.assertFalse(path.exists())
        receipt = app.apply_and_export(self.connection, self.bundle, self.approved,
            confirmation=app.confirmation_token(self.approved), applied_at="2026-10-01T19:02:00Z", receipt_path=path)
        self.assertEqual(receipt["applied_at"], APPLIED)
        self.assertEqual(json.loads(path.read_text()), receipt)

    def test_source_queue_canonical_and_predicate_drift_rejects_application(self):
        statements = [
            ("UPDATE source_records SET resolution_status='error' WHERE source_record_id=?", (self.bundle["records"][0]["source_record_id"],)),
            ("UPDATE review_queue SET priority='high' WHERE queue_item_id=?", (self.bundle["records"][0]["queue_item_id"],)),
            ("UPDATE entities SET canonical_name='drift' WHERE entity_id=?", ("ent-6c4ca66180de59919755e0b34b3c695b",)),
            ("UPDATE predicate_vocabulary SET definition='drift' WHERE predicate='MEMBER_OF'", ()),
        ]
        for statement, parameters in statements:
            self.connection.execute(statement, parameters)
            with self.assertRaises(ValueError):
                app.preflight(self.connection, self.bundle, self.approved)
            self.connection.rollback()

    def test_missing_held_item_is_not_silently_dropped(self):
        held = next(r for r in self.bundle["records"] if r["payload"]["hold"])
        self.connection.execute("DELETE FROM review_queue WHERE queue_item_id=?", (held["queue_item_id"],))
        with self.assertRaises(ValueError):
            app.preflight(self.connection, self.bundle, self.approved)

    def test_artifact_authority_code_and_policy_drift_are_rejected(self):
        changed = copy.deepcopy(self.approved)
        changed["draft"]["actions"][0]["record"]["confidence"] = "high"
        with self.assertRaisesRegex(ValueError, "changed"):
            app.validate_artifact(changed)
        changed = copy.deepcopy(self.approved)
        changed["approval"]["authorization_note"] = "different authorization"
        with self.assertRaises(ValueError):
            app.validate_artifact(changed)
        actual = app.file_lock
        def drift(path):
            value = actual(path)
            if path == app.POLICY_ACCEPTANCE:
                value["sha256"] = "0" * 64
            return value
        with patch.object(app, "file_lock", side_effect=drift):
            with self.assertRaises(ValueError):
                app.validate_artifact(self.approved)

    def test_existing_transaction_is_not_committed_or_rolled_back(self):
        self.connection.execute("UPDATE entities SET notes='pending caller edit' WHERE entity_id=?", ("ent-6c4ca66180de59919755e0b34b3c695b",))
        with self.assertRaisesRegex(ValueError, "dedicated connection"):
            app.apply_manifest(self.connection, self.bundle, self.approved, confirmation=app.confirmation_token(self.approved), applied_at=APPLIED)
        row = self.connection.execute("SELECT notes FROM entities WHERE entity_id=?", ("ent-6c4ca66180de59919755e0b34b3c695b",)).fetchone()
        self.assertEqual(row["notes"], "pending caller edit")
        self.connection.rollback()

    def test_post_apply_drift_and_receipt_tampering_fail_verification(self):
        self.apply()
        target = next(a["target_id"] for a in self.approved["draft"]["actions"] if a["record_type"] == "entity")
        self.connection.execute("UPDATE entities SET canonical_name='tampered' WHERE entity_id=?", (target,))
        with self.assertRaisesRegex(ValueError, "projection"):
            app.verify_receipt(self.connection, self.bundle, self.approved)
        self.connection.rollback()
        self.connection.execute("UPDATE canonical_manifest_receipts SET receipt_sha256=?", ("0" * 64,))
        with self.assertRaisesRegex(ValueError, "integrity"):
            app.verify_receipt(self.connection, self.bundle, self.approved)
        self.connection.rollback()

    def test_timestamp_cannot_predate_approval(self):
        with self.assertRaisesRegex(ValueError, "predates"):
            app.apply_manifest(self.connection, self.bundle, self.approved, confirmation=app.confirmation_token(self.approved), applied_at=PREPARED)


class AppointmentsApplySQLiteTests(ApplicationCases, unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(Path(self.directory.name) / "apply.db", timestamp=PREPARED)
        self.prepare()

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()


@unittest.skipUnless(POSTGRES_URL, "set POWER_MAP_TEST_DATABASE_URL for isolated PostgreSQL application tests")
class AppointmentsApplyPostgreSQLTests(ApplicationCases, unittest.TestCase):
    def setUp(self):
        import psycopg
        from psycopg import sql
        self.directory = tempfile.TemporaryDirectory()
        self.schema = "appointments_apply_test_" + uuid.uuid4().hex
        self.admin = psycopg.connect(POSTGRES_URL, autocommit=True)
        self.admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))
        self.connection = initialize(POSTGRES_URL, timestamp=PREPARED, schema=self.schema)
        self.prepare()

    def tearDown(self):
        from psycopg import sql
        self.connection.close()
        self.admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(self.schema)))
        self.admin.close()
        self.directory.cleanup()

    def test_concurrent_writer_causes_fail_closed_lock_rejection(self):
        from power_map.db import connect
        other = connect(POSTGRES_URL, schema=self.schema)
        try:
            other.execute("UPDATE review_queue SET priority='high' WHERE queue_item_id=?", (self.bundle["records"][0]["queue_item_id"],))
            with self.assertRaisesRegex(Exception, "lock"):
                self.apply()
        finally:
            other.rollback()
            other.close()
        self.assertEqual(self.connection.execute("SELECT count(*) AS n FROM canonical_manifest_receipts").fetchone()["n"], 0)


if __name__ == "__main__":
    unittest.main()
