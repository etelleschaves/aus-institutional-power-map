"""Offline acceptance tests and deliberate invalid mutations for Article Lens."""
import contextlib
from copy import deepcopy
import hashlib
from html.parser import HTMLParser
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).absolute().parent.parent
spec = importlib.util.spec_from_file_location("article_lens", HERE / "tools/lens.py")
lens = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lens)


def fixture():
    """Synthetic claims test invariants, not facts about Services Australia."""
    return {
        "schema_version": "0.1.0", "packet_id": "synthetic-lens-test",
        "title": "Synthetic acceptance fixture", "created_on": "2026-10-20",
        "inventory_manifest": lens.MANIFEST,
        "inventory_sha256": hashlib.sha256((lens.ROOT / lens.MANIFEST).read_bytes()).hexdigest(),
        "article": {"source_id": "s-news", "cutoff": "2026-09-21", "cutoff_basis": "Synthetic test boundary."},
        "scope": {"summary": "Synthetic records, not research findings.", "jurisdictions": ["AU"],
                  "research_as_of": "2026-10-20", "limitations": ["No factual conclusions."]},
        "sources": [
            {"id": "s-news", "title": "Synthetic news fixture", "url": "https://example.org/news",
             "kind": "news", "publication_date": {"value": "2026-09-20", "precision": "day"},
             "retrieved_on": "2026-10-20", "access": "full_text",
             "inspection_note": "Synthetic text fixture only.", "availability_at_cutoff": "before_or_on"},
            {"id": "s-official", "title": "Synthetic later official fixture", "url": "https://example.org/later",
             "kind": "official", "publication_date": {"value": "2026-10-01", "precision": "day"},
             "retrieved_on": "2026-10-20", "access": "full_text",
             "inspection_note": "Synthetic later context only.", "availability_at_cutoff": "after"}
        ],
        "evidence": [
            {"id": "ev-news", "source_id": "s-news", "locator": "Synthetic paragraph 2",
             "paraphrase": "The synthetic publisher reports a hypothetical action.", "role": "support"},
            {"id": "ev-later", "source_id": "s-official", "locator": "Synthetic paragraph 1",
             "paraphrase": "Later fictional context.", "role": "context"}
        ],
        "entities": [
            {"id": "actor-services", "label": "Services Australia", "kind": "organisation",
             "discovery": "explicit", "rationale": "Fixture identity reference only.", "evidence_refs": ["ev-news"],
             "inventory": {"status": "canonical_match", "queries": ["Services Australia"],
                           "matches": [{"inventory_id": "canonical", "pointer": "/tables/entities/320",
                                        "record_id": "ent-9703bb5c187f5e3db3baa52adbdc113b", "label": "Services Australia"}],
                           "note": "Exact inventory reference, not a claim about a real action."}},
            {"id": "actor-system", "label": "Imaginary Lens Test System", "kind": "system",
             "discovery": "explicit", "rationale": "Fictional test object.", "evidence_refs": ["ev-news"],
             "inventory": {"status": "no_match", "queries": ["Imaginary Lens Test System"], "matches": [],
                           "note": "No candidate in pinned canonical name/alias universe only."}}
        ],
        "claims": [{"id": "claim-action", "text": "Synthetic source reports the agency used the fictional system.",
                    "kind": "reported_action", "status": "source_reported",
                    "entity_ids": ["actor-services", "actor-system"], "evidence_refs": ["ev-news"],
                    "attribution": "Synthetic news publisher", "event_date": {"value": None, "precision": "unknown"},
                    "limits": ["Synthetic test only; not an actual incident."]}],
        "connections": [{"id": "edge-action", "from": "actor-services", "to": "actor-system",
                         "predicate": "reportedly used", "kind": "action", "claim_ids": ["claim-action"]}],
        "report": [{"heading": "Synthetic finding", "claim_ids": ["claim-action"]}],
        "gaps": [{"id": "gap-date", "question": "When was the hypothetical action?",
                  "entity_ids": ["actor-services"], "evidence_refs": [], "reason": "Not established.",
                  "next_evidence": "A dated primary source."}],
        "review": {"status": "draft", "reviewer": None, "reviewed_on": None,
                   "note": "Synthetic fixture, no research review.", "human_approved": False},
        "controls": {"canonical_record": False, "canonical_writes": False, "published": False, "mcp_activated": False}
    }


class LensTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = lens.load_inventory()

    def invalid(self, packet, text):
        errors = lens.validate_packet(packet)
        self.assertTrue(any(text in e for e in errors), errors)

    def test_valid_fixture_and_deterministic_nonmutating_render(self):
        p = fixture()
        before = deepcopy(p)
        self.assertEqual(lens.validate_packet(p), [])
        self.assertEqual(lens.render_packet(p), lens.render_packet(deepcopy(p)))
        self.assertEqual(p, before)

    def test_normalized_exact_lookup_retains_separate_layers(self):
        rows = lens.lookup("SERVICES—AUSTRALIA", self.inventory)
        self.assertEqual({r["inventory_kind"] for r in rows}, {"canonical_snapshot", "research_spine"})
        self.assertEqual({r["match_kind"] for r in rows}, {"exact"})
        self.assertEqual(len(lens.lookup("Services Australia", self.inventory, canonical_only=True)), 1)

    def test_alias_lookup_returns_entity_pointer_not_alias_identity(self):
        alias = next(r for r in self.inventory["loaded"]["canonical"]["document"]["tables"]["entity_aliases"]
                     if len(r["name"]) > 12)
        rows = lens.lookup(alias["name"], self.inventory, canonical_only=True)
        self.assertIn(alias["entity_id"], [r["record_id"] for r in rows])
        self.assertTrue(all(r["pointer"].startswith("/tables/entities/") for r in rows))

    def test_substring_candidate_is_not_automatic_identity(self):
        rows = lens.lookup("Australia", self.inventory, canonical_only=True)
        self.assertGreater(len(rows), 1)
        self.assertTrue(any(r["match_kind"] == "substring" for r in rows))
        self.assertEqual(lens.lookup("Imaginary Lens Test System", self.inventory), [])

    def test_empty_query_rejected(self):
        with self.assertRaisesRegex(ValueError, "letters or digits"):
            lens.lookup(" - ", self.inventory)

    def test_unknown_fields_duplicate_ids_and_cross_collection_collision(self):
        p = fixture()
        p["unexpected"] = True
        self.invalid(p, "schema")
        p = fixture()
        p["entities"].append(deepcopy(p["entities"][0]))
        self.invalid(p, "duplicate IDs")
        p = fixture()
        p["gaps"][0]["id"] = "s-news"
        self.invalid(p, "cross-collection ID collision")

    def test_json_duplicate_keys_and_nan_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            for raw in [b'{"a":1,"a":2}', b'{"a":NaN}']:
                p.write_bytes(raw)
                with self.assertRaises(ValueError):
                    lens.read_json(p)

    def test_malicious_urls_rejected(self):
        for value in ["javascript:alert(1)", "//example.org", "http://example.org",
                      "https://user:password@example.org/x", "https://example.org/\nattack",
                      "https://example.org/%0d%0aattack", "https://exa%40mple.org/x",
                      "https://example.org\\@evil.org", "https://example.org:bad/x",
                      "https://exam<ple.org/x", "https://example.org)/x"]:
            p = fixture()
            p["sources"][0]["url"] = value
            with self.subTest(url=value):
                self.invalid(p, "source")

    def test_url_markdown_delimiters_are_encoded(self):
        result = lens.safe_url("https://example.org/a(b)?q=x[y]#a(b)")
        self.assertNotIn("(", result)
        self.assertNotIn(")", result)
        self.assertNotIn("[", result)

    def test_partial_unknown_and_invalid_dates(self):
        self.assertEqual(lens.date_interval({"value": "2024-02", "precision": "month"})[1].day, 29)
        self.assertIsNone(lens.date_interval({"value": None, "precision": "unknown"}))
        for value, precision in [("2026-02-30", "day"), ("2026-13", "month"), ("2026-01-01", "month"),
                                 ("2026", "unknown"), (None, "day")]:
            p = fixture()
            p["claims"][0]["event_date"] = {"value": value, "precision": precision}
            with self.subTest(value=value):
                self.assertTrue(lens.validate_packet(p))

    def test_late_source_cannot_be_relabelled_before_cutoff(self):
        p = fixture()
        p["sources"][1]["availability_at_cutoff"] = "before_or_on"
        self.invalid(p, "availability/date mismatch")

    def test_unknown_or_overlapping_publication_does_not_prove_before_cutoff(self):
        for d in [{"value": None, "precision": "unknown"}, {"value": "2026-09", "precision": "month"}]:
            p = fixture()
            p["sources"][0]["publication_date"] = d
            self.invalid(p, "availability/date mismatch")
            p["sources"][0]["availability_at_cutoff"] = "unknown"
            self.assertEqual(lens.validate_packet(p), [])

    def test_per_claim_late_evidence_flag_and_inspection_limits_render(self):
        p = fixture()
        p["claims"][0]["evidence_refs"].append("ev-later")
        report = lens.render_packet(p)
        body = report.split("## Actors and other entities")[0]
        self.assertIn("LATE: published after the analysis cutoff", body)
        self.assertIn("Access: full\\_text", body)
        self.assertNotIn("Synthetic later context only", body)
        self.assertEqual(report.count("Synthetic later context only"), 1)
        self.assertEqual(report.count("Later fictional context"), 1)
        self.assertLess(report.index("## Actors and other entities"), report.index("## Inventory boundary appendix"))
        self.assertIn("Not established", body)

    def test_future_retrieval_or_cutoff_after_research_rejected(self):
        p = fixture()
        p["sources"][0]["retrieved_on"] = "2026-10-21"
        self.invalid(p, "retrieval after")
        p = fixture()
        p["article"]["cutoff"] = "2026-10-21"
        self.invalid(p, "cutoff is after")

    def test_inventory_manifest_hash_drift_rejected(self):
        p = fixture()
        p["inventory_sha256"] = "0" * 64
        self.invalid(p, "manifest SHA-256 mismatch")

    def test_inventory_actual_file_hash_and_counts_verified(self):
        original = json.loads((lens.ROOT / lens.MANIFEST).read_text())
        for change in ["hash", "counts", "date"]:
            manifest = deepcopy(original)
            if change == "hash":
                manifest["inventories"][0]["sha256"] = "0" * 64
            elif change == "counts":
                manifest["inventories"][0]["counts"]["entities"] = 999
            else:
                manifest["inventories"][0]["snapshot_date"] = "2026-09-01"
            with tempfile.TemporaryDirectory(dir=lens.ROOT / "power-map/14-article-lens") as d:
                path = Path(d) / "manifest.json"
                path.write_text(json.dumps(manifest))
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, "mismatch"):
                    lens.load_inventory(str(path.relative_to(lens.ROOT)))

    def test_reference_id_label_pointer_and_query_must_agree(self):
        for field, value in [("record_id", "ent-wrong"), ("label", "Wrong label"),
                             ("pointer", "/tables/entities/1"),
                             ("pointer", "/tables/entity_aliases/1")]:
            p = fixture()
            p["entities"][0]["inventory"]["matches"][0][field] = value
            with self.subTest(field=field):
                self.assertTrue(lens.validate_packet(p))
        p = fixture()
        p["entities"][0]["inventory"]["queries"] = ["Nothing In Inventory 999"]
        self.invalid(p, "not returned by recorded lookup")

    def test_canonical_kind_and_duplicate_identity_collision_rejected(self):
        p = fixture()
        p["entities"][0]["kind"] = "person"
        self.invalid(p, "canonical entity kind mismatch")
        p = fixture()
        extra = deepcopy(p["entities"][0])
        extra["id"] = "another-actor"
        p["entities"].append(extra)
        self.invalid(p, "canonical identity collision")

    def test_actual_canonical_arrangement_product_reform_kinds_match(self):
        for kind in ["arrangement", "product", "reform"]:
            row = next(r for r in self.inventory["rows"]
                       if r["inventory_kind"] == "canonical_snapshot" and r["record_kind"] == kind)
            p = fixture()
            actor = p["entities"][0]
            actor.update(kind=kind, label=row["label"])
            actor["inventory"] = {
                "status": "canonical_match", "queries": [row["label"]],
                "matches": [{k: row[k] for k in ["inventory_id", "pointer", "record_id", "label"]}],
                "note": "Synthetic compatibility check of a real pinned inventory record, not a factual claim."
            }
            with self.subTest(kind=kind):
                self.assertEqual(lens.validate_packet(p), [])
                actor["kind"] = "event"
                self.invalid(p, "canonical entity kind mismatch")

    def test_no_match_recomputed_and_not_project_wide(self):
        p = fixture()
        p["entities"][1]["inventory"]["queries"] = ["Services Australia"]
        self.invalid(p, "no-match contradicted")
        self.assertIn("project-wide absence", self.inventory["manifest"]["lookup_scope"])

    def test_research_only_remains_noncanonical(self):
        p = fixture()
        p["entities"][0]["inventory"] = {
            "status": "research_only", "queries": ["Services Australia"],
            "matches": [{"inventory_id": "spine", "pointer": "/bodies/75",
                         "record_id": "gpb-0076", "label": "Services Australia"}],
            "note": "Research context only."}
        self.assertEqual(lens.validate_packet(p), [])
        p["entities"][0]["inventory"]["status"] = "canonical_match"
        self.invalid(p, "requires exactly one canonical")

    def test_research_position_is_not_a_person(self):
        row = next(r for r in self.inventory["rows"] if r["record_id"] == "gpo-0533")
        p = fixture()
        actor = p["entities"][0]
        actor.update(kind="office", label=row["label"])
        actor["inventory"] = {
            "status": "research_only", "queries": [row["label"]],
            "matches": [{k: row[k] for k in ["inventory_id", "pointer", "record_id", "label"]}],
            "note": "Synthetic office/holder distinction test."
        }
        self.assertEqual(lens.validate_packet(p), [])
        actor["kind"] = "person"
        self.invalid(p, "research row category mismatch")

    def test_actual_research_position_pool_is_collective_not_individual_office(self):
        row = next(r for r in self.inventory["rows"] if r["record_id"] == "gpo-0004")
        self.assertEqual(row["record_subtype"], "position_pool")
        p = fixture()
        actor = p["entities"][0]
        actor.update(kind="collective", label=row["label"])
        actor["inventory"] = {
            "status": "research_only", "queries": [row["label"]],
            "matches": [{k: row[k] for k in ["inventory_id", "pointer", "record_id", "label"]}],
            "note": "Synthetic compatibility check: Senate state places are a pool, not one office."
        }
        self.assertEqual(lens.validate_packet(p), [])
        for wrong_kind in ["office", "person"]:
            actor["kind"] = wrong_kind
            with self.subTest(kind=wrong_kind):
                self.invalid(p, "research row category mismatch")

    def test_blocked_and_search_only_support_not_promoted(self):
        p = fixture()
        p["sources"][0]["access"] = "blocked"
        self.invalid(p, "blocked source cannot supply")
        p = fixture()
        p["sources"][0]["access"] = "search_only"
        self.assertEqual(lens.validate_packet(p), [])  # Attributed inspected-snippet scope.
        p["claims"][0].update(kind="analysis", status="supported")
        p["connections"] = []
        self.invalid(p, "search-only support cannot be rescued")

    def test_inspected_context_cannot_rescue_unread_substantive_support(self):
        p = fixture()
        p["sources"][0]["access"] = "search_only"
        p["claims"][0].update(kind="identity", status="supported", evidence_refs=["ev-news", "ev-later"])
        p["connections"] = []
        self.invalid(p, "search-only support cannot be rescued")

    def test_jurisdictional_lead_still_needs_cited_reason(self):
        p = fixture()
        p["entities"][1].update(discovery="jurisdictional_lead", evidence_refs=[])
        p["connections"] = []
        self.invalid(p, "schema")

    def test_missing_evidence_and_source_references_rejected(self):
        p = fixture()
        p["claims"][0]["evidence_refs"] = []
        self.invalid(p, "substantive claim requires evidence")
        p = fixture()
        p["evidence"][0]["source_id"] = "missing"
        self.invalid(p, "unknown sources reference")
        p = fixture()
        p["claims"][0]["evidence_refs"] = ["missing"]
        self.invalid(p, "unknown evidence reference")

    def test_news_company_and_official_reported_action_need_attribution(self):
        for kind in ["news", "company", "official"]:
            p = fixture()
            p["sources"][0]["kind"] = kind
            p["claims"][0]["attribution"] = None
            with self.subTest(kind=kind):
                self.invalid(p, "needs attribution")

    def test_news_reporting_cannot_become_documented_action_or_authority(self):
        for kind in ["documented_action", "authority"]:
            p = fixture()
            p["claims"][0].update(kind=kind, status="supported")
            p["connections"][0]["kind"] = "authority" if kind == "authority" else "action"
            with self.subTest(kind=kind):
                self.assertTrue(lens.validate_packet(p))

    def test_unknown_and_context_cannot_become_action_edges(self):
        p = fixture()
        p["claims"][0].update(kind="unknown", status="unresolved")
        self.invalid(p, "hypothesis edges only")
        p["connections"][0]["kind"] = "hypothesis"
        self.assertEqual(lens.validate_packet(p), [])
        for discovery in ["jurisdictional_lead", "context_only"]:
            p = fixture()
            p["entities"][0]["discovery"] = discovery
            self.invalid(p, "cannot receive action/authority")
        p = fixture()
        p["claims"][0].update(kind="jurisdiction", status="supported")
        self.invalid(p, "inappropriate claim kind")
        p["connections"][0]["kind"] = "context"
        self.assertEqual(lens.validate_packet(p), [])

    def test_edge_needs_both_endpoints_and_appropriate_claim(self):
        p = fixture()
        p["claims"][0]["entity_ids"] = ["actor-services"]
        self.invalid(p, "must name both endpoints")
        p = fixture()
        p["connections"][0]["kind"] = "context"
        self.invalid(p, "context edge cannot substitute")

    def test_report_cannot_omit_a_claim(self):
        p = fixture()
        p["report"][0]["claim_ids"] = ["missing"]
        self.invalid(p, "report must expose all claims")

    def test_approval_and_promotion_flags_cannot_be_fabricated(self):
        for field in fixture()["controls"]:
            p = fixture()
            p["controls"][field] = True
            self.invalid(p, "schema")
        p = fixture()
        p["review"]["human_approved"] = True
        self.invalid(p, "schema")
        p = fixture()
        p["review"]["status"] = "assistant_reviewed"
        self.invalid(p, "requires reviewer and date")

    def test_untrusted_text_cannot_create_html_links_or_headings(self):
        p = fixture()
        p["claims"][0]["text"] = '<script>alert(1)</script>\n# forged\n[click](javascript:alert(1))'
        report = lens.render_packet(p)
        self.assertNotIn("<script>", report)
        self.assertNotIn("\n# forged", report)
        self.assertNotIn("[click](javascript:", report)
        self.assertIn("&lt;script&gt;", report)

    def test_apostrophes_and_claim_headings_survive_markdown_render(self):
        p = fixture()
        p["claims"][0]["text"] = """P's account & source "notes" remain literal."""
        extra = deepcopy(p["claims"][0])
        extra["id"] = "c-second"
        p["claims"].append(extra)
        p["report"][0]["claim_ids"].append("c-second")
        report = lens.render_packet(p)
        self.assertIn("""P's account &amp; source "notes" remain literal""", report)
        self.assertNotIn("&\\#x27;", report)
        lines = report.splitlines()
        self.assertTrue(all(i == 0 or lines[i - 1] == "" for i, line in enumerate(lines) if line.startswith("### ")))
        # Optional end-to-end smoke check with the desktop's existing renderer;
        # no installation and no production dependency on Node or marked.
        bundle = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node"
        node, marked = bundle / "bin/node", bundle / "node_modules/marked/lib/marked.esm.js"
        if not (node.is_file() and marked.is_file()):
            return
        script = ("import {readFileSync} from 'node:fs';"
                  "const {marked}=await import(process.argv[1]);"
                  "process.stdout.write(marked.parse(readFileSync(0,'utf8')));")
        rendered = subprocess.run([str(node), "--input-type=module", "-e", script, str(marked)],
                                  input=report, text=True, capture_output=True, check=True).stdout

        class TextReader(HTMLParser):
            def __init__(self):
                super().__init__()
                self.parts = []

            def handle_data(self, data):
                self.parts.append(data)

        reader = TextReader()
        reader.feed(rendered)
        self.assertIn("""P's account & source "notes" remain literal.""", "".join(reader.parts))
        self.assertIn("</ul>\n<h3>", rendered)

    def test_traversal_and_symlinks_rejected(self):
        for path in ["../outside", "/etc/passwd", "C:\\temp\\x", "a\\b"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                lens.safe_path(lens.ROOT, path)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root / "link").symlink_to(root / "target")
            with self.assertRaisesRegex(ValueError, "symlink"):
                lens.safe_path(root, "link/x")
        p = fixture()
        p["inventory_manifest"] = "../outside"
        self.invalid(p, "unsafe")

    def test_render_check_does_not_write_and_write_is_bounded(self):
        p = fixture()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            # Keep real pinned inventory reads but substitute the output root.
            with patch.object(lens, "render_packet", return_value="checked report\n"):
                with self.assertRaisesRegex(ValueError, "missing or drifted"):
                    lens.render_reports([p], root=root)
                self.assertEqual(list(root.rglob("*")), [])
                expected = root / "power-map/14-article-lens/reports/synthetic-lens-test.md"
                lens.render_reports([p], write=True, root=root)
                before = (expected.read_bytes(), expected.stat().st_mtime_ns)
                lens.render_reports([p], root=root)
                self.assertEqual(before, (expected.read_bytes(), expected.stat().st_mtime_ns))
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    lens.render_reports([p, p], write=True, root=root)
                expected.unlink()
                expected.symlink_to(root / "outside")
                with self.assertRaisesRegex(ValueError, "symlink"):
                    lens.render_reports([p], write=True, root=root)
                self.assertFalse((root / "outside").exists())

    def test_write_validates_every_packet_before_writing(self):
        p = fixture()
        bad = deepcopy(p)
        bad["packet_id"] = "bad-second"
        bad["controls"]["canonical_record"] = True
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            with patch.object(lens, "load_inventory", return_value=self.inventory):
                with self.assertRaises(ValueError):
                    lens.render_reports([p, bad], write=True, root=root)
            self.assertEqual(list(root.rglob("*")), [])

    def test_lookup_cli_does_not_change_pinned_inputs(self):
        paths = [lens.ROOT / lens.MANIFEST] + [lens.ROOT / r["path"] for r in self.inventory["manifest"]["inventories"]]
        before = [(p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lens.main(["lookup", "Services Australia"]), 0)
        after = [(p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
