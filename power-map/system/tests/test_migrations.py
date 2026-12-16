import re
import unittest
from pathlib import Path


SYSTEM_ROOT = Path(__file__).resolve().parents[1]
REQUIRED_TABLES = {
    "schema_migrations",
    "source_catalog",
    "evidence_sources",
    "source_snapshots",
    "evidence_anchors",
    "entities",
    "entity_aliases",
    "external_identifiers",
    "events",
    "event_participants",
    "event_reforms",
    "relationships",
    "relationship_events",
    "record_evidence",
    "reform_components",
    "claims",
    "claim_evidence",
    "claim_corrections",
    "canonical_manifest_receipts",
    "ingest_runs",
    "source_records",
    "identity_resolutions",
    "review_queue",
    "export_runs",
}


def migration_tables(path: Path) -> set[str]:
    sql = path.read_text(encoding="utf-8")
    return set(re.findall(r"CREATE TABLE(?: IF NOT EXISTS)?\s+([a-z_]+)", sql))


def backend_tables(backend: str) -> set[str]:
    tables: set[str] = set()
    for path in sorted((SYSTEM_ROOT / "migrations" / backend).glob("*.sql")):
        tables.update(migration_tables(path))
    return tables


class MigrationContractTests(unittest.TestCase):
    def test_postgresql_and_sqlite_define_the_same_tables(self):
        postgresql = backend_tables("postgresql")
        sqlite = backend_tables("sqlite")
        self.assertEqual(postgresql, sqlite)
        self.assertTrue(REQUIRED_TABLES.issubset(postgresql))

    def test_postgresql_migration_records_its_version(self):
        sql = (SYSTEM_ROOT / "migrations" / "postgresql" / "0001_initial.sql").read_text(
            encoding="utf-8"
        )
        self.assertIn("VALUES ('0001_initial')", sql)

        product_sql = (
            SYSTEM_ROOT / "migrations" / "postgresql" / "0002_product_ontology.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("VALUES ('0002_product_ontology')", product_sql)

        claim_sql = (
            SYSTEM_ROOT / "migrations" / "postgresql" / "0004_claim_positions.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("VALUES ('0004_claim_positions')", claim_sql)

        supersession_sql = (
            SYSTEM_ROOT
            / "migrations"
            / "postgresql"
            / "0005_source_record_supersession.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("VALUES ('0005_source_record_supersession')", supersession_sql)

        correction_sql = (
            SYSTEM_ROOT
            / "migrations"
            / "postgresql"
            / "0006_claim_corrections.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("VALUES ('0006_claim_corrections')", correction_sql)

        receipt_sql = (
            SYSTEM_ROOT / "migrations" / "postgresql" / "0007_canonical_manifest_receipts.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("VALUES ('0007_canonical_manifest_receipts')", receipt_sql)


if __name__ == "__main__":
    unittest.main()
