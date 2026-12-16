from copy import deepcopy
from itertools import permutations
import json
import unittest

from jsonschema import ValidationError

from power_map.appointments_browser import APP, load_inputs, build_model
from power_map.appointments_overlap import (
    build_inventory, derive_witnesses, normalize_query, query_inventory, query_groups,
    union_intervals, validate_contract, valid_date, verify_approval,
)


def query(start="2026-10-01", end=None, bodies=None, search=""):
    return {"mode": "on_date" if end is None else "within_window", "from": start, "to": end or start, "body_ids": sorted(bodies or []), "search": search}


def synthetic_rows(template, specs):
    """Synthetic fixtures never pass through the pinned production builder."""
    rows, links = [], []
    for i, (person, body, start, end) in enumerate(specs, 1):
        row = deepcopy(template)
        row.update(row_id=f"arow-{i:032x}", body_id=f"ent-{body + 1000:032x}", name="Same Display Name",
                   role="Synthetic role " + str(i), interval={"from": start, "to": end})
        row["canonical"].update(person_id=f"ent-{person:032x}", event_id=f"evt-{i:032x}", relationship_id=f"rel-{i:032x}")
        row["source"]["cells"][1] = "Synthetic source name"
        row["source"]["original_interval"] = deepcopy(row["interval"])
        for kind, record in [("entity", row["canonical"]["person_id"]), ("entity", row["body_id"]),
                             ("event", row["canonical"]["event_id"]), ("relationship", row["canonical"]["relationship_id"])]:
            link = {"record_kind": kind, "record_id": record, "anchor_id": "anc-" + "a" * 32, "evidence_source_id": "src-test"}
            if link not in links:
                links.append(link)
        rows.append(row)
    return rows, {row["body_id"] for row in rows}, links


class AppointmentsOverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        values, hashes, _ = load_inputs()
        cls.model = build_model(values, hashes)
        cls.inventory = build_inventory(cls.model)
        cls.template = cls.model["reviewed_rows"][0]

    def synthetic(self, specs):
        return derive_witnesses(*synthetic_rows(self.template, specs))

    def test_explicit_approval_is_scoped_and_proposal_is_preserved(self):
        approval = verify_approval()
        self.assertEqual(approval["authorization_quote"], "All approved D1-D8")
        self.assertIn("canonical_database_write", approval["not_authorized"])
        self.assertFalse(approval["agent_review_is_user_approval"])

    def test_inventory_and_default_response_match_saved_artifacts(self):
        self.assertEqual(self.inventory, json.loads((APP / "data/appointments-declared-overlap.v0.1.0.json").read_bytes()))
        response = query_inventory(self.inventory, query())
        self.assertEqual(response, json.loads((APP / "data/appointments-declared-overlap.snapshot-response.v0.1.0.json").read_bytes()))
        self.assertEqual(response["result_counts"], dict.fromkeys(["distinct_people", "distinct_body_pairs", "person_body_pair_results", "witness_row_pairs"], 2))
        self.assertEqual({g["person_name"] for g in response["groups"]}, {"Gina Cass-Gottlieb", "John Lonsdale"})
        self.assertFalse(response["canonical_record"])

    def test_approved_full_intervals_and_inclusive_boundaries(self):
        expected = {"Gina Cass-Gottlieb": ("2023-08-01", "2027-03-20", "2023-07-31", "2027-03-21"),
                    "John Lonsdale": ("2022-11-01", "2027-10-30", "2022-10-31", "2027-10-31")}
        for w in self.inventory["witnesses"]:
            start, end, before, after = expected[w["person_name"]]
            self.assertEqual(w["full_overlap"], {"from": start, "to": end})
            for day, count in [(start, 1), (end, 1), (before, 0), (after, 0)]:
                groups, _ = query_groups([w], query(day))
                self.assertEqual(len(groups), count)
                if groups:
                    self.assertEqual(groups[0]["witnesses"][0]["effective_overlap"], {"from": day, "to": day})

    def test_window_clips_without_mutating_input(self):
        before = deepcopy(self.inventory)
        response = query_inventory(self.inventory, query("2026-01-01", "2026-12-31"))
        for g in response["groups"]:
            self.assertEqual(g["coverage_intervals"], [{"from": "2026-01-01", "to": "2026-12-31"}])
            self.assertNotEqual(g["witnesses"][0]["full_overlap"], g["witnesses"][0]["effective_overlap"])
        self.assertEqual(before, self.inventory)

    def test_body_selectors_zero_one_two_and_rejections(self):
        pair = self.inventory["witnesses"][0]["body_ids"]
        bodies = {b["entity_id"] for b in self.model["bodies"]}
        for selected in [[], [pair[0]], pair]:
            actual = query_inventory(self.inventory, query(bodies=selected))
            self.assertGreaterEqual(len(actual["groups"]), 1)
        for selected in [[pair[0], pair[0]], ["unknown"], list(bodies)[:3], [[]], None]:
            invalid = query(); invalid["body_ids"] = selected
            with self.assertRaises(ValueError):
                normalize_query(invalid, bodies)

    def test_invalid_queries_are_errors_not_empty_results(self):
        for invalid in [query(""), query("0000-01-01"), query("2026-02-29"), query("2026-02-30"), query("2026-12-31", "2026-01-01"),
                        {**query(), "extra": True}, {**query(), "mode": "unknown"}, {**query(), "to": "2026-10-02"}, query(search="x" * 201)]:
            with self.assertRaises(ValueError):
                normalize_query(invalid, set())
        self.assertTrue(valid_date("2024-02-29"))
        self.assertTrue(valid_date("0001-01-01"))
        self.assertEqual(query_inventory(self.inventory, query("2000-01-01"))["groups"], [])

    def test_same_body_and_identical_names_do_not_create_matches(self):
        self.assertEqual(self.synthetic([(1, 1, "2026-01-01", "2026-12-31"), (1, 1, "2026-01-01", "2026-12-31")]), [])
        self.assertEqual(self.synthetic([(1, 1, "2026-01-01", "2026-12-31"), (2, 2, "2026-01-01", "2026-12-31")]), [])
        names = {w["person_name"] for w in self.inventory["witnesses"]}
        self.assertNotIn("Andrea Laing", names); self.assertNotIn("Jenny Wilkinson", names)

    def test_same_day_and_disjoint_terms(self):
        same_day = self.synthetic([(1, 1, "2026-01-01", "2026-02-01"), (1, 2, "2026-02-01", "2026-03-01")])
        self.assertEqual(same_day[0]["full_overlap"], {"from": "2026-02-01", "to": "2026-02-01"})
        self.assertEqual(self.synthetic([(1, 1, "2026-01-01", "2026-01-31"), (1, 2, "2026-02-01", "2026-03-01")]), [])

    def test_multiple_roles_merge_coverage_not_witnesses_or_people(self):
        witnesses = self.synthetic([(1, 1, "2026-01-01", "2026-03-31"), (1, 1, "2026-02-01", "2026-04-30"), (1, 2, "2026-01-01", "2026-12-31")])
        groups, counts = query_groups(witnesses, query("2026-01-01", "2026-12-31"))
        self.assertEqual(counts, {"distinct_people": 1, "distinct_body_pairs": 1, "person_body_pair_results": 1, "witness_row_pairs": 2})
        self.assertEqual(groups[0]["coverage_intervals"], [{"from": "2026-01-01", "to": "2026-04-30"}])
        self.assertEqual(len(groups[0]["witnesses"]), 2)

    def test_adjacent_coverage_merges_but_real_gap_is_preserved(self):
        intervals = [{"from": "2024-02-28", "to": "2024-02-29"}, {"from": "2024-03-01", "to": "2024-03-02"}, {"from": "2024-03-04", "to": "2024-03-05"}]
        self.assertEqual(union_intervals(intervals), [{"from": "2024-02-28", "to": "2024-03-02"}, intervals[2]])

    def test_two_people_on_one_body_pair_have_separate_counts(self):
        witnesses = self.synthetic([(p, b, "2026-01-01", "2026-12-31") for p in (1, 2) for b in (1, 2)])
        _, counts = query_groups(witnesses, query())
        self.assertEqual(counts, {"distinct_people": 2, "distinct_body_pairs": 1, "person_body_pair_results": 2, "witness_row_pairs": 2})

    def test_three_bodies_do_not_imply_joint_simultaneity(self):
        witnesses = self.synthetic([(1, 1, "2026-01-01", "2026-04-30"), (1, 2, "2026-04-01", "2026-08-31"), (1, 3, "2026-08-01", "2026-12-31")])
        groups, counts = query_groups(witnesses, query("2026-01-01", "2026-12-31"))
        self.assertEqual(counts["distinct_body_pairs"], 2)
        self.assertEqual([g["coverage_intervals"] for g in groups], [[{"from": "2026-04-01", "to": "2026-04-30"}], [{"from": "2026-08-01", "to": "2026-08-31"}]])
        self.assertEqual(query_groups(witnesses, query("2026-06-01"))[0], [])

    def test_held_unknown_sentinel_and_duplicate_reviewed_rows_fail_closed(self):
        rows, bodies, links = synthetic_rows(self.template, [(1, 1, "2026-01-01", "2026-12-31"), (1, 2, "2026-01-01", "2026-12-31")])
        for mutate in [lambda r: r.update(held=True), lambda r: r.update(interval=None), lambda r: r["interval"].update(to="2099-12-31"),
                       lambda r: r["interval"].update(to="2025-01-01"), lambda r: r["canonical"].update(review_status="proposed")]:
            damaged = deepcopy(rows); mutate(damaged[0])
            with self.assertRaises(ValueError): derive_witnesses(damaged, bodies, links)
        with self.assertRaises(ValueError): derive_witnesses(rows + [rows[0]], bodies, links)
        with self.assertRaises(ValueError): build_inventory({**self.model, "held_rows": []})

    def test_evidence_is_record_specific_and_sources_do_not_get_promoted(self):
        by_record = {}
        for link in self.model["record_evidence"]:
            by_record.setdefault((link["record_kind"], link["record_id"]), set()).add(link["anchor_id"])
        for witness in self.inventory["witnesses"]:
            for row in witness["backing_rows"]:
                self.assertEqual({e["purpose"] for e in row["record_specific_evidence"]}, {"person_identity", "appointment", "membership", "body_context"})
                for link in row["record_specific_evidence"]:
                    self.assertEqual(set(link["anchor_ids"]), by_record[(link["record_kind"], link["record_id"])])
        self.assertEqual(self.inventory["basis"]["evidence"], self.model["evidence"])
        self.assertEqual(self.inventory["basis"]["held_rows"], self.model["held_rows"])

    def test_rejects_witness_provenance_and_schema_tampering(self):
        for mutate in [lambda i: i["witnesses"][0]["full_overlap"].update(to="2030-01-01"), lambda i: i["provenance"].update(snapshot_sha256="0" * 64)]:
            bad = deepcopy(self.inventory); mutate(bad)
            with self.assertRaises(ValueError): query_inventory(bad, query())
        for mutate in [lambda i: i.update(canonical_record=True), lambda i: i.update(review_status="verified"), lambda i: i["witnesses"][0].update(body_ids=[i["witnesses"][0]["body_ids"][0]] * 2)]:
            bad = deepcopy(self.inventory); mutate(bad)
            with self.assertRaises(ValidationError): validate_contract(bad)

    def test_derived_witness_order_is_deterministic(self):
        rows, bodies, links = synthetic_rows(self.template, [(1, 1, "2026-01-01", "2026-12-31"), (1, 2, "2026-01-01", "2026-12-31"), (1, 3, "2026-01-01", "2026-12-31")])
        expected = derive_witnesses(rows, bodies, links)
        for order in permutations(rows): self.assertEqual(derive_witnesses(list(order), bodies, list(reversed(links))), expected)


if __name__ == "__main__":
    unittest.main()
