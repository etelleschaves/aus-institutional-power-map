"""Offline Lens 0.2 regression checks; synthetic assertions are not research."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).absolute().parent.parent
spec = importlib.util.spec_from_file_location("lens_v02_contract", HERE / "tools/lens_v02.py")
lens = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lens)
old_spec = importlib.util.spec_from_file_location("lens_v01_fixtures", HERE.parent / "tests/test_lens.py")
old = importlib.util.module_from_spec(old_spec)
old_spec.loader.exec_module(old)


def fixture(case=None):
    case = deepcopy(case) if case else old.fixture()
    modes = {c["id"]: c["kind"] for c in case["claims"]}
    return {
        "schema_version": "0.2.0", "packet_id": case["packet_id"] + "-lens02",
        "created_on": "2026-10-20", "parent": None, "case": case,
        "claim_details": [
            {"claim_id": c["id"], "mode": c["kind"], "jurisdictions": case["scope"]["jurisdictions"],
             "conditions": c["limits"] if c["kind"] == "authority" else [],
             "qualifiers": c["limits"], "dates": [], "assessment_note": "Synthetic annotation only."}
            for c in case["claims"]
        ],
        "source_details": [
            {"source_id": s["id"], "edition": "Synthetic source version, not a historical capture.",
             "content_date": {"value": None, "precision": "unknown"},
             "inspection_note": s["inspection_note"], "artifact": None}
            for s in case["sources"]
        ],
        "local_evidence": [],
        "connection_details": [
            {"connection_id": e["id"],
             "mode": modes[e["claim_ids"][0]] if len({modes[c] for c in e["claim_ids"]}) == 1 else "analysis",
             "note": "Synthetic typed relationship, no canonical assertion."}
            for e in case["connections"]
        ],
        "coverage": {"status": "not_applicable", "basis": "Synthetic case is not a recommendation document.",
                     "source_id": case["article"]["source_id"], "expected_sections": [], "rows": []},
        "quantities": [], "calculations": [],
        "review": {"status": "unreviewed", "reviewer": None, "reviewed_on": None,
                   "content_sha256": None, "scope": ["Synthetic unit test only."],
                   "limitations": ["Not factual review or human approval."], "human_approved": False},
        "controls": deepcopy(case["controls"])
    }


def authority_fixture():
    p = fixture()
    c = p["case"]["claims"][0]
    c.update(kind="authority", status="supported", evidence_refs=["ev-later"])
    p["case"]["evidence"][1]["role"] = "support"
    p["case"]["connections"][0]["kind"] = "authority"
    p["claim_details"][0].update(mode="authority", conditions=["Only if the synthetic statutory precondition is met."])
    p["connection_details"][0]["mode"] = "authority"
    return p


def proposal_fixture():
    p = fixture()
    p["case"]["claims"][0].update(kind="announcement")
    p["claim_details"][0]["mode"] = "proposal"
    p["connection_details"][0]["mode"] = "proposal"
    p["coverage"].update(
        status="enumerated",
        expected_sections=[{"id": "R1", "expected_count": 1}],
        rows=[{"id": "R1A", "section_id": "R1", "locator": "Synthetic recommendation 1",
               "claim_id": "claim-action", "check_claim_ids": [], "disposition": "represented",
               "reason": "Synthetic proposal recorded; no adoption established.",
               "qualifiers": ["Only applies under synthetic condition A."]}])
    return p


def add_quantity(p, qid, value, unit="TJ/year", **changes):
    q = {"id": qid, "claim_id": "claim-action", "evidence_refs": ["ev-news"],
         "subject": "Synthetic annual supply", "value": value, "unit": unit,
         "period": "annual flow basis", "scenario": "Synthetic central scenario",
         "edition": "Synthetic edition 1", "note": "Synthetic numeric test, not a published finding."}
    q.update(changes)
    p["quantities"].append(q)
    return q


def calculation_fixture():
    p = fixture()
    add_quantity(p, "q-baseline", 2109)
    add_quantity(p, "q-comparison", 691)
    add_quantity(p, "q-reported", 61, "%")
    p["calculations"] = [
        {"id": "calc-decrease", "kind": "percent_decrease",
         "input_ids": ["q-baseline", "q-comparison"], "reported_quantity_id": "q-reported",
         "result_unit": "%", "tolerance": 0.1,
         "note": "Flag the mismatch; do not silently alter the source or infer its intended time unit."}
    ]
    return p


class ContractTests(unittest.TestCase):
    def invalid(self, p, message):
        errors = lens.validate_packet(p)
        self.assertTrue(any(message in e for e in errors), errors)

    def test_valid_envelope_nonmutating(self):
        p = fixture()
        original = deepcopy(p)
        self.assertEqual(lens.validate_packet(p), [])
        self.assertEqual(p, original)
        self.assertEqual(lens.content_digest(p), lens.content_digest(deepcopy(p)))

    def test_real_derivatives_validate_and_pin_originals(self):
        paths = sorted((HERE / "packets").glob("*.json"))
        self.assertEqual(len(paths), 3)
        for path in paths:
            p = lens.read_json(path)
            self.assertEqual(lens.validate_packet(p), [], path.name)
            self.assertEqual(lens.read_json(lens.ROOT / p["parent"]["path"]), p["case"])

    def test_legacy_checks_still_enforced(self):
        p = fixture()
        p["case"]["claims"][0]["evidence_refs"] = ["not-an-evidence-id"]
        self.invalid(p, "case:")

    def test_strict_schema_and_noncanonical_controls(self):
        for mutation in (lambda p: p.update(unexpected=True),
                         lambda p: p["controls"].update(canonical_writes=True),
                         lambda p: p["review"].update(human_approved=True)):
            p = fixture()
            mutation(p)
            self.invalid(p, "schema")

    def test_exhaustive_annotation_sets(self):
        for collection in ("claim_details", "source_details", "connection_details"):
            p = fixture()
            p[collection].pop()
            self.assertTrue(lens.validate_packet(p))

    def test_duplicate_annotation_ids_rejected(self):
        p = fixture()
        p["claim_details"].append(deepcopy(p["claim_details"][0]))
        self.invalid(p, "duplicate IDs")

    def test_embedded_case_must_equal_pinned_parent(self):
        path = HERE.parent / "packets/bbc-openai-2026-09-24.json"
        p = fixture(lens.read_json(path))
        p["parent"] = {"path": str(path.relative_to(lens.ROOT)), "sha256": lens.digest(path.read_bytes())}
        self.assertEqual(lens.validate_packet(p), [])
        p["case"]["claims"][0]["text"] += " Synthetic unauthorized revision."
        self.invalid(p, "differs from pinned parent")

    def test_parent_hash_is_exact(self):
        p = fixture()
        p["parent"] = {"path": str((HERE.parent / "packets/bbc-openai-2026-09-24.json").relative_to(lens.ROOT)),
                       "sha256": "0" * 64}
        self.invalid(p, "SHA-256 mismatch")

    def test_artifact_paths_reject_parent_and_absolute_escape(self):
        for path in ("../outside.json", "/tmp/outside.json", "C:\\outside.json"):
            p = fixture()
            p["source_details"][0]["artifact"] = {"path": path, "sha256": "0" * 64}
            self.invalid(p, "unsafe repository-relative path")

    def test_symlink_artifact_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            target = root / "source.json"
            target.write_text("{}", encoding="utf-8")
            (root / "alias.json").symlink_to(target)
            p = fixture()
            p["source_details"][0]["artifact"] = {"path": "alias.json", "sha256": lens.digest(target.read_bytes())}
            with patch.object(lens.legacy, "validate_packet", return_value=[]):
                self.assertTrue(any("symlink" in e for e in lens.validate_packet(p, root)))

    def test_source_and_local_artifact_hashes_verified(self):
        path = HERE.parent / "schema.json"
        artifact = {"path": str(path.relative_to(lens.ROOT)), "sha256": lens.digest(path.read_bytes())}
        p = fixture()
        p["source_details"][0]["artifact"] = artifact
        p["local_evidence"] = [{"id": "local-test", **artifact, "locator": "Schema title",
                                "description": "Local schema context, not institutional powers.",
                                "claim_ids": [], "role": "context", "limits": "Synthetic context only."}]
        self.assertEqual(lens.validate_packet(p), [])
        p["local_evidence"][0]["sha256"] = "0" * 64
        self.invalid(p, "SHA-256 mismatch")

    def test_local_evidence_cannot_be_authority_support(self):
        p = fixture()
        path = HERE.parent / "schema.json"
        p["local_evidence"] = [{"id": "local-test", "path": str(path.relative_to(lens.ROOT)),
                                "sha256": lens.digest(path.read_bytes()), "locator": "Title",
                                "description": "Synthetic.", "claim_ids": ["claim-action"],
                                "role": "support", "limits": "Synthetic."}]
        self.invalid(p, "schema")

    def test_announcement_and_proposal_cannot_be_promoted(self):
        p = proposal_fixture()
        self.assertEqual(lens.validate_packet(p), [])
        p["claim_details"][0]["mode"] = "documented_action"
        self.invalid(p, "cannot promote")

    def test_connection_cannot_promote_announced_role_to_exercise(self):
        p = proposal_fixture()
        p["connection_details"][0]["mode"] = "documented_action"
        self.invalid(p, "preserve its supporting claim mode")

    def test_authority_needs_conditions_and_jurisdiction(self):
        p = authority_fixture()
        self.assertEqual(lens.validate_packet(p), [])
        p["claim_details"][0]["conditions"] = []
        self.invalid(p, "explicit conditions")
        p = authority_fixture()
        p["claim_details"][0]["jurisdictions"] = []
        self.invalid(p, "explicit jurisdictions")

    def test_known_exercise_not_inferred_from_authority(self):
        p = authority_fixture()
        p["claim_details"][0]["dates"] = [
            {"kind": "exercise", "date": {"value": "2026-10-01", "precision": "day"},
             "evidence_refs": ["ev-later"], "note": "Synthetic exercise inference."}]
        self.invalid(p, "exercise date requires an action")

    def test_unknown_exercise_can_explicitly_remain_unknown(self):
        p = authority_fixture()
        p["claim_details"][0]["dates"] = [
            {"kind": "exercise", "date": {"value": None, "precision": "unknown"},
             "evidence_refs": [], "note": "Actual exercise is not verified."}]
        self.assertEqual(lens.validate_packet(p), [])

    def test_date_precision_and_relevance(self):
        p = fixture()
        p["claim_details"][0]["dates"] = [
            {"kind": "reported_event", "date": {"value": "2026-02-31", "precision": "day"},
             "evidence_refs": ["ev-news"], "note": "Synthetic date."}]
        self.invalid(p, "claim detail claim-action date:")
        p["claim_details"][0]["dates"][0]["date"]["value"] = "2026-09-20"
        p["claim_details"][0]["dates"][0]["evidence_refs"] = ["ev-later"]
        self.invalid(p, "must also support or qualify")

    def test_known_date_needs_evidence(self):
        p = fixture()
        p["claim_details"][0]["dates"] = [
            {"kind": "reported_event", "date": {"value": "2026-09", "precision": "month"},
             "evidence_refs": [], "note": "Synthetic date."}]
        self.invalid(p, "known event date requires evidence")

    def test_scheduled_future_date_not_performed_exercise(self):
        p = fixture()
        p["claim_details"][0]["dates"] = [
            {"kind": "exercise", "date": {"value": "2027-04-01", "precision": "day"},
             "evidence_refs": ["ev-news"], "note": "A future scheduled act is not a performed action."}]
        self.invalid(p, "future exercise")

    def test_coverage_dropped_row_and_duplicate_detection(self):
        p = proposal_fixture()
        p["coverage"]["rows"] = []
        self.invalid(p, "row count")
        p = proposal_fixture()
        p["coverage"]["rows"].append(deepcopy(p["coverage"]["rows"][0]))
        self.invalid(p, "duplicate IDs")

    def test_coverage_does_not_conflate_recommendation_and_adoption(self):
        p = proposal_fixture()
        p["claim_details"][0]["mode"] = "announcement"
        p["connection_details"][0]["mode"] = "announcement"
        self.invalid(p, "must remain a proposal")

    def test_deferred_coverage_explicit(self):
        p = proposal_fixture()
        p["coverage"]["rows"][0].update(disposition="deferred", claim_id=None,
                                       reason="Not assessed; retained in denominator.")
        self.assertEqual(lens.validate_packet(p), [])
        p["coverage"]["rows"][0]["check_claim_ids"] = ["claim-action"]
        self.invalid(p, "must not imply completed")

    def test_quantity_mismatch_detected_without_rewriting(self):
        p = calculation_fixture()
        before = deepcopy(p)
        self.assertEqual(lens.validate_packet(p), [])
        result = lens.quantity_results(p)[0]
        self.assertEqual(result["status"], "discrepancy")
        self.assertTrue(result["calculated"].startswith("67.235656"))
        self.assertEqual(result["reported"], "61")
        self.assertEqual(p, before)

    def test_quantity_comparison_requires_compatible_meaning(self):
        for key in ("subject", "unit", "period", "scenario", "edition"):
            p = calculation_fixture()
            p["quantities"][1][key] += " different"
            self.invalid(p, "incompatible " + key)

    def test_zero_denominator_and_nonfinite_quantity_rejected(self):
        p = calculation_fixture()
        p["quantities"][0]["value"] = 0
        self.invalid(p, "baseline must be positive")
        p = calculation_fixture()
        p["quantities"][0]["value"] = float("nan")
        self.invalid(p, "non-finite")

    def test_tj_to_pj_keeps_rate_basis(self):
        p = fixture()
        add_quantity(p, "q-capacity", 95)
        p["calculations"] = [
            {"id": "calc-capacity", "kind": "unit_conversion", "input_ids": ["q-capacity"],
             "reported_quantity_id": None, "result_unit": "PJ/year", "tolerance": 0,
             "note": "Convert only; capacity is not observed production."}]
        self.assertEqual(lens.validate_packet(p), [])
        self.assertEqual(lens.quantity_results(p)[0]["calculated"], "0.095")
        p["calculations"][0]["result_unit"] = "PJ"
        self.invalid(p, "incompatible unit dimensions")

    def test_unknown_quantity_reference_is_error_not_crash(self):
        p = calculation_fixture()
        p["calculations"][0]["input_ids"][0] = "missing-quantity"
        self.invalid(p, "unknown reference")

    def test_review_digest_includes_all_content_not_metadata(self):
        p = fixture()
        digest = lens.content_digest(p)
        p["review"].update(status="assistant_reviewed", reviewer="Synthetic test reviewer",
                           reviewed_on="2026-10-20", content_sha256=digest)
        self.assertEqual(lens.validate_packet(p), [])
        self.assertEqual(lens.content_digest(p), digest)
        p["claim_details"][0]["qualifiers"].append("New interpretation after review.")
        self.invalid(p, "review content SHA-256 is stale")

    def test_review_rejects_inherited_claim_of_approval(self):
        p = fixture()
        p["review"]["reviewer"] = "Old case reviewer"
        self.invalid(p, "unreviewed envelope cannot imply")
        p = fixture()
        p["review"].update(status="assistant_reviewed", content_sha256=lens.content_digest(p))
        self.invalid(p, "requires reviewer")

    def test_same_digest_for_whitespace_and_key_order_only(self):
        p = fixture()
        reordered = json.loads(json.dumps(p, sort_keys=True, indent=4))
        self.assertEqual(lens.content_digest(p), lens.content_digest(reordered))

    def test_semantics_still_need_review_not_keyword_certification(self):
        p = fixture()
        p["case"]["claims"][0]["text"] = "Synthetic materially misleading prose."
        # Structure alone cannot certify truth. A pinned parent or completed
        # content review detects a later change, but draft prose needs a reviewer.
        self.assertEqual(lens.validate_packet(p), [])


if __name__ == "__main__":
    unittest.main()
