import json
import re
import tempfile
import unittest
from pathlib import Path

from power_map.db import POWER_MAP_ROOT
from power_map.obsidian_export import GENERATED_MARKER, build_obsidian_export


SNAPSHOT = (
    POWER_MAP_ROOT
    / "05-phase2"
    / "reform"
    / "canonical-export.2026-09-17"
    / "canonical-snapshot.json"
)
CURRENT_SNAPSHOT = (
    POWER_MAP_ROOT
    / "05-phase2"
    / "reform"
    / "canonical-export.2026-09-20"
    / "canonical-snapshot.json"
)
PROCUREMENT_SNAPSHOT = (
    POWER_MAP_ROOT
    / "05-phase2"
    / "reform"
    / "canonical-export.2026-09-26"
    / "canonical-snapshot.json"
)


class ObsidianExportTests(unittest.TestCase):
    def test_builds_stable_id_views_and_preserves_research_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "obsidian"
            research_note = output / "research-notes" / "ent-custom research.md"
            research_note.parent.mkdir(parents=True)
            research_note.write_text("Human interpretation.\n", encoding="utf-8")

            first = build_obsidian_export(SNAPSHOT, output)
            first_manifest = (output / "generated" / ".manifest.json").read_bytes()
            treasury_note = (
                output
                / "generated"
                / "entities"
                / "ent-04b6dca104c55fa6bf53b31b82115529.md"
            )
            first_treasury = treasury_note.read_bytes()

            second = build_obsidian_export(SNAPSHOT, output)
            self.assertEqual(first, second)
            self.assertEqual(
                first_manifest,
                (output / "generated" / ".manifest.json").read_bytes(),
            )
            self.assertEqual(first_treasury, treasury_note.read_bytes())
            self.assertEqual(research_note.read_text(encoding="utf-8"), "Human interpretation.\n")

            self.assertEqual(first["entities"], 139)
            self.assertEqual(first["relationships"], 105)
            self.assertEqual(first["events"], 23)
            self.assertEqual(first["reform_components"], 4)
            self.assertEqual(first["claims"], 51)
            self.assertEqual(first["evidence_sources"], 24)
            self.assertEqual(first["generated_markdown_files"], 353)

            rendered = treasury_note.read_text(encoding="utf-8")
            self.assertIn(GENERATED_MARKER, rendered)
            self.assertIn("# Australian Treasury", rendered)
            self.assertIn("`ent-04b6dca104c55fa6bf53b31b82115529`", rendered)
            self.assertIn("ent-04b6dca104c55fa6bf53b31b82115529 research", rendered)
            self.assertIn("## Record evidence", rendered)

            generated_notes = list((output / "generated").rglob("*.md"))
            stems = [path.stem for path in generated_notes]
            self.assertEqual(len(stems), len(set(stems)))
            known_targets = set(stems)
            for note in generated_notes:
                for target in re.findall(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", note.read_text()):
                    target = target.rstrip("\\")
                    if target.startswith("power-map/07-obsidian/research-notes/"):
                        continue
                    self.assertIn(target.rsplit("/", 1)[-1], known_targets, (note, target))

    def test_removes_only_manifested_stale_generated_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "obsidian"
            build_obsidian_export(SNAPSHOT, output)
            generated = output / "generated"
            stale = generated / "entities" / "ent-stale.md"
            stale.write_text(f"{GENERATED_MARKER}\n# stale\n", encoding="utf-8")
            protected = generated / "entities" / "manual.md"
            protected.write_text("# hand-authored\n", encoding="utf-8")
            manifest_path = generated / ".manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["files"].extend(["entities/ent-stale.md", "entities/manual.md"])
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            build_obsidian_export(SNAPSHOT, output)

            self.assertFalse(stale.exists())
            self.assertTrue(protected.exists())

    def test_rejects_incomplete_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "snapshot.json"
            snapshot.write_text(
                json.dumps({"snapshot_date": "2026-09-17", "tables": {"entities": []}}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "missing tables"):
                build_obsidian_export(snapshot, root / "output")

    def test_builds_historical_outcome_application_views(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "obsidian"
            result = build_obsidian_export(CURRENT_SNAPSHOT, output)
            outcomes = (
                output
                / "generated"
                / "applications"
                / "apra-2021-product-outcomes.md"
            ).read_text(encoding="utf-8")
            continuity = (
                output
                / "generated"
                / "applications"
                / "apra-2021-product-continuity.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(result["generated_markdown_files"], 475)
            self.assertIn("| Tested products | 80 |", outcomes)
            self.assertIn("| Pass | 67 |", outcomes)
            self.assertIn("| Fail | 13 |", outcomes)
            self.assertIn("**41 products.**", continuity)
            self.assertIn("**39 products require separate lineage research.**", continuity)
            self.assertIn("is not thereby closed", outcomes)

    def test_builds_procurement_landscape_application_view(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "obsidian"
            build_obsidian_export(PROCUREMENT_SNAPSHOT, output)
            landscape = (
                output
                / "generated"
                / "applications"
                / "commonwealth-procurement-landscape.md"
            ).read_text(encoding="utf-8")
            index = (output / "generated" / "index.md").read_text(encoding="utf-8")
            self.assertIn("| Included contract notices | 1,023 |", landscape)
            self.assertIn("| Canonical agency–supplier relationships | 1,019 |", landscape)
            self.assertIn("| Reported notice value | $359,034,090.22 |", landscape)
            self.assertIn("not actual expenditure", landscape)
            self.assertIn("[[ent-", landscape)
            self.assertIn("[[rel-", landscape)
            self.assertIn("[[commonwealth-procurement-landscape|", index)


if __name__ == "__main__":
    unittest.main()
