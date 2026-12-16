import os
import tempfile
import unittest
import uuid
from pathlib import Path

try:
    import psycopg
    from psycopg import sql
except ImportError:  # pragma: no cover - permits SQLite-only test installs
    psycopg = None
    sql = None

from power_map.db import initialize, transactional
from power_map.claim_corrections import (
    apply_claim_correction,
    build_claim_correction_manifest,
    claim_state,
)
from power_map.queries import (
    compare_actor_positions,
    get_entity_profile,
    list_reforms,
    search_entities,
    trace_claim_evidence,
)
from power_map.workflow import build_demo
from tests.test_queries import (
    ACTOR_A_ID,
    ACTOR_B_ID,
    CLAIM_A_ONE,
    REFORM_ID,
    TIMESTAMP,
    seed_query_fixture,
)


POSTGRES_TEST_URL = os.environ.get("POWER_MAP_TEST_DATABASE_URL")


@unittest.skipUnless(
    POSTGRES_TEST_URL and psycopg,
    "set POWER_MAP_TEST_DATABASE_URL and install the postgres extra",
)
class PostgreSQLWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.schema = f"power_map_test_{uuid.uuid4().hex}"
        self.admin = psycopg.connect(POSTGRES_TEST_URL, autocommit=True)
        self.admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))

    def tearDown(self):
        self.admin.execute(
            sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(self.schema))
        )
        self.admin.close()

    def test_postgresql_end_to_end_matches_sqlite_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            postgres_result = build_demo(
                database_target=POSTGRES_TEST_URL,
                schema=self.schema,
                data_root=root / "postgres-data",
                output_dir=root / "postgres-export",
            )
            sqlite_result = build_demo(
                database_target=root / "sqlite.db",
                data_root=root / "sqlite-data",
                output_dir=root / "sqlite-export",
            )

            self.assertEqual(postgres_result["sha256"], sqlite_result["sha256"])
            self.assertEqual(
                (root / "postgres-export" / "canonical-snapshot.json").read_bytes(),
                (root / "sqlite-export" / "canonical-snapshot.json").read_bytes(),
            )
            self.assertEqual(
                (root / "postgres-export" / "ingest-audit.json").read_bytes(),
                (root / "sqlite-export" / "ingest-audit.json").read_bytes(),
            )

            connection = initialize(
                POSTGRES_TEST_URL,
                timestamp="2026-09-10T16:00:00Z",
                schema=self.schema,
            )
            try:
                self.assertEqual(connection.backend, "postgresql")
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) AS count FROM entities").fetchone()["count"],
                    6,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT version FROM schema_migrations ORDER BY version"
                    ).fetchall(),
                    [
                        {"version": "0001_initial"},
                        {"version": "0002_product_ontology"},
                        {"version": "0003_policy_evidence"},
                        {"version": "0004_claim_positions"},
                        {"version": "0005_source_record_supersession"},
                        {"version": "0006_claim_corrections"},
                        {"version": "0007_canonical_manifest_receipts"},
                    ],
                )

                @transactional
                def failing_operation(repository):
                    repository.execute(
                        """
                        INSERT INTO entity_type_vocabulary(entity_type, definition)
                        VALUES (?, ?)
                        """,
                        ("postgres_rollback_sentinel", "This row must be rolled back"),
                    )
                    raise RuntimeError("postgres transaction sentinel")

                with self.assertRaisesRegex(RuntimeError, "transaction sentinel"):
                    failing_operation(connection)
                self.assertIsNone(
                    connection.execute(
                        "SELECT entity_type FROM entity_type_vocabulary WHERE entity_type = ?",
                        ("postgres_rollback_sentinel",),
                    ).fetchone()
                )
            finally:
                connection.close()

    def test_postgresql_query_contract_matches_sqlite_semantics(self):
        connection = initialize(
            POSTGRES_TEST_URL,
            timestamp=TIMESTAMP,
            schema=self.schema,
        )
        try:
            seed_query_fixture(connection)
            self.assertEqual(
                search_entities(connection, "ATC")["entities"][0]["entity_id"],
                ACTOR_A_ID,
            )
            self.assertEqual(list_reforms(connection)["reforms"][0]["entity_id"], REFORM_ID)
            self.assertEqual(
                get_entity_profile(connection, ACTOR_A_ID, as_of="2026-07-01")["counts"][
                    "relationships"
                ],
                0,
            )
            comparison = compare_actor_positions(
                connection,
                REFORM_ID,
                [ACTOR_A_ID, ACTOR_B_ID],
            )
            self.assertEqual(
                comparison["classification_counts"],
                {"aligned": 1, "divergent": 1, "unrecorded": 1},
            )
            evidence = trace_claim_evidence(connection, CLAIM_A_ONE)
            self.assertEqual(evidence["evidence"][0]["locator"], "page 4")
            self.assertEqual(
                evidence["evidence"][0]["published_at"],
                "2026-03-01",
            )
        finally:
            connection.close()

    def test_postgresql_claim_correction_preserves_both_versions(self):
        connection = initialize(
            POSTGRES_TEST_URL,
            timestamp=TIMESTAMP,
            schema=self.schema,
        )
        try:
            seed_query_fixture(connection)
            predecessor = claim_state(connection, CLAIM_A_ONE)["claim"]
            replacement_id = "clm-33333333333333333333333333333333"
            manifest = build_claim_correction_manifest(
                connection,
                predecessor_claim_id=CLAIM_A_ONE,
                replacement={
                    "claim_id": replacement_id,
                    "claimant_id": predecessor["claimant_id"],
                    "reform_id": predecessor["reform_id"],
                    "component_id": predecessor["component_id"],
                    "submission_event_id": predecessor["submission_event_id"],
                    "claim_kind": predecessor["claim_kind"],
                    "stance": "conditional",
                    "statement": "PostgreSQL correction successor.",
                    "reasons": ["Backend parity"],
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
                },
                reason_code="interpretation_correction",
                rationale="Verify non-destructive PostgreSQL correction semantics.",
                generated_at="2026-09-17T16:30:00Z",
                approved=True,
                reviewer="postgres test reviewer",
                authorization_note="Approved in an isolated test schema.",
            )
            receipt = apply_claim_correction(
                connection,
                manifest,
                applied_at="2026-09-17T16:31:00Z",
            )
            self.assertEqual(receipt["replacement_claim_id"], replacement_id)
            self.assertEqual(
                connection.execute(
                    "SELECT review_status FROM claims WHERE claim_id = ?", (CLAIM_A_ONE,)
                ).fetchone()["review_status"],
                "superseded",
            )
            self.assertEqual(
                connection.execute(
                    "SELECT review_status FROM claims WHERE claim_id = ?", (replacement_id,)
                ).fetchone()["review_status"],
                "verified",
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) AS count FROM claim_corrections").fetchone()[
                    "count"
                ],
                1,
            )
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
