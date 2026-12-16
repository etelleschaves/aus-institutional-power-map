import copy
import unittest
import validate_review as v


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.doc = v.read(v.HERE / "nsw-assembly/review.json")

    def test_clean_study(self):
        self.assertEqual(v.validate_study(self.doc, "PA", 4), [])

    def test_duplicate_decision(self):
        self.doc["rows"][1]["decision_id"] = "PA1"
        self.assertIn("Decision coverage mismatch", v.validate_study(self.doc, "PA", 4))

    def test_approval_rejected(self):
        self.doc["rows"][0]["user_decision"] = "approved"
        self.assertIn("Decision is not pending/unapplied", v.validate_study(self.doc, "PA", 4))

    def test_application_rejected(self):
        self.doc["rows"][0]["applied"] = True
        self.assertIn("Unexpected approval/application", v.validate_study(self.doc, "PA", 4))

    def test_missing_source(self):
        self.doc["rows"][0]["evidence"][0]["source_id"] = "absent"
        self.assertIn("Unknown source reference", v.validate_study(self.doc, "PA", 4))

    def test_missing_locator(self):
        del self.doc["rows"][0]["evidence"][0]["locator"]
        self.assertIn("Incomplete evidence locator", v.validate_study(self.doc, "PA", 4))

    def test_holder_rejected(self):
        self.doc["boundaries"]["holder_names"] = ["test"]
        self.assertIn("Forbidden holder/hold/identity mutation", v.validate_study(self.doc, "PA", 4))

    def test_wrong_index_pointer(self):
        docs = {s: v.read(v.HERE / s / "review.json") for s in v.STUDIES}
        index = copy.deepcopy(v.read(v.HERE / "review-index.json"))
        index["rows"][0]["pointer"] = "/rows/1"
        self.assertIn("Review index target mismatch", v.validate_index(index, docs))

    def test_pointer_escaping(self):
        self.assertEqual(v.pointer({"a/b": {"~c": [3]}}, "/a~1b/~0c/0"), 3)


if __name__ == "__main__":
    unittest.main()
