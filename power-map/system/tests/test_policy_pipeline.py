import hashlib
import importlib.util
import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from io import BytesIO
from pathlib import Path

from pypdf import PdfWriter

from power_map.adapters.base import AdapterError, AdapterResult, CandidateRecord
from power_map.adapters.policy_document import PolicyDocumentAdapter
from power_map.adapters.treasury_capture import TreasuryConsultationCaptureAdapter
from power_map.apra_2021_crosswalk import normal_name
from power_map.db import initialize
from power_map.evidence import search_evidence_anchors
from power_map.fixture_loader import load_fixture
from power_map.ids import claim_id_from_external, derived_event_id, reform_component_id
from power_map.pipeline import ingest_result, register_snapshot
from power_map.review import supersede_review_items
from power_map.review_batch import (
    apply_review_batch,
    build_source_claim_review_batch,
    build_source_event_review_batch,
)
from power_map.snapshot import capture_bytes
from power_map.submission_batch import validate_submission_batch_manifest
from power_map.workflow import PHASE0_FIXTURE


class PolicyAdapterTests(unittest.TestCase):
    def test_extracts_a_hash_locked_page_anchor(self):
        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.write(output)
        payload = output.getvalue()
        package = {
            "package_version": "0.1.0",
            "package_id": "test-policy-package",
            "expected_sha256": hashlib.sha256(payload).hexdigest(),
            "title": "Test document",
            "records": [
                {
                    "source_external_key": "entity:test",
                    "proposed_record_type": "entity",
                    "source_anchor": {
                        "pdf_page": 1,
                        "locator": "PDF p. 1",
                        "required_terms": [],
                        "paraphrase": "The page supports the test record.",
                    },
                    "payload": {"canonical_name": "Test"},
                }
            ],
        }
        result = PolicyDocumentAdapter().parse(payload, package=package)
        self.assertEqual(result.source_metadata["anchored_pages"], [1])
        self.assertEqual(result.records[0].payload["source_anchor"]["locator"], "PDF p. 1")

    def test_extracts_multiple_page_anchors(self):
        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.add_blank_page(width=612, height=792)
        writer.write(output)
        payload = output.getvalue()
        package = {
            "package_version": "0.1.0",
            "package_id": "test-multi-page-package",
            "expected_sha256": hashlib.sha256(payload).hexdigest(),
            "records": [
                {
                    "source_external_key": "claim:test:multi-page",
                    "proposed_record_type": "claim",
                    "source_anchors": [
                        {"pdf_page": 1, "locator": "PDF p. 1", "required_terms": []},
                        {"pdf_page": 2, "locator": "PDF p. 2", "required_terms": []},
                    ],
                    "payload": {"stance": "supports", "statement": "Test claim"},
                }
            ],
        }
        result = PolicyDocumentAdapter().parse(payload, package=package)
        self.assertEqual(result.source_metadata["anchored_pages"], [1, 2])
        self.assertNotIn("source_anchor", result.records[0].payload)
        self.assertEqual(
            [anchor["locator"] for anchor in result.records[0].payload["source_anchors"]],
            ["PDF p. 1", "PDF p. 2"],
        )

    def test_rejects_ambiguous_singular_and_plural_anchors(self):
        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.write(output)
        payload = output.getvalue()
        package = {
            "package_version": "0.1.0",
            "package_id": "test-ambiguous-anchor-package",
            "expected_sha256": hashlib.sha256(payload).hexdigest(),
            "records": [
                {
                    "source_external_key": "claim:test:ambiguous",
                    "proposed_record_type": "claim",
                    "source_anchor": {"pdf_page": 1},
                    "source_anchors": [{"pdf_page": 1}],
                    "payload": {"stance": "supports", "statement": "Test claim"},
                }
            ],
        }
        with self.assertRaisesRegex(AdapterError, "cannot declare both"):
            PolicyDocumentAdapter().parse(payload, package=package)

    def test_accepts_a_claim_proposal(self):
        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.write(output)
        payload = output.getvalue()
        package = {
            "package_version": "0.1.0",
            "package_id": "test-claim-package",
            "expected_sha256": hashlib.sha256(payload).hexdigest(),
            "records": [
                {
                    "source_external_key": "claim:test",
                    "proposed_record_type": "claim",
                    "source_anchor": {"pdf_page": 1, "required_terms": []},
                    "payload": {"stance": "supports", "statement": "Test claim"},
                }
            ],
        }
        result = PolicyDocumentAdapter().parse(payload, package=package)
        self.assertEqual(result.records[0].proposed_record_type, "claim")

    def test_parses_rendered_treasury_timeline_as_events(self):
        capture = {
            "url": "https://consult.treasury.gov.au/c2026-763205",
            "h1": "Strengthening the superannuation performance test",
            "bodyText": (
                "Opened 7 May 2026. Closed 19 June 2026. "
                "adjust benchmarks for emerging and alternative assets; "
                "assess risk‑adjusted returns; review the benchmarks on a regular basis; "
                "extend the test to more superannuation products."
            ),
            "capture_method": "test",
            "captured_at": "2026-09-14T00:00:00Z",
        }
        result = TreasuryConsultationCaptureAdapter().parse(json.dumps(capture).encode())
        events = [record for record in result.records if record.proposed_record_type == "event"]
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0].payload["event_date"], "2026-05-07")
        self.assertEqual(events[1].payload["event_date"], "2026-06-19")


