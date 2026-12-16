from copy import deepcopy
import json
import re
import unittest

from jsonschema import ValidationError
from power_map.accc_institutional_profile import ACCC, APP, BODY, EMPTY_REFORM, EMPTY_POSITIONS, ROLE_SEMANTICS, build_model, encode, load_basis, render, validate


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


class ACCCProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.basis, cls.audit, cls.approval = load_basis()
        cls.model = build_model(cls.basis, cls.audit, cls.approval)

    def test_deterministic_artifacts_and_no_input_mutation(self):
        before = deepcopy(self.basis)
        self.assertEqual(build_model(self.basis, self.audit, self.approval), self.model)
        self.assertEqual(self.basis, before)
        self.assertEqual(encode(self.model), (APP / "data/accc-profile.v0.1.0.json").read_bytes())
        self.assertEqual(render(self.model), (APP / "index.html").read_bytes())

    def test_separate_successor_approval_preserves_apra(self):
        self.assertEqual(self.approval["scope"]["organisation_id"], ACCC)
        self.assertEqual(len(self.approval["sequence"]), 3)
        self.assertIn("APRA_release_rewrite", self.approval["not_authorized"])
        self.assertIn("MCP_activation", self.approval["not_authorized"])
        self.assertFalse(self.approval["independent_human_review_asserted"])

    def test_identity_and_arrangement_never_merge(self):
        self.assertEqual(self.model["organisation"]["id"], ACCC)
        context = self.model["body_review_context"]
        self.assertEqual(context["body"]["id"], BODY)
        self.assertFalse(context["canonical_relationship"])
        self.assertEqual(context["body"]["identifiers"], [])
        self.assertFalse(self.model["canonical_record"])

    def test_honest_reform_empty_state_is_bounded_to_audited_reforms(self):
        context = self.model["historical_reform"]
        self.assertEqual(context["relationships"], [])
        self.assertEqual(context["events"], [])
        self.assertEqual(context["message"], EMPTY_REFORM)
        self.assertEqual(context["reform_ids_searched"], sorted(c["reform"]["entity_id"] for c in self.audit["reform_contexts"]))

    def test_no_position_claim_is_fabricated(self):
        self.assertEqual(self.model["positions_2026"]["claims"], [])
        self.assertEqual(self.model["positions_2026"]["message"], EMPTY_POSITIONS)
        self.assertNotIn(ACCC, {a["actorId"] for a in self.basis["positions"]["actors"]})

    def test_all_eighteen_contracts_exactly_reconcile(self):
        source = {r["contractNoticeId"]: r for r in self.basis["procurement"]["contracts"] if r["agencyId"] == ACCC}
        rows = self.model["procurement"]["notices"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(sorted(source), self.approval["scope"]["procurement_notice_ids"])
        self.assertEqual(len({r["relationship_record"]["id"] for r in rows}), 18)
        for r in rows:
            s = source[r["notice_id"]]
            self.assertEqual([r["supplier"]["id"], r["reported_value_aud"], r["start_date"], r["end_date"], r["event_record"]["id"], r["relationship_record"]["id"]], [s["supplierId"], s["reportedValueAud"], s["startDate"], s["endDate"], s["eventId"], s["relationshipId"]])

    def test_thirteen_commission_rows_preserve_exact_source_cells(self):
        source = {r["row_id"]: r for r in self.basis["appointments"]["reviewed_rows"] if r["body_id"] == BODY}
        rows = self.model["body_review_context"]["rows"]
        self.assertEqual(len(rows), 13)
        self.assertEqual(sorted(source), self.approval["scope"]["reviewed_appointment_row_ids"])
        for r in rows:
            s = source[r["row_id"]]
            self.assertEqual(r["source_cells"], s["source"]["cells"])
            self.assertEqual(r["term"], s["interval"])
            self.assertEqual(r["review_assessment"], s["review_assessment"])
            self.assertEqual(r["event_record"]["id"], s["canonical"]["event_id"])

    def test_associate_roles_are_preserved_not_full_commissioners(self):
        context = self.model["body_review_context"]
        roles = [r["role"] for r in context["rows"]]
        self.assertEqual({r: roles.count(r) for r in set(roles)}, {"Chair": 1, "Deputy Chair": 2, "Commissioner": 4, "Associate member": 6})
        self.assertEqual(context["role_semantics"], ROLE_SEMANTICS)

    def test_two_holds_have_no_accepted_record_or_term(self):
        context = self.model["body_review_context"]
        excluded = set(context["excluded_held_row_ids"])
        self.assertEqual(len(excluded), 2)
        self.assertFalse(excluded & {r["row_id"] for r in context["rows"]})
        for r in self.basis["appointments"]["held_rows"]:
            if r["row_id"] in excluded:
                self.assertIsNone(r["canonical"])
                self.assertIsNone(r["interval"])
        self.assertEqual(self.model["exclusions"], self.audit["exclusions"])

    def test_evidence_statuses_dates_hashes_and_notes_are_record_specific(self):
        t = self.basis["snapshot"]["tables"]
        sources = {s["evidence_source_id"]: s for s in t["evidence_sources"]}
        for record in records(self.model):
            expected = {(r["anchor_id"], r["evidence_source_id"]) for r in t["record_evidence"] if r["record_kind"] == record["kind"] and r["record_id"] == record["id"]}
            self.assertEqual({(e["anchor_id"], e["source_id"]) for e in record["evidence"]}, expected)
            for e in record["evidence"]:
                s = sources[e["source_id"]]
                for key in ("snapshot_status", "retrieved_at", "published_at", "content_hash"):
                    self.assertEqual(e[key], s[key])
                self.assertEqual(e["source_review_status"], s["review_status"])
            self.assertTrue((APP / record["note_path"]).is_file())

    def test_schema_rejects_promotion_wrong_ids_counts_and_invalid_dates(self):
        mutations = [lambda m: m.update(canonical_record=True), lambda m: m["body_review_context"].update(canonical_relationship=True),
            lambda m: m["organisation"].update(id=BODY), lambda m: m["positions_2026"]["claims"].append({}),
            lambda m: m["historical_reform"]["relationships"].append({}), lambda m: m["procurement"]["notices"].pop(),
            lambda m: m["body_review_context"]["excluded_held_row_ids"].pop(), lambda m: m.update(influence_score=100),
            lambda m: m["body_review_context"]["rows"][0]["term"].update(to="2030-02-30")]
        for mutate in mutations:
            bad = deepcopy(self.model); mutate(bad)
            with self.assertRaises(ValidationError): validate(bad)

    def test_builder_rejects_unverified_or_unbacked_identity(self):
        b = deepcopy(self.basis)
        next(r for r in b["snapshot"]["tables"]["entities"] if r["entity_id"] == ACCC)["review_status"] = "proposed"
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)
        b = deepcopy(self.basis)
        b["snapshot"]["tables"]["record_evidence"] = [r for r in b["snapshot"]["tables"]["record_evidence"] if r["record_id"] != ACCC]
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)

    def test_builder_rejects_contract_endpoint_or_basis_event_drift(self):
        b = deepcopy(self.basis)
        next(r for r in b["procurement"]["contracts"] if r["agencyId"] == ACCC)["supplierId"] = BODY
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)
        b = deepcopy(self.basis); eid = self.model["procurement"]["notices"][0]["event_record"]["id"]
        b["snapshot"]["tables"]["relationship_events"] = [r for r in b["snapshot"]["tables"]["relationship_events"] if r["event_id"] != eid]
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)

    def test_builder_rejects_role_rewrite_and_hold_promotion(self):
        b = deepcopy(self.basis)
        next(r for r in b["appointments"]["reviewed_rows"] if r["body_id"] == BODY and r["role"] == "Associate member")["role"] = "Commissioner"
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)
        b = deepcopy(self.basis)
        next(r for r in b["appointments"]["held_rows"] if r["body_id"] == BODY)["canonical"] = {}
        with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)

    def test_builder_rejects_new_reform_position_or_parent_connection(self):
        for kind in ("reform", "position", "parent"):
            b = deepcopy(self.basis); t = b["snapshot"]["tables"]
            if kind == "reform":
                r = next(r for r in t["relationships"] if r["reform_id"])
                r["subject_id"] = ACCC
            elif kind == "position":
                next(r for r in t["claims"] if r["reform_id"] == self.model["positions_2026"]["reform_id"])["claimant_id"] = ACCC
            else:
                t["relationships"].append({**t["relationships"][0], "subject_id": ACCC, "object_id": BODY, "reform_id": None})
            with self.assertRaises(ValueError): build_model(b, self.audit, self.approval)

    def test_embedded_json_is_safe_and_lossless(self):
        probe = deepcopy(self.model); probe["organisation"]["name"] = '</script><script>alert(1)</script>&\u2028'
        payload = re.search(r'<script type="application/json" id="profile-data">(.*?)</script>', render(probe).decode(), re.S)[1]
        self.assertNotIn("<", payload)
        self.assertEqual(json.loads(payload), probe)


if __name__ == "__main__":
    unittest.main()
