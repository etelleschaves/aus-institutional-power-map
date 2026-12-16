"""Offline HTML packaging, semantic parity, CSP and output-boundary tests."""

import base64
from contextlib import redirect_stdout
import hashlib
from html.parser import HTMLParser
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch


APP = Path(__file__).absolute().parents[1]
TOOLS = APP / "tools"
sys.path.insert(0, str(TOOLS))
SPEC = importlib.util.spec_from_file_location("atlas_build_html", TOOLS / "build_atlas.py")
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


class TagInventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class AtlasBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((APP / "data/atlas.v0.1.0.json").read_text())
        cls.assets = [(APP / name).read_text() for name in builder.ASSETS]
        cls.outputs = builder.build()
        cls.document = cls.outputs["index.html"].decode()
        cls.report = json.loads(cls.outputs["build-verification.json"])
        cls.parsed = builder.inspect(cls.document)

    def render(self, data=None, assets=None):
        return builder.render(*(assets or self.assets), self.data if data is None else data)

    def test_build_is_deterministic_and_matches_saved_outputs(self):
        self.assertEqual(builder.build(), self.outputs)
        builder.check(self.outputs)
        self.assertEqual(set(self.outputs), set(builder.OUTPUTS))

    def test_every_embedded_field_and_raw_payload_survives(self):
        scripts = [body for tag, body in self.parsed.assets if tag == "script"]
        embedded = json.loads(scripts[0])
        self.assertEqual(embedded, self.data)
        self.assertEqual(embedded["raw"], self.data["raw"])
        self.assertEqual(embedded["neighborhood"]["context"], self.data["neighborhood"]["context"])
        self.assertEqual(embedded["neighborhood"]["empty_sections"], self.data["neighborhood"]["empty_sections"])
        self.assertEqual(len(scripts), 3)

    def test_csp_hashes_match_exact_inline_bytes(self):
        security = self.report["security"]
        for tag in ("script", "style"):
            expected = [
                "'sha256-" + base64.b64encode(hashlib.sha256(body.encode()).digest()).decode() + "'"
                for kind, body in self.parsed.assets if kind == tag
            ]
            self.assertEqual(expected, security["inline_hashes"][tag])
            for digest in expected:
                self.assertIn(digest, self.parsed.csp[0])
        self.assertEqual(self.parsed.csp, [security["content_security_policy"]])
        self.assertNotIn("'unsafe-inline'", self.parsed.csp[0])
        self.assertNotIn("'unsafe-eval'", self.parsed.csp[0])

    def test_csp_disables_network_assets_and_form_submission(self):
        directives = self.parsed.csp[0].split(";")
        for name in ["default-src", "connect-src", "img-src", "font-src", "object-src", "base-uri", "form-action"]:
            self.assertIn(f"{name} 'none'", [directive.strip() for directive in directives])
        for name in ["script-src", "style-src"]:
            selected = next(d.strip() for d in directives if d.strip().startswith(name + " "))
            self.assertNotRegex(selected, r"https?:|https:|data:|\*")

    def test_safe_json_neutralizes_script_closers_and_round_trips(self):
        value = {
            "title": "</ScRiPt><script>alert('x')</script><!--",
            "text": "<img src=x onerror=alert(1)> & > \u2028 \u2029",
            "nested": [None, False, 0, {"unicode": "Australia — λ"}],
        }
        encoded = builder.safe_json(value)
        self.assertEqual(json.loads(encoded), value)
        for literal in ["<", ">", "&", "\u2028", "\u2029"]:
            self.assertNotIn(literal, encoded)
        document, _ = self.render(data=value)
        parsed = builder.inspect(document.decode())
        scripts = [body for tag, body in parsed.assets if tag == "script"]
        self.assertEqual(len(scripts), 3)
        self.assertEqual(json.loads(scripts[0]), value)
        inventory = TagInventory()
        inventory.feed(document.decode())
        self.assertFalse(any(tag == "img" for tag, _ in inventory.tags))

    def test_nonfinite_json_numbers_rejected(self):
        for number in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(number=number), self.assertRaises(ValueError):
                builder.safe_json({"value": number})

    def test_template_contains_no_handlers_styles_or_remote_assets(self):
        inventory = TagInventory()
        inventory.feed(self.assets[0])
        for tag, attrs in inventory.tags:
            self.assertFalse(any(key.startswith("on") for key in attrs))
            self.assertNotIn("style", attrs)
            self.assertNotIn(tag, ["link", "iframe", "object", "embed", "img", "audio", "video"])
            self.assertNotIn("src", attrs)
            if "href" in attrs:
                self.assertTrue(attrs["href"].startswith("#"))
        self.assertNotRegex(self.assets[1], r"(?i)@import\b")
        for target in re.findall(r"(?i)url\s*\(([^)]*)\)", self.assets[1]):
            # SVG marker fragments are local references, not asset requests.
            self.assertRegex(target.strip().strip("'\""), r"^#[A-Za-z][A-Za-z0-9_-]*$")

    def test_ui_has_no_automatic_network_or_storage_apis(self):
        code = self.assets[2] + self.assets[3]
        self.assertNotRegex(
            code,
            r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|WebTransport|sendBeacon|Worker|SharedWorker)\s*\(",
        )
        self.assertNotRegex(code, r"\b(?:localStorage|sessionStorage|indexedDB|serviceWorker)\b")
        self.assertNotRegex(code, r"document\s*\.\s*cookie")
        self.assertNotRegex(code, r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|document\.write)\b")

    def test_render_rejects_automatic_network_and_storage(self):
        for addition in [
            "fetch('https://example.invalid')",
            "new XMLHttpRequest()",
            "new WebSocket('wss://example.invalid')",
            "navigator.sendBeacon('https://example.invalid')",
            "localStorage.getItem('test')",
            "sessionStorage.clear()",
            "indexedDB.open('test')",
        ]:
            with self.subTest(addition=addition):
                assets = list(self.assets)
                assets[3] += "\n" + addition
                with self.assertRaisesRegex(ValueError, "prohibited"):
                    self.render(assets=assets)

    def test_render_rejects_source_closers(self):
        for index, closer in [(1, "</style>"), (2, "</script>"), (3, "</ScRiPt>")]:
            assets = list(self.assets)
            assets[index] += closer
            with self.subTest(closer=closer), self.assertRaisesRegex(ValueError, "Unsafe"):
                self.render(assets=assets)

    def test_render_rejects_template_handlers_and_external_assets(self):
        snippets = [
            '<button onclick="alert(1)">bad</button>',
            '<div style="color:red">bad</div>',
            '<script src="https://example.invalid/x.js"></script>',
            '<link href="https://example.invalid/x.css" rel="stylesheet">',
            '<img src="https://example.invalid/x.png">',
        ]
        for snippet in snippets:
            assets = list(self.assets)
            assets[0] = assets[0].replace("</body>", snippet + "</body>")
            with self.subTest(snippet=snippet), self.assertRaises(ValueError):
                self.render(assets=assets)

    def test_marker_missing_duplicate_and_unknown_rejected(self):
        for template in [
            self.assets[0].replace("@@UI@@", ""),
            self.assets[0] + "@@UI@@",
            self.assets[0] + "@@UNKNOWN@@",
        ]:
            assets = list(self.assets)
            assets[0] = template
            with self.assertRaisesRegex(ValueError, "template marker"):
                self.render(assets=assets)

    def test_duplicate_dom_ids_rejected(self):
        assets = list(self.assets)
        assets[0] = assets[0].replace("</body>", '<div id="app"></div></body>')
        with self.assertRaisesRegex(ValueError, "Duplicate DOM"):
            self.render(assets=assets)

    def test_report_binds_data_assets_builder_and_document(self):
        self.assertEqual(self.report["index_sha256"], hashlib.sha256(self.outputs["index.html"]).hexdigest())
        self.assertEqual(self.report["data_sha256"], hashlib.sha256((APP / "data/atlas.v0.1.0.json").read_bytes()).hexdigest())
        self.assertEqual(self.report["builder_sha256"], hashlib.sha256((TOOLS / "build_atlas.py").read_bytes()).hexdigest())
        for name in builder.ASSETS:
            self.assertEqual(self.report["asset_sha256"][name], hashlib.sha256((APP / name).read_bytes()).hexdigest())
        self.assertTrue(self.report["security"]["payload_parity"])
        for flag in ["deployment", "mcp_activation"]:
            self.assertFalse(self.report[flag])
        for count in ["canonical_writes", "source_changes", "research_admissions"]:
            self.assertEqual(self.report[count], 0)

    def test_default_main_checks_without_calling_write(self):
        with patch.object(sys, "argv", ["build_atlas.py"]), \
                patch.object(builder, "build", return_value=self.outputs), \
                patch.object(builder, "write") as write, \
                patch.object(builder, "check") as check, redirect_stdout(io.StringIO()) as output:
            builder.main()
        write.assert_not_called()
        check.assert_called_once_with(self.outputs)
        self.assertEqual(json.loads(output.getvalue())["mode"], "check")

    def test_real_read_only_check_leaves_output_bytes_and_mtimes_unchanged(self):
        before = {name: ((APP / name).read_bytes(), (APP / name).stat().st_mtime_ns)
                  for name in builder.OUTPUTS}
        builder.check(builder.build())
        after = {name: ((APP / name).read_bytes(), (APP / name).stat().st_mtime_ns)
                 for name in builder.OUTPUTS}
        self.assertEqual(before, after)

    def test_write_rejects_unexpected_target_name(self):
        with tempfile.TemporaryDirectory() as temporary:
            app = Path(temporary).resolve()
            outputs = {**self.outputs, "../outside.txt": b"no"}
            with self.assertRaisesRegex(ValueError, "Unexpected output"):
                builder.write(outputs, app)
            self.assertEqual(list(app.iterdir()), [])

    def test_write_preflights_all_targets_before_replacement(self):
        with tempfile.TemporaryDirectory() as temporary:
            app = Path(temporary).resolve()
            (app / "index.html").write_bytes(b"original index")
            (app / "outside.json").write_bytes(b"untouched")
            (app / "build-verification.json").symlink_to(app / "outside.json")
            with self.assertRaisesRegex(ValueError, "Symlink"):
                builder.write(self.outputs, app)
            self.assertEqual((app / "index.html").read_bytes(), b"original index")
            self.assertEqual((app / "outside.json").read_bytes(), b"untouched")
            self.assertFalse(list(app.glob(".atlas-build-*")))

    def test_write_rejects_directory_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            app = Path(temporary).resolve()
            (app / "index.html").mkdir()
            with self.assertRaisesRegex(ValueError, "not a file"):
                builder.write(self.outputs, app)

    def test_check_detects_drift_without_repairing(self):
        with tempfile.TemporaryDirectory() as temporary:
            app = Path(temporary).resolve()
            for name, content in self.outputs.items():
                (app / name).write_bytes(content)
            index = app / "index.html"
            index.write_bytes(index.read_bytes() + b"drift")
            before = index.read_bytes()
            with self.assertRaisesRegex(ValueError, "drift"):
                builder.check(self.outputs, app)
            self.assertEqual(index.read_bytes(), before)

    def test_checked_rejects_symlink_ancestor(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "real").mkdir()
            (root / "linked").symlink_to(root / "real", target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                builder.checked(root / "linked" / "index.html")


if __name__ == "__main__":
    unittest.main()