class EvidenceSearchTests(unittest.TestCase):
    def test_normalizes_postgresql_dates_for_json_output(self):
        class Cursor:
            def fetchall(self):
                return [
                    {
                        "published_at": date(2026, 5, 7),
                        "retrieved_at": datetime(2026, 9, 14, tzinfo=timezone.utc),
                    }
                ]

        class Connection:
            def execute(self, statement, parameters):
                return Cursor()

        result = search_evidence_anchors(Connection(), "performance test")
        self.assertEqual(result[0]["published_at"], "2026-05-07")
        self.assertEqual(result[0]["retrieved_at"], "2026-09-14T00:00:00Z")


class EventReviewBatchTests(unittest.TestCase):
    def test_applies_a_source_event_with_reform_and_evidence_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            connection = initialize(root / "test.sqlite", timestamp="2026-09-14T00:00:00Z")
            try:
                load_fixture(connection, PHASE0_FIXTURE)
                scope_id = "test-source-event"
                event_id = derived_event_id("test", "policy-notice")
                result = AdapterResult(
                    source_metadata={"scope_id": scope_id, "published_at": "2026-09-13"},
                    records=[
                        CandidateRecord(
                            source_external_key="event:policy-notice",
                            proposed_record_type="event",
                            payload={
                                "event_id": event_id,
                                "event_type": "policy_notice",
                                "name": "Test policy notice",
                                "description": None,
                                "event_date": "2026-09-13",
                                "event_end_date": None,
                                "date_precision": "day",
                                "decision_stage": "review",
                                "participant_external_ids": [
                                    {
                                        "system": "treasury_consultation_id",
                                        "value": "c2026-763205",
                                        "role": "subject",
                                    }
                                ],
                                "reform_external_ids": [
                                    {"system": "treasury_consultation_id", "value": "c2026-763205"}
                                ],
                                "jurisdictions": ["AU-COMMONWEALTH"],
                                "outcome_status": "published",
                                "confidence": "high",
                                "attributes": {"test": True},
                                "source_anchor": {
                                    "anchor_type": "section",
                                    "locator": "Test section",
                                    "paraphrase": "Supports the event.",
                                    "extracted_text": "A test policy notice was published.",
                                },
                            },
                        )
                    ],
                )
                manifest = capture_bytes(
                    b"test source",
                    data_root=root / "data",
                    catalog_source_id="src-performance-test-consultation-2026",
                    canonical_url="https://consult.treasury.gov.au/c2026-763205",
                    retrieved_at="2026-09-14T00:00:00Z",
                    content_type="text/plain",
                    adapter_name="test_policy_event",
                    adapter_version="0.1.0",
                    metadata=result.source_metadata,
                )
                register_snapshot(
                    connection,
                    manifest,
                    source_type="test",
                    timestamp="2026-09-14T00:00:00Z",
                )
                ingest_result(
                    connection,
                    adapter_name="test_policy_event",
                    adapter_version="0.1.0",
                    manifest=manifest,
                    result=result,
                    timestamp="2026-09-14T00:00:00Z",
                )
                batch = build_source_event_review_batch(
                    connection,
                    scope_id=scope_id,
                    adapter_name="test_policy_event",
                    expected_event_count=1,
                    generated_at="2026-09-14T00:01:00Z",
                    approved=True,
                    reviewer="test reviewer",
                    authorization_note="Test owner approved.",
                )
                receipt = apply_review_batch(
                    connection, batch, applied_at="2026-09-14T00:02:00Z"
                )
                self.assertEqual(receipt["counts"], {"create": 1})
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM event_reforms WHERE event_id = ?", (event_id,)
                    ).fetchone()[0],
                    1,
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM record_evidence WHERE record_kind = 'event' AND record_id = ?",
                        (event_id,),
                    ).fetchone()[0],
                    1,
                )
            finally:
                connection.close()


