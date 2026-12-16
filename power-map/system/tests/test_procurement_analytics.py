import hashlib
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from power_map.austender_apply import (
    apply_approved_manifest,
    approval_confirmation_token,
)
from power_map.db import POWER_MAP_ROOT, initialize
from power_map.procurement_analytics import build_procurement_reconciliation
from power_map.queries import get_procurement_contract, list_procurement_contracts
from power_map.read_models import build_procurement_landscape_model
from tests.test_austender_apply import EXCLUSION, TIMESTAMP, load_json, seed_canonical_dependencies


APPROVED_MANIFEST = (
    POWER_MAP_ROOT
    / "08-procurement-consulting/review/outputs/austender-application-readiness"
    / "austender-procurement-manifest.approved.2026-09-26.json"
)
SCHEMA = (
    POWER_MAP_ROOT
    / "06-phase3/contracts/procurement-landscape.v0.1.0.schema.json"
)


class ProcurementAnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir=POWER_MAP_ROOT / "system/tmp")
        cls.connection = initialize(Path(cls.temp.name) / "procurement.sqlite", timestamp=TIMESTAMP)
        manifest = load_json(APPROVED_MANIFEST)
        seed_canonical_dependencies(cls.connection, manifest)
        manifest_sha = hashlib.sha256(APPROVED_MANIFEST.read_bytes()).hexdigest()
        apply_approved_manifest(
            cls.connection,
            root=POWER_MAP_ROOT.parent,
            approved_manifest_path=APPROVED_MANIFEST,
            exclusion_path=EXCLUSION,
            confirmation_token=approval_confirmation_token(
                manifest["manifest_id"], manifest_sha
            ),
            applied_at=TIMESTAMP,
        )

    @classmethod
    def tearDownClass(cls):
        cls.connection.close()
        cls.temp.cleanup()

    def test_reconciles_workbook_audit_and_canonical_populations(self):
        report = build_procurement_reconciliation(
            self.connection, generated_at=TIMESTAMP
        )
        self.assertEqual(report["status"], "pass", report["failures"])
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["accounting"]["sourceNotices"], 1028)
        self.assertEqual(report["accounting"]["canonicalContractEvents"], 1023)
        self.assertEqual(report["accounting"]["excludedContractNotices"], 5)
        self.assertEqual(report["accounting"]["canonicalRelationships"], 1019)
        self.assertEqual(report["accounting"]["relationshipConsolidations"], 4)
        self.assertEqual(
            report["reportedValueAud"]["originalWorkbook"], "361662797.32"
        )
        self.assertEqual(
            Decimal(report["reportedValueAud"]["canonicalIncluded"])
            + Decimal(report["reportedValueAud"]["excludedHeldNotices"]),
            Decimal(report["reportedValueAud"]["originalWorkbook"]),
        )

    def test_contract_queries_support_identity_date_category_and_value_filters(self):
        exact = get_procurement_contract(self.connection, "cn4163253")["contract"]
        filtered = list_procurement_contracts(
            self.connection,
            agency_id=exact["agency_id"],
            supplier_id=exact["supplier_id"],
            category=exact["category"],
            active_on="2026-01-01",
            min_value_aud=exact["reported_value_aud"],
            max_value_aud=exact["reported_value_aud"],
            limit=2000,
        )
        self.assertIn(
            "CN4163253",
            {item["contract_notice_id"] for item in filtered["contracts"]},
        )
        self.assertTrue(all(item["evidence"] for item in filtered["contracts"]))
        with self.assertRaisesRegex(ValueError, "start_date_from"):
            list_procurement_contracts(
                self.connection,
                start_date_from="2026-06-01",
                start_date_to="2026-01-01",
            )

    def test_read_model_validates_against_versioned_contract(self):
        model = build_procurement_landscape_model(
            self.connection,
            snapshot_date="2026-09-26",
            snapshot_sha256="a" * 64,
            generated_at=TIMESTAMP,
        )
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(model)

        self.assertEqual(model["schemaVersion"], "0.1.0")
        self.assertEqual(model["reconciliation"]["status"], "pass")
        self.assertEqual(model["stats"]["contractNotices"], 1023)
        self.assertEqual(model["stats"]["relationships"], 1019)
        self.assertEqual(model["stats"]["agencies"], 103)
        self.assertEqual(model["stats"]["suppliers"], 217)
        self.assertEqual(model["stats"]["unresolvedSourceRecords"], 11)
        self.assertEqual(len(model["contracts"]), 1023)
        self.assertEqual(len(model["relationships"]), 1019)
        self.assertEqual(len(model["unresolved"]), 11)
        self.assertIn("not actual expenditure", model["controls"]["reported_value"])


if __name__ == "__main__":
    unittest.main()
