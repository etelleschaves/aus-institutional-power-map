"""Checks for source loss, premature identity merges and date interpretation."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from power_map.appointments_pilot import (
    encoded, make_proposals, name_candidate, parse_observation,
    repeated_identity_candidates, sha256, validate_population,
    validate_proposals, verify_selection_lock, write_once,
)
from power_map.db import POWER_MAP_ROOT
from power_map.snapshot import capture_bytes


DOMAIN = POWER_MAP_ROOT / "09-appointments-interlocks"


class AppointmentsPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope = json.loads((DOMAIN / "commonwealth-appointments-pilot-scope.v0.1.0.json").read_text())
        cls.observations = json.loads((DOMAIN / "source/directory-rendered-observations.2026-10-01.json").read_text())
        cls.pages = {p["page_id"]: p for p in cls.scope["source"]["pages"]}

    def test_captured_rows_correct_earlier_name_count_and_keep_vacancies(self):
        rows, pages = validate_population(self.observations, self.scope)
        occupied = [r for r in rows if not r["vacant"]]
        groups = repeated_identity_candidates(rows)
        self.assertEqual((len(rows), len(occupied), len(pages)), (44, 42, 5))
        self.assertEqual(len({r["name_candidate_key"] for r in occupied}), 38)
        self.assertEqual(sum(g["cross_body"] for g in groups), 3)
        self.assertEqual({g["name_candidate_key"] for g in groups if g["cross_body"]}, {"john lonsdale", "gina cass gottlieb", "jenny wilkinson"})
        self.assertEqual(sum("end_date_2099_meaning_unresolved" in r["flags"] for r in rows), 4)
        self.assertTrue(all(p["occupied_delta_from_audit"] == 0 and p["vacancy_delta_from_audit"] == 0 for p in pages))

    def test_name_normalization_is_candidate_only_and_preserves_source_spacing(self):
        self.assertEqual(name_candidate("The Hon. David Bradbury"), "david bradbury")
        self.assertEqual(name_candidate("Ms  Meredith Leigh"), "meredith leigh")
        rows, _ = validate_population(self.observations, self.scope)
        meredith = next(r for r in rows if r["name_candidate_key"] == "meredith leigh")
        self.assertEqual(meredith["source_row"]["cells"][1], "Ms  Meredith Leigh")

    def test_unknown_end_date_does_not_become_open_ended_or_verified_overlap(self):
        rows, _ = validate_population(self.observations, self.scope)
        jenny_rows = [r for r in rows if r["name_candidate_key"] == "jenny wilkinson"]
        self.assertTrue(all(r["valid_to_as_reported"] == "2099-01-01" for r in jenny_rows))
        group = next(g for g in repeated_identity_candidates(rows) if g["name_candidate_key"] == "jenny wilkinson")
        self.assertIsNone(group["reported_term_overlap_candidate"])
        self.assertFalse(group["canonical_relationship_created"])

    def test_schema_valid_proposals_do_not_merge_names_or_create_vacancy_people(self):
        rows, _ = validate_population(self.observations, self.scope)
        snapshots = {p["page_id"]: {"evidence_source_id": "src-test-" + p["page_id"], "snapshot_id": "snap-test", "sha256": "a" * 64} for p in self.scope["source"]["pages"]}
        proposals = make_proposals(rows, snapshots, "2026-10-01T17:20:00Z")
        validation = validate_proposals(proposals, POWER_MAP_ROOT / "01-ontology/schemas")
        self.assertEqual(validation["schema_valid_records"], 131)
        people = [p for p in proposals["entities"] if p["entity_type"] == "person"]
        self.assertEqual(len(people), 42)
        self.assertEqual(len({p["entity_id"] for p in people}), 42)
        self.assertTrue(all(p["canonical_name"] != "VACANT" and p["valid_from"] is None for p in people))
        self.assertEqual(len(proposals["row_review"]), 42)
        self.assertTrue(all(r["decision"] is None for r in proposals["row_review"]))
        self.assertEqual({r["predicate"] for r in proposals["relationships"]}, {"MEMBER_OF"})
        self.assertEqual(len(proposals["events"]), 42)

    def test_parser_refuses_changed_columns_duplicate_rows_and_invalid_dates(self):
        original = self.observations[0]
        for mutation in ("headers", "width", "date", "duplicate", "title", "missing_heading"):
            observation = copy.deepcopy(original)
            table = observation["tables"][0]
            if mutation == "headers":
                table["headers"][2] = "Published"
            elif mutation == "width":
                table["rows"][0]["cells"].pop()
            elif mutation == "date":
                table["rows"][0]["cells"][2] = "31 February 2026"
            elif mutation == "duplicate":
                table["rows"][1] = copy.deepcopy(table["rows"][0])
                table["rows"][1]["row_index"] = 2
            elif mutation == "title":
                observation["page_titles"] = ["Different body"]
            else:
                observation["headings"].remove("Current board appointments")
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                parse_observation(observation, self.pages[observation["page_id"]])

    def test_population_refuses_duplicate_missing_or_out_of_scope_pages(self):
        variants = [self.observations[:-1], self.observations + [self.observations[0]]]
        changed = copy.deepcopy(self.observations)
        changed[0]["url"] = "https://example.com/other-body"
        variants.append(changed)
        for observations in variants:
            with self.assertRaises(ValueError):
                validate_population(observations, self.scope)

    def test_missing_dates_remain_missing_and_vacancy_person_links_fail(self):
        observation = copy.deepcopy(self.observations[0])
        observation["tables"][0]["rows"][0]["cells"][3] = ""
        rows = parse_observation(observation, self.pages[observation["page_id"]])
        self.assertIsNone(rows[0]["valid_to_as_reported"])
        self.assertIn("missing_term_date", rows[0]["flags"])
        observation["tables"][0]["rows"][0]["cells"] = ["Member", "VACANT", "", ""]
        with self.assertRaises(ValueError):
            parse_observation(observation, self.pages[observation["page_id"]])

    def test_reordering_does_not_change_appointment_keys(self):
        original = self.observations[0]
        changed = copy.deepcopy(original)
        changed["tables"][0]["rows"].reverse()
        for i, row in enumerate(changed["tables"][0]["rows"], 1):
            row["row_index"] = i
        page = self.pages[original["page_id"]]
        before = parse_observation(original, page)
        after = parse_observation(changed, page)
        self.assertEqual({r["row_id"] for r in before}, {r["row_id"] for r in after})

    def test_content_addressed_capture_round_trips_and_refuses_tampering(self):
        original = self.observations[0]
        payload = encoded(original)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            kwargs = dict(data_root=root, catalog_source_id="src-test-appointments", canonical_url=original["url"], retrieved_at=original["captured_at"], content_type="application/json", adapter_name="directory_appointments_rendered", adapter_version="0.1.0")
            manifest = capture_bytes(payload, **kwargs)
            path = root / manifest["storage_path"]
            self.assertEqual(json.loads(path.read_bytes()), original)
            self.assertEqual(manifest["sha256"], sha256(payload))
            self.assertEqual(capture_bytes(payload, **kwargs), manifest)
            path.write_bytes(b"tampered test fixture")
            with self.assertRaises(ValueError):
                capture_bytes(payload, **kwargs)

    def test_preserves_original_selection_lock_and_refuses_artifact_overwrite(self):
        verify_selection_lock(DOMAIN / "review/commonwealth-appointments-domain-selection-lock.2026-09-27.json", POWER_MAP_ROOT.parent)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "artifact.json"
            write_once(path, b"first")
            write_once(path, b"first")
            with self.assertRaises(ValueError):
                write_once(path, b"changed")


if __name__ == "__main__":
    unittest.main()
