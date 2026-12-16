from copy import deepcopy
import json
import re
import unittest

from jsonschema import ValidationError
from power_map.institutional_profile import APP, APRA, BOARD, EMPTY_POSITIONS, build_model, encode, load_basis, render, validate


def records(value):
    if isinstance(value, dict):
        if set(value) == {"kind", "id", "review_status", "confidence", "note_path", "evidence"}:
            yield value
        else:
            for item in value.values():
                yield from records(item)
    elif isinstance(value, list):
        for item in value:
            yield from records(item)


class InstitutionalProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.basis, cls.audit, cls.approval = load_basis()
        cls.model = build_model(cls.basis, cls.audit, cls.approval)

    def test_deterministic_artifacts_and_unchanged_inputs(self):
        before = deepcopy(self.basis)
        self.assertEqual(build_model(self.basis, self.audit, self.approval), self.model)
        self.assertEqual(self.basis, before)
        self.assertEqual(encode(self.model), (APP / "data/apra-profile.v0.1.0.json").read_bytes())
        self.assertEqual(render(self.model), (APP / "index.html").read_bytes())

    def test_approval_is_apra_only_contextual_and_local(self):
        self.assertEqual(self.approval["scope"]["organisation_id"], APRA)
        self.assertEqual(self.approval["scope"]["optional_ACCC_comparator"], "deferred")
        self.assertIn("canonical_write", self.approval["not_authorized"])
        self.assertIn("MCP_activation", self.approval["not_authorized"])
        self.assertFalse(self.approval["independent_human_review_asserted"])

    def test_organisation_and_board_are_distinct(self):
        self.assertEqual(self.model["organisation"]["id"], APRA)
        b = self.model["board_review_context"]
        self.assertEqual(b["body"]["id"], BOARD)
        self.assertFalse(b["canonical_relationship"])
        self.assertEqual(b["kind"], "review_metadata_only_not_canonical_relationship")
        self.assertFalse(self.model["canonical_record"])
        self.assertEqual(b["body"]["identifiers"], [])

    def test_historical_roles_preserve_exact_dates_and_endpoints(self):
        rows = self.model["historical_reform"]["relationships"]
        self.assertEqual({r["predicate"] for r in rows}, {"ADMINISTERS", "IMPLEMENTS"})
        self.assertEqual({r["valid_from"] for r in rows}, {"2021-07-01", "2021-08-06"})
        self.assertTrue(all(r["valid_to"] is None and r["subject_id"] == APRA for r in rows))
        self.assertEqual({r["record"]["id"] for r in rows}, {r["record_id"] for r in self.audit["existing_cross_domain_bridges"][0]["reform_relationships"]})

    def test_event_participation_not_inferred_from_name(self):
        rows = self.model["historical_reform"]["events"]
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["event_date"] for r in rows}, {"2021-08-06", "2021-08-31"})
        for row in rows:
            expected = sorted(p["role"] for p in self.basis["snapshot"]["tables"]["event_participants"] if p["entity_id"] == APRA and p["event_id"] == row["record"]["id"])
            self.assertEqual(row["roles"], expected)

    def test_all_ten_contracts_reconcile(self):
        source = {r["contractNoticeId"]: r for r in self.basis["procurement"]["contracts"] if r["agencyId"] == APRA}
        rows = self.model["procurement"]["notices"]
        self.assertEqual(len(rows), 10)
        self.assertEqual({r["notice_id"] for r in rows}, set(source))
        self.assertEqual(len({r["relationship_record"]["id"] for r in rows}), 10)
        for r in rows:
            s = source[r["notice_id"]]
            self.assertEqual([r["supplier"]["id"], r["reported_value_aud"], r["start_date"], r["end_date"], r["event_record"]["id"]], [s["supplierId"], s["reportedValueAud"], s["startDate"], s["endDate"], s["eventId"]])

    def test_no_2026_position_is_fabricated(self):
        self.assertEqual(self.model["positions_2026"]["claims"], [])
        self.assertEqual(self.model["positions_2026"]["message"], EMPTY_POSITIONS)
        self.assertNotIn(APRA, {r["actorId"] for r in self.basis["positions"]["actors"]})

    def test_four_board_rows_keep_original_values_and_holds_excluded(self):
        source = {r["row_id"]: r for r in self.basis["appointments"]["reviewed_rows"] if r["body_id"] == BOARD}
        rows = self.model["board_review_context"]["rows"]
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertEqual(r["source_cells"], source[r["row_id"]]["source"]["cells"])
            self.assertEqual(r["term"], source[r["row_id"]]["interval"])
            self.assertEqual(r["body_id"], BOARD)
        self.assertEqual(self.model["exclusions"], self.audit["exclusions"])

    def test_all_evidence_remains_record_specific(self):
        t = self.basis["snapshot"]["tables"]
        sources = {r["evidence_source_id"]: r for r in t["evidence_sources"]}
        for record in records(self.model):
            expected = {(r["anchor_id"], r["evidence_source_id"]) for r in t["record_evidence"] if r["record_kind"] == record["kind"] and r["record_id"] == record["id"]}
            self.assertEqual({(r["anchor_id"], r["source_id"]) for r in record["evidence"]}, expected)
            for evidence in record["evidence"]:
                self.assertEqual(evidence["source_review_status"], sources[evidence["source_id"]]["review_status"])
                self.assertEqual(evidence["content_hash"], sources[evidence["source_id"]]["content_hash"])
            self.assertTrue((APP / record["note_path"]).is_file())

    def test_contract_rejects_promotion_scope_expansion_and_bad_dates(self):
        mutations = [lambda m: m.update(canonical_record=True), lambda m: m["board_review_context"].update(canonical_relationship=True),
            lambda m: m["organisation"].update(id=BOARD), lambda m: m["positions_2026"]["claims"].append({}),
            lambda m: m["procurement"]["notices"].pop(), lambda m: m.update(influence_score=100),
            lambda m: m["procurement"]["notices"][0].update(start_date="2026-02-30")]
        for mutate in mutations:
            bad = deepcopy(self.model); mutate(bad)
            with self.assertRaises(ValidationError): validate(bad)

    def test_builder_rejects_unverified_missing_evidence_and_changed_endpoints(self):
        b = deepcopy(self.basis)
        next(r for r in b["snapshot"]["tables"]["entities"] if r["entity_id"] == APRA)["review_status"] = "proposed"
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)
        b = deepcopy(self.basis)
        b["snapshot"]["tables"]["record_evidence"] = [r for r in b["snapshot"]["tables"]["record_evidence"] if r["record_id"] != APRA]
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)
        b = deepcopy(self.basis)
        next(r for r in b["procurement"]["contracts"] if r["agencyId"] == APRA)["supplierId"] = BOARD
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)

    def test_embedded_json_is_safe_and_lossless(self):
        probe = deepcopy(self.model)
        probe["organisation"]["name"] = '</script><script>globalThis.injected=true</script>&\u2028'
        rendered = render(probe).decode()
        payload = re.search(r'<script type="application/json" id="profile-data">(.*?)</script>', rendered, re.S)[1]
        self.assertNotIn("<", payload)
        self.assertEqual(json.loads(payload), probe)


if __name__ == "__main__":
    unittest.main()
