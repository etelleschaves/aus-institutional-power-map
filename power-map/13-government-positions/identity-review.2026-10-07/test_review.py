"""Adversarial tests for a read-only, pending-decision review packet."""
import copy
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_review as v

D = "decisions.json"
E = "research-electoral.json"
S = "research-shadow.json"
M = "research-model.json"
B = "preservation-baseline.json"
C = "catalog.json"
T = "source-temporality.json"


def assign(packet, filename, pointer, value):
    prefix, key = pointer.rsplit("/", 1)
    parent = v.pointer(packet[filename], prefix) if prefix else packet[filename]
    parent[int(key) if isinstance(parent, list) else key] = value


MUTATIONS = [
    ("review_status", D, "/status", "approved", "review:pending-status"),
    ("human_impersonation", D, "/review_actor/human_reviewer_impersonated", True, "review:no-human-impersonation"),
    ("positions_added", D, "/scope/new_positions", 1, "scope:review-only"),
    ("templates_added", D, "/scope/new_templates", 1, "scope:review-only"),
    ("holders", D, "/scope/holders_included", True, "scope:review-only"),
    ("inventory", D, "/scope/division_inventory_populated", True, "scope:review-only"),
    ("canonical", D, "/scope/canonical_import_authorized", True, "scope:review-only"),
    ("mcp", D, "/scope/mcp_deployed", True, "scope:review-only"),
    ("outreach", D, "/scope/outreach", "allowed", "scope:review-only"),
    ("boolean_as_count", D, "/scope/new_positions", False, "scope:review-only"),
    ("input_digest", D, "/input_files/0/sha256", "0" * 64, "inputs:13-exact"),
    ("input_path_traversal", D, "/input_files/0/path", "../../outside.json", "inputs:13-exact"),
    ("missing_input", D, "/input_files", [], "inputs:13-exact"),
    ("proposal_id", D, "/decisions/0/proposal_id", "b16-ip-99", "decisions:five-exact"),
    ("proposal_original_pointer", D, "/decisions/0/original_proposal/pointer", "/proposals/1", "decision:0:original-reference"),
    ("proposal_original_path", D, "/decisions/0/original_proposal/path", "elsewhere.json", "decision:0:original-reference"),
    ("recommendation_is_approval", D, "/decisions/0/recommendation", "approved", "decision:0:recommendation-not-approval"),
    ("wrong_research_claim", D, "/decisions/0/evidence/0/pointer", "/decision_recommendations/1", "claim-specific-research-reference"),
    ("empty_evidence", D, "/decisions/0/evidence", [], "reasoned-and-evidenced"),
    ("empty_refinements", D, "/decisions/0/refinements", [], "reasoned-and-evidenced"),
    ("empty_acceptance", D, "/decisions/0/acceptance_criteria", [], "reasoned-and-evidenced"),
    ("shadow_executive_family", D, "/candidate_choices/shadow_template/family_id", "political_executive", "shadow:parliamentary"),
    ("shadow_executive_facet", D, "/candidate_choices/shadow_template/function_facets", ["political_executive"], "shadow:parliamentary"),
    ("shadow_added", D, "/candidate_choices/shadow_template/status", "added", "shadow:parliamentary"),
    ("geography_as_office", D, "/candidate_choices/electoral_universe/source_unit", "office", "electoral:geography"),
    ("direct_foundation_admission", D, "/candidate_choices/electoral_universe/direct_foundation_admission", True, "electoral:geography"),
    ("current_electoral_scope", D, "/candidate_choices/electoral_universe/election_scope", "current", "electoral:geography"),
    ("permanent_membership", D, "/candidate_choices/electoral_universe/persistent_membership_identity", "permanent", "electoral:geography"),
    ("continuity_automatic_merge", D, "/candidate_choices/continuity/automatic_merge", True, "continuity:separate"),
    ("continuity_reviewer_outcome", D, "/candidate_choices/continuity/reviewer_identity_outcome", "continue", "continuity:separate"),
    ("continuity_axes_collapsed", D, "/candidate_choices/continuity/change_kind_separate_from_identity_outcome", False, "continuity:separate"),
    ("legacy_discarded", D, "/candidate_choices/continuity/legacy_relations_preserved", False, "continuity:separate"),
    ("unavailable_read_date", D, "/candidate_choices/time/unavailable_read_date", "2026-10-07", "time:attempt-not-read"),
    ("propagate_validity", D, "/candidate_choices/time/position_validity_propagation", True, "time:attempt-not-read"),
    ("rewrite_history", D, "/candidate_choices/time/scope_of_correction", "rewrite_frozen_rows", "time:attempt-not-read"),
    ("source_missing_locator", S, "/sources/0/locator", "", "evidence:read-source-and-locator"),
    ("source_unread", S, "/sources/0/access_state", "unavailable", "evidence:read-source-and-locator"),
    ("failed_source_supports_fact", S, "/source_findings/0/source_ids", ["ir-shadow-s02"], "evidence:read-source-and-locator"),
    ("shadow_research_approval", S, "/decision_recommendations/0/approval_status", "approved", "research:recommendations-not-approval"),
    ("electoral_research_approval", E, "/recommendations/0/reviewer_approval", "P", "research:recommendations-not-approval"),
    ("model_research_approval", M, "/recommended_decision/status", "approved", "research:recommendations-not-approval"),
    ("universe_populated", E, "/candidate_universe/inventory", ["Example division"], "electoral:source-unit"),
    ("universe_denominator", E, "/candidate_universe/coverage_denominator_promoted", True, "electoral:source-unit"),
    ("invented_code", E, "/candidate_universe/external_division_code_available_in_selected_table", True, "electoral:source-unit"),
    ("universe_count", E, "/candidate_universe/inspection_row_count", 151, "electoral:150"),
    ("universe_state_count", E, "/candidate_universe/inspection_counts_by_state_territory/NSW", 47, "electoral:150"),
    ("ACT_completed", E, "/recommendations/1/act_example/formal_determination_verified_on", "2026-10-08", "time:ACT-planned"),
    ("ACT_invented_election", E, "/recommendations/1/act_example/next_general_election_date", "2027-05-01", "time:ACT-planned"),
    ("applied_findings", D, "/findings_requiring_followup/0/resolution", "applied", "findings:unapplied"),
    ("model_applied_schema", M, "/applied_schema_changes", ["v0.2"], "model:research-not-application"),
    ("missing_affected_rows", M, "/findings/2/affected_rows", [], "time:nine-exact"),
    ("wrong_affected_pointer", M, "/findings/2/affected_rows/0/temporal_locator", "/rows/12", "time:nine-exact"),
    ("wrong_affected_source", M, "/findings/2/affected_rows/0/source_id", "b16-committee-house-home", "time:nine-exact"),
    ("attempt_date_changed", T, "/rows/11/observed_on", "2026-10-06", "time:attempt-provenance"),
    ("failed_source_date_asserted", T, "/rows/11/publication_date", "2026-01-01", "time:failed-source-no-substantive"),
    ("attempt_adopted", T, "/rows/11/adopted_as_position_validity", True, "time:failed-source-no-substantive"),
    ("validity_assessed", T, "/position_validity_assessed", True, "time:no-validity-adoption"),
    ("new_valid_from", C, "/positions/504/valid_from", "2025-07-01", "catalogue:83-null-validity"),
    ("new_valid_to", C, "/positions/504/valid_to", "2026-10-07", "catalogue:83-null-validity"),
    ("new_position_failed_evidence", C, "/positions/504/evidence/0/source_id", "b16-committee-attempt-house-alias", "catalogue:83-read-label"),
    ("new_position_authority_claim", C, "/positions/504/evidence/0/claim_scope", "appointment_authority", "catalogue:83-read-label"),
    ("new_position_no_locator", C, "/positions/504/evidence/0/locator", "", "catalogue:83-read-label"),
    ("new_position_id", C, "/positions/504/id", "gpo-9999", "catalogue:83-new-ids"),
    ("baseline_count", D, "/catalogue_baseline/positions", 588, "catalogue:unchanged-baseline"),
    ("preservation_count", B, "/recorded_package_files", 290, "preservation:18-receipts"),
    ("receipt_failure", B, "/receipts/0/failures", ["bad"], "preservation:18-receipts"),
    ("receipt_file_count", B, "/receipts/0/files_checked", 8, "preservation:18-receipts"),
    ("missing_canonical", B, "/canonical_files", [], "preservation:five-canonical"),
    ("wrong_canonical_reference", B, "/canonical_files/0/sha256", "0" * 64, "preservation:canonical-reference"),
]


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = v.load_packet()

    def test_real_packet_and_full_preservation(self):
        result = v.validate(self.packet)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["checks"]["frozen_files_checked"], 291)

    def test_no_file_writes_during_check(self):
        original = io.open
        def readonly(file, mode="r", *args, **kwargs):
            self.assertFalse(any(c in mode for c in "wax+"), str(file))
            return original(file, mode, *args, **kwargs)
        with mock.patch("io.open", side_effect=readonly):
            self.assertTrue(v.validate(self.packet)["ok"])

    def test_loaded_sealed_document_drift_is_rejected(self):
        for name in v.SEALED_DOCUMENTS:
            with self.subTest(document=name):
                packet = copy.deepcopy(self.packet)
                if name in {S, E}:
                    packet[name]["sources"][0]["url"] = "https://example.invalid/changed-source"
                else:
                    packet[name]["untrusted_added_field"] = True
                result = v.validate(packet, check_files=True)
                self.assertFalse(result["ok"], result)
                self.assertIn(f"loaded-document-content:{name}", result["errors"])

    def run_copied_packet(self, *, mutate_research):
        # These are disposable test fixtures, never edits to project artifacts.
        with tempfile.TemporaryDirectory(prefix="identity-review-test-") as temporary:
            directory = Path(temporary)
            for name in (D, B, S, E, M):
                document = copy.deepcopy(self.packet[name])
                if mutate_research and name == E:
                    document["sources"][0]["url"] = "https://example.invalid/substituted-evidence"
                # Deliberately reformat exact copies: identity is JSON content,
                # while the original source bytes still have their own seals.
                (directory / name).write_text(v.json.dumps(document), encoding="utf-8")
            return subprocess.run([sys.executable, str(v.HERE / "validate_review.py"),
                                   "--directory", str(directory)], capture_output=True, text=True,
                                  env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def test_cli_exact_content_copy_passes(self):
        result = self.run_copied_packet(mutate_research=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = v.json.loads(result.stdout)
        self.assertEqual(data["checks"]["loaded_document_comparisons"], 7)

    def test_cli_substituted_research_fails(self):
        result = self.run_copied_packet(mutate_research=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        data = v.json.loads(result.stdout)
        self.assertIn("loaded-document-content:research-electoral.json", data["errors"])

    def test_every_decision_remains_pending(self):
        for i in range(5):
            for key, value in {"user_decision": "approved", "reviewer": "P", "decided_on": "2026-10-07",
                               "decision_rationale": "Approved", "implementation_status": "applied"}.items():
                with self.subTest(decision=i, field=key):
                    packet = copy.deepcopy(self.packet)
                    packet[D]["decisions"][i][key] = value
                    result = v.validate(packet, check_files=False)
                    self.assertIn(f"decision:{i}:pending-not-applied", result["errors"])

    def test_duplicate_proposal(self):
        packet = copy.deepcopy(self.packet)
        packet[D]["decisions"][1] = copy.deepcopy(packet[D]["decisions"][0])
        self.assertFalse(v.validate(packet, check_files=False)["ok"])

    def test_duplicate_input(self):
        packet = copy.deepcopy(self.packet)
        packet[D]["input_files"][1] = copy.deepcopy(packet[D]["input_files"][0])
        self.assertIn("inputs:13-exact-sealed-references", v.validate(packet, check_files=False)["errors"])

    def test_duplicate_receipt(self):
        packet = copy.deepcopy(self.packet)
        packet[B]["receipts"][1]["path"] = packet[B]["receipts"][0]["path"]
        self.assertIn("preservation:unique-receipts", v.validate(packet, check_files=False)["errors"])

    def test_missing_unknown_and_malformed_references(self):
        for pointer in ("/no-such-field", "/decisions/-1", "/decisions/00", "not-a-pointer"):
            with self.subTest(pointer=pointer):
                packet = copy.deepcopy(self.packet)
                packet[D]["decisions"][0]["evidence"][0]["pointer"] = pointer
                self.assertFalse(v.validate(packet, check_files=False)["ok"])

    def test_changed_input_file_bytes_detected(self):
        real_sha = v.sha
        def altered(path):
            return "0" * 64 if str(path).endswith("research-shadow.json") else real_sha(path)
        with mock.patch.object(v, "sha", side_effect=altered):
            result = v.validate(self.packet)
        self.assertTrue(any(e.startswith("input-hash:") for e in result["errors"]))

    def test_changed_frozen_file_detected(self):
        real_sha = v.sha
        def altered(path):
            return "0" * 64 if "spine.v0.1.0/schema.json" in str(path) else real_sha(path)
        with mock.patch.object(v, "sha", side_effect=altered):
            result = v.validate(self.packet)
        self.assertTrue(any(e.startswith("preserved-file:") for e in result["errors"]))

    def test_changed_canonical_file_detected(self):
        real_sha = v.sha
        def altered(path):
            return "0" * 64 if str(path).endswith("Canonical_glossary.md") else real_sha(path)
        with mock.patch.object(v, "sha", side_effect=altered):
            result = v.validate(self.packet)
        self.assertTrue(any(e.startswith("canonical-hash:") for e in result["errors"]))

    def test_changed_receipt_detected(self):
        real_sha = v.sha
        def altered(path):
            return "0" * 64 if "spine.v0.1.0/verification.json" in str(path) else real_sha(path)
        with mock.patch.object(v, "sha", side_effect=altered):
            result = v.validate(self.packet)
        self.assertTrue(any(e.startswith("receipt-hash:") for e in result["errors"]))

    def test_cli_missing_directory_is_structured_failure(self):
        result = subprocess.run([sys.executable, str(v.HERE / "validate_review.py"), "--directory",
                                 str(v.HERE / "does-not-exist")], capture_output=True, text=True,
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(result.returncode, 1)
        self.assertFalse(v.json.loads(result.stdout)["ok"])

    def test_malformed_packet_safe_failure(self):
        for packet in ({}, {D: None}, {D: []}):
            self.assertFalse(v.validate(packet, check_files=False)["ok"])


def make_test(filename, pointer, value, expected):
    def test(self):
        packet = copy.deepcopy(self.packet)
        assign(packet, filename, pointer, value)
        result = v.validate(packet, check_files=False)
        self.assertFalse(result["ok"], result)
        self.assertTrue(any(expected in error for error in result["errors"]), result)
    return test


for name, filename, pointer, value, expected in MUTATIONS:
    setattr(ReviewTests, "test_reject_" + name, make_test(filename, pointer, value, expected))


if __name__ == "__main__":
    unittest.main()
