from copy import deepcopy
import json
from pathlib import Path
import unittest

from jsonschema import ValidationError

from power_map.appointments_browser import (
    APP, ROOT, EXPECTED_COUNTS, build_model, encode, load_inputs, render, validate_model,
)


class AppointmentsBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values, cls.hashes, cls.locks = load_inputs()
        cls.model = build_model(cls.values, cls.hashes)

    def test_frozen_population_and_evidence_reconcile(self):
        self.assertEqual(self.model["counts"], EXPECTED_COUNTS)
        self.assertEqual(len(self.model["record_evidence"]), 298)
        self.assertEqual(len({r["record_id"] for r in self.model["record_evidence"]}), 110)
        evidence = {e["anchor_id"]: e for e in self.model["evidence"]}
        for link in self.model["record_evidence"]:
            self.assertEqual(evidence[link["anchor_id"]]["source_id"], link["evidence_source_id"])
        self.assertGreaterEqual(len(self.locks), 95)

    def test_holds_have_no_canonical_identity_or_computable_interval(self):
        for row in self.model["held_rows"]:
            self.assertIsNone(row["canonical"])
            self.assertIsNone(row["interval"])
            self.assertTrue(row["release_condition"])
            self.assertEqual(len(row["staged_items"]), 3)
        self.assertEqual(sum("2099" in r["source"]["original_interval"]["to"] for r in self.model["held_rows"]), 4)
        symons = next(r for r in self.model["held_rows"] if r["name"] == "Kate Symons")
        self.assertIn("26 September 2029", symons["research_rationale"])
        self.assertEqual(symons["source"]["cells"][3], "25 September 2029")

    def test_fry_correction_preserves_original_spelling_and_term(self):
        row = next(r for r in self.model["reviewed_rows"] if "Fry" in r["name"])
        self.assertEqual(row["name"], "Renée Fry-McKibbin")
        self.assertIn("Renee Fry-McKibbon", row["source"]["cells"][1])
        self.assertEqual(row["interval"]["to"], "2030-02-28")
        self.assertEqual(row["source"]["original_interval"]["to"], "2028-02-28")

    def test_identity_reuse_keeps_distinct_role_records(self):
        rows = [r for r in self.model["reviewed_rows"] if r["name"] == "Andrea Laing"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(len({r["canonical"]["person_id"] for r in rows}), 1)
        self.assertEqual(len({r["canonical"]["relationship_id"] for r in rows}), 2)
        self.assertEqual(len({r["body_id"] for r in rows}), 1)

    def test_rejects_canonical_date_and_endpoint_drift(self):
        for table, key, value in [("events", "event_date", "2000-01-01"), ("relationships", "subject_id", "ent-" + "a" * 32)]:
            with self.subTest(table=table):
                values = deepcopy(self.values)
                targets = set(values["receipt"]["target_ids"])
                id_field = {"events": "event_id", "relationships": "relationship_id"}[table]
                row = next(r for r in values["snapshot"]["tables"][table] if r[id_field] in targets)
                row[key] = value
                with self.assertRaisesRegex(ValueError, "Canonical projection mismatch"):
                    build_model(values, self.hashes)

    def test_rejects_released_hold(self):
        values = deepcopy(self.values)
        queue_id = values["manifest"]["draft"]["excluded"][0]["queue_item_id"]
        next(q for q in values["audit"]["open_review_items"] if q["queue_item_id"] == queue_id)["status"] = "resolved"
        with self.assertRaisesRegex(ValueError, "Held queue item no longer open"):
            build_model(values, self.hashes)

    def test_rejects_false_independent_signoff(self):
        values = deepcopy(self.values)
        values["review"]["rows"][0]["p_review"]["independent_human_signoff"] = True
        with self.assertRaisesRegex(ValueError, "Review attribution changed"):
            build_model(values, self.hashes)

    def test_contract_rejects_usable_held_dates_and_extra_fields(self):
        for mutate in (lambda m: m["held_rows"][0].update(interval={"from": "2020-01-01", "to": "2099-12-31"}),
                       lambda m: m.update(deployment_authorized=True)):
            model = deepcopy(self.model); mutate(model)
            with self.assertRaises(ValidationError):
                validate_model(model)

    def test_source_status_and_pdf_page_provenance_preserved(self):
        self.assertTrue(any(e["source_review_status"] == "proposed" for e in self.model["evidence"]))
        for item in self.model["evidence"]:
            if "PDF p.165" in item["locator"]:
                self.assertTrue(item["url"].endswith("#page=165"))
            if item["snapshot_status"] == "reference_only":
                self.assertIsNone(item["content_hash"])

    def test_generated_outputs_are_deterministic_and_json_cannot_close_script(self):
        self.assertEqual((APP / "data/appointments.v0.1.0.json").read_bytes(), encode(self.model))
        self.assertEqual((APP / "index.html").read_bytes(), render(self.model))
        model = deepcopy(self.model)
        model["reviewed_rows"][0]["name"] = "</script><script>bad()</script>"
        from power_map.appointments_overlap import build_inventory
        html = render(model, overlap=build_inventory(self.model)).decode()
        self.assertNotIn("</script><script>bad()", html)
        self.assertIn("\\u003c/script>", html)
        self.assertNotIn("fetch(", html)

    def test_local_canonical_note_targets_exist(self):
        for link in self.model["record_evidence"]:
            folder = {"entity": "entities", "event": "events", "relationship": "relationships"}[link["record_kind"]]
            self.assertTrue((ROOT / "power-map/07-obsidian/generated" / folder / (link["record_id"] + ".md")).is_file())


if __name__ == "__main__":
    unittest.main()
