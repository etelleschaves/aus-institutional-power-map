#!/usr/bin/env python3
"""Offline tests; all generated fixtures live in temporary directories."""
import contextlib
from email.message import Message
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import capture_baselines as cap
import validate_activation as validator

ENTRIES, OLD, PARSER = cap.approved_inputs()
POLICIES = cap.read(cap.RUN / "archive-decisions.json")
INVENTORY = cap.read(cap.DOMAIN / "scope-review.2026-10-03/source-inventory.proposed.json")
HTML = b"<title>Waterloo South</title><main>Historical context</main><script>never execute</script>"


class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="waterloo-activation-test-")
        self.root = Path(self.temp.name)
        self.run = self.root / "run"
        self.run.mkdir()
        (self.run / "archive-decisions.json").write_text(json.dumps(POLICIES))
        self.patches = [patch.object(cap, "RUN", self.run), patch.object(OLD, "PRIVATE", self.root / "private"), patch.object(cap, "approved_inputs", return_value=(ENTRIES, OLD, PARSER))]
        for p in self.patches:
            p.start()
        self.addCleanup(self.temp.cleanup)
        for p in self.patches:
            self.addCleanup(p.stop)

    def capture(self):
        with patch.object(cap, "fetch_once", return_value=(HTML, "text/html")) as fetch, contextlib.redirect_stdout(io.StringIO()):
            cap.capture("X12")
        return fetch, cap.read(self.run / "capture-x12.json")

    def test_single_fetch_exact_retained_buffer(self):
        fetch, receipt = self.capture()
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual((OLD.PRIVATE / receipt["storage_path"]).read_bytes(), HTML)
        self.assertEqual(receipt["sha256"], cap.sha(HTML))
        self.assertEqual(receipt["status"], "retained_restricted_pending_content_review")
        self.assertEqual(receipt["metadata_from_same_buffer"]["normalized_text_sha256"], PARSER.parse_html(HTML, ENTRIES["X12"]["url"])["normalized_text_sha256"])

    def test_repeat_capture_refuses_before_network(self):
        self.capture()
        with patch.object(cap, "fetch_once", side_effect=AssertionError("network")), self.assertRaisesRegex(ValueError, "Existing capture receipt"):
            cap.capture("X12")

    def test_sealed_run_refuses_before_network(self):
        (self.run / "packet-lock.json").write_text("{}")
        with patch.object(cap, "fetch_once", side_effect=AssertionError("network")), self.assertRaisesRegex(ValueError, "Sealed"):
            cap.capture("X12")

    def test_dangling_seal_refuses(self):
        (self.run / "packet-lock.json").symlink_to(self.root / "absent")
        with self.assertRaisesRegex(ValueError, "Sealed"):
            cap.capture("X12")

    def test_outside_targets_and_held_pdfs_rejected(self):
        for target in ("X02", "W65", "other", "W75", "X01"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                cap.validate_policy(target, POLICIES)

    def test_duplicate_policy_rejected(self):
        with self.assertRaises(ValueError):
            cap.validate_policy("X12", {"records": POLICIES["records"] * 2})

    def test_pdf_changed_hash_rejected_before_parse(self):
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            cap.inspect_bytes(ENTRIES["W75"], b"not-reviewed", {"expected_sha256": "0" * 64}, PARSER)

    def test_private_permissions_and_immutability(self):
        _, receipt = self.capture()
        path = validator.private_file(OLD.PRIVATE, receipt["storage_path"])
        OLD.write_new(path, HTML, private=True)
        with self.assertRaisesRegex(ValueError, "overwrite"):
            OLD.write_new(path, b"changed", private=True)

    def test_private_escape_and_symlinks_rejected(self):
        with self.assertRaises(ValueError):
            OLD.write_new(self.root / "outside", b"x", private=True)
        OLD.private_dirs(OLD.PRIVATE)
        (OLD.PRIVATE / "linked").symlink_to(self.run)
        with self.assertRaises(ValueError):
            OLD.write_new(OLD.PRIVATE / "linked" / "x", b"x", private=True)

    def test_manifest_symlink_rejected(self):
        manifest = OLD.PRIVATE / "manifests" / ("snap-" + cap.sha(HTML)[:32] + ".json")
        OLD.private_dirs(manifest.parent)
        manifest.symlink_to(self.root / "absent")
        with patch.object(cap, "fetch_once", return_value=(HTML, "text/html")), self.assertRaisesRegex(ValueError, "Symlink manifest"):
            cap.capture("X12")

    def test_portal_mixed_host_inventory_exact_set(self):
        links = [{"url": r["url"], "label": r["id"]} for r in INVENTORY["records"] if r["id"].startswith("W")]
        self.assertEqual(len(links), 119)
        self.assertEqual(sum("apps.planningportal" in r["url"] for r in links), 1)
        sample = PARSER.parse_html(HTML, ENTRIES["X14"]["url"]) | {"_links": links}
        parser = SimpleNamespace(parse_html=lambda *args: sample)
        result = cap.inspect_bytes(ENTRIES["X14"], HTML, {}, parser)
        self.assertEqual(result["document_reconciliation"]["matched_inventory_urls"], 119)
        for bad in (links[:-1], links + [{"url": "https://example.invalid/new.pdf", "label": "new"}]):
            with self.subTest(length=len(bad)), self.assertRaisesRegex(ValueError, "population changed"):
                cap.inspect_bytes(ENTRIES["X14"], HTML, {}, SimpleNamespace(parse_html=lambda *args: sample | {"_links": bad}))

    def test_literal_plus_and_scripts_not_executed(self):
        parsed = PARSER.parse_html(b'<title>Waterloo</title><a href="/one+two.pdf">link</a><script>raise error</script>', "https://example.invalid/")
        self.assertEqual(parsed["_links"][0]["url"], "https://example.invalid/one+two.pdf")
        self.assertEqual(parsed["normalized_text_characters"], len("Waterloo link"))

    def test_lock_drift_rejected(self):
        file = self.run / "input"
        file.write_bytes(b"one")
        lock = self.run / "packet-lock.json"
        lock.write_text(json.dumps({"files": [{"path": "input", "sha256": cap.sha(b"one")}]}))
        expected = cap.sha(lock.read_bytes())
        self.assertEqual(cap.verify_lock(self.run, expected), 1)
        file.write_bytes(b"two")
        with self.assertRaisesRegex(ValueError, "Sealed file changed"):
            cap.verify_lock(self.run, expected)
        with self.assertRaisesRegex(ValueError, "Lock changed"):
            cap.verify_lock(self.run, "0" * 64)

    def test_fetch_bounds_type_status_and_redirect(self):
        class Response:
            url = ENTRIES["X12"]["url"]
            status = 200
            headers = Message()
            headers["Content-Type"] = "text/html"
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size): return b"abcd"[:size]
        response = Response()
        opener = SimpleNamespace(open=lambda *args, **kwargs: response)
        with patch.object(cap, "build_opener", return_value=opener), patch.object(cap, "LIMIT", 3), self.assertRaisesRegex(ValueError, "limit"):
            cap.fetch_once(ENTRIES["X12"], OLD)
        for status, url, media in ((500, response.url, "text/html"), (200, "https://example.invalid/redirect", "text/html"), (200, response.url, "application/pdf")):
            response.status, response.url = status, url
            response.headers.replace_header("Content-Type", media)
            with self.subTest(status=status, url=url, media=media), patch.object(cap, "build_opener", return_value=opener), self.assertRaises(ValueError):
                cap.fetch_once(ENTRIES["X12"], OLD)
        with self.assertRaisesRegex(ValueError, "Redirect"):
            OLD.NoRedirect().redirect_request(None, None, 302, "redirect", {}, "https://example.invalid/")


if __name__ == "__main__":
    unittest.main(verbosity=2)
