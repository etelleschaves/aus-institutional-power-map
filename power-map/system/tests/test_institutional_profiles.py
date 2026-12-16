from copy import deepcopy
from hashlib import sha256
import json
import re
import unittest
from jsonschema import ValidationError
from power_map.institutional_profiles import APP, KEYS, build_model, encode, load_basis, parity_report, records, render, validate


class SharedProfilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures, cls.approval = load_basis()
        cls.model = build_model(cls.fixtures, cls.approval)

    def test_deterministic_build_and_input_nonmutation(self):
        before = deepcopy(self.fixtures)
        self.assertEqual(build_model(self.fixtures, self.approval), self.model)
        self.assertEqual(before, self.fixtures)
        self.assertEqual(encode(self.model), (APP / "data/profiles.v0.1.0.json").read_bytes())
        self.assertEqual(render(self.model), (APP / "index.html").read_bytes())

    def test_exact_payload_bytes_match_both_sealed_fixtures(self):
        for key in KEYS:
            entry = self.model["profiles"][key]
            self.assertEqual(entry["payload"], self.fixtures[key])
            self.assertEqual(sha256(encode(entry["payload"])).hexdigest(), entry["source_model"]["sha256"])

    def test_parity_report_is_deterministic_and_has_no_diff(self):
        report = parity_report(self.model, self.fixtures)
        self.assertEqual(encode(report), (APP / "semantic-parity.json").read_bytes())
        for key in KEYS:
            self.assertEqual(report["profiles"][key]["structural_diff"], [])
            self.assertEqual(report["profiles"][key]["semantic_diff"], [])

    def test_only_two_explicit_adapters_and_successor_authority(self):
        self.assertEqual(set(self.model["profiles"]), {"apra", "accc"})
        self.assertEqual(self.approval["scope"]["adapter_keys"], list(KEYS))
        for forbidden in ("canonical_write", "new_population", "held_record_release", "MCP_activation"):
            self.assertIn(forbidden, self.approval["not_authorized"])

    def test_context_keys_keep_original_distinction(self):
        for key, expected in (("apra", "board_review_context"), ("accc", "body_review_context")):
            entry = self.model["profiles"][key]
            self.assertEqual(entry["adapter"]["body_context_key"], expected)
            self.assertFalse(entry["payload"][expected]["canonical_relationship"])
            self.assertNotEqual(entry["payload"]["organisation"]["id"], entry["payload"][expected]["body"]["id"])

    def test_observed_and_empty_sections_remain_distinct(self):
        apra, accc = (self.model["profiles"][k] for k in KEYS)
        self.assertEqual(apra["adapter"]["sections"]["reform"]["state"], "observed_records")
        self.assertEqual(accc["adapter"]["sections"]["reform"]["state"], "no_verified_records_in_scope")
        self.assertEqual(len(apra["payload"]["historical_reform"]["relationships"]), 2)
        self.assertEqual(accc["payload"]["historical_reform"]["relationships"], [])
        for p in (apra, accc):
            self.assertEqual(p["adapter"]["sections"]["positions"]["state"], "no_verified_records_in_scope")
            self.assertEqual(p["payload"]["positions_2026"]["claims"], [])

    def test_notice_and_appointment_ids_counts_roles_are_exact(self):
        for key, n, rows in (("apra", 10, 4), ("accc", 18, 13)):
            entry = self.model["profiles"][key]; p = entry["payload"]; body_key = entry["adapter"]["body_context_key"]
            self.assertEqual(len(p["procurement"]["notices"]), n)
            self.assertEqual(len(p[body_key]["rows"]), rows)
            self.assertEqual(p[body_key]["rows"], self.fixtures[key][body_key]["rows"])

    def test_holds_never_enter_accepted_rows(self):
        for key, expected in (("apra", 0), ("accc", 2)):
            entry = self.model["profiles"][key]; a = entry["adapter"]
            self.assertEqual(len(a["excluded_held_row_ids"]), expected)
            ids = {r["row_id"] for r in entry["payload"][a["body_context_key"]]["rows"]}
            self.assertFalse(ids & set(a["excluded_held_row_ids"]))
            self.assertEqual(entry["payload"]["exclusions"]["total_existing_open_review_items"], 29)

    def test_all_evidence_and_dates_are_preserved_not_rederived(self):
        for key in KEYS:
            original = list(records(self.fixtures[key]))
            successor = list(records(self.model["profiles"][key]["payload"]))
            self.assertEqual(original, successor)
            self.assertTrue(all((APP / r["note_path"]).is_file() for r in successor))

    def test_schema_rejects_new_adapter_or_combined_totals(self):
        for mutation in (lambda m: m["profiles"].update(treasury=m["profiles"]["apra"]), lambda m: m.update(combined_contracts=28), lambda m: m.update(canonical_record=True)):
            bad = deepcopy(self.model); mutation(bad)
            with self.assertRaises(ValidationError): validate(bad)

    def test_schema_rejects_wrong_inclusion_rules_and_context_promotion(self):
        mutations = [lambda m: m["profiles"]["accc"]["adapter"]["sections"]["reform"].update(state="observed_records"),
            lambda m: m["profiles"]["apra"]["payload"]["board_review_context"].update(canonical_relationship=True),
            lambda m: m["profiles"]["accc"]["adapter"]["excluded_held_row_ids"].clear()]
        for mutation in mutations:
            bad = deepcopy(self.model); mutation(bad)
            with self.assertRaises(ValidationError): validate(bad)

    def test_semantic_hash_rejects_role_flattening(self):
        bad = deepcopy(self.model)
        row = next(r for r in bad["profiles"]["accc"]["payload"]["body_review_context"]["rows"] if r["role"] == "Associate member")
        row["role"] = "Commissioner"
        with self.assertRaisesRegex(ValueError, "Semantic fixture drift"): validate(bad)

    def test_semantic_hash_rejects_evidence_or_date_rewrites(self):
        for field, value in (("reported_value_aud", "1.00"), ("end_date", "2028-01-01")):
            bad = deepcopy(self.model); bad["profiles"]["apra"]["payload"]["procurement"]["notices"][0][field] = value
            with self.assertRaisesRegex(ValueError, "Semantic fixture drift"): validate(bad)
        bad = deepcopy(self.model); bad["profiles"]["accc"]["payload"]["organisation"]["record"]["evidence"][0]["source_review_status"] = "verified"
        # Use an unmistakably different string even if that source was already verified.
        bad["profiles"]["accc"]["payload"]["organisation"]["record"]["evidence"][0]["source_review_status"] = "invented_promotion"
        with self.assertRaisesRegex(ValueError, "Semantic fixture drift"): validate(bad)

    def test_held_row_replacement_rejected_even_with_same_count(self):
        bad = deepcopy(self.model); entry = bad["profiles"]["accc"]
        entry["payload"]["body_review_context"]["rows"][0]["row_id"] = entry["adapter"]["excluded_held_row_ids"][0]
        with self.assertRaisesRegex(ValueError, "Semantic fixture drift"): validate(bad)

    def test_invalid_dates_rejected_by_locally_registered_source_schema(self):
        bad = deepcopy(self.model)
        bad["profiles"]["apra"]["payload"]["procurement"]["notices"][0]["start_date"] = "2026-02-30"
        with self.assertRaises(ValidationError): validate(bad)

    def test_embedded_json_safe_and_lossless(self):
        bad = deepcopy(self.model); bad["profiles"]["apra"]["payload"]["organisation"]["name"] = '</script><script>alert(1)</script>&\u2028'
        payload = re.search(r'<script type="application/json" id="profile-data">(.*?)</script>', render(bad).decode(), re.S)[1]
        self.assertNotIn("<", payload)
        self.assertEqual(json.loads(payload), bad)


if __name__ == "__main__":
    unittest.main()
