import copy
import unittest

import validate_followup as v


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.docs = {name: v.read(v.HERE / name / "findings.json")
                     for name, _ in v.EXPECTED.values()}
        self.index = v.read(v.HERE / "recommendations.json")

    def test_valid_documents_and_index(self):
        for name, doc in self.docs.items():
            self.assertEqual(v.validate_document(doc, name), [], name)
        self.assertEqual(v.validate_index(self.index, self.docs), [])

    def test_study_cannot_infer_approval(self):
        self.docs["albury"]["recommendations"][0]["user_decision"] = "accepted"
        self.assertIn("Decision is not pending/unapplied",
                      v.validate_document(self.docs["albury"], "albury"))

    def test_study_cannot_apply(self):
        self.docs["nsw-local-court"]["recommendations"][0]["applied"] = True
        self.assertIn("Decision is not pending/unapplied",
                      v.validate_document(self.docs["nsw-local-court"], "nsw-local-court"))

    def test_index_cannot_infer_approval(self):
        self.index["rows"][0]["user_decision"] = "accepted"
        self.assertIn("Index is not pending/unapplied", v.validate_index(self.index, self.docs))

    def test_cannot_drop_decision(self):
        self.index["rows"].pop()
        self.assertIn("Index decision coverage mismatch", v.validate_index(self.index, self.docs))

    def test_scope_must_match_bound_study(self):
        self.index["rows"][0]["proposed_scope"] = "Apply all canonical identities"
        self.assertIn("Proposed scope mismatch", v.validate_index(self.index, self.docs))

    def test_pointer_cannot_select_another_object(self):
        self.index["rows"][0]["study_ref"]["pointer"] = "/scope"
        errors = v.validate_index(self.index, self.docs)
        self.assertIn("Study binding mismatch", errors)
        self.assertIn("Unresolved study binding", errors)

    def test_study_path_cannot_change(self):
        self.index["rows"][0]["study_ref"]["path"] = "power-map/other.json"
        self.assertIn("Study binding mismatch", v.validate_index(self.index, self.docs))

    def test_reference_hash_must_match(self):
        ref = copy.deepcopy(self.docs["albury"]["source_references"][0])
        ref["sha256"] = "0" * 64
        errors = []
        self.assertIsNone(v.checked_ref(ref, errors))
        self.assertTrue(any("Reference hash mismatch" in e for e in errors))

    def test_reference_pointer_must_resolve(self):
        doc = copy.deepcopy(self.docs["albury"])
        doc["source_references"][0]["pointer"] = "/rows/99999"
        errors = []
        v.validate_source_refs(doc, errors, set())
        self.assertTrue(any("Unresolved reference pointer" in e for e in errors))

    def test_unknown_evidence_id_rejected(self):
        self.docs["albury"]["findings"][0]["evidence"][0]["source_id"] = "missing"
        self.assertIn("Unknown evidence source", v.validate_document(self.docs["albury"], "albury"))

    def test_evidence_locator_required(self):
        del self.docs["albury"]["recommendations"][0]["evidence"][0]["locator"]
        self.assertIn("Incomplete evidence locator", v.validate_document(self.docs["albury"], "albury"))

    def test_source_access_and_visual_metadata_required(self):
        source = self.docs["albury"]["sources"][0]
        del source["access_status"]
        del source["visual_status"]
        errors = v.validate_document(self.docs["albury"], "albury")
        self.assertIn("Incomplete source metadata: access_status", errors)
        self.assertIn("Incomplete source metadata: visual_status", errors)

    def test_source_edition_and_limits_required(self):
        source = self.docs["albury"]["sources"][0]
        source["edition"] = None
        source["limits"] = []
        errors = v.validate_document(self.docs["albury"], "albury")
        self.assertIn("Incomplete source metadata: edition", errors)
        self.assertIn("Incomplete source metadata: limits", errors)

    def test_outreach_boundary_cannot_disappear(self):
        bounds = self.docs["albury"]["boundaries"]
        for key in v.BOUNDARY_GROUPS["outreach"]:
            bounds.pop(key, None)
        self.assertIn("Explicit unchanged boundary required: outreach",
                      v.validate_document(self.docs["albury"], "albury"))

    def test_holder_collection_forbidden(self):
        self.docs["albury"]["boundaries"]["holder_names_retained"] = True
        self.assertIn("Explicit unchanged boundary required: holders",
                      v.validate_document(self.docs["albury"], "albury"))

    def test_global_holds_cannot_change(self):
        self.index["retained_global_holds"].pop()
        self.assertIn("Global holds changed", v.validate_index(self.index, self.docs))

    def test_hold_release_forbidden(self):
        self.docs["albury"]["boundaries"]["holds_released"] = ["C3"]
        self.assertIn("Forbidden hold/holder/identity mutation",
                      v.validate_document(self.docs["albury"], "albury"))

    def test_reference_cannot_escape_workspace(self):
        errors = []
        v.checked_ref({"path": "../outside.json", "sha256": "0" * 64}, errors)
        self.assertIn("Malformed reference", errors)

    def test_negative_array_pointer_rejected(self):
        with self.assertRaises(ValueError):
            v.pointer([1, 2], "/-1")


if __name__ == "__main__":
    unittest.main()

