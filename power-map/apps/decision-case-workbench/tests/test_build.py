"""Meaningful frozen-input, embedding and output-boundary regression checks."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from types import ModuleType
import unittest
from unittest.mock import patch


BUILDER = Path(__file__).resolve().parents[1] / "tools/build_workbench.py"
build = ModuleType("tested_workbench_builder")
build.__file__ = str(BUILDER)
exec(compile(BUILDER.read_bytes(), str(BUILDER), "exec"), build.__dict__)

TEMPLATE = """<!doctype html><html><head>
<meta http-equiv="Content-Security-Policy" content="{{CSP}}">
<style>\n{{STYLE}}\n</style></head><body>
<script id="case-data" type="application/json">{{DATA}}</script>
<script>\n{{CORE}}\n</script><script>\n{{UI}}\n</script>
</body></html>"""


class WorkbenchBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.envelope = build.load_cases()
        cls.validator, cls.adapter = build.contract_modules()

    def temporary_app(self, path):
        path = Path(path).resolve()
        for name, content in {"template.html": TEMPLATE, "style.css": "body { color: #123; }",
                              "core.js": "window.sample = true;", "browser.js": "window.ready = true;"}.items():
            (path / name).write_text(content, encoding="utf-8")
        return path

    def test_full_approved_case_payloads_are_unchanged(self):
        self.assertEqual(self.envelope["version"], "0.1.0")
        self.assertEqual(len(self.envelope["cases"]), 2)
        for case, (relative, expected) in zip(self.envelope["cases"], build.CASE_FILES):
            raw = (build.REPO / relative).read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), expected)
            self.assertEqual(case, json.loads(raw))
            self.assertEqual(self.adapter.encoded(self.adapter.build_all()[Path(relative).name]), raw)

    def test_changed_case_hash_and_invalid_case_are_rejected(self):
        case = deepcopy(self.envelope["cases"][0])
        case["canonical_record"] = True
        raw = json.dumps(case).encode("utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            build.decode_case(raw, build.CASE_FILES[0][1], self.validator)
        with self.assertRaisesRegex(ValueError, "Invalid approved case"):
            build.decode_case(raw, build.digest(raw), self.validator)

    def test_adapter_drift_is_rejected(self):
        generated = self.adapter.build_all()
        generated["yfys-2021.case.json"]["title"] = "Changed interpretation"
        with patch.object(self.adapter, "build_all", return_value=generated), \
                patch.object(build, "contract_modules", return_value=(self.validator, self.adapter)):
            with self.assertRaisesRegex(ValueError, "differs from read-only adapter"):
                build.load_cases()

    def test_json_html_escaping_preserves_literal_values(self):
        payload = {"value": "</script><script>alert('&')</script>\u2028\u2029"}
        encoded = build.safe_json(payload)
        for unsafe in ("<", ">", "&", "\u2028", "\u2029"):
            self.assertNotIn(unsafe, encoded)
        self.assertEqual(json.loads(encoded), payload)
        rendered, verification = build.render(TEMPLATE, "body{}", "window.a=1;", "window.b=2;", payload)
        self.assertTrue(verification["literal_payload_parity"])
        self.assertEqual(len([a for a in build.inspect_inline(rendered.decode()).assets if a["tag"] == "script"]), 3)

    def test_csp_hashes_actual_inline_bytes_including_wrapper_whitespace(self):
        rendered, verification = build.render(TEMPLATE, "body{}", "window.a=1;", "window.b=2;", self.envelope)
        assets = build.inspect_inline(rendered.decode()).assets
        expected_scripts = [build.csp_hash(a["body"]) for a in assets if a["tag"] == "script"]
        self.assertEqual(verification["script_hashes"], expected_scripts)
        self.assertIn(build.csp_hash("\nwindow.a=1;\n"), expected_scripts)
        self.assertNotIn("unsafe-inline", verification["content_security_policy"])
        self.assertIn("connect-src 'none'", verification["content_security_policy"])

    def test_template_marker_and_active_content_errors_are_rejected(self):
        for template in (TEMPLATE.replace("{{DATA}}", ""), TEMPLATE + "{{DATA}}",
                         TEMPLATE.replace("{{UI}}", "{{UNKNOWN}}"),
                         TEMPLATE.replace('<body>', '<body onload="alert(1)">'),
                         TEMPLATE.replace('<body>', '<body style="color:red">')):
            with self.subTest(template=template), self.assertRaises(ValueError):
                build.render(template, "body{}", "window.a=1;", "window.b=2;", self.envelope)
        with self.assertRaisesRegex(ValueError, "unsafe closing tag"):
            build.render(TEMPLATE, "body{}", "</script>", "", self.envelope)

    def test_build_is_deterministic_and_reads_without_input_writes(self):
        inputs = {str(build.REPO / path) for path, _ in build.CASE_FILES}
        inputs.update(str(build.REPO / row["path"]) for case in self.envelope["cases"] for row in case["inputs"])
        before = {path: build.digest(Path(path).read_bytes()) for path in inputs}
        with tempfile.TemporaryDirectory() as directory:
            app = self.temporary_app(directory)
            resources_before = {p.name: p.read_bytes() for p in app.iterdir()}
            first, second = build.build(app), build.build(app)
            self.assertEqual(first, second)
            self.assertEqual(resources_before, {p.name: p.read_bytes() for p in app.iterdir()})
            with self.assertRaisesRegex(ValueError, "Generated output drift"):
                build.check_outputs(first, app)
            self.assertEqual(resources_before, {p.name: p.read_bytes() for p in app.iterdir()})
        self.assertEqual(before, {path: build.digest(Path(path).read_bytes()) for path in inputs})

    def test_write_targets_are_bounded_atomic_and_verifiable(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.temporary_app(directory)
            outputs = build.build(app)
            build.write_outputs(outputs, app)
            build.check_outputs(outputs, app)
            self.assertEqual(set(p.name for p in app.iterdir()), set(build.RESOURCES) | set(build.OUTPUTS))
            (app / "index.html").write_bytes(b"drift")
            with self.assertRaisesRegex(ValueError, "Generated output drift"):
                build.check_outputs(outputs, app)
            with self.assertRaisesRegex(ValueError, "Unexpected output target"):
                build.write_outputs({"other-file": b"bad"}, app)

    def test_output_and_input_symlinks_are_rejected_without_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.temporary_app(directory)
            outputs = build.build(app)
            protected = app / "protected.txt"
            protected.write_bytes(b"unchanged")
            (app / "index.html").symlink_to(protected)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                build.write_outputs(outputs, app)
            self.assertEqual(protected.read_bytes(), b"unchanged")
            (app / "index.html").unlink()
            (app / "style.css").unlink()
            (app / "style.css").symlink_to(protected)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                build.build(app)


if __name__ == "__main__":
    unittest.main()