class ClaimReviewBatchTests(unittest.TestCase):
    def test_applies_a_component_claim_with_submission_and_evidence_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            timestamp = "2026-09-14T00:00:00Z"
            connection = initialize(root / "test.sqlite", timestamp=timestamp)
            try:
                load_fixture(connection, PHASE0_FIXTURE)
                reform_id = "ent-reform-strengthen-performance-test-2026"
                component_key = "risk_adjusted_returns"
                component_id = reform_component_id(reform_id, component_key)
                connection.execute(
                    """
                    INSERT INTO reform_components(
                        component_id, reform_id, component_key, name, description,
                        sort_order, status, review_status, source_anchor_id,
                        created_at, updated_at, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        component_id, reform_id, component_key, "Risk-adjusted returns", None,
                        1, "proposed", "verified", "anc-2026-consultation-scope",
                        timestamp, timestamp, "Test component",
                    ),
                )
                connection.commit()

                scope_id = "test-source-claim"
                event_id = derived_event_id("test", "submission")
                claim_id = claim_id_from_external("test", "submission:risk")
                result = AdapterResult(
                    source_metadata={"scope_id": scope_id, "published_at": "2026-09-13"},
                    records=[
                        CandidateRecord(
                            source_external_key="event:submission",
                            proposed_record_type="event",
                            payload={
                                "event_id": event_id,
                                "event_type": "submission_made",
                                "name": "Test submission",
                                "event_date": "2026-09-13",
                                "date_precision": "day",
                                "decision_stage": "consultation",
                                "participant_external_ids": [
                                    {
                                        "system": "treasury_consultation_id",
                                        "value": "c2026-763205",
                                        "role": "submitter",
                                    }
                                ],
                                "reform_external_ids": [
                                    {"system": "treasury_consultation_id", "value": "c2026-763205"}
                                ],
                                "jurisdictions": ["AU-COMMONWEALTH"],
                                "outcome_status": "completed",
                                "source_anchor": {"locator": "Event", "extracted_text": "Test"},
                            },
                        ),
                        CandidateRecord(
                            source_external_key="claim:submission:risk",
                            proposed_record_type="claim",
                            payload={
                                "claim_id": claim_id,
                                "claimant_external_ids": [
                                    {"system": "treasury_consultation_id", "value": "c2026-763205"}
                                ],
                                "reform_external_ids": [
                                    {"system": "treasury_consultation_id", "value": "c2026-763205"}
                                ],
                                "component_key": component_key,
                                "submission_event_id": event_id,
                                "claim_kind": "position",
                                "stance": "conditional",
                                "statement": "Support subject to design safeguards.",
                                "reasons": ["Test reason"],
                                "valid_from": "2026-09-13",
                                "assertion_type": "declared",
                                "confidence": "high",
                                "source_anchors": [
                                    {"locator": "Claim summary", "extracted_text": "Test"},
                                    {"locator": "Claim reasons", "extracted_text": "Reason"},
                                ],
                            },
                        ),
                    ],
                )
                manifest = capture_bytes(
                    b"test claim source",
                    data_root=root / "data",
                    catalog_source_id="src-performance-test-consultation-2026",
                    canonical_url="https://consult.treasury.gov.au/c2026-763205",
                    retrieved_at=timestamp,
                    content_type="text/plain",
                    adapter_name="test_policy_claim",
                    adapter_version="0.2.0",
                    metadata=result.source_metadata,
                )
                register_snapshot(connection, manifest, source_type="test", timestamp=timestamp)
                ingest_result(
                    connection,
                    adapter_name="test_policy_claim",
                    adapter_version="0.2.0",
                    manifest=manifest,
                    result=result,
                    timestamp=timestamp,
                )
                event_batch = build_source_event_review_batch(
                    connection,
                    scope_id=scope_id,
                    adapter_name="test_policy_claim",
                    expected_event_count=1,
                    generated_at="2026-09-14T00:01:00Z",
                    approved=True,
                    reviewer="test reviewer",
                    authorization_note="Test owner approved.",
                )
                apply_review_batch(connection, event_batch, applied_at="2026-09-14T00:02:00Z")
                claim_batch = build_source_claim_review_batch(
                    connection,
                    scope_id=scope_id,
                    adapter_name="test_policy_claim",
                    expected_claim_count=1,
                    generated_at="2026-09-14T00:03:00Z",
                    approved=True,
                    reviewer="test reviewer",
                    authorization_note="Test owner approved.",
                )
                receipt = apply_review_batch(
                    connection, claim_batch, applied_at="2026-09-14T00:04:00Z"
                )
                self.assertEqual(receipt["counts"], {"create": 1})
                claim = connection.execute(
                    "SELECT * FROM claims WHERE claim_id = ?", (claim_id,)
                ).fetchone()
                self.assertEqual(claim["component_id"], component_id)
                self.assertEqual(claim["submission_event_id"], event_id)
                self.assertEqual(
                    connection.execute(
                        "SELECT COUNT(*) FROM claim_evidence WHERE claim_id = ?", (claim_id,)
                    ).fetchone()[0],
                    2,
                )
            finally:
                connection.close()


class ReviewSupersessionTests(unittest.TestCase):
    def test_supersedes_an_open_item_without_deleting_its_source_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            timestamp = "2026-09-16T00:00:00Z"
            connection = initialize(root / "test.sqlite", timestamp=timestamp)
            try:
                load_fixture(connection, PHASE0_FIXTURE)
                result = AdapterResult(
                    source_metadata={"scope_id": "supersession-test"},
                    records=[
                        CandidateRecord(
                            source_external_key="claim:superseded",
                            proposed_record_type="claim",
                            payload={
                                "stance": "supports",
                                "statement": "Superseded test claim",
                                "source_anchor": {
                                    "locator": "Test anchor",
                                    "extracted_text": "Test",
                                },
                            },
                        )
                    ],
                )
                manifest = capture_bytes(
                    b"supersession test",
                    data_root=root / "data",
                    catalog_source_id="src-performance-test-consultation-2026",
                    canonical_url="https://consult.treasury.gov.au/c2026-763205",
                    retrieved_at=timestamp,
                    content_type="text/plain",
                    adapter_name="test_supersession",
                    adapter_version="0.1.0",
                    metadata=result.source_metadata,
                )
                register_snapshot(connection, manifest, source_type="test", timestamp=timestamp)
                ingest_result(
                    connection,
                    adapter_name="test_supersession",
                    adapter_version="0.1.0",
                    manifest=manifest,
                    result=result,
                    timestamp=timestamp,
                )
                item = connection.execute(
                    "SELECT queue_item_id, source_record_id FROM review_queue WHERE status = 'open'"
                ).fetchone()
                count = supersede_review_items(
                    connection,
                    [item["queue_item_id"]],
                    reviewer="test reviewer",
                    timestamp="2026-09-16T00:01:00Z",
                    notes="Replaced by corrected extraction.",
                )
                self.assertEqual(count, 1)
                self.assertEqual(
                    connection.execute(
                        "SELECT status FROM review_queue WHERE queue_item_id = ?",
                        (item["queue_item_id"],),
                    ).fetchone()[0],
                    "superseded",
                )
                self.assertEqual(
                    connection.execute(
                        "SELECT resolution_status FROM source_records WHERE source_record_id = ?",
                        (item["source_record_id"],),
                    ).fetchone()[0],
                    "superseded",
                )
            finally:
                connection.close()


class CrosswalkTests(unittest.TestCase):
    def test_name_normalization_is_explicit_and_conservative(self):
        self.assertEqual(normal_name("  Fund\u00a0Name  "), "fund name")
        self.assertNotEqual(normal_name("Fund Name"), normal_name("Fund Name (Closed)"))


class SubmissionBatchTests(unittest.TestCase):
    def test_validates_the_2026_submission_pilot_batch_index(self):
        path = (
            Path(__file__).resolve().parents[2]
            / "05-phase2"
            / "reform"
            / "submission-position-pilot.v0.1.0.json"
        )
        result = validate_submission_batch_manifest(path)
        self.assertEqual(result["status"], "valid")
        self.assertEqual(
            result["totals"],
            {"sources": 5, "entity": 5, "event": 5, "relationship": 4, "claim": 18},
        )

    def test_validates_the_2026_access_completion_batch_index(self):
        project_root = Path(__file__).resolve().parents[2]
        path = (
            project_root
            / "05-phase2"
            / "reform"
            / "submission-position-access-completion.v0.1.0.json"
        )
        result = validate_submission_batch_manifest(path)
        self.assertEqual(result["status"], "valid")
        self.assertEqual(
            result["totals"],
            {"sources": 2, "entity": 1, "event": 2, "relationship": 2, "claim": 8},
        )

    def test_access_completion_packages_are_reproducible_and_parse_archived_pdfs(self):
        project_root = Path(__file__).resolve().parents[2]
        builder_path = (
            project_root
            / "05-phase2"
            / "reform"
            / "build_submission_access_completion_packages.py"
        )
        specification = importlib.util.spec_from_file_location(
            "access_completion_builder", builder_path
        )
        self.assertIsNotNone(specification)
        module = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(module)

        expected_pages = {
            "asfa-performance-test-submission-2026": [2, 3, 5, 9, 10, 12, 13],
            "australiansuper-performance-test-submission-2026": [1, 2, 3, 4, 5, 6],
        }
        expected_counts = {
            "asfa-performance-test-submission-2026": 7,
            "australiansuper-performance-test-submission-2026": 6,
        }
        for source in module.SOURCES:
            package_path = module.PACKAGE_DIR / f"{source['package_id']}.package.json"
            package = json.loads(package_path.read_text(encoding="utf-8"))
            expected_package = {
                "package_version": "0.1.0",
                "package_id": source["package_id"],
                "title": source["title"],
                "catalog_source_id": source["catalog_source_id"],
                "canonical_url": source["canonical_url"],
                "source_type": "consultation_submission",
                "published_at": source["published_at"],
                "expected_sha256": source["sha256"],
                "records": module.build_records(source),
            }
            self.assertEqual(package, expected_package)
            digest = source["sha256"]
            pdf_path = (
                project_root
                / "system"
                / "data"
                / "raw"
                / source["catalog_source_id"]
                / "2026"
                / "09"
                / digest[:2]
                / f"{digest}.pdf"
            )
            result = PolicyDocumentAdapter().parse(pdf_path.read_bytes(), package=package)
            self.assertEqual(result.source_metadata["anchored_pages"], expected_pages[source["package_id"]])
            self.assertEqual(len(result.records), expected_counts[source["package_id"]])


if __name__ == "__main__":
    unittest.main()
