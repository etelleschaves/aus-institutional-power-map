#!/usr/bin/env python3
"""Independent negative tests for the historical House pilot's safety gates."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import ValidationError
from validate_house import HERE, read, validate


class HouseTests(unittest.TestCase):
    def setUp(self):
        self.document = read(HERE / "house-contexts.json")
        self.research = read(HERE / "house-research.json")

    def reject(self, mutate):
        mutate(self.document)
        with self.assertRaises((ValueError, KeyError, ValidationError)):
            validate(self.document, self.research, check_files=False)

    def test_valid_semantics(self):
        result = validate(self.document, self.research, check_files=False)
        self.assertEqual(result["historical_division_contexts"], 150)
        self.assertEqual(result["catalogue_positions_added"], 0)

    def test_preservation_and_approval(self):
        self.assertTrue(validate()["preservation_and_approval_checked"])

    def test_supplied_schema_cannot_relax_authority_gates(self):
        schema = read(HERE / "house-context-schema.json")
        schema["$defs"]["document"]["properties"]["scope"] = {"type": "object"}
        self.document["scope"]["canonical_import_authorized"] = True
        with self.assertRaisesRegex(ValueError, "loaded strict schema"):
            validate(self.document, self.research, schema=schema)

    def test_supplied_schema_checked_in_semantic_only_mode(self):
        with self.assertRaisesRegex(ValueError, "loaded strict schema"):
            validate(self.document, self.research, schema={}, check_files=False)

    def test_exact_mixed_case_crosscheck(self):
        rows = {r["primary_exact_label"]: r for r in self.document["reconciliation"]}
        for primary, cross in [("MCMAHON", "McMahon"), ("MCEWEN", "McEwen"),
                               ("MCPHERSON", "McPherson"), ("O'CONNOR", "O'Connor")]:
            self.assertEqual(rows[primary]["cross_check_exact_label"], cross)

    def test_no_spelling_normalization_beyond_case(self):
        self.reject(lambda d: d["reconciliation"][12].update(cross_check_exact_label="Eden Monaro"))

    def test_missing_context(self):
        self.reject(lambda d: d["contexts"].pop())

    def test_missing_membership(self):
        self.reject(lambda d: d["membership_descriptions"].pop())

    def test_duplicate_context_id(self):
        self.reject(lambda d: d["contexts"][1].update(id=d["contexts"][0]["id"]))

    def test_duplicate_member_id(self):
        self.reject(lambda d: d["membership_descriptions"][1].update(id=d["membership_descriptions"][0]["id"]))

    def test_repeated_reconciliation_row(self):
        self.reject(lambda d: d["reconciliation"][1].update(primary_row=1))

    def test_repeated_crosscheck_row(self):
        self.reject(lambda d: d["reconciliation"][1].update(cross_check_row=d["reconciliation"][0]["cross_check_row"]))

    def test_wrong_reporting_group(self):
        self.reject(lambda d: d["contexts"][0].update(source_reporting_group="VIC"))

    def test_wrong_source_row(self):
        self.reject(lambda d: d["contexts"][0]["source_evidence"].update(source_row=2))

    def test_wrong_locator(self):
        self.reject(lambda d: d["contexts"][0]["source_evidence"].update(locator="unrelated table"))

    def test_wrong_universe(self):
        self.reject(lambda d: d["contexts"][0].update(source_universe_id="edu-00000000-0000-4000-8000-000000000000"))

    def test_wrong_geography_link(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(geography_context_id=d["contexts"][1]["id"]))

    def test_wrong_election_link(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(election_scope_ref="ele-00000000-0000-4000-8000-000000000000"))

    def test_wrong_derivation_link(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(derivation_ref="der-00000000-0000-4000-8000-000000000000"))

    def test_wrong_decomposition_link(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(decomposition_mapping_ref="dec-00000000-0000-4000-8000-000000000000"))

    def test_wrong_chamber(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(chamber_context_id="gpb-0002"))

    def test_label_cannot_be_source_exact_title(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(title_origin="source_exact"))

    def test_generated_wording_checked(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(description="Senator for BANKS"))

    def test_raw_primary_case_preserved(self):
        self.reject(lambda d: d["contexts"][0].update(exact_division_label="Banks"))

    def test_no_invented_boundary_edition(self):
        self.reject(lambda d: d["contexts"][0].update(boundary_version_id="2025-current"))

    def test_no_invented_external_identifier(self):
        self.reject(lambda d: d["contexts"][0].update(external_identifiers=[{
            "namespace": "AEC", "scheme": "invented", "value": "BANKS",
            "source_edition": "2025", "source_id": "b17-house-s01", "locator": "row 1"}]))

    def test_incomplete_external_identifier_rejected(self):
        self.reject(lambda d: d["contexts"][0].update(external_identifiers=[{"value": "001"}]))

    def test_no_territory_containment_inference(self):
        self.reject(lambda d: d["contexts"][145].update(territory_attachments=["Norfolk Island"]))

    def test_no_holder(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(holder="Synthetic Person"))

    def test_no_capacity(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(capacity=1))

    def test_no_currentness(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(current_status="current"))

    def test_no_vacancy_inference(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(vacancy_status="filled"))

    def test_no_validity_from_page_update(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(valid_from="2025-04-10"))

    def test_no_parliament_inference(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(parliament_scope_ref="48th"))

    def test_no_individual_approval(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(review_status="approved", reviewer="P"))

    def test_no_catalogue_admission(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(catalogue_position_id="gpo-0588"))

    def test_no_canonical_identity(self):
        self.reject(lambda d: d["membership_descriptions"][0].update(canonical_entity_id="ent-test"))

    def test_no_aggregate_addition(self):
        self.reject(lambda d: d["decomposition_mapping"].update(additive_with_aggregate=True,
                                                               aggregate_count_contribution=1,
                                                               combined_seat_count=151))

    def test_no_component_omission(self):
        self.reject(lambda d: d["decomposition_mapping"]["component_ids"].pop())

    def test_no_new_universe_kind(self):
        self.reject(lambda d: d["derivation_rule"]["foundation_universe_kinds_unchanged"].append("electoral_divisions"))

    def test_no_denominator_promotion(self):
        self.reject(lambda d: d["source_universe"].update(coverage_denominator_promoted=True))

    def test_no_newest_page_as_current_edition(self):
        self.reject(lambda d: d["source_universe"].update(current_boundary_edition_claimed=True))

    def test_no_name_based_continuity(self):
        self.reject(lambda d: d["reconciliation"][0].update(continuity_inferred=True))

    def test_no_source_result_column(self):
        self.research["extraction"]["cross_check_rows"][0]["party"] = "Synthetic Party"
        with self.assertRaises(ValidationError):
            validate(self.document, self.research, check_files=False)

    def test_coordinated_invented_label_rejected(self):
        row = self.document["reconciliation"][0]
        cross_row = row["cross_check_row"] - 1
        self.research["extraction"]["primary_rows"][0]["division_label"] = "INVENTED"
        self.research["extraction"]["cross_check_rows"][cross_row]["division_label"] = "Invented"
        row.update(primary_exact_label="INVENTED", cross_check_exact_label="Invented")
        self.document["contexts"][0]["exact_division_label"] = "INVENTED"
        self.document["membership_descriptions"][0]["description"] = "Member for INVENTED"
        with self.assertRaisesRegex(ValueError, "research receipt"):
            validate(self.document, self.research, check_files=False)

    def test_ids_are_not_name_slugs(self):
        self.reject(lambda d: d["contexts"][0].update(id="edc-banks-2025"))

    def test_immutable_id_cannot_be_regenerated(self):
        old = self.document["contexts"][0]["id"]
        new = "edc-00000000-0000-4000-8000-000000000000"
        self.document["contexts"][0]["id"] = new
        self.document["membership_descriptions"][0]["geography_context_id"] = new
        self.document["reconciliation"][0]["context_id"] = new
        self.assertNotEqual(old, new)
        with self.assertRaisesRegex(ValueError, "Immutable local ID"):
            validate(self.document, self.research, check_files=False)

    def test_cli_reads_supplied_packet_and_rejects_altered_copy(self):
        with tempfile.TemporaryDirectory(prefix="house-sidecar-test-") as temp:
            target = Path(temp)
            for name in ("house-contexts.json", "house-research.json", "house-context-schema.json"):
                (target / name).write_bytes((HERE / name).read_bytes())
            command = [sys.executable, str(HERE / "validate_house.py"), "--directory", str(target)]
            good = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stderr)
            altered = deepcopy(self.document)
            altered["membership_descriptions"][0]["description"] = "Member for INVENTED"
            (target / "house-contexts.json").write_text(json.dumps(altered))
            bad = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("reviewed derivation", bad.stderr)


if __name__ == "__main__":
    unittest.main()
