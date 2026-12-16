"""Offline acceptance and regression tests for the two local decision adapters.

Fixture equality tests protect source meaning; generic validation checks shape,
references and provenance. Passing schema validation alone does not prove a
paraphrase true or establish an unknown historical action date.
"""
import contextlib
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_cases as build
import validate_cases as validation


PINNED_INPUTS = {
    "yfys_ledger": "e6ef27619085e98ade8e97bd832f3d34719deccb809f198fbe71a06da636a0b2",
    "ndis_ledger": "acc106c8943935d84ca001552cdf511b758b1b5a659a68d87a82b21d0de14fbf",
    "yfys_brief": "005f2a53ede17e2c98fdc7c7ffb6e8585d703cfcb0fc28abaeedd64f0a83c862",
    "ndis_brief": "d0094473f0aee581be9e650f314cce9e175fbdfae8d950b60ab93bc85cb11118",
    "bindings": "84e8acfb488b0f09245227b3633d1ebf84297f791dfde72afd97d9b8217163c2",
}
APRA_ID = "ent-2fce6be6cb3557e0b5e94ebe91d9c61c"
CORE_IDS = {APRA_ID, "ent-dad0fdc1ef2857a283d2f39b671e6b75", "ent-2e153f69643e5b7fb74d3003ae151f5b"}


def by_id(rows):
    return {row["id"]: row for row in rows}


class CaseFormatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.yledger = build.read_input("yfys_ledger")
        cls.nledger = build.read_input("ndis_ledger")
        cls.bindings = build.read_input("bindings")
        cls.cases = build.build_all()
        cls.yfys = cls.cases["yfys-2021.case.json"]
        cls.ndis = cls.cases["ndis-therapy-2024.case.json"]

    def assert_invalid(self, case, expected=None):
        errors = validation.validate_case(case)
        self.assertTrue(errors, "Mutation was incorrectly accepted")
        if expected:
            self.assertTrue(any(expected in error for error in errors), "\n".join(errors))

    def test_both_cases_pass_schema_and_semantic_validation(self):
        for name, case in self.cases.items():
            with self.subTest(case=name):
                self.assertEqual(validation.validate_case(case), [])

    def test_deterministic_build_and_json_round_trip(self):
        repeated = build.build_all()
        self.assertEqual(set(repeated), {"yfys-2021.case.json", "ndis-therapy-2024.case.json"})
        for name, case in self.cases.items():
            with self.subTest(case=name):
                self.assertEqual(build.encoded(case), build.encoded(repeated[name]))
                self.assertEqual(json.loads(build.encoded(case)), case)

    def test_cli_write_then_read_only_check_detects_output_drift(self):
        # Exercise the actual CLI on disposable output paths; inputs stay in the
        # real repository, and no generated case in the working packet is touched.
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve()
            with patch.object(build, "HERE", directory), contextlib.redirect_stdout(io.StringIO()):
                with patch("sys.argv", ["build_cases.py", "--check"]):
                    with self.assertRaisesRegex(ValueError, "Generated case drift"):
                        build.main()
                with patch("sys.argv", ["build_cases.py", "--write"]):
                    build.main()
                before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                          for p in (directory / "cases").glob("*.json")}
                with patch("sys.argv", ["build_cases.py", "--check"]):
                    build.main()
                after = {p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                         for p in (directory / "cases").glob("*.json")}
                self.assertEqual(before, after)
                target = directory / "cases/yfys-2021.case.json"
                target.write_bytes(target.read_bytes() + b" ")
                with patch("sys.argv", ["build_cases.py", "--check"]):
                    with self.assertRaisesRegex(ValueError, "Generated case drift"):
                        build.main()

    def test_original_five_input_hashes_are_pinned_and_unchanged(self):
        self.assertEqual({key: value[1] for key, value in build.INPUTS.items()}, PINNED_INPUTS)
        for key, digest in PINNED_INPUTS.items():
            with self.subTest(input=key):
                self.assertEqual(sha256((build.ROOT / build.INPUTS[key][0]).read_bytes()).hexdigest(), digest)
        for case in self.cases.values():
            for item in case["inputs"]:
                self.assertEqual(item["sha256"], PINNED_INPUTS[item["id"]])

    def test_adapter_refuses_replaced_seed_without_repinning(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve()
            relative = build.INPUTS["yfys_ledger"][0]
            altered = directory / relative
            altered.parent.mkdir(parents=True)
            altered.write_bytes(b"{}\n")
            with patch.object(build, "ROOT", directory):
                with self.assertRaisesRegex(ValueError, "Frozen input changed"):
                    build.read_input("yfys_ledger")

    def test_all_eighteen_source_rows_are_lossless(self):
        self.assertEqual(len(self.yfys["sources"]), 7)
        self.assertEqual(len(self.ndis["sources"]), 11)
        for case, original, ledger_name in ((self.yfys, self.yledger, "yfys_ledger"),
                                            (self.ndis, self.nledger, "ndis_ledger")):
            self.assertEqual([s["id"] for s in case["sources"]], [s["id"] for s in original["sources"]])
            for index, (source, row) in enumerate(zip(case["sources"], original["sources"])):
                with self.subTest(source=row["id"]):
                    self.assertEqual(source["metadata"], row)
                    self.assertEqual(source["origin"], {"input_id": ledger_name, "pointer": f"/sources/{index}"})

    def test_ndis_all_eleven_findings_keep_text_limits_and_source_associations(self):
        records = by_id(self.ndis["records"])
        self.assertEqual(set(records), {f["id"] for f in self.nledger["findings"]})
        self.assertEqual(len(records), 11)
        for index, finding in enumerate(self.nledger["findings"]):
            with self.subTest(finding=finding["id"]):
                result = records[finding["id"]]
                self.assertEqual(result["statement"], finding["statement"])
                self.assertEqual(result["limits"], [finding["limit"]])
                self.assertEqual({a["source_id"] for a in result["evidence"]}, set(finding["source_refs"]))
                self.assertEqual([loc for a in result["evidence"] for loc in a["locators"]], finding["locators"])
                self.assertEqual(result["origin"], {"input_id": "ndis_ledger", "pointer": f"/findings/{index}"})
        ahpa = records["ahpa_request"]["evidence"]
        self.assertEqual([(a["source_id"], a["role"]) for a in ahpa],
                         [("ahpa_submission", "support"), ("apr_report", "context")])

    def test_yfys_all_five_request_texts_limits_and_anchors_survive(self):
        requests = {r["id"]: r for r in self.yfys["records"] if r["kind"] == "request"}
        self.assertEqual(set(requests), {"Y1", "Y2", "Y3", "Y4", "Y5"})
        for index, original in enumerate(self.yledger["requests"]):
            with self.subTest(request=original["id"]):
                row = requests[original["id"]]
                self.assertEqual(row["statement"], original["request"])
                self.assertIn(original["limit"], row["limits"])
                self.assertEqual(row["evidence"], [{"source_id": original["source_id"],
                                                   "locators": [original["locator"]], "role": "support"}])
                self.assertEqual(row["origin"], {"input_id": "yfys_ledger", "pointer": f"/requests/{index}"})

    def test_yfys_two_reported_actions_preserve_every_raw_metric(self):
        records = by_id(self.yfys["records"])
        self.assertEqual({r["id"] for r in records.values() if r["kind"] == "reported_action"}, {"Y6", "Y7"})
        for index, original in enumerate(self.yledger["implementation_observations"]):
            with self.subTest(observation=original["id"]):
                row = records[original["id"]]
                expected = {k: v for k, v in original.items()
                            if k not in ("id", "source_id", "locators", "evidence_type", "limit")}
                self.assertEqual(row["metrics"], expected)
                self.assertEqual(row["evidence"], [{"source_id": original["source_id"],
                                                   "locators": original["locators"], "role": "support"}])
                self.assertEqual(row["origin"], {"input_id": "yfys_ledger", "pointer": f"/implementation_observations/{index}"})
                if "limit" in original:
                    self.assertIn(original["limit"], row["limits"])

    def test_statutory_trustees_are_not_conflated_with_asic_review_sample(self):
        actors, records = by_id(self.yfys["actors"]), by_id(self.yfys["records"])
        statutory, sampled = actors["statutory_trustees"], actors["trustees"]
        self.assertNotEqual(statutory["id"], sampled["id"])
        self.assertEqual(statutory["evidence"], [{"source_id": "ACT", "role": "support",
                                                "locators": ["s60E, PDF pp24–25", "s60F, PDF p26"]}])
        self.assertEqual({a["source_id"] for a in sampled["evidence"]}, {"ASIC729"})
        self.assertIn("Legal obligor category", statutory["limit"])
        self.assertIn("Aggregate sample", sampled["limit"])
        self.assertEqual(records["Y2-rule"]["actor_ids"], ["statutory_trustees", "asic"])
        self.assertEqual({r["id"] for r in records.values() if "statutory_trustees" in r["actor_ids"]}, {"Y2-rule"})
        self.assertEqual({r["id"] for r in records.values() if "trustees" in r["actor_ids"]}, {"Y6", "Y7"})

    def test_six_unique_questions_preserve_original_statuses(self):
        for case, ledger, name in ((self.yfys, self.yledger, "yfys_ledger"), (self.ndis, self.nledger, "ndis_ledger")):
            self.assertEqual([q["id"] for q in case["questions"]], [f"Q{i}" for i in range(1, 7)])
            self.assertEqual(len({q["question"] for q in case["questions"]}), 6)
            for index, (question, original) in enumerate(zip(case["questions"], ledger["questions"])):
                self.assertEqual(question["original_status"], original["status"])
                self.assertEqual(question["origin"], {"input_id": name, "pointer": f"/questions/{index}"})

    def test_month_year_and_unknown_dates_are_not_invented_days(self):
        ysources, nsources = by_id(self.yfys["sources"]), by_id(self.ndis["sources"])
        self.assertEqual([(d["value"], d["precision"], d["role"]) for d in ysources["SCA"]["dates"]],
                         [("2021-05", "month", "document_date")])
        for sid, value, precision in (("review_tor", "2024-01", "month"),
                                      ("ahpa_submission", "2024-03", "month"),
                                      ("apr_report", "2024-06", "month"),
                                      ("independent_pricing_report", "2025", "year")):
            source = nsources[sid]
            self.assertEqual([(d["value"], d["precision"]) for d in source["dates"] if d["role"] == "document_date"], [(value, precision)])
            self.assertFalse(any(d["role"] == "publication_date" for d in source["dates"]))
            self.assertEqual(source["availability_at_decision_end"], "not_established")

    def test_asic_action_dates_are_unknown_deadline_and_publication_are_separate(self):
        records = by_id(self.yfys["records"])
        for key in ("Y6", "Y7"):
            dates = records[key]["dates"]
            self.assertEqual([(d["value"], d["precision"]) for d in dates if d["role"] == "action_date"], [(None, "unknown")])
            self.assertEqual([d["value"] for d in dates if d["role"] == "publication_date"], ["2022-06-24"])
        self.assertEqual([d["value"] for d in records["Y6"]["dates"] if d["role"] == "deadline"], ["2021-09-27"])
        self.assertFalse(any(d["role"] == "deadline" for d in records["Y7"]["dates"]))
        asic = by_id(self.yfys["sources"])["ASIC729"]
        self.assertEqual(asic["temporal_use"], "retrospective")
        self.assertEqual(asic["availability_at_decision_end"], "published_after_cutoff")

    def test_ndis_context_and_metadata_do_not_become_july_rules_or_observed_actions(self):
        sources, records = by_id(self.ndis["sources"]), by_id(self.ndis["records"])
        for sid, temporal in (("papl_february_2024", "earlier_framework"),
                               ("papl_october_2024", "metadata_only"),
                               ("independent_pricing_report", "retrospective")):
            self.assertEqual(sources[sid]["role"], "context_only")
            self.assertEqual(sources[sid]["temporal_use"], temporal)
        self.assertEqual(records["earlier_applicability"]["kind"], "context")
        self.assertEqual(records["retrospective_applicability"]["kind"], "context")
        self.assertEqual(records["version_history"]["kind"], "version_metadata")
        self.assertEqual(records["announced_decision"]["kind"], "announced_decision")
        self.assertFalse(any(r["kind"] in ("reported_action", "enacted_rule") for r in records.values()))
        self.assertFalse(any(d["role"] == "action_date" for r in records.values() for d in r["dates"]))
        self.assertEqual(by_id(self.ndis["gaps"])["original_july_instrument"]["status"],
                         by_id(self.nledger["gaps"])["original_july_instrument"]["status"])

    def test_exact_canonical_references_remain_reference_only(self):
        self.assertEqual({r["id"] for r in self.yfys["canonical_references"]}, CORE_IDS)
        for reference in self.yfys["canonical_references"]:
            self.assertEqual(reference["usage"], "reference_only")
            self.assertEqual(reference["input_id"], "bindings")
            original = validation._pointer(self.bindings, reference["pointer"])
            self.assertEqual(original["entity_id"], reference["id"])
        self.assertEqual(by_id(self.yfys["actors"])["apra"]["canonical_ref"], APRA_ID)
        self.assertEqual(self.ndis["canonical_references"], [])
        self.assertTrue(all(a["canonical_ref"] is None for a in self.ndis["actors"]))
        for case in self.cases.values():
            self.assertFalse(case["canonical_record"])
            self.assertTrue(all(value is False for value in case["controls"].values()))
            self.assertFalse(any("merge" in key for key in case))

    def test_ndia_agency_board_and_ceo_remain_distinct(self):
        actors = by_id(self.ndis["actors"])
        self.assertEqual({key: actors[key]["kind"] for key in ("ndia", "board", "ceo")},
                         {"ndia": "organisation", "board": "body", "ceo": "office"})
        self.assertEqual(len({actors[key]["label"] for key in ("ndia", "board", "ceo")}), 3)
        self.assertEqual(by_id(self.ndis["records"])["authority_framework"]["actor_ids"], ["ndia", "board", "ceo"])

    def test_participant_mixed_management_caveat_keeps_its_later_context_anchor(self):
        participants = by_id(self.ndis["actors"])["participants"]
        self.assertEqual(participants["evidence"], [
            {"source_id": "papl_february_2024", "locators": ["pp9–10"], "role": "context"},
            {"source_id": "independent_pricing_report", "locators": ["p15, section 1.4 and footnote 15"], "role": "context"},
        ])
        self.assertIn("later 2025 report", participants["limit"])
        self.assertIn("mixed management across supports", participants["limit"])
        self.assertIn("does not verify original July rules", participants["limit"])
        later_source = by_id(self.ndis["sources"])["independent_pricing_report"]
        self.assertEqual(later_source["role"], "context_only")
        self.assertEqual(later_source["temporal_use"], "retrospective")

    def test_comparisons_preserve_missing_responses_without_claiming_influence(self):
        self.assertEqual(len(self.yfys["comparisons"]), 5)
        self.assertEqual(len(self.ndis["comparisons"]), 1)
        for case in self.cases.values():
            records = by_id(case["records"])
            for comparison in case["comparisons"]:
                self.assertFalse(comparison["causal_influence_established"])
                response = comparison["documented_response"]
                self.assertEqual(response["state"], "not_established")
                self.assertEqual(response["record_ids"], [])
                self.assertTrue(response["gap_ids"])
                self.assertEqual(records[comparison["comparison_record_id"]]["kind"], "analyst_comparison")

    def test_negative_dangling_references(self):
        mutations = [lambda c: c["questions"][0]["record_ids"].append("missing-record"),
                     lambda c: c["records"][0]["actor_ids"].append("missing-actor"),
                     lambda c: c["records"][0]["evidence"][0].update(source_id="missing-source"),
                     lambda c: c["records"][0]["gap_ids"].append("missing-gap"),
                     lambda c: c["actors"][0].update(canonical_ref="missing-canonical")]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                case = deepcopy(self.yfys)
                mutate(case)
                self.assert_invalid(case, "unknown")

    def test_negative_duplicate_question_and_record_ids(self):
        for collection in ("questions", "records", "sources", "actors"):
            with self.subTest(collection=collection):
                case = deepcopy(self.yfys)
                case[collection][1]["id"] = case[collection][0]["id"]
                self.assert_invalid(case, "duplicate IDs")
        case = deepcopy(self.yfys)
        case["questions"].pop()
        self.assert_invalid(case, "schema")

    def test_negative_wrong_date_values_or_precision(self):
        for value, precision in (("2021-05", "day"), ("2021-05-25", "month"),
                                 ("2021-13", "month"), ("2021-02-30", "day"),
                                 ("2021-09-27", "unknown"), (None, "day")):
            with self.subTest(value=value, precision=precision):
                case = deepcopy(self.yfys)
                by_id(case["records"])["Y6"]["dates"][0].update(value=value, precision=precision)
                self.assert_invalid(case)

    def test_negative_altered_source_metadata_and_hashes(self):
        case = deepcopy(self.yfys)
        by_id(case["sources"])["SCA"]["metadata"]["visual_check_completed"] = True
        self.assert_invalid(case, "metadata differs")
        case = deepcopy(self.yfys)
        case["inputs"][0]["sha256"] = "0" * 64
        self.assert_invalid(case, "SHA-256 mismatch")

    def test_negative_source_identity_and_original_status_relabelling(self):
        case = deepcopy(self.yfys)
        by_id(case["sources"])["SCA"]["id"] = "different-source"
        self.assert_invalid(case, "source ID differs")
        case = deepcopy(self.ndis)
        case["questions"][0]["original_status"] = "fully_verified"
        self.assert_invalid(case, "original_status differs")

    def test_negative_canonical_or_causal_promotion(self):
        for control in self.yfys["controls"]:
            case = deepcopy(self.yfys)
            case["controls"][control] = True
            self.assert_invalid(case, "schema")
        case = deepcopy(self.yfys)
        case["canonical_record"] = True
        self.assert_invalid(case, "schema")
        case = deepcopy(self.yfys)
        case["canonical_references"][0]["usage"] = "canonical_update"
        self.assert_invalid(case, "schema")
        case = deepcopy(self.yfys)
        case["comparisons"][0]["causal_influence_established"] = True
        self.assert_invalid(case, "schema")

    def test_negative_wrong_comparison_record_kinds(self):
        for field, replacement in (("comparison_record_id", "Y1"),
                                    ("request_record_ids", ["Y1-rule"]),
                                    ("outcome_record_ids", ["Y1-comparison"]),
                                    ("outcome_record_ids", ["Y6"])):
            with self.subTest(field=field):
                case = deepcopy(self.yfys)
                case["comparisons"][0][field] = replacement
                self.assert_invalid(case, "incompatible record kind")

    def test_negative_missing_response_gap_and_fabricated_response(self):
        case = deepcopy(self.yfys)
        case["comparisons"][0]["documented_response"]["gap_ids"] = []
        self.assert_invalid(case, "explicit gap")
        case = deepcopy(self.ndis)
        case["comparisons"][0]["documented_response"] = {
            "state": "documented", "record_ids": ["announced_decision"], "gap_ids": []}
        self.assert_invalid(case, "incompatible record kind")

    def test_negative_availability_and_context_promotion(self):
        case = deepcopy(self.yfys)
        by_id(case["sources"])["ASIC729"]["availability_at_decision_end"] = "published_by_cutoff"
        self.assert_invalid(case, "cutoff")
        case = deepcopy(self.yfys)
        by_id(case["sources"])["SCA"]["availability_at_decision_end"] = "published_by_cutoff"
        self.assert_invalid(case, "publication date")
        case = deepcopy(self.yfys)
        by_id(case["sources"])["ASIC729"]["temporal_use"] = "decision_period"
        self.assert_invalid(case, "later publication")
        case = deepcopy(self.ndis)
        by_id(case["records"])["earlier_applicability"]["evidence"][0]["role"] = "support"
        self.assert_invalid(case, "context/discovery")

    def test_negative_context_cannot_become_substantive_counter_evidence(self):
        case = deepcopy(self.ndis)
        by_id(case["records"])["retrospective_applicability"]["evidence"][0]["role"] = "counter"
        self.assert_invalid(case, "context/discovery")

    def test_negative_record_mechanism_and_date_evidence_connections(self):
        case = deepcopy(self.yfys)
        case["mechanisms"][0]["record_ids"] = []
        self.assert_invalid(case)
        case = deepcopy(self.yfys)
        by_id(case["records"])["Y6"]["dates"][0]["source_id"] = "SCA"
        self.assert_invalid(case)

    def test_negative_publication_date_disagrees_with_preserved_metadata(self):
        case = deepcopy(self.yfys)
        source = by_id(case["sources"])["ASIC729"]
        source["dates"][0]["value"] = "2021-06-24"
        source["availability_at_decision_end"] = "published_by_cutoff"
        source["temporal_use"] = "decision_period"
        self.assert_invalid(case)

    def test_negative_invalid_provenance_pointer_and_unsafe_input_path(self):
        case = deepcopy(self.yfys)
        case["records"][0]["origin"]["pointer"] = "/requests/999"
        self.assert_invalid(case, "invalid input pointer")
        case = deepcopy(self.yfys)
        case["canonical_references"][0]["pointer"] = "/canonical_records/entities/999"
        self.assert_invalid(case, "pointer")
        case = deepcopy(self.yfys)
        case["inputs"][0]["path"] = "../outside.json"
        self.assert_invalid(case, "unsafe repository-relative")
        case = deepcopy(self.yfys)
        case["records"][0]["origin"] = {"input_id": "yfys_brief", "pointer": "/requests/0"}
        self.assert_invalid(case)


if __name__ == "__main__":
    unittest.main()
