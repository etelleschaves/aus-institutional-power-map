"""Isolated preparer write-boundary checks; no project inputs are modified."""
from contextlib import ExitStack, redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lens02_preparer_safety", HERE / "tools/prepare_derivatives.py")
preparer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preparer)


class PreparerSafety(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="lens02-preparer-safety-")
        self.addCleanup(self.temp.cleanup)
        self.temp_path = Path(self.temp.name).resolve()
        self.root = self.temp_path / "allowed"
        self.base = self.root / "power-map/14-article-lens"
        self.here = self.base / "v0.2"
        self.outside = self.temp_path / "outside"
        (self.base / "packets").mkdir(parents=True)
        self.here.mkdir()
        self.outside.mkdir()
        self.write_json(self.here / "preservation.json", {"files": []})
        self.write_json(self.base / "packets/one.json", {"packet_id": "one"})
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        for key, value in (("ROOT", self.root), ("BASE", self.base), ("HERE", self.here)):
            self.stack.enter_context(patch.object(preparer, key, value))
        self.stack.enter_context(patch("sys.argv", ["prepare_derivatives.py", "--write"]))
        self.stack.enter_context(redirect_stdout(io.StringIO()))

    @staticmethod
    def write_json(path, obj):
        # Synthetic files are confined to a fresh test-owned temporary folder.
        path.write_text(json.dumps(obj), encoding="utf-8")

    def test_output_parent_symlink_rejected_before_creation(self):
        (self.here / "packets").symlink_to(self.outside, target_is_directory=True)
        with patch.object(preparer, "derivative") as derivative:
            with self.assertRaisesRegex(ValueError, "symlink"):
                preparer.main()
            derivative.assert_not_called()
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_input_symlink_rejected_before_read_or_pin(self):
        source = self.outside / "source.json"
        self.write_json(source, {"untrusted": "synthetic outside input"})
        link = self.base / "packets/linked.json"
        link.symlink_to(source)
        for operation in (preparer.read, preparer.pin):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "symlink"):
                    operation(link)

    def test_preserved_input_drift_stops_before_derivation_or_writes(self):
        source = self.base / "packets/one.json"
        recorded = hashlib.sha256(source.read_bytes()).hexdigest()
        self.write_json(self.here / "preservation.json", {
            "files": [{"path": str(source.relative_to(self.root)), "sha256": recorded}]
        })
        self.write_json(source, {"packet_id": "one", "changed": True})
        with patch.object(preparer, "derivative") as derivative:
            with self.assertRaisesRegex(ValueError, "Preserved input changed"):
                preparer.main()
            derivative.assert_not_called()
        self.assertFalse((self.here / "packets").exists())

    def test_invalid_second_derivative_prevents_all_output_writes(self):
        self.write_json(self.base / "packets/two.json", {"packet_id": "two"})
        with patch.object(preparer, "derivative", side_effect=lambda p: {"id": p.stem}):
            with patch.object(preparer.contract, "validate_packet",
                              side_effect=lambda p, root: [] if p["id"] == "one" else ["Synthetic invalid second packet"]):
                with self.assertRaisesRegex(ValueError, "Synthetic invalid second packet"):
                    preparer.main()
        self.assertFalse((self.here / "packets").exists())


if __name__ == "__main__":
    unittest.main()
