"""Known-case guards, not a general-purpose factual or legal truth checker.

The catalogue records prior review corrections. Assertions intentionally bind
to these case IDs and their reviewed content, with separate manual obligations.
Mutation tests exercise v0.2 protections using copies only; originals are never
edited and synthetic review metadata never leaves process memory.
"""
import copy
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]
CATALOGUE = json.loads((HERE / "regressions.json").read_text())
PACKET_IDS = (
    "bbc-openai-2026-09-24",
    "grattan-gas-2026-05-31",
    "regis-underground-2024-05-07",
)


def load_contract():
    spec = importlib.util.spec_from_file_location(
        "lens_v02_regression_contract", HERE / "tools/lens_v02.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_packets():
    return {
        key: json.loads((HERE / "packets" / (key + "-lens02.json")).read_text())
        for key in PACKET_IDS
    }


def field(record, dotted):
    for part in dotted.split("."):
        record = record[part]
    return record


def selected(packet, assertion):
    collection = field(packet, assertion["collection"])
    found = [r for r in collection
             if r[assertion.get("key", "id")] == assertion["id"]]
    if len(found) != 1:
        raise AssertionError(
            f"{assertion['collection']}: expected one {assertion['id']}, got {len(found)}")
    return field(found[0], assertion["field"])


class KnownCaseRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets = load_packets()


def catalogue_test(case):
    def test(self):
        packet = self.packets[case["packet"]]
        for assertion in case["assertions"]:
            with self.subTest(assertion=assertion, obligation=case["review_obligation"]):
                actual = selected(packet, assertion)
                expected = assertion.get("value")
                op = assertion["op"]
                if op == "equals":
                    self.assertEqual(actual, expected)
                elif op == "contains":
                    text = "\n".join(actual) if isinstance(actual, list) else actual
                    self.assertIn(expected.casefold(), text.casefold())
                elif op == "contains_item":
                    self.assertIn(expected, actual)
                elif op == "length":
                    self.assertEqual(len(actual), expected)
                elif op == "nonempty":
                    self.assertTrue(actual)
                elif op == "has_date":
                    self.assertTrue(any(
                        row["date"] == expected
                        and ("kind" not in assertion or row["kind"] == assertion["kind"])
                        for row in actual))
                else:
                    self.fail("Unknown catalogue assertion operator: " + op)
    return test


for _case in CATALOGUE["cases"]:
    setattr(KnownCaseRegressions, "test_" + _case["id"].replace("-", "_"),
            catalogue_test(_case))


class ReleaseIntegrityRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets = load_packets()
        cls.lens = load_contract()

    def assert_rejected(self, packet):
        errors = self.lens.validate_packet(packet)
        self.assertTrue(errors, "Known-invalid mutation unexpectedly validated")
        return "\n".join(errors).casefold()

    def test_all_three_derivatives_validate(self):
        for key, packet in self.packets.items():
            with self.subTest(packet=key):
                self.assertEqual(self.lens.validate_packet(packet), [])

    def test_original_bytes_and_embedded_cases_preserved(self):
        for key, packet in self.packets.items():
            with self.subTest(packet=key):
                path = ROOT / packet["parent"]["path"]
                raw = path.read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(),
                                 packet["parent"]["sha256"])
                self.assertEqual(json.loads(raw), packet["case"])
                self.assertEqual(path.name, key + ".json")

    def test_entire_frozen_preservation_manifest(self):
        manifest = json.loads((HERE / "preservation.json").read_text())
        self.assertGreaterEqual(len(manifest["files"]), 9)
        for item in manifest["files"]:
            with self.subTest(path=item["path"]):
                self.assertEqual(
                    hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest(),
                    item["sha256"])

    def test_catalogue_has_unique_named_cases_and_manual_obligations(self):
        cases = CATALOGUE["cases"]
        self.assertEqual(len(cases), len({c["id"] for c in cases}))
        self.assertGreaterEqual(len(cases), 23)
        self.assertTrue(CATALOGUE["manual_review_obligations"])
        for case in cases:
            self.assertTrue(case["assertions"])
            self.assertTrue(case["review_obligation"])

    def test_39_recommendations_all_exposed_as_proposals(self):
        packet = self.packets["grattan-gas-2026-05-31"]
        rows = packet["coverage"]["rows"]
        original = json.loads((
            ROOT / "power-map/14-article-lens/research/grattan-gas.2026-10-20/recommendation-coverage.json"
        ).read_text())["rows"]
        self.assertEqual(len(rows), 39)
        self.assertEqual({r["claim_id"] for r in rows},
                         {r["claim_id"] for r in original})
        details = {d["claim_id"]: d for d in packet["claim_details"]}
        for row in rows:
            with self.subTest(recommendation=row["id"]):
                self.assertEqual(row["disposition"], "represented")
                self.assertEqual(details[row["claim_id"]]["mode"], "proposal")
                self.assertTrue(row["reason"])

    def test_recommendation_denominators_preserved(self):
        packet = self.packets["grattan-gas-2026-05-31"]
        expected = sorted(s["expected_count"] for s in packet["coverage"]["expected_sections"])
        self.assertEqual(expected, sorted([6, 7, 8, 5, 3, 4, 6]))

    def test_rental_commencement_is_not_reused_as_making_date(self):
        packet = self.packets["grattan-gas-2026-05-31"]
        detail = next(d for d in packet["claim_details"] if d["claim_id"] == "c-rentalmade")
        commencement = [d for d in detail["dates"] if d["kind"] == "commencement"]
        decisions = [d for d in detail["dates"] if d["kind"] == "decision"]
        self.assertEqual(len(commencement), 1)
        self.assertEqual(commencement[0]["date"],
                         {"value": "2025-07-01", "precision": "day"})
        self.assertEqual(len(decisions), 1)
        self.assertEqual(decisions[0]["date"],
                         {"value": None, "precision": "unknown"})
        self.assertTrue(any(d["kind"] == "application" for d in detail["dates"]))

    def test_lost_recommendation_is_rejected(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        packet["coverage"]["rows"].pop()
        self.assert_rejected(packet)

    def test_missing_annotation_is_rejected(self):
        packet = copy.deepcopy(self.packets["bbc-openai-2026-09-24"])
        packet["claim_details"].pop()
        self.assert_rejected(packet)

    def test_announced_relationship_cannot_be_promoted_to_performed(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        row = next(d for d in packet["connection_details"]
                   if d["connection_id"] == "x-observer")
        row["mode"] = "documented_action"
        self.assert_rejected(packet)

    def test_proposal_cannot_be_promoted_by_annotation(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        row = next(d for d in packet["claim_details"] if d["claim_id"] == "c-r6c")
        row["mode"] = "documented_action"
        self.assert_rejected(packet)

    def test_authority_cannot_drop_all_conditions(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        row = next(d for d in packet["claim_details"] if d["claim_id"] == "c-aemopowers")
        row["conditions"] = []
        self.assert_rejected(packet)

    def test_original_case_cannot_be_rewritten_inside_derivative(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        row = next(c for c in packet["case"]["claims"] if c["id"] == "c-aemopowers")
        row["text"] = "AEMO exercised unconditional authority over every gas user."
        errors = self.assert_rejected(packet)
        self.assertTrue("parent" in errors or "original" in errors,
                        "The immutable-parent check should detect changed reviewed text")

    def test_known_archive_hashes_are_machine_fields_not_only_prose(self):
        packet = self.packets["grattan-gas-2026-05-31"]
        details = {r["source_id"]: r for r in packet["source_details"]}
        expected = {
            "s-grattan": "612f88e4b7ad317ad473d6ec3b13e2aaddef833f3b62a8dd09131d8c37bfba3c",
            "s-solrrule": "f4aff9be49ecf0ec936b7058fec4e327b66ce8ed69c615e619e6f1033d2d6fc0",
        }
        for source_id, value in expected.items():
            artifact = details[source_id]["artifact"]
            self.assertEqual(artifact["sha256"], value)
            self.assertEqual(
                hashlib.sha256((ROOT / artifact["path"]).read_bytes()).hexdigest(), value)

    def test_archive_hash_corruption_is_rejected(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        row = next(d for d in packet["source_details"] if d["source_id"] == "s-grattan")
        row["artifact"]["sha256"] = "0" * 64
        self.assert_rejected(packet)

    def test_local_evidence_cannot_escape_repository(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        self.assertTrue(packet["local_evidence"], "Expected explicit seed-file context")
        packet["local_evidence"][0]["path"] = "../outside-repository.md"
        self.assert_rejected(packet)

    def test_percentage_discrepancy_is_calculated_not_silently_repaired(self):
        packet = self.packets["grattan-gas-2026-05-31"]
        calculation = next(c for c in packet["calculations"] if c["kind"] == "percent_decrease")
        result = next(r for r in self.lens.quantity_results(packet)
                      if r["id"] == calculation["id"])
        expected = (Decimal("2109") - Decimal("691")) / Decimal("2109") * 100
        self.assertLess(abs(Decimal(str(result["calculated"])) - expected), Decimal("0.0001"))
        self.assertEqual(Decimal(str(result["reported"])), Decimal("61"))
        self.assertTrue(result["discrepancy"])
        source_claim = next(c for c in packet["case"]["claims"] if c["id"] == "c-numberaudit")
        self.assertIn("not 61%", source_claim["text"])

    def test_model_or_period_mismatch_cannot_be_calculated_as_comparable(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        calculation = next(c for c in packet["calculations"] if c["kind"] == "percent_decrease")
        row = next(q for q in packet["quantities"] if q["id"] == calculation["input_ids"][1])
        row["scenario"] = "A different scenario deliberately inserted by a regression test"
        self.assert_rejected(packet)

    def test_review_digest_detects_semantic_annotation_edit(self):
        packet = copy.deepcopy(self.packets["grattan-gas-2026-05-31"])
        packet["review"] = {
            "status": "assistant_reviewed",
            "reviewer": "Synthetic in-memory regression-test fixture, not a real review",
            "reviewed_on": packet["created_on"],
            "content_sha256": None,
            "scope": ["Test only"],
            "limitations": ["Not saved; does not assert actual review"],
            "human_approved": False,
        }
        packet["review"]["content_sha256"] = self.lens.content_digest(packet)
        self.assertEqual(self.lens.validate_packet(packet), [])
        row = next(d for d in packet["claim_details"] if d["claim_id"] == "c-aemopowers")
        row["conditions"] = ["Unconditional powers asserted by deliberately invalid edit"]
        errors = self.assert_rejected(packet)
        self.assertTrue(any(word in errors for word in ["digest", "sha256", "sha-256", "stale"]),
                        "Changed annotations must stale the reviewed-content binding")


if __name__ == "__main__":
    unittest.main()
