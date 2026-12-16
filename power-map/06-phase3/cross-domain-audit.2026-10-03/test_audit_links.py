from copy import deepcopy
import json
import unittest

from audit_links import HERE, audit, encoded, intersections, load_basis, primary_populations, typed_links


class CrossDomainAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.basis = load_basis()
        cls.result = audit(cls.basis)

    def test_saved_audit_is_deterministic_and_inputs_unchanged(self):
        before = deepcopy(self.basis)
        self.assertEqual(encoded(audit(self.basis)), (HERE / "cross-domain-audit.json").read_bytes())
        self.assertEqual(self.basis, before)

    def test_exact_primary_coverage_and_zero_connections(self):
        self.assertEqual({k: v["count"] for k, v in self.result["primary_populations"].items()}, {"appointments": 38, "procurement": 320, "positions_2026": 14})
        self.assertEqual(len(self.result["entity_coverage"]), 372)
        self.assertTrue(all(x["count"] == 0 for x in self.result["primary_exact_id_intersections"]))
        self.assertTrue(all(x["count"] == 0 for x in self.result["primary_direct_typed_links"]))
        self.assertEqual(self.result["primary_shared_events"], [])

    def test_names_cannot_create_identity_matches(self):
        a = {"reviewed_rows": [{"name": "Identical name", "canonical": {"person_id": "person-A"}, "body_id": "body-A"}]}
        p = {"contracts": [{"agencyId": "org-A", "supplierId": "org-B", "agencyName": "Identical name"}]}
        r = {"actors": [{"actorId": "org-C", "name": "Identical name"}]}
        populations = primary_populations(a, p, r)
        self.assertTrue(all(x["count"] == 0 for x in intersections(populations)))
        r["actors"][0]["actorId"] = "org-A"
        self.assertEqual(sum(x["count"] for x in intersections(primary_populations(a, p, r))), 1)

    def test_typed_links_use_existing_verified_records_not_names(self):
        row = {"relationship_id": "edge-1", "subject_id": "A", "object_id": "B", "review_status": "verified", "superseded_at": None}
        groups = {"one": {"A"}, "two": {"B"}}
        self.assertEqual(typed_links([row], groups)[0]["relationship_ids"], ["edge-1"])
        self.assertEqual(typed_links([{**row, "review_status": "proposed"}], groups)[0]["count"], 0)
        self.assertEqual(typed_links([{**row, "superseded_at": "2026-01-01"}], groups)[0]["count"], 0)

    def test_apra_is_historical_context_not_a_2026_position(self):
        self.assertEqual(len(self.result["existing_cross_domain_bridges"]), 1)
        bridge = self.result["existing_cross_domain_bridges"][0]
        self.assertEqual(bridge["entity"]["entity_id"], "ent-2fce6be6cb3557e0b5e94ebe91d9c61c")
        self.assertEqual(bridge["reform_id"], "ent-dad0fdc1ef2857a283d2f39b671e6b75")
        self.assertEqual({r["predicate"] for r in bridge["reform_relationships"]}, {"ADMINISTERS", "IMPLEMENTS"})
        self.assertEqual(len(bridge["procurement_notices"]), 10)
        self.assertEqual(bridge["position_claim_ids"], [])
        current = next(x for x in self.result["reform_contexts"] if x["reform"]["entity_id"] == "ent-20a594711c355c6fa0f906f7dc8d25d0")
        self.assertEqual(current["exact_primary_intersections"]["procurement"], [])

    def test_contextual_parents_are_not_canonical_edges(self):
        rows = self.result["body_context_audit"]
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum(bool(x["contextual_parent"]) for x in rows), 2)
        self.assertTrue(all(not x["existing_parent_relationship_ids"] for x in rows))
        counts = {x["body"]["name"]: len(x["parent_procurement_notice_ids"]) for x in rows}
        self.assertEqual(counts["APRA Executive Board"], 10)
        self.assertEqual(counts["ACCC Commission (decision-making body)"], 18)
        self.assertTrue(all(x["body"]["entity_id"] != x["contextual_parent"]["entity_id"] for x in rows if x["contextual_parent"]))

    def test_treasury_gap_stays_unresolved_with_distinct_ids(self):
        rows = self.result["identity_review_gaps"]["treasury_separate_records"]
        self.assertEqual(len({r["entity_id"] for r in rows}), 3)
        self.assertEqual([len(r["procurement_agency_notice_ids"]) for r in rows], [0, 22, 0])
        self.assertEqual([len(r["procurement_supplier_notice_ids"]) for r in rows], [0, 0, 12])
        self.assertIn("92 802 414 793", rows[1]["review_notes"])
        self.assertIn("92 802 414 793", rows[2]["review_notes"])
        self.assertEqual(self.result["identity_review_gaps"]["structured_identifier_collisions"], [])
        self.assertEqual([r["external_identifiers"][0]["system"] for r in rows], ["official_website", "agor", "abn"])

    def test_holds_and_queue_are_unchanged_and_excluded(self):
        x = self.result["exclusions"]
        self.assertEqual([x[k] for k in ("held_appointment_rows", "held_appointment_queue_items", "vacancies", "procurement_open_source_records", "total_existing_open_review_items")], [6, 18, 2, 11, 29])
        self.assertFalse(x["new_audit_gaps_written_to_canonical_queue"])
        self.assertEqual(sum(len(b["reviewed_appointment_row_ids"]) for b in self.result["body_context_audit"]), 36)

    def test_missing_or_misattributed_evidence_fails(self):
        basis = deepcopy(self.basis)
        claim_id = basis["positions"]["claims"][0]["claimId"]
        basis["snapshot"]["tables"]["claim_evidence"] = [r for r in basis["snapshot"]["tables"]["claim_evidence"] if r["claim_id"] != claim_id]
        with self.assertRaisesRegex(ValueError, "lacks evidence"):
            audit(basis)
        basis = deepcopy(self.basis)
        basis["procurement"]["contracts"][0]["agencyId"] = basis["procurement"]["contracts"][0]["supplierId"]
        with self.assertRaises(ValueError):
            audit(basis)

    def test_source_status_and_hash_availability_are_not_promoted(self):
        sources = {r["evidence_source_id"]: r for r in self.basis["snapshot"]["tables"]["evidence_sources"]}
        for item in self.result["evidence_catalogue"]:
            for key in ("review_status", "snapshot_status", "content_hash", "retrieved_at"):
                self.assertEqual(item[key], sources[item["evidence_source_id"]][key])
        self.assertTrue(any(r["review_status"] == "proposed" for r in self.result["evidence_catalogue"]))
        self.assertTrue(any(r["content_hash"] is None for r in self.result["evidence_catalogue"]))


if __name__ == "__main__":
    unittest.main()
