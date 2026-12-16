"""Presentation fidelity/safety checks, not a fresh factual review of the study."""
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).absolute().parent.parent
spec = importlib.util.spec_from_file_location("reading_build_test", HERE / "tools/build_reader.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
reading, lens, ROOT = build.reading, build.lens, build.ROOT


def text_of(block):
    if block["type"] == "list":
        return "\n".join("".join(i["text"] for i in item) for item in block["items"])
    return "".join(i["text"] for i in block["inlines"])


class InstitutionalReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets = {p.stem: json.loads(p.read_text()) for p in (HERE / "packets").glob("*.json")}
        cls.grattan = cls.packets["grattan-gas-2026-05-31-lens02"]
        cls.projection = reading.project(cls.grattan, ROOT, lens.legacy)
        cls.source = (ROOT / reading.STUDY).read_text()

    def test_all_three_have_named_readings_without_packet_mutation(self):
        for packet in self.packets.values():
            before = deepcopy(packet)
            digest = lens.content_digest(packet)
            result = reading.project(packet, ROOT, lens.legacy)
            self.assertTrue(result["title"])
            self.assertTrue(result["sections"])
            self.assertEqual(before, packet)
            self.assertEqual(digest, lens.content_digest(packet))

    def test_selected_sections_and_all_seven_workstreams(self):
        sections = self.projection["sections"]
        self.assertEqual([s["id"] for s in sections], ["central-finding", "argument-and-contestation", "seven-workstreams"])
        subheads = [text_of(b) for b in sections[2]["blocks"] if b["type"] == "heading"]
        self.assertEqual([t[:3] for t in subheads], [f"2.{n}" for n in range(1, 8)])
        self.assertNotIn("## 3. What the unnamed-actor investigation added", "\n".join(text_of(b) for s in sections for b in s["blocks"]))

    def test_every_visible_block_matches_original_text_in_order(self):
        # Independent Markdown-to-visible-text normalization, compared block by block.
        for section, (_, start, stop, _) in zip(self.projection["sections"], reading.SECTIONS):
            body = self.source.split(start + "\n", 1)[1].split(stop + "\n", 1)[0].strip()
            expected = []
            for block in re.split(r"\n\s*\n", body):
                is_list = all(line.startswith("- ") for line in block.splitlines())
                block = re.sub(r"^### |^- ", "", block, flags=re.M)
                block = re.sub(r"\[([^\]]+)\]\([^\n)]+\)", r"\1", block)
                block = block.replace("**", "").replace("*", "")
                if not is_list:
                    block = block.replace("\n", " ")
                expected.append(block)
            self.assertEqual([text_of(b) for b in section["blocks"]], expected)

    def test_every_citation_label_and_destination_retained(self):
        for section, (_, start, stop, _) in zip(self.projection["sections"], reading.SECTIONS):
            body = self.source.split(start + "\n", 1)[1].split(stop + "\n", 1)[0]
            expected = [(label, href.removeprefix(str(ROOT) + "/")) for label, href in re.findall(r"\[([^\]]+)\]\(([^\n)]+)\)", body)]
            actual = []
            for block in section["blocks"]:
                groups = block.get("items", [block.get("inlines", [])])
                actual.extend((item["text"], item["href"]) for group in groups for item in group if item["type"] == "link")
            self.assertEqual(actual, expected)

    def test_source_pinned_and_related_claims_exist(self):
        self.assertEqual(self.projection["source"], {"path": reading.STUDY, "sha256": reading.STUDY_SHA256})
        self.assertEqual(hashlib.sha256((ROOT / reading.STUDY).read_bytes()).hexdigest(), reading.STUDY_SHA256)
        ids = {c["id"] for c in self.grattan["case"]["claims"]}
        for section in self.projection["sections"]:
            self.assertTrue(set(section["claim_ids"]) <= ids)
        self.assertIn("not sentence-level verification", self.projection["note"])
        self.assertIn("later enrichment", self.projection["note"])

    def test_unconfigured_future_cases_keep_exact_claim_fallback(self):
        for key, packet in self.packets.items():
            if "grattan" in key:
                continue
            future = deepcopy(packet)
            future["case"]["packet_id"] = "synthetic-future-case"
            result = reading.project(future, ROOT, lens.legacy)
            self.assertEqual(result["kind"], "claim_reading")
            self.assertIsNone(result["source"])
            ids = [cid for s in result["sections"] for cid in s["claim_ids"]]
            self.assertCountEqual(ids, [c["id"] for c in packet["case"]["claims"]])
            body = [text_of(b) for s in result["sections"] for b in s["blocks"]]
            for claim in packet["case"]["claims"]:
                self.assertIn(claim["text"], body)
                self.assertIn("Qualification: " + " ".join(claim["limits"]), body)

    def test_bbc_and_regis_have_complete_authored_studies(self):
        for key in reading.AUTHORED_CASES:
            packet = self.packets[key + "-lens02"]
            result = reading.project(packet, ROOT, lens.legacy)
            self.assertEqual(result["kind"], "authored_study")
            self.assertEqual(len(result["sections"]), 7)
            self.assertEqual(result["sections"][0]["title"], "The central finding")
            self.assertEqual(result["sections"][-1]["title"], "Research boundary")
            self.assertEqual({cid for s in result["sections"] for cid in s["claim_ids"]},
                             {c["id"] for c in packet["case"]["claims"]})
            source = (ROOT / result["source"]["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(source).hexdigest(), result["source"]["sha256"])
            self.assertIn("not sentence-level verification", result["note"])
            self.assertGreater(sum(len(text_of(b).split()) for s in result["sections"] for b in s["blocks"]), 1000)

    def test_authored_prose_and_citations_match_complete_source_sections(self):
        for key in reading.AUTHORED_CASES:
            result = reading.project(self.packets[key + "-lens02"], ROOT, lens.legacy)
            source = (ROOT / result["source"]["path"]).read_text()
            source_parts = re.split(r"^## (.+)\n", source, flags=re.M)[1:]
            self.assertEqual(source_parts[::2], [s["title"] for s in result["sections"]])
            for section, body in zip(result["sections"], source_parts[1::2]):
                expected = []
                for block in re.split(r"\n\s*\n", body.strip()):
                    is_list = all(line.startswith("- ") for line in block.splitlines())
                    block = re.sub(r"^### |^- ", "", block, flags=re.M)
                    block = re.sub(r"\[([^\]]+)\]\([^\n)]+\)", r"\1", block)
                    block = block.replace("**", "").replace("*", "")
                    expected.append(block if is_list else block.replace("\n", " "))
                self.assertEqual([text_of(b) for b in section["blocks"]], expected)
                expected_links = re.findall(r"\[([^\]]+)\]\(([^\n)]+)\)", body)
                actual_links = []
                for block in section["blocks"]:
                    groups = block.get("items", [block.get("inlines", [])])
                    actual_links.extend((i["text"], i["href"]) for g in groups for i in g if i["type"] == "link")
                self.assertEqual(actual_links, expected_links)

    def test_authored_manifest_mutations_fail_closed(self):
        original = json.loads((ROOT / reading.AUTHORED_MANIFEST).read_text())
        packet = self.packets["bbc-openai-2026-09-24-lens02"]
        mutations = [
            lambda m: m.update(version="2"),
            lambda m: m["cases"].pop("regis-underground-2024-05-07"),
            lambda m: m["cases"][packet["case"]["packet_id"]].update(sha256="0" * 64),
            lambda m: m["cases"][packet["case"]["packet_id"]]["sections"].pop(),
            lambda m: m["cases"][packet["case"]["packet_id"]]["sections"][0].update(claim_ids=["not-a-claim"]),
            lambda m: m["cases"][packet["case"]["packet_id"]]["sections"][1].update(id="central-finding"),
            lambda m: m["cases"][packet["case"]["packet_id"]]["sections"][0].update(heading="Wrong heading"),
            lambda m: m["cases"][packet["case"]["packet_id"]].update(path="../outside.md"),
        ]
        for mutate in mutations:
            modified = deepcopy(original)
            mutate(modified)
            with patch.object(reading.json, "loads", return_value=modified):
                with self.assertRaises(ValueError):
                    reading.project(packet, ROOT, lens.legacy)

    def test_source_hash_drift_rejected(self):
        with patch.object(reading, "STUDY_SHA256", "0" * 64):
            with self.assertRaisesRegex(ValueError, "hash changed"):
                reading.project(self.grattan, ROOT, lens.legacy)

    def test_missing_duplicate_and_reordered_boundaries_rejected(self):
        for body in ("start\nbody", "start\nstart\nstop", "stop\nstart"):
            with self.assertRaises(ValueError):
                reading.section_text(body, "start", "stop")

    def test_unsupported_blocks_rejected_not_silently_dropped(self):
        for body in ("# unexpected", "| table |", "```code", "- first\n continuation", "### heading\ncontinued"):
            with self.assertRaises(ValueError):
                reading.blocks(body, ROOT, lens.legacy)

    def test_unsafe_missing_and_symlink_citations_rejected(self):
        for href in ("javascript:alert", "http://example.com", "../outside", "/tmp/outside", "absent-file.md"):
            with self.assertRaises(ValueError):
                reading.inlines(f"[bad]({href})", ROOT, lens.legacy)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "alias").symlink_to(ROOT / reading.STUDY)
            with self.assertRaisesRegex(ValueError, "symlink"):
                reading.inlines("[bad](alias)", root, lens.legacy)

    def test_markup_remains_text_and_https_link_is_structured(self):
        result = reading.inlines('<script>alert(1)</script> **strong** *emphasis* [source](https://example.org/a)', ROOT, lens.legacy)
        self.assertEqual(result[0], {"type": "text", "text": "<script>alert(1)</script> "})
        self.assertEqual([i["type"] for i in result], ["text", "strong", "text", "emphasis", "text", "link"])
        self.assertEqual(result[-1]["link_kind"], "remote")

    def test_bundle_is_deterministic_and_preservation_holds(self):
        first, second = build.outputs(), build.outputs()
        self.assertEqual(first, second)
        self.assertEqual(build.check_preservation(), [])
        for path, raw in first.items():
            self.assertEqual((ROOT / path).read_bytes(), raw)
        self.assertIn(b'"institutional_reading"', first["power-map/apps/article-lens/data.js"])


if __name__ == "__main__":
    unittest.main()
