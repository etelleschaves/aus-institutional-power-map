"""Staging isolation, provenance, idempotency and fail-closed manifest checks."""
import copy
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import tempfile
import unittest
import uuid
from unittest.mock import patch

from power_map.appointments_ingest import (
    DOMAIN, JSON_FIELDS, PROTECTED_TABLES, build_manifest, fingerprint,
    prepare_bundle, preflight_manifest, stage_bundle, stage_state,
    table_state, validate_bundle, verify_stage,
)
from power_map.db import initialize
from power_map.ids import stable_id
from power_map.review import apply_entity_create

TIMESTAMP = "2026-10-01T18:20:00Z"
POSTGRES_URL = os.environ.get("POWER_MAP_TEST_DATABASE_URL")


def seed_identity_baseline(connection):
    """Copy the frozen identity baseline into an isolated verification DB only."""
    baseline = json.loads((DOMAIN / "review/canonical-baseline.2026-10-01.json").read_text())
    for table in ("entities", "entity_aliases", "external_identifiers"):
        for record in baseline[table]:
            columns = list(record)
            connection.execute(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})",
                [connection.json(record[k]) if k in JSON_FIELDS else record[k] for k in columns])
    connection.commit()


class IngestCases:
    def test_bundle_population_and_unverified_boundary(self):
        result = validate_bundle(self.bundle)
        self.assertEqual(result["schema_valid_records"], 110)
        self.assertEqual(result["people_planned"], 33)
        self.assertEqual(len(self.bundle["runs"]), 5)
        self.assertEqual(sum(r["counts"]["unmatched"] for r in self.bundle["runs"]), 131)
        held = [r for r in self.bundle["records"] if r["payload"]["hold"]]
        self.assertEqual(len(held), 18)
        self.assertEqual(len({r["payload"]["row_id"] for r in held}), 6)
        self.assertTrue(all(r["payload"]["candidate"] is None for r in held if r["proposed_record_type"] != "entity"))
        self.assertTrue(all(e["review_status"] == "proposed" for e in self.bundle["evidence"]))

    def test_stage_is_atomic_noncanonical_and_idempotent(self):
        before = table_state(self.connection)
        receipt = stage_bundle(self.connection, self.bundle)
        self.assertEqual(receipt["status"], "staged")
        self.assertEqual(table_state(self.connection), before)
        self.assertTrue(receipt["canonical_graph_unchanged"])
        self.assertEqual(len(stage_state(self.connection, self.bundle)["review_queue"]), 131)
        again = stage_bundle(self.connection, self.bundle)
        self.assertEqual(again["status"], "already_staged")
        self.assertEqual(receipt["staged_state_sha256"], again["staged_state_sha256"])
        self.assertEqual(table_state(self.connection), before)

    def test_midstage_failure_rolls_back_all_evidence_and_audit_writes(self):
        before = table_state(self.connection)
        execute = self.connection.execute
        inserted = 0
        def fail(statement, parameters=()):
            nonlocal inserted
            if statement.startswith("INSERT INTO source_records"):
                inserted += 1
                if inserted == 10:
                    raise RuntimeError("injected staging failure")
            return execute(statement, parameters)
        with patch.object(self.connection, "execute", side_effect=fail):
            with self.assertRaisesRegex(RuntimeError, "injected"):
                stage_bundle(self.connection, self.bundle)
        self.assertTrue(all(not rows for rows in stage_state(self.connection, self.bundle).values()))
        self.assertEqual(table_state(self.connection), before)

    def test_exact_manifest_has_real_bindings_and_separate_policy_gate(self):
        stage_bundle(self.connection, self.bundle)
        before = table_state(self.connection)
        manifest = build_manifest(self.connection, self.bundle)
        self.assertEqual(len(manifest["actions"]), 110)
        self.assertEqual(sum(len(a["bindings"]) for a in manifest["actions"]), 113)
        self.assertEqual(len(manifest["excluded"]), 18)
        self.assertEqual(sum(len(a["bindings"]) - 1 for a in manifest["actions"]), 3)
        self.assertIsNone(manifest["approval"])
        self.assertFalse(manifest["controls"]["canonical_apply"])
        self.assertFalse(manifest["controls"]["endpoint_policy_approved"])
        result = preflight_manifest(self.connection, self.bundle, manifest)
        self.assertEqual(result["technical_validation"], "pass")
        self.assertFalse(result["application_ready"])
        self.assertEqual(result["canonical_writes"], 0)
        self.assertEqual(table_state(self.connection), before)

    def test_corrected_date_retains_original_and_corroborating_anchors(self):
        row = next(r for r in self.bundle["records"] if r["proposed_record_type"] == "event" and r["payload"]["candidate"] and "Fry-McKibbin" in r["payload"]["candidate"]["name"])
        p = row["payload"]
        self.assertEqual(p["original_row"]["valid_to_as_reported"], "2028-02-28")
        self.assertEqual(p["candidate"]["event_end_date"], "2030-02-28")
        self.assertEqual(len({e["evidence_source_id"] for e in p["evidence_links"]}), 3)
        self.assertEqual(p["candidate"]["attributes"]["original_interval"]["to"], "2028-02-28")

    def test_subsecond_capture_precision_is_preserved_and_drift_detected(self):
        stage_bundle(self.connection, self.bundle)
        original = self.bundle["snapshots"][0]
        live = next(s for s in verify_stage(self.connection, self.bundle)["source_snapshots"] if s["snapshot_id"] == original["snapshot_id"])
        self.assertEqual(datetime.fromisoformat(live["retrieved_at"]), datetime.fromisoformat(original["retrieved_at"]))
        changed = (datetime.fromisoformat(original["retrieved_at"]) + timedelta(milliseconds=1)).isoformat()
        self.connection.execute("UPDATE source_snapshots SET retrieved_at = ? WHERE snapshot_id = ?", (changed, original["snapshot_id"]))
        with self.assertRaisesRegex(ValueError, "retrieved_at"):
            verify_stage(self.connection, self.bundle)
        self.connection.rollback()

    def test_manual_generic_entity_accept_is_not_a_backdoor(self):
        stage_bundle(self.connection, self.bundle)
        for held in (False, True):
            r = next(r for r in self.bundle["records"] if r["proposed_record_type"] == "entity" and r["payload"]["hold"] == held)
            with self.assertRaisesRegex(ValueError, "no deterministic canonical ID"):
                apply_entity_create(self.connection, r["queue_item_id"], reviewer="test", timestamp=TIMESTAMP, notes="not an approval")

    def test_bundle_tampering_rejected_before_any_write(self):
        variants = []
        r = copy.deepcopy(self.bundle)
        r["records"][0]["payload"]["candidate"]["canonical_name"] = "Wrong body"
        variants.append(r)
        r = copy.deepcopy(self.bundle)
        r["controls"]["canonical_apply"] = True
        variants.append(r)
        for r in variants:
            with self.assertRaises(ValueError):
                stage_bundle(self.connection, r)
        self.assertTrue(all(not rows for rows in stage_state(self.connection, self.bundle).values()))

    def test_source_queue_evidence_and_manifest_drift_fail_closed(self):
        stage_bundle(self.connection, self.bundle)
        manifest = build_manifest(self.connection, self.bundle)
        r = self.bundle["records"][0]
        self.connection.execute("UPDATE review_queue SET status = 'accepted' WHERE queue_item_id = ?", (r["queue_item_id"],))
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()
        self.connection.execute("UPDATE source_records SET payload = ? WHERE source_record_id = ?", (self.connection.json({}), r["source_record_id"]))
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()
        self.connection.execute("UPDATE evidence_anchors SET paraphrase = 'tampered' WHERE anchor_id = ?", (r["payload"]["evidence_links"][0]["anchor_id"],))
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()
        altered = copy.deepcopy(manifest)
        altered["actions"].pop()
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, altered)

    def test_missing_held_row_and_extra_queue_fail_completeness(self):
        stage_bundle(self.connection, self.bundle)
        manifest = build_manifest(self.connection, self.bundle)
        held = next(r for r in self.bundle["records"] if r["payload"]["hold"])
        self.connection.execute("DELETE FROM source_records WHERE source_record_id = ?", (held["source_record_id"],))
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()
        self.connection.execute("INSERT INTO review_queue(queue_item_id,queue_type,source_record_id,proposed_action,reason_code,priority,payload,status,created_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (stable_id("rev", "injected"), "identity", held["source_record_id"], "hold", "injected", "normal", self.connection.json({}), "open", TIMESTAMP))
        with self.assertRaises(ValueError):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()

    def test_canonical_identity_and_predicate_drift_are_detected(self):
        self.connection.execute("UPDATE entities SET canonical_name = 'changed' WHERE entity_id = ?", ("ent-6c4ca66180de59919755e0b34b3c695b",))
        with self.assertRaisesRegex(ValueError, "baseline drifted"):
            stage_bundle(self.connection, self.bundle)
        stage_bundle(self.connection, self.bundle)
        manifest = build_manifest(self.connection, self.bundle)
        self.connection.execute("UPDATE predicate_vocabulary SET subject_types = ? WHERE predicate = 'MEMBER_OF'", (self.connection.json(["organisation"]),))
        with self.assertRaisesRegex(ValueError, "type contract changed"):
            preflight_manifest(self.connection, self.bundle, manifest)
        self.connection.rollback()


class AppointmentsIngestSQLiteTests(IngestCases, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = prepare_bundle(TIMESTAMP)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(Path(self.directory.name) / "verify.db", timestamp=TIMESTAMP)
        seed_identity_baseline(self.connection)

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()


@unittest.skipUnless(POSTGRES_URL, "set POWER_MAP_TEST_DATABASE_URL for isolated PostgreSQL staging tests")
class AppointmentsIngestPostgreSQLTests(IngestCases, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = prepare_bundle(TIMESTAMP)

    def setUp(self):
        import psycopg
        from psycopg import sql
        self.schema = "appointments_test_" + uuid.uuid4().hex
        self.admin = psycopg.connect(POSTGRES_URL, autocommit=True)
        self.admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))
        self.connection = initialize(POSTGRES_URL, timestamp=TIMESTAMP, schema=self.schema)
        seed_identity_baseline(self.connection)

    def tearDown(self):
        from psycopg import sql
        self.connection.close()
        self.admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(self.schema)))
        self.admin.close()


if __name__ == "__main__":
    unittest.main()
