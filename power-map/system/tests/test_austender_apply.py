import json
import tempfile
import unittest
from pathlib import Path

from power_map.austender_apply import (
    _write_json,
    apply_approved_manifest,
    approve_manifest,
    verify_applied_manifest,
)
from power_map.db import initialize


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SYSTEM_ROOT = PROJECT_ROOT / "power-map/system"
OUTPUT = (
    PROJECT_ROOT
    / "power-map/08-procurement-consulting/review/outputs/austender-approved-manifest"
)
REVIEW_MANIFEST = OUTPUT / "austender-procurement-manifest.review-ready.2026-09-25.json"
VALIDATION = OUTPUT / "austender-procurement-dry-run-validation.2026-09-25.json"
PACKAGE_LOCK = OUTPUT / "austender-procurement-package-lock.2026-09-25.json"
EXCLUSION = OUTPUT / "austender-procurement-exclusions.2026-09-25.json"
SOURCE_SNAPSHOT_MANIFEST = (
    SYSTEM_ROOT
    / "data/manifests/snap-94f3aa7a57d42b4c8780a3ac04569c25.json"
)
TIMESTAMP = "2026-09-26T15:00:00Z"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def seed_canonical_dependencies(connection, manifest):
    match = next(item for item in manifest["identity_actions"] if item["action"] == "match")
    state = match["expected_existing_entity_state"]
    entity = state["entity"]
    connection.execute(
        """
        INSERT INTO entities(
            entity_id, entity_type, entity_subtypes, canonical_name, description,
            jurisdictions, tags, status, valid_from, valid_to, review_status,
            confidence, created_at, updated_at, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            entity["entity_id"],
            entity["entity_type"],
            connection.json(entity["entity_subtypes"]),
            entity["canonical_name"],
            entity["description"],
            connection.json(entity["jurisdictions"]),
            connection.json(entity["tags"]),
            entity["status"],
            entity["valid_from"],
            entity["valid_to"],
            entity["review_status"],
            entity["confidence"],
            entity["created_at"],
            entity["updated_at"],
            entity["notes"],
        ),
    )
    for alias in state["aliases"]:
        connection.execute(
            """
            INSERT INTO entity_aliases(
                alias_id, entity_id, name, normalized_name, alias_type,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            tuple(
                alias[key]
                for key in (
                    "alias_id",
                    "entity_id",
                    "name",
                    "normalized_name",
                    "alias_type",
                    "valid_from",
                    "valid_to",
                    "created_at",
                )
            ),
        )
    for external in state["external_identifiers"]:
        connection.execute(
            """
            INSERT INTO external_identifiers(
                external_identifier_id, entity_id, system, value, normalized_value,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            tuple(
                external[key]
                for key in (
                    "external_identifier_id",
                    "entity_id",
                    "system",
                    "value",
                    "normalized_value",
                    "valid_from",
                    "valid_to",
                    "created_at",
                )
            ),
        )

    existing_sources = manifest["preconditions"]["expected_existing_evidence_source_ids"]
    for source_id in existing_sources:
        connection.execute(
            """
            INSERT INTO evidence_sources(
                evidence_source_id, catalog_source_id, source_type, authority_tier,
                publisher, title, canonical_url, published_at, retrieved_at,
                snapshot_status, content_hash, archived_location, jurisdictions,
                review_status, created_at, updated_at, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_id,
                "src-austender" if "94f3" in source_id else None,
                "procurement_record" if "94f3" in source_id else "official_register",
                1,
                "Test publisher",
                "Seeded existing source",
                "https://example.test/source",
                None,
                TIMESTAMP,
                "archived",
                "sha256:" + "0" * 64,
                "seeded/source",
                connection.json(["AU-COMMONWEALTH"]),
                "proposed",
                TIMESTAMP,
                TIMESTAMP,
                "Temporary application-test dependency.",
            ),
        )
    run = manifest["ingest_run_action"]
    austender_source = next(source for source in existing_sources if "94f3" in source)
    snapshot_manifest = load_json(SOURCE_SNAPSHOT_MANIFEST)
    connection.execute(
        """
        INSERT INTO source_snapshots(
            snapshot_id, evidence_source_id, catalog_source_id, canonical_url,
            retrieved_at, content_type, sha256, byte_length, storage_path,
            adapter_name, adapter_version, metadata
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run["snapshot_id"],
            austender_source,
            "src-austender",
            snapshot_manifest["canonical_url"],
            TIMESTAMP,
            snapshot_manifest["content_type"],
            snapshot_manifest["sha256"],
            snapshot_manifest["byte_length"],
            snapshot_manifest["storage_path"],
            run["adapter_name"],
            run["adapter_version"],
            connection.json(snapshot_manifest["metadata"]),
        ),
    )
    connection.commit()


class AustenderApplicationTests(unittest.TestCase):
    def setUp(self):
        SYSTEM_ROOT.joinpath("tmp").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=SYSTEM_ROOT / "tmp")
        self.temp_root = Path(self.temp.name)
        self.review_manifest = load_json(REVIEW_MANIFEST)
        self.approved_path = self.temp_root / "approved.json"
        self.approval_path = self.temp_root / "approval.json"
        approval = approve_manifest(
            root=PROJECT_ROOT,
            review_manifest_path=REVIEW_MANIFEST,
            validation_path=VALIDATION,
            package_lock_path=PACKAGE_LOCK,
            approved_manifest_path=self.approved_path,
            approval_record_path=self.approval_path,
            reviewer="M",
            approved_at=TIMESTAMP,
            authorization_note="Approved for application readiness testing.",
        )
        self.token = approval["approval_record"]["required_apply_confirmation_token"]
        self.connection = initialize(self.temp_root / "test.sqlite", timestamp=TIMESTAMP)
        seed_canonical_dependencies(self.connection, self.review_manifest)

    def tearDown(self):
        self.connection.close()
        self.temp.cleanup()

    def counts(self):
        tables = (
            "evidence_sources",
            "evidence_anchors",
            "entities",
            "events",
            "relationships",
            "record_evidence",
            "ingest_runs",
            "source_records",
            "identity_resolutions",
            "review_queue",
        )
        return {
            table: self.connection.execute(
                f"SELECT COUNT(*) AS count FROM {table}"
            ).fetchone()["count"]
            for table in tables
        }

    def test_wrong_confirmation_is_refused_before_any_write(self):
        before = self.counts()
        with self.assertRaisesRegex(ValueError, "confirmation token"):
            apply_approved_manifest(
                self.connection,
                root=PROJECT_ROOT,
                approved_manifest_path=self.approved_path,
                exclusion_path=EXCLUSION,
                confirmation_token="wrong token",
                applied_at=TIMESTAMP,
            )
        self.assertEqual(self.counts(), before)

    def test_forced_failure_rolls_back_every_table(self):
        before = self.counts()

        def fail(stage):
            if stage == "entities":
                raise RuntimeError("forced rollback sentinel")

        with self.assertRaisesRegex(RuntimeError, "forced rollback sentinel"):
            apply_approved_manifest(
                self.connection,
                root=PROJECT_ROOT,
                approved_manifest_path=self.approved_path,
                exclusion_path=EXCLUSION,
                confirmation_token=self.token,
                applied_at=TIMESTAMP,
                failure_injector=fail,
            )
        self.assertEqual(self.counts(), before)

    def test_full_application_and_replay_refusal(self):
        receipt = apply_approved_manifest(
            self.connection,
            root=PROJECT_ROOT,
            approved_manifest_path=self.approved_path,
            exclusion_path=EXCLUSION,
            confirmation_token=self.token,
            applied_at=TIMESTAMP,
        )
        self.assertEqual(receipt["status"], "applied")
        self.assertEqual(receipt["write_counts"]["entities"], 319)
        self.assertEqual(receipt["write_counts"]["events"], 1023)
        self.assertEqual(receipt["write_counts"]["relationships"], 1019)
        self.assertEqual(receipt["write_counts"]["source_records"], 2377)
        self.assertEqual(receipt["open_review_items_preserved"], 11)
        self.assertEqual(
            self.connection.execute(
                "SELECT COUNT(*) AS count FROM review_queue WHERE status = 'open'"
            ).fetchone()["count"],
            11,
        )
        receipt_path = self.temp_root / "receipt.json"
        _write_json(receipt_path, receipt)
        verification = verify_applied_manifest(
            self.connection,
            root=PROJECT_ROOT,
            approved_manifest_path=self.approved_path,
            exclusion_path=EXCLUSION,
            receipt_path=receipt_path,
            generated_at=TIMESTAMP,
        )
        self.assertEqual(verification["status"], "pass", verification["failures"])
        self.assertEqual(verification["failures"], [])
        self.assertEqual(verification["coverage"]["missing_evidence_records"], 0)
        self.assertEqual(verification["unresolved"]["open_review_items"], 11)
        self.assertEqual(len(verification["relationship_consolidations"]), 4)
        after = self.counts()
        with self.assertRaisesRegex(ValueError, "revalidation failed"):
            apply_approved_manifest(
                self.connection,
                root=PROJECT_ROOT,
                approved_manifest_path=self.approved_path,
                exclusion_path=EXCLUSION,
                confirmation_token=self.token,
                applied_at=TIMESTAMP,
            )
        self.assertEqual(self.counts(), after)


if __name__ == "__main__":
    unittest.main()
