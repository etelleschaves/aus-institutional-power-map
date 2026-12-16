"""Coverage accounting tests; not legal/evidence-content approval."""

import copy
import unittest
from unittest.mock import patch

import audit_coverage as audit


class CoverageAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = audit.read(audit.LATEST / "catalog.json")
        cls.result = audit.build_audit()

    def mutated(self):
        return copy.deepcopy(self.catalogue)

    def test_snapshot_totals(self):
        t = self.result["totals"]
        self.assertEqual((t["descriptions"], t["identifiable"], t["pools"]), (504,447,57))

    def test_every_template_once(self):
        rows = self.result["templates"]
        self.assertEqual(len(rows),214)
        self.assertEqual(len({r["id"] for r in rows}),214)
        self.assertEqual(sum(r["descriptions"]>0 for r in rows),84)

    def test_six_empty_families(self):
        self.assertEqual(set(self.result["totals"]["unpopulated_families"]),
                         {"parliament_committees","political_staff","professional","military_justice","diplomatic","joint_inquiry"})
        self.assertEqual(sum(f["templates"] for f in self.result["families"] if not f["descriptions"]),56)

    def test_family_and_domain_sums(self):
        for key in ("families","domains","jurisdictions"):
            self.assertEqual(sum(x["descriptions"] for x in self.result[key]),504)

    def test_multiple_tags_are_not_people(self):
        self.assertEqual(sum(x["descriptions"] for x in self.result["templates"]),512)
        self.assertEqual(sum(self.result["dimensions"]["function_facets"].values()),515)
        self.assertEqual(self.result["totals"]["multi_family_descriptions"],0)

    def test_matrix_and_applicability_groups(self):
        self.assertEqual(self.result["totals"]["coverage_cells"],480)
        self.assertEqual(self.result["not_surveyed_by_scope_group"],
                         {"main_nine":23,"eight_special_territories":96,"local_scopes":253})

    def test_source_observations_are_not_unique_urls(self):
        e=self.result["evidence"]
        self.assertEqual((e["source_observations"],e["distinct_exact_urls"]),(622,578))
        self.assertEqual((e["direct_position_links"],e["direct_position_source_ids"],e["direct_position_exact_urls"]),(536,306,292))

    def test_no_currentness_or_capacity_claim(self):
        self.assertEqual(self.result["dimensions"]["current_status"],{"not_assessed":504})
        self.assertEqual(self.result["evidence"]["capacity_known"],0)
        self.assertEqual(self.result["evidence"]["valid_from_known"],0)
        self.assertEqual(self.result["evidence"]["valid_to_known"],0)

    def test_history_telescopes(self):
        self.assertEqual(len(self.result["history"]),15)
        self.assertEqual(sum(x["added_descriptions"] for x in self.result["history"]),504)

    def test_history_is_frozen_without_directory_discovery(self):
        with patch.object(audit.Path,"glob",side_effect=AssertionError("Must not discover future batches")):
            paths=audit.snapshot_paths()
        self.assertEqual(len(paths),15)
        self.assertEqual(paths[-1],audit.LATEST/"catalog.json")
        self.assertNotIn("population-batch-16.2026-10-07",{p.parent.name for p in paths})

    def test_commonwealth_is_only_one_source_universe(self):
        x=self.result["commonwealth_source_index"]
        self.assertEqual(x["rows"],197)
        self.assertEqual(x["position_coverage"],{"not_started":150,"sampled":47})

    def test_saved_json_reproducible(self):
        self.assertEqual(audit.read(audit.HERE/"coverage-audit.json"),self.result)

    def test_saved_markdown_reproducible(self):
        self.assertEqual((audit.HERE/"Coverage_tables.md").read_text(),audit.render_tables(self.result))

    def test_duplicate_record_rejected(self):
        c=self.mutated();c["positions"].append(copy.deepcopy(c["positions"][0]))
        with self.assertRaisesRegex(ValueError,"Duplicate ID"):
            audit.catalogue_metrics(c)

    def test_missing_source_rejected(self):
        c=self.mutated();c["positions"][0]["evidence"][0]["source_id"]="missing"
        with self.assertRaisesRegex(ValueError,"Missing source"):
            audit.catalogue_metrics(c)

    def test_unread_evidence_rejected(self):
        c=self.mutated();c["sources"][0]["access_state"]="discovery_only"
        with self.assertRaisesRegex(ValueError,"Unread direct"):
            audit.catalogue_metrics(c)

    def test_no_evidence_rejected(self):
        c=self.mutated();c["positions"][0]["evidence"]=[]
        with self.assertRaisesRegex(ValueError,"No direct evidence"):
            audit.catalogue_metrics(c)

    def test_context_jurisdiction_mismatch_rejected(self):
        c=self.mutated();c["bodies"][0]["jurisdiction_id"]="NSW"
        with self.assertRaisesRegex(ValueError,"Context jurisdiction mismatch"):
            audit.catalogue_metrics(c)

    def test_missing_template_rejected(self):
        c=self.mutated();c["positions"][0]["role_type_ids"]=["missing"]
        with self.assertRaisesRegex(ValueError,"Missing role template"):
            audit.catalogue_metrics(c)

    def test_missing_matrix_cell_rejected(self):
        c=self.mutated();c["coverage"].pop()
        with self.assertRaisesRegex(ValueError,"Coverage cells"):
            audit.catalogue_metrics(c)

    def test_duplicate_matrix_cell_rejected(self):
        c=self.mutated();c["coverage"].append(copy.deepcopy(c["coverage"][0]))
        with self.assertRaisesRegex(ValueError,"Coverage cells"):
            audit.catalogue_metrics(c)

    def test_incorrect_membership_rejected(self):
        c=self.mutated();c["coverage"][0]["record_ids"].append("gpo-0002")
        with self.assertRaisesRegex(ValueError,"Coverage membership mismatch"):
            audit.catalogue_metrics(c)

    def test_incorrect_status_rejected(self):
        c=self.mutated();c["coverage"][0]["status"]="not_surveyed"
        with self.assertRaisesRegex(ValueError,"Coverage status mismatch"):
            audit.catalogue_metrics(c)

    def test_completeness_assertion_rejected(self):
        c=self.mutated();c["coverage"][0]["completion_percentage"]=100
        with self.assertRaisesRegex(ValueError,"Unexpected completeness"):
            audit.catalogue_metrics(c)


if __name__ == "__main__":
    unittest.main()
