"""Tamper tests use in-memory fixtures; the full package check is read-only."""
import copy
import unittest

import validate_followup as v


def fixture_documents():
    template = v.read(v.HERE / "tabling" / "findings.json")
    docs = {}
    for decision_id, (name, _) in v.EXPECTED.items():
        doc = copy.deepcopy(template)
        doc["recommendations"][0]["decision_id"] = decision_id
        docs[name] = doc
    return docs


def fixture_index(docs):
    return {
        "document_type": "test_index",
        "recorded_on": "2026-10-15",
        "reviewer": "assistant_as_P",
        "status": "pending_user_decisions",
        "rows": [{"decision_id": key,
                  "study_path": str((v.HERE / name / "findings.json").relative_to(v.ROOT)),
                  "study_sha256": "0" * 64,
                  "study_pointer": f"/recommendations/{ordinal}",
                  "proposed_scope": docs[name]["recommendations"][ordinal]["proposed_scope"],
                  "user_decision": None, "applied": False}
                 for key, (name, ordinal) in v.EXPECTED.items()],
        "retained_global_holds": v.HOLD_IDS.copy(),
        "boundaries": copy.deepcopy(docs["tabling"]["boundaries"]),
    }


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.docs = fixture_documents()
        self.index = fixture_index(self.docs)

    def test_valid_fixture_documents_and_index(self):
        for name, doc in self.docs.items():
            self.assertEqual(v.validate_document(doc, name), [], name)
        self.assertEqual(v.validate_index(self.index, self.docs), [])

    def test_study_cannot_infer_approval(self):
        self.docs["tabling"]["recommendations"][0]["user_decision"] = "accepted"
        self.assertIn("Decision is not pending/unapplied", v.validate_document(self.docs["tabling"], "tabling"))

    def test_study_cannot_apply(self):
        self.docs["tabling"]["recommendations"][0]["applied"] = True
        self.assertIn("Decision is not pending/unapplied", v.validate_document(self.docs["tabling"], "tabling"))

    def test_missing_pending_fields_rejected(self):
        del self.docs["tabling"]["recommendations"][0]["user_decision"]
        self.assertIn("Decision is not pending/unapplied", v.validate_document(self.docs["tabling"], "tabling"))

    def test_index_cannot_infer_approval(self):
        self.index["rows"][0]["user_decision"] = "accepted"
        self.assertIn("Index is not pending/unapplied", v.validate_index(self.index, self.docs))

    def test_index_cannot_apply(self):
        self.index["rows"][0]["applied"] = True
        self.assertIn("Index is not pending/unapplied", v.validate_index(self.index, self.docs))

    def test_cannot_drop_decision(self):
        self.index["rows"].pop()
        self.assertIn("Index decision coverage mismatch", v.validate_index(self.index, self.docs))

    def test_cannot_duplicate_decision(self):
        self.index["rows"][1] = copy.deepcopy(self.index["rows"][0])
        self.assertIn("Index decision coverage mismatch", v.validate_index(self.index, self.docs))

    def test_study_decision_id_bound(self):
        self.docs["tabling"]["recommendations"][0]["decision_id"] = "PO1"
        self.assertIn("Study decision coverage mismatch", v.validate_document(self.docs["tabling"], "tabling"))

    def test_scope_must_match_study(self):
        self.index["rows"][0]["proposed_scope"] = "Apply all canonical identities"
        self.assertIn("Proposed scope mismatch", v.validate_index(self.index, self.docs))

    def test_pointer_cannot_select_another_object(self):
        self.index["rows"][0]["study_pointer"] = "/scope"
        errors = v.validate_index(self.index, self.docs)
        self.assertIn("Study binding mismatch", errors)
        self.assertIn("Unresolved study binding", errors)

    def test_study_path_cannot_change(self):
        self.index["rows"][0]["study_path"] = "power-map/other.json"
        self.assertIn("Study binding mismatch", v.validate_index(self.index, self.docs))

    def test_study_hash_must_be_valid(self):
        self.index["rows"][0]["study_sha256"] = "not-a-hash"
        self.assertIn("Invalid study hash", v.validate_index(self.index, self.docs))

    def test_reference_hash_must_match(self):
        ref = copy.deepcopy(self.docs["tabling"]["source_references"][0])
        ref["sha256"] = "0" * 64
        errors = []
        self.assertIsNone(v.checked_ref(ref, errors))
        self.assertTrue(any("Reference hash mismatch" in error for error in errors))

    def test_reference_pointer_must_resolve(self):
        self.docs["tabling"]["source_references"][0]["pointer"] = "/rows/99999"
        errors = []
        v.validate_source_refs(self.docs["tabling"], errors, set())
        self.assertTrue(any("Unresolved reference pointer" in error for error in errors))

    def test_reference_pointer_required(self):
        del self.docs["tabling"]["source_references"][0]["pointer"]
        errors = []
        v.validate_source_refs(self.docs["tabling"], errors, set())
        self.assertIn("Source reference pointer required", errors)

    def test_unknown_evidence_id_rejected(self):
        self.docs["tabling"]["findings"][0]["evidence"][0]["source_id"] = "missing"
        self.assertIn("Unknown evidence source", v.validate_document(self.docs["tabling"], "tabling"))

    def test_evidence_locator_required(self):
        del self.docs["tabling"]["recommendations"][0]["evidence"][0]["locator"]
        self.assertIn("Incomplete evidence locator", v.validate_document(self.docs["tabling"], "tabling"))

    def test_duplicate_source_id_rejected(self):
        self.docs["tabling"]["sources"][1]["id"] = self.docs["tabling"]["sources"][0]["id"]
        self.assertIn("Missing/duplicate source ID", v.validate_document(self.docs["tabling"], "tabling"))

    def test_duplicate_finding_id_rejected(self):
        self.docs["tabling"]["findings"][1]["id"] = self.docs["tabling"]["findings"][0]["id"]
        self.assertIn("Duplicate finding ID", v.validate_document(self.docs["tabling"], "tabling"))

    def test_access_visual_metadata_required(self):
        source = self.docs["tabling"]["sources"][0]
        del source["access_status"]
        del source["visual_status"]
        errors = v.validate_document(self.docs["tabling"], "tabling")
        self.assertIn("Incomplete source metadata: access_status", errors)
        self.assertIn("Incomplete source metadata: visual_status", errors)

    def test_edition_and_limits_required(self):
        source = self.docs["tabling"]["sources"][0]
        source["edition"] = None
        source["limits"] = []
        errors = v.validate_document(self.docs["tabling"], "tabling")
        self.assertIn("Incomplete source metadata: edition", errors)
        self.assertIn("Incomplete source metadata: limits", errors)

    def test_source_observation_date_bound(self):
        self.docs["tabling"]["sources"][0]["observed_on"] = "2023-11-27"
        self.assertIn("Source observation date mismatch", v.validate_document(self.docs["tabling"], "tabling"))

    def test_outreach_boundary_cannot_disappear(self):
        for key in v.BOUNDARY_GROUPS["outreach"]:
            self.docs["tabling"]["boundaries"].pop(key, None)
        self.assertIn("Explicit unchanged boundary required: outreach", v.validate_document(self.docs["tabling"], "tabling"))

    def test_boundary_zero_cannot_masquerade_as_false(self):
        self.docs["tabling"]["boundaries"]["outreach"] = 0
        self.assertIn("Explicit unchanged boundary required: outreach", v.validate_document(self.docs["tabling"], "tabling"))

    def test_holder_collection_forbidden(self):
        self.docs["tabling"]["boundaries"]["holder_names"] = ["Example holder"]
        self.assertIn("Forbidden hold/holder/identity mutation", v.validate_document(self.docs["tabling"], "tabling"))

    def test_global_holds_cannot_change(self):
        self.index["retained_global_holds"].pop()
        self.assertIn("Global holds changed", v.validate_index(self.index, self.docs))

    def test_hold_release_forbidden(self):
        self.docs["tabling"]["boundaries"]["holds_released"] = ["C3"]
        self.assertIn("Forbidden hold/holder/identity mutation", v.validate_document(self.docs["tabling"], "tabling"))

    def test_reference_cannot_escape_workspace(self):
        errors = []
        v.checked_ref({"path": "../outside.json", "sha256": "0" * 64}, errors)
        self.assertIn("Malformed reference", errors)

    def test_absolute_reference_rejected(self):
        errors = []
        v.checked_ref({"path": str(v.HERE / "tabling/findings.json"), "sha256": "0" * 64}, errors)
        self.assertIn("Malformed reference", errors)

    def test_negative_array_pointer_rejected(self):
        with self.assertRaises(ValueError):
            v.pointer([1, 2], "/-1")

    def test_noncanonical_array_pointer_rejected(self):
        with self.assertRaises(ValueError):
            v.pointer([1, 2], "/01")

    def test_bad_escape_pointer_rejected(self):
        with self.assertRaises(ValueError):
            v.pointer({}, "/bad~2")

    def test_protected_file_cannot_be_dropped(self):
        baseline = v.read(v.HERE / "preservation-baseline.json")
        baseline["prior_package_files"].pop()
        self.assertIn("Protected prior-file coverage mismatch", v.validate_baseline(baseline, check_files=False))

    def test_protected_file_cannot_be_duplicated(self):
        baseline = v.read(v.HERE / "preservation-baseline.json")
        baseline["prior_package_files"][1] = copy.deepcopy(baseline["prior_package_files"][0])
        self.assertIn("Protected prior-file coverage mismatch", v.validate_baseline(baseline, check_files=False))

    def test_canonical_component_cannot_be_dropped(self):
        baseline = v.read(v.HERE / "preservation-baseline.json")
        baseline["canonical_release_components"].pop()
        self.assertIn("Canonical component coverage mismatch", v.validate_baseline(baseline, check_files=False))

    def test_frozen_baseline_and_components_pass(self):
        self.assertEqual(v.digest(v.HERE / "preservation-baseline.json"), v.BASELINE_SHA256)
        self.assertEqual(v.validate_baseline(v.read(v.HERE / "preservation-baseline.json")), [])


if __name__ == "__main__":
    unittest.main()
