import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from power_map.db import POWER_MAP_ROOT, initialize
from power_map.lineage import build_historical_product_lineage_register
from power_map.queries import (
    get_historical_product_outcome,
    list_historical_product_outcomes,
)
from power_map.read_models import build_historical_product_outcomes_model


TIMESTAMP = "2026-09-21T12:00:00Z"


def seed_historical_outcome_fixture(connection):
    for source_id, source_type, title, url, published in (
        (
            "src-results",
            "official_performance_results_workbook",
            "APRA 2021 performance results",
            "https://example.test/results.xlsx",
            "2021-08-31",
        ),
        (
            "src-register",
            "official_historical_register_workbook",
            "APRA 2021 product register",
            "https://example.test/register.xlsx",
            None,
        ),
    ):
        connection.execute(
            """
            INSERT INTO evidence_sources(
                evidence_source_id, catalog_source_id, source_type, authority_tier,
                publisher, title, canonical_url, published_at, retrieved_at,
                snapshot_status, content_hash, archived_location, jurisdictions,
                review_status, created_at, updated_at, notes
            ) VALUES (?, NULL, ?, 1, 'APRA', ?, ?, ?, ?, 'archived', ?, ?, ?,
                      'verified', ?, ?, NULL)
            """,
            (
                source_id,
                source_type,
                title,
                url,
                published,
                TIMESTAMP,
                "sha256:" + ("a" if source_id == "src-results" else "b") * 64,
                f"raw/{source_id}.xlsx",
                connection.json(["AU-COMMONWEALTH"]),
                TIMESTAMP,
                TIMESTAMP,
            ),
        )
    for anchor_id, source_id, locator, paraphrase in (
        ("anc-result-pass", "src-results", "Table 1!A2:C2", "APRA reports Pass*."),
        ("anc-result-fail", "src-results", "Table 1!A3:C3", "APRA reports Fail."),
        ("anc-register-current", "src-register", "Products!A2:I2", "APRA lists PUI 11111111111111."),
        ("anc-register-historical", "src-register", "Products!A3:I3", "APRA lists PUI 22222222222222."),
    ):
        connection.execute(
            """
            INSERT INTO evidence_anchors(
                anchor_id, evidence_source_id, anchor_type, locator, paraphrase,
                verbatim_quote, created_at, extracted_text
            ) VALUES (?, ?, 'row', ?, ?, NULL, ?, NULL)
            """,
            (anchor_id, source_id, locator, paraphrase, TIMESTAMP),
        )
    products = (
        ("ent-product-current", "Current Product", "current", "11111111111111"),
        ("ent-product-historical", "Historical Product", "historical", "22222222222222"),
    )
    for index, (product_id, name, status, pui) in enumerate(products, start=1):
        connection.execute(
            """
            INSERT INTO entities(
                entity_id, entity_type, entity_subtypes, canonical_name, description,
                jurisdictions, tags, status, valid_from, valid_to, review_status,
                confidence, created_at, updated_at, notes
            ) VALUES (?, 'product', ?, ?, NULL, ?, ?, ?, NULL, NULL, 'verified',
                      'high', ?, ?, NULL)
            """,
            (
                product_id,
                connection.json(["mysuper_product"]),
                name,
                connection.json(["AU-COMMONWEALTH"]),
                connection.json(["superannuation"]),
                status,
                TIMESTAMP,
                TIMESTAMP,
            ),
        )
        connection.execute(
            """
            INSERT INTO external_identifiers(
                external_identifier_id, entity_id, system, value, normalized_value,
                valid_from, valid_to, created_at
            ) VALUES (?, ?, 'apra_product_unique_identifier', ?, ?, NULL, NULL, ?)
            """,
            (f"xid-product-{index}", product_id, pui, pui, TIMESTAMP),
        )
        connection.execute(
            """
            INSERT INTO record_evidence(record_kind, record_id, evidence_source_id, anchor_id)
            VALUES ('entity', ?, 'src-register', ?)
            """,
            (
                product_id,
                "anc-register-current" if status == "current" else "anc-register-historical",
            ),
        )
    events = (
        (
            "evt-result-pass",
            "ent-product-current",
            "11111111111111",
            "Historical Pass Label",
            "Pass*",
            "pass",
            True,
            "exact_fund_and_product_name",
            "high",
            "anc-result-pass",
        ),
        (
            "evt-result-fail",
            "ent-product-historical",
            "22222222222222",
            "Historical Product",
            "Fail",
            "fail",
            False,
            "same_fund_unique_product_type_reviewed_label_variant",
            "medium",
            "anc-result-fail",
        ),
    )
    for row_number, (
        event_id,
        product_id,
        pui,
        historical_name,
        published_result,
        result,
        short_history,
        match_method,
        confidence,
        anchor_id,
    ) in enumerate(events, start=2):
        attributes = {
            "aggregate_event_id": "evt-aggregate",
            "historical_product_name": historical_name,
            "historical_product_type": "Generic",
            "historical_result_source_row": row_number,
            "historical_rse": "Example RSE",
            "identity_decision_set": "apra-2021-performance-result-product-identities",
            "identity_match_method": match_method,
            "pass_due_to_short_history": short_history,
            "product_unique_identifier": pui,
            "published_result_indicator": published_result,
            "result": result,
        }
        connection.execute(
            """
            INSERT INTO events(
                event_id, event_type, name, description, event_date, event_end_date,
                date_precision, decision_stage, jurisdictions, outcome_status,
                review_status, confidence, created_at, updated_at, notes, attributes
            ) VALUES (?, 'test_result', ?, NULL, '2021-08-31', NULL, 'day',
                      'implementation', ?, 'completed', 'verified', ?, ?, ?, NULL, ?)
            """,
            (
                event_id,
                historical_name + " result",
                connection.json(["AU-COMMONWEALTH"]),
                confidence,
                TIMESTAMP,
                TIMESTAMP,
                connection.json(attributes),
            ),
        )
        connection.execute(
            "INSERT INTO event_participants(event_id, entity_id, role) VALUES (?, ?, 'tested_product')",
            (event_id, product_id),
        )
        connection.execute(
            """
            INSERT INTO record_evidence(record_kind, record_id, evidence_source_id, anchor_id)
            VALUES ('event', ?, 'src-results', ?)
            """,
            (event_id, anchor_id),
        )
    connection.commit()


class HistoricalOutcomeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(
            Path(self.directory.name) / "historical.sqlite",
            timestamp=TIMESTAMP,
        )
        seed_historical_outcome_fixture(self.connection)

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()

    def test_filters_and_preserves_non_inference_boundary(self):
        full = list_historical_product_outcomes(self.connection)
        absent = list_historical_product_outcomes(
            self.connection,
            result="fail",
            current_presence="not_present_in_current_snapshot",
            product_type="generic",
            match_confidence="medium",
        )
        self.assertEqual(full["matched_count"], 2)
        self.assertEqual(absent["matched_count"], 1)
        self.assertEqual(absent["outcomes"][0]["product_unique_identifier"], "22222222222222")
        self.assertIsNone(absent["outcomes"][0]["current_product_name"])
        self.assertEqual(
            {item["evidence_kind"] for item in absent["outcomes"][0]["evidence"]},
            {"outcome", "product_identity"},
        )
        self.assertIn("does not establish closure", absent["controls"]["continuity"])

    def test_profile_requires_one_stable_identifier(self):
        profile = get_historical_product_outcome(
            self.connection,
            product_unique_identifier="11111111111111",
        )
        self.assertEqual(profile["outcome"]["event_id"], "evt-result-pass")
        self.assertEqual(profile["outcome"]["published_result_indicator"], "Pass*")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            get_historical_product_outcome(self.connection)

    def test_read_model_validates_against_versioned_schema(self):
        model = build_historical_product_outcomes_model(
            self.connection,
            snapshot_date="2026-09-21",
            snapshot_sha256="c" * 64,
        )
        schema = json.loads(
            (
                POWER_MAP_ROOT
                / "06-phase3"
                / "contracts"
                / "historical-product-outcomes.v0.1.0.schema.json"
            ).read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(model)
        self.assertEqual(model["stats"]["total"], 2)
        self.assertEqual(model["stats"]["passDueToShortHistory"], 1)
        self.assertEqual(model["stats"]["presentInCurrentSnapshot"], 1)
        self.assertEqual(model["stats"]["notPresentInCurrentSnapshot"], 1)

    def test_lineage_register_contains_only_unresolved_absence_candidates(self):
        register = build_historical_product_lineage_register(
            self.connection,
            snapshot_date="2026-09-21",
            snapshot_sha256="d" * 64,
            generated_at=TIMESTAMP,
        )
        schema = json.loads(
            (
                POWER_MAP_ROOT
                / "01-ontology"
                / "schemas"
                / "historical_product_lineage_research.schema.v0.1.0.json"
            ).read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(register)
        self.assertEqual(register["counts"], {"candidates": 1, "pending": 1, "evidence_backed": 0})
        self.assertEqual(register["items"][0]["product_unique_identifier"], "22222222222222")
        self.assertEqual(register["items"][0]["lineage_events"], [])


if __name__ == "__main__":
    unittest.main()
