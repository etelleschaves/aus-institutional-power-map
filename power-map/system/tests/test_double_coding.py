import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from power_map.double_coding import validate_blind_double_coding_packet


class DoubleCodingPacketTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.source = self.root / "source.pdf"
        self.source.write_bytes(b"fixture source")
        digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.manifest_path = self.root / "manifest.json"
        self.template_path = self.root / "template.json"
        self.manifest = {
            "packet_id": "fixture",
            "documents": [
                {"assignment_id": "D01", "source_file": "source.pdf", "sha256": digest}
            ],
            "components": [{"component_key": "component_one"}],
        }
        self.template = {
            "responses": {
                "D01": {
                    "component_one": {
                        "addressed": None,
                        "stance": None,
                        "statement": None,
                        "reasons": [],
                        "evidence_locators": [],
                        "exclusion_reason": None,
                    }
                }
            }
        }
        self._write()

    def tearDown(self):
        self.directory.cleanup()

    def _write(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")
        self.template_path.write_text(json.dumps(self.template), encoding="utf-8")

    def test_valid_blank_packet_passes(self):
        report = validate_blind_double_coding_packet(self.manifest_path, self.template_path)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["counts"]["verified_sources"], 1)

    def test_hash_mismatch_fails(self):
        self.manifest["documents"][0]["sha256"] = "0" * 64
        self._write()
        report = validate_blind_double_coding_packet(self.manifest_path, self.template_path)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["failures"][0]["check"], "source_integrity")

    def test_canonical_answer_key_is_rejected(self):
        self.template["responses"]["D01"]["component_one"]["current_stance"] = "supports"
        self._write()
        report = validate_blind_double_coding_packet(self.manifest_path, self.template_path)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["failures"][0]["check"], "canonical_answer_disclosure")


if __name__ == "__main__":
    unittest.main()
