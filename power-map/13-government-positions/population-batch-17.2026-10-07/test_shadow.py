#!/usr/bin/env python3
"""Independent mutation checks for the narrow shadow-role research admission."""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("shadow_validator", HERE / "validate_shadow.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


class ShadowTests(unittest.TestCase):
    def setUp(self):
        self.r = v.read(HERE / "shadow-research.json")
        self.o = v.read(HERE / "shadow-overlay.json")

    def test_valid_baseline(self):
        result = v.validate(self.r, self.o)
        self.assertEqual(result["new_positions"], 42)
        self.assertEqual(result["table_labels_reconciled"], 89)

    def test_catalogue_shapes_remain_parent_schema_compatible(self):
        # The validator invokes the actual parent's strict per-record schema.
        self.assertEqual(v.validate(self.r, self.o)["status"], "pass")

    def test_assisting_preserved_not_assistant(self):
        roles = {p["title"]: p for p in self.o["positions"]}
        self.assertIn("Shadow Minister Assisting for Fisheries and Forestry", roles)
        self.assertFalse(any(p["title"].startswith("Shadow Assistant") for p in roles.values()))

    def test_specialist_titles_admitted_from_context(self):
        titles = {p["title"] for p in self.o["positions"]}
        self.assertIn("Shadow Treasurer", titles)
        self.assertIn("Shadow Attorney-General", titles)

    def test_compound_title_is_one_description(self):
        title = "Shadow Minister for Regional Development, Local Government and Territories"
        self.assertEqual(sum(p["title"] == title for p in self.o["positions"]), 1)

    def test_duplicates_reuse_included_and_excluded_dispositions(self):
        rows = self.r["table_occurrences"]
        duplicates = [r for r in rows if r["disposition"] == "duplicate_of"]
        self.assertEqual(len(duplicates), 3)
        self.assertEqual(sum(r["position_id"] is not None for r in duplicates), 1)

    def test_deferred_variants_not_admitted(self):
        titles = {p["title"] for p in self.o["positions"]}
        for group in self.r["variant_groups"]:
            self.assertFalse(titles.intersection(group["table_titles"]))
            self.assertIsNone(group["reviewer_identity_outcome"])

    def test_individual_identity_not_approved(self):
        self.assertEqual(self.o["scope"]["identity_decisions_applied"], 0)

    def test_local_ids_append_parent_without_recycling(self):
        self.assertEqual(self.o["positions"][0]["id"], "gpo-0588")
        self.assertEqual(self.o["positions"][-1]["id"], "gpo-0629")
        self.assertEqual(self.o["bodies"][0]["id"], "gpb-0269")

    def test_supplied_modified_parent_rejected(self):
        parent = v.read(v.PARENT / "catalog.json")
        parent["positions"][0]["title"] = "Changed"
        with self.assertRaises(ValueError):
            v.validate(self.r, self.o, parent=parent)

    def test_research_binding_applies_without_file_checks(self):
        self.r["reviewer_identity_outcome"] = "continue"
        with self.assertRaisesRegex(ValueError, "complete reviewed research packet"):
            v.validate(self.r, self.o, check_files=False)

    def test_research_object_key_order_irrelevant(self):
        reordered = dict(reversed(list(self.r.items())))
        self.assertEqual(v.validate(reordered, self.o)["status"], "pass")

    def test_coordinated_provenance_rewrite_rejected(self):
        self.r["sources"][0]["publisher"] = "Invented publisher"
        self.o["sources"][0]["publisher"] = "Invented publisher"
        with self.assertRaisesRegex(ValueError, "complete reviewed research packet"):
            v.validate(self.r, self.o, check_files=False)

    def test_cli_validates_supplied_copy_not_original(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            (out / "shadow-research.json").write_text(json.dumps(self.r))
            altered = copy.deepcopy(self.o)
            altered["positions"][0]["current_status"] = "current"
            (out / "shadow-overlay.json").write_text(json.dumps(altered))
            result = subprocess.run([sys.executable, str(HERE / "validate_shadow.py"), "--directory", d],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unsupported current_status", result.stderr)


def reject_case(name, mutation):
    def method(self):
        mutation(self.r, self.o)
        with self.assertRaises((ValueError, KeyError, TypeError)):
            v.validate(self.r, self.o, check_files=False)
    method.__name__ = "test_reject_" + name
    setattr(ShadowTests, method.__name__, method)


def change_position(field, value):
    return lambda r, o: o["positions"][0].__setitem__(field, value)


for field, value in [
    ("title", "Minister for the Public Service"),
    ("body_id", "gpb-0002"),
    ("role_type_ids", ["minister"]),
    ("function_facets", ["political_executive"]),
    ("position_form", "organisational_job"),
    ("capacity", 1),
    ("valid_from", "2026-02-17"),
    ("valid_to", "2026-03-16"),
    ("current_status", "current"),
    ("vacancy_status", "vacant"),
    ("review_status", "approved"),
    ("classification_status", "confirmed"),
    ("identity_status", "canonical"),
    ("canonical_entity_id", "ent-example"),
    ("government_level", "state"),
    ("jurisdiction_id", "NSW"),
    ("observed_on", "2026-02-17"),
    ("record_kind", "position_pool"),
    ("holder", "not-permitted"),
    ("external_id", "fabricated-id"),
    ("chamber_id", "house"),
    ("legal_powers", []),
    ("appointment_edges", []),
]:
    reject_case("position_" + field, change_position(field, value))

reject_case("template_executive_family", lambda r, o: o["role_types"][0].update(family_id="political_executive"))
reject_case("template_widening", lambda r, o: o["role_types"][0].update(existence_rule="Includes every party job"))
reject_case("template_duplicate", lambda r, o: o["role_types"].append(copy.deepcopy(o["role_types"][0])))
reject_case("body_executive", lambda r, o: o["bodies"][0].update(id="gpb-0002"))
reject_case("body_current_claim", lambda r, o: r["context"].update(current_arrangement_claim=True))
reject_case("body_jurisdiction_rewrite", lambda r, o: o["bodies"][0].update(jurisdiction_id="NSW"))
reject_case("body_extra_fields", lambda r, o: o["bodies"][0].update(reviewer_identity_outcome="continue"))
reject_case("overlay_extra_fields", lambda r, o: o.update(reviewer_identity_outcome="continue"))
reject_case("body_employer_claim", lambda r, o: r["context"].update(employer_claim=True))
reject_case("source_boundary_missing", lambda r, o: r["context"].update(boundary_source_id="b17-shadow-feb17"))
reject_case("source_url_substitution", lambda r, o: (o["sources"][1].update(url="https://example.org/"), r["sources"][1].update(url="https://example.org/")))
reject_case("failed_attempt_is_read", lambda r, o: r["retrieval_observations"][-1].update(substantively_read_on="2026-10-07"))
reject_case("failed_source_upgraded", lambda r, o: (o["sources"][-1].update(access_state="html_read"), r["sources"][-1].update(access_state="html_read")))
reject_case("publication_becomes_observation", lambda r, o: r["retrieval_observations"][1].update(substantively_read_on="2026-02-17"))
reject_case("publication_becomes_as_at", lambda r, o: r["retrieval_observations"][1].update(document_as_at="2026-02-17"))
reject_case("publication_becomes_validity", lambda r, o: r["retrieval_observations"][1].update(adopted_as_position_validity=True))
reject_case("invented_peo_update_date", lambda r, o: r["retrieval_observations"][0].update(displayed_update_date="2026-10-07"))
reject_case("retrieval_extra_approval_metadata", lambda r, o: r["retrieval_observations"][0].update(reviewer_identity_outcome="continue"))
reject_case("later_announcement_current_roster", lambda r, o: o["scope"].update(current_roster_claim=True))
reject_case("later_announcement_retires_role", lambda r, o: r["later_counterevidence"].update(adopted_as_position_validity=True))
reject_case("later_announcement_added_positions", lambda r, o: r["later_counterevidence"].update(new_positions_from_this_source=1))
reject_case("later_title_normalization", lambda r, o: r["later_counterevidence"]["selected_role_labels"].__setitem__(1, "Shadow Minister for Veterans’ Affairs"))
reject_case("continuity_autoapproval", lambda r, o: r["variant_groups"][0].update(reviewer_identity_outcome="continue"))
reject_case("variant_prose_title_rewrite", lambda r, o: r["variant_groups"][0].update(prose_titles=["Invented"]))
reject_case("variant_issue_rewrite", lambda r, o: r["variant_groups"][0].update(issue="Variants are approved as identical"))
reject_case("research_extra_identity_outcome", lambda r, o: r.update(reviewer_identity_outcome="continue"))
reject_case("research_context_label_rewrite", lambda r, o: r["context"].update(label="Australian Government"))
reject_case("research_selection_complete_claim", lambda r, o: r["selection"].update(title_universe="Complete current October roster"))
reject_case("variant_becomes_office", lambda r, o: next(x for x in r["table_occurrences"] if x["disposition"] == "deferred_variant").update(position_id="gpo-0629"))
reject_case("assistant_tier_admitted", lambda r, o: next(x for x in r["table_occurrences"] if x["title"] == "Shadow Assistant Treasurer").update(disposition="admit"))
reject_case("rhetorical_phrase_admitted", lambda r, o: next(x for x in r["prose_occurrences"] if x["disposition"] == "excluded_rhetorical_wording").update(disposition="corroborates_label"))
reject_case("duplicate_new_office", lambda r, o: next(x for x in r["table_occurrences"] if x["disposition"] == "duplicate_of" and x["position_id"]).update(position_id="gpo-0630"))
reject_case("duplicate_wrong_occurrence", lambda r, o: next(x for x in r["table_occurrences"] if x["disposition"] == "duplicate_of").update(duplicate_of="b17-st-001"))
reject_case("table_label_deleted", lambda r, o: r["table_occurrences"].pop())
reject_case("prose_label_deleted", lambda r, o: r["prose_occurrences"].pop())
reject_case("table_label_qualifier_removed", lambda r, o: next(x for x in r["table_occurrences"] if "Assisting" in x["title"]).update(title="Shadow Minister for Fisheries and Forestry"))
reject_case("prose_reference_wrong_title", lambda r, o: r["prose_occurrences"][0].update(related_table_occurrence_ids=["b17-st-001"]))
reject_case("position_recycled_id", lambda r, o: o["positions"][0].update(id="gpo-0005"))
reject_case("extra_position", lambda r, o: o["positions"].append(copy.deepcopy(o["positions"][0])))
reject_case("claim_scope_expanded", lambda r, o: o["positions"][0]["evidence"][0].update(claim_scope="authority"))
reject_case("position_uses_unread_source", lambda r, o: o["positions"][0]["evidence"][0].update(source_id="b17-shadow-aph-attempt"))
reject_case("count_inflation", lambda r, o: o["counts"].update(new_positions=89))
reject_case("canonical_authority", lambda r, o: o["scope"].update(canonical_import_authorized=True))
reject_case("mcp_deployment", lambda r, o: o["scope"].update(mcp_deployed=True))
reject_case("holder_collection", lambda r, o: o.update(holders=[]))
reject_case("scope_addition", lambda r, o: o["scope"].update(identity_cases_approved=True))
reject_case("parent_hash", lambda r, o: o.update(parent_catalog_sha256="0" * 64))

if __name__ == "__main__":
    unittest.main()
