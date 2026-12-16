"""Offline positive and adversarial tests for the draft research prototype.

Normal reruns print results and leave all packet files unchanged. An explicit
--write-receipt writes the fixed compatibility-results.json only before sealing.
Existing sources, parent packets, global schemas and databases are never changed.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import tempfile
import unittest
from unittest.mock import patch

import validate_research_packet as v


def require_unsealed_receipt_destination(directory):
    seal = Path(directory) / "packet-lock.json"
    v.require(not seal.exists() and not seal.is_symlink(), "Receipt write refused: packet is sealed")


def write_draft_receipt(receipt, directory):
    require_unsealed_receipt_destination(directory)
    target = Path(directory) / "compatibility-results.json"
    v.require(not target.is_symlink(), "Receipt target symlink forbidden")
    target.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")


class ResearchContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = v.load_parent()
        cls.original = v.read(v.EXAMPLE)

    def setUp(self):
        self.packet = copy.deepcopy(self.original)

    def row(self, seed):
        return next(r for r in self.packet["records"] if r["seed_record_key"] == seed)

    def rejected(self, example=False):
        with self.assertRaises(ValueError):
            if example:
                v.validate_example(self.packet, self.parent)
            else:
                v.validate_packet(self.packet)

    def test_accept_exact_partial_seed_demonstration(self):
        result = v.validate_example(self.packet, self.parent)
        self.assertEqual(result["evidence_states"], {"source_backed_partial": 10, "blocked_evidence": 2})
        self.assertEqual(result["source_snapshots_verified"], 4)

    def test_accept_sector_neutral_inventory_names(self):
        self.packet["case_label"] = "Synthetic unrelated institutional study"
        mapping = {s["source_ref"]: f"local:source:generic-{n}" for n, s in enumerate(self.packet["source_refs"])}
        def relabel(value):
            if isinstance(value, str):
                return mapping.get(value, value)
            if isinstance(value, list):
                return [relabel(x) for x in value]
            if isinstance(value, dict):
                return {k: relabel(x) for k, x in value.items()}
            return value
        self.packet = relabel(self.packet)
        for n, source in enumerate(self.packet["source_refs"]):
            source["inventory_key"] = f"registry-record-{n}"
        v.validate_packet(self.packet)

    def test_accept_nullable_unresolved_identity_candidate(self):
        self.assertEqual(len(self.packet["identity_candidates"]), 1)
        candidate = self.packet["identity_candidates"][0]
        self.assertIsNone(candidate["proposed_category"])
        self.assertIsNone(candidate["candidate_role"])
        self.assertIsNone(candidate["canonical_mapping"])
        self.assertEqual(len(candidate["supporting_research_ids"]), 3)
        v.validate_packet(self.packet)

    def test_reject_canonical_identity_mapping(self):
        self.packet["identity_candidates"][0]["canonical_mapping"] = "ent-invented"
        self.rejected()

    def test_reject_unbacked_identity_label(self):
        self.packet["identity_candidates"][0]["reported_label"] = "Synthetic unsupported identity"
        self.rejected()

    def test_reject_broken_identity_support(self):
        self.packet["identity_candidates"][0]["supporting_research_ids"] = ["local:research:missing"]
        self.rejected()

    def test_reject_missing_reverse_identity_binding(self):
        self.row("T01")["identity_refs"] = []
        self.rejected()

    def test_accept_duplicate_content_aliases_not_duplicate_ids(self):
        sources = {s["inventory_key"]: s for s in self.packet["source_refs"]}
        self.assertEqual(sources["W12"]["content_sha256"], sources["W115"]["content_sha256"])
        v.validate_packet(self.packet)

    def test_accept_all_explicit_unknown_fields(self):
        self.assertIsNone(self.row("T02")["payload"]["territorial_scope"])
        self.assertIsNone(self.row("T09")["payload"]["dependencies"])
        self.assertIsNone(self.row("T11")["payload"]["visual_reviewed_at"])
        v.validate_packet(self.packet)

    def test_reject_import_flag(self):
        self.packet["controls"]["import_ready"] = True
        self.rejected()

    def test_reject_production_authorization(self):
        self.packet["controls"]["production_extraction_authorized"] = True
        self.rejected()

    def test_reject_new_source_extraction_flag(self):
        self.packet["controls"]["new_source_extraction"] = True
        self.rejected()

    def test_reject_canonical_record_id(self):
        self.row("T01")["research_id"] = "ent-fabricated-actor"
        self.rejected()

    def test_reject_canonical_attribution_enum_substitution(self):
        self.row("T01")["attribution_basis"] = "observed"
        self.rejected()

    def test_reject_extra_root_property(self):
        self.packet["canonical_manifest"] = {}
        self.rejected()

    def test_reject_extra_payload_property(self):
        self.row("T06")["payload"]["claimant_id"] = "ent-fabricated-person"
        self.rejected()

    def test_reject_missing_required_unknown_field(self):
        del self.row("T02")["payload"]["delegation_reported_date"]
        self.rejected()

    def test_reject_nonexistent_calendar_date(self):
        self.row("T01")["payload"]["decision_reported_date"] = "2021-02-31"
        self.rejected()

    def test_reject_duplicate_source_id(self):
        self.packet["source_refs"].append(copy.deepcopy(self.packet["source_refs"][0]))
        self.rejected()

    def test_reject_duplicate_research_id(self):
        self.packet["records"][1]["research_id"] = self.packet["records"][0]["research_id"]
        self.rejected()

    def test_reject_missing_source_anchor_reference(self):
        self.row("T01")["anchors"][0]["source_ref"] = "local:source:missing"
        self.rejected()

    def test_reject_anchor_hash_drift(self):
        self.row("T01")["anchors"][0]["content_sha256"] = "0" * 64
        self.rejected()

    def test_reject_anchor_page_out_of_range(self):
        self.row("T01")["anchors"][0]["pdf_page"] = 999999
        self.rejected()

    def test_reject_held_source_claiming_snapshot(self):
        s = next(s for s in self.packet["source_refs"] if s["inventory_key"] == "W65")
        s["content_sha256"] = "0" * 64
        s["snapshot_reference"] = "synthetic-snapshot"
        self.rejected()

    def test_reject_held_anchor_claiming_review(self):
        self.row("T06")["anchors"][0]["text_check"] = "read_from_retained_source"
        self.rejected()

    def test_reject_invented_resident_document(self):
        self.row("T06")["payload"]["document_local_key"] = "local:document:invented"
        self.rejected()

    def test_reject_invented_resident_statement(self):
        self.row("T06")["payload"]["necessary_request"] = "Synthetic invented statement"
        self.rejected()

    def test_reject_person_identity_creation(self):
        self.row("T06")["payload"]["person_identity_created"] = True
        self.rejected()

    def test_reject_counts_combined(self):
        self.row("T07")["payload"]["aggregation_performed"] = True
        self.rejected()

    def test_reject_unique_people_denominator(self):
        self.row("T07")["payload"]["unique_people"] = 2507
        self.rejected()

    def test_reject_unanchored_count_source(self):
        self.row("T07")["payload"]["reported_counts"][0]["source_ref"] = "local:source:w12"
        self.rejected()

    def test_reject_obligation_as_performance(self):
        self.row("T09")["payload"]["performance_verified"] = True
        self.rejected()

    def test_reject_obligation_dependency_missing(self):
        self.row("T09")["payload"]["dependencies"] = ["local:research:missing"]
        self.rejected()

    def test_reject_obligation_extent_wrong_kind(self):
        self.row("T09")["payload"]["extent_reference"] = self.row("T01")["research_id"]
        self.rejected()

    def test_reject_conflict_winner(self):
        self.row("T10")["payload"]["selected_assertion"] = "local:source:w01"
        self.rejected()

    def test_reject_conflict_silently_resolved(self):
        self.row("T10")["payload"]["conflict_resolved"] = True
        self.rejected()

    def test_reject_reversed_date_interval(self):
        self.row("T10")["payload"]["date_assertions"][0]["event_end_reported"] = "2020-01-01"
        self.rejected()

    def test_reject_ocr_performed_on_blocked_scan(self):
        self.row("T11")["payload"]["actual_source_ocr_completed"] = True
        self.rejected()

    def test_reject_synthetic_ocr_as_source_evidence(self):
        self.row("T11")["payload"]["synthetic_helper_test_is_source_evidence"] = True
        self.rejected()

    def test_reject_fabricated_visual_reviewer(self):
        self.row("T11")["payload"]["visual_reviewer"] = "Synthetic invented reviewer"
        self.rejected()

    def test_reject_geographic_equivalence(self):
        self.row("T12")["payload"]["geographic_equivalence_asserted"] = True
        self.rejected()

    def test_reject_claim_of_legal_effect(self):
        self.row("T03")["payload"]["legal_commencement_verified"] = True
        self.rejected()

    def test_reject_causal_influence(self):
        self.row("T08")["payload"]["causation_established"] = True
        self.rejected()

    def test_reject_unverified_publication_date(self):
        self.packet["source_refs"][0]["publication_date"] = "2022-01-01"
        self.rejected()

    def test_reject_unverified_author_label(self):
        self.packet["source_refs"][0]["author_label"] = "Synthetic invented author"
        self.rejected()

    def test_reject_reversed_authority_validity(self):
        p = self.row("T02")["payload"]
        p["validity_start"], p["validity_end"] = "2022-01-01", "2021-01-01"
        self.rejected()

    def test_reject_release_of_seed_hold(self):
        self.row("T06")["holds"].remove("H6")
        self.rejected(example=True)

    def test_reject_seed_observation_rewording(self):
        self.row("T01")["payload"]["summary"] += " Synthetic unsupported conclusion."
        self.rejected(example=True)

    def test_reject_seed_row_digest_drift(self):
        self.row("T01")["seed_record_sha256"] = "0" * 64
        self.rejected(example=True)

    def test_reject_parent_lock_pointer_drift(self):
        self.packet["parent_basis"]["lock_relative_path"] = "../../unapproved/packet-lock.json"
        self.rejected(example=True)

    def test_reject_parent_lock_digest_drift(self):
        self.packet["parent_basis"]["lock_sha256"] = "0" * 64
        self.rejected(example=True)

    def test_reject_seed_population_truncation(self):
        self.packet["records"].pop()
        self.rejected(example=True)

    def test_reject_source_snapshot_drift_without_modifying_original(self):
        original_sha = v.sha
        def altered_sha(path):
            return "0" * 64 if ".restricted-evidence/raw/" in str(path) else original_sha(path)
        with patch.object(v, "sha", side_effect=altered_sha), self.assertRaisesRegex(ValueError, "source hash drift"):
            v.load_parent()

    def test_reject_frozen_ontology_drift_without_modifying_original(self):
        original_sha = v.sha
        def altered_sha(path):
            return "0" * 64 if "01-ontology/schemas/event.schema" in str(path) else original_sha(path)
        with patch.object(v, "sha", side_effect=altered_sha), self.assertRaisesRegex(ValueError, "ontology input drift"):
            v.load_parent()

    def test_accept_valid_small_lock_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            root = Path(d)
            data = root / "data.json"
            data.write_text("{}")
            lock = root / "packet-lock.json"
            lock.write_text(json.dumps({"files": [{"path": "data.json", "sha256": v.sha(data)}]}))
            v.verify_lock(root, v.sha(lock), root)

    def test_reject_changed_locked_file_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            root = Path(d)
            data = root / "data.json"
            data.write_text("{}")
            lock = root / "packet-lock.json"
            lock.write_text(json.dumps({"files": [{"path": "data.json", "sha256": v.sha(data)}]}))
            expected = v.sha(lock)
            data.write_text("{\"changed\":true}")
            with self.assertRaisesRegex(ValueError, "Locked file drift"):
                v.verify_lock(root, expected, root)

    def test_reject_lock_path_escape_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            outer = Path(d)
            root = outer / "bounded"
            root.mkdir()
            data = outer / "outside.json"
            data.write_text("{}")
            lock = root / "packet-lock.json"
            lock.write_text(json.dumps({"files": [{"path": "../outside.json", "sha256": v.sha(data)}]}))
            with self.assertRaisesRegex(ValueError, "escapes boundary"):
                v.verify_lock(root, v.sha(lock), root)

    def test_reject_lock_symlink_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            root = Path(d)
            data = root / "data.json"
            data.write_text("{}")
            (root / "alias.json").symlink_to(data)
            lock = root / "packet-lock.json"
            lock.write_text(json.dumps({"files": [{"path": "alias.json", "sha256": v.sha(data)}]}))
            with self.assertRaisesRegex(ValueError, "Symlink"):
                v.verify_lock(root, v.sha(lock), root)

    def test_reject_changed_lock_digest_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            root = Path(d)
            lock = root / "packet-lock.json"
            lock.write_text(json.dumps({"files": []}))
            with self.assertRaisesRegex(ValueError, "Pinned parent lock drift"):
                v.verify_lock(root, "0" * 64, root)

    def test_reject_receipt_write_to_sealed_packet(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            root = Path(d)
            (root / "packet-lock.json").write_text("{}")
            target = root / "compatibility-results.json"
            target.write_text("original receipt\n")
            with self.assertRaisesRegex(ValueError, "packet is sealed"):
                write_draft_receipt({"synthetic": True}, root)
            self.assertEqual(target.read_text(), "original receipt\n")

    def test_accept_explicit_receipt_write_to_unsealed_fixture(self):
        with tempfile.TemporaryDirectory(prefix="waterloo-contract-test-") as d:
            write_draft_receipt({"synthetic": True}, Path(d))
            self.assertEqual(v.read(Path(d) / "compatibility-results.json"), {"synthetic": True})


class ReceiptResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.outcomes = []

    def addSuccess(self, test):
        super().addSuccess(test)
        name = test.id().split(".")[-1]
        self.outcomes.append({"test": name, "expected": "accept_valid_fixture" if name.startswith("test_accept") else "reject_invalid_fixture", "actual": "expectation_met", "passed": True})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.outcomes.append({"test": test.id().split(".")[-1], "actual": "unexpected_failure", "passed": False})

    def addError(self, test, err):
        super().addError(test, err)
        self.outcomes.append({"test": test.id().split(".")[-1], "actual": "unexpected_error", "passed": False})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true", help="Explicitly refresh the draft receipt; refused if packet-lock.json exists")
    args = parser.parse_args()
    if args.write_receipt:
        require_unsealed_receipt_destination(v.RUN)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ResearchContractTests)
    result = unittest.TextTestRunner(verbosity=2, resultclass=ReceiptResult).run(suite)
    parent = v.load_parent()
    receipt = {
        "kind": "draft_noncanonical_research_contract_compatibility",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "status": "passed" if result.wasSuccessful() else "failed",
        "tests_run": result.testsRun, "tests_passed": sum(x["passed"] for x in result.outcomes),
        "failures": len(result.failures), "errors": len(result.errors), "tests": result.outcomes,
        "example_validation": v.validate_example(v.read(v.EXAMPLE), parent),
        "hashes": {str(p.relative_to(v.RUN)): v.sha(p) for p in [v.SCHEMA, v.EXAMPLE, Path(v.__file__), Path(__file__).resolve()]},
        "parent_lock_sha256": v.PARENT_LOCK_HASH, "scope_lock_sha256": v.SCOPE_LOCK_HASH,
        "runtime": {"python": platform.python_version(), "jsonschema": version("jsonschema")},
        "controls": {"network_calls": 0, "database_opened": False, "canonical_writes": 0, "ontology_changes": 0, "source_extraction": False, "parent_files_changed": False, "import_ready": False},
        "limits": ["Proposal prototype constrained to partial and blocked evidence states, not a general production engine", "Schema acceptance is not factual, legal, identity or privacy approval", "Twelve existing observations transformed without new extraction; ten partial and two blocked", "Generic schema fixtures do not establish cross-sector empirical validation", "No contract approval or new RC1-RC6 decision is recorded"],
    }
    if args.write_receipt:
        write_draft_receipt(receipt, v.RUN)
    print(json.dumps({"status": receipt["status"], "tests_run": receipt["tests_run"],
                      "tests_passed": receipt["tests_passed"], "failures": receipt["failures"],
                      "errors": receipt["errors"], "receipt_written": args.write_receipt,
                      "example_validation": receipt["example_validation"]}, indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)
