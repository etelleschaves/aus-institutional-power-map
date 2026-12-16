"""Offline regressions for bounded Waterloo capture. Only temporary fixtures mutate."""
from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import urllib.request

import capture_sources as capture


class CaptureSafetyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="waterloo-capture-test-", dir="/private/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run = self.root / "run"
        self.review = self.root / "review"
        self.private = self.root / "restricted"
        self.run.mkdir()
        self.review.mkdir()
        for name, value in (("RUN", self.run), ("REVIEW", self.review), ("PRIVATE", self.private)):
            self.enterContext(patch.object(capture, name, value))
        # Fail immediately if any regression accidentally reaches an actual network.
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Network disabled in tests")))
        self.enterContext(patch.object(capture.urllib.request, "build_opener", side_effect=AssertionError("Network disabled in tests")))

    @staticmethod
    def write_json(path, value):
        path.write_bytes(capture.encoded(value))

    def approval_fixture(self, decisions=None):
        scope = {"primary_source_ids": ["W01"], "context_reference_ids": ["X13"]}
        inventory = {"records": [{"id": "W01"}, {"id": "X13"}]}
        files = []
        for name, value in (("waterloo-scope.proposed.json", scope), ("source-inventory.proposed.json", inventory)):
            self.write_json(self.review / name, value)
            files.append({"path": name, "sha256": capture.digest((self.review / name).read_bytes())})
        self.write_json(self.review / "packet-lock.json", {"files": files})
        approval = {
            "scope_review_packet_sha256": capture.digest((self.review / "packet-lock.json").read_bytes()),
            "decisions": decisions if decisions is not None else {f"D{i}": "approved" for i in range(1, 9)},
        }
        self.write_json(self.run / "approval-receipt.json", approval)
        return approval

    def test_exact_d1_d8_approval_accepts_ordered_source_population(self):
        self.approval_fixture()
        self.assertEqual(capture.check_approval(), [{"id": "W01"}, {"id": "X13"}])

    def test_missing_extra_or_unapproved_decision_is_rejected(self):
        approved = {f"D{i}": "approved" for i in range(1, 9)}
        examples = [
            {k: v for k, v in approved.items() if k != "D8"},
            approved | {"D9": "approved"},
            approved | {"D8": "pending"},
            {},
        ]
        for decisions in examples:
            with self.subTest(decisions=decisions):
                self.approval_fixture(decisions)
                with self.assertRaisesRegex(ValueError, "Approval missing"):
                    capture.check_approval()

    def test_scope_packet_hash_drift_is_rejected(self):
        approval = self.approval_fixture()
        approval["scope_review_packet_sha256"] = "0" * 64
        self.write_json(self.run / "approval-receipt.json", approval)
        with self.assertRaisesRegex(ValueError, "Scope lock drift"):
            capture.check_approval()

    def test_approved_source_inventory_drift_is_rejected(self):
        self.approval_fixture()
        self.write_json(self.review / "source-inventory.proposed.json", {"records": []})
        with self.assertRaisesRegex(ValueError, "Approved input drift"):
            capture.check_approval()

    def test_all_redirect_statuses_refuse_before_followup_request(self):
        handler = capture.NoRedirect()
        request = urllib.request.Request("https://approved.example/source")
        for status in (301, 302, 303, 307, 308):
            with self.subTest(status=status):
                with self.assertRaisesRegex(ValueError, "before contact"):
                    handler.redirect_request(request, None, status, "redirect", {}, "https://unapproved.example/source")

    def fake_response(self, data=b"Waterloo", url="https://approved.example/source"):
        response = MagicMock()
        response.__enter__.return_value = response
        response.url = url
        response.status = 200
        response.headers = {"Content-Type": "text/html"}
        response.read.return_value = data
        return response

    def test_fetch_installs_no_redirect_handler_and_uses_exact_url(self):
        response = self.fake_response()
        opener = MagicMock()
        opener.open.return_value = response
        with patch.object(capture.urllib.request, "build_opener", return_value=opener) as factory:
            self.assertEqual(capture.fetch({"url": response.url})[0], b"Waterloo")
        self.assertIsInstance(factory.call_args.args[0], capture.NoRedirect)
        self.assertEqual(opener.open.call_args.args[0].full_url, response.url)
        self.assertEqual(response.read.call_args.args, (capture.MAX_BYTES + 1,))

    def test_fetch_rejects_oversized_response(self):
        opener = MagicMock()
        opener.open.return_value = self.fake_response(data=b"x" * 9)
        with patch.object(capture, "MAX_BYTES", 8), patch.object(capture.urllib.request, "build_opener", return_value=opener):
            with self.assertRaisesRegex(ValueError, "bounded download size"):
                capture.fetch({"url": "https://approved.example/source"})

    def test_fetch_rejects_mismatching_response_url(self):
        opener = MagicMock()
        response = self.fake_response(url="https://unapproved.example/source")
        opener.open.return_value = response
        with patch.object(capture.urllib.request, "build_opener", return_value=opener):
            with self.assertRaisesRegex(ValueError, "Redirect requires review"):
                capture.fetch({"url": "https://approved.example/source"})
        response.read.assert_not_called()

    def test_source_family_holds_do_not_fetch(self):
        held = {"X02", "X03", "X04", "X05", "X11", "W65", "X01", "X07", "X08", "X09", "X10"}
        with patch.object(capture, "fetch") as fetch:
            for source_id in held:
                result = capture.inspect({"id": source_id, "url": "https://example.invalid/held"})
                self.assertFalse(result["bytes_retained"])
                self.assertIn(result["status"], {"pending_access_method_review", "pending_rights_review"})
        fetch.assert_not_called()

    def test_private_files_and_directories_have_restrictive_modes(self):
        target = self.private / "raw" / "test" / "source.pdf"
        capture.write_new(target, b"source", private=True)
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
        for directory in (self.private, self.private / "raw", target.parent):
            self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)

    def test_private_directory_outside_root_or_parent_traversal_rejected(self):
        for target in (self.root / "outside", self.private / ".." / "outside"):
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    capture.private_dirs(target)

    def test_private_root_symlink_rejected(self):
        destination = self.root / "outside"
        destination.mkdir()
        self.private.symlink_to(destination, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symlink evidence root"):
            capture.private_dirs(self.private / "raw")
        self.assertFalse((destination / "raw").exists())

    def test_internal_and_external_directory_symlinks_rejected(self):
        capture.private_dirs(self.private)
        internal = self.private / "real"
        external = self.root / "outside"
        internal.mkdir()
        external.mkdir()
        for label, destination in (("internal", internal), ("external", external)):
            alias = self.private / label
            alias.symlink_to(destination, target_is_directory=True)
            with self.subTest(label=label):
                with self.assertRaisesRegex(ValueError, "Symlink evidence directory"):
                    capture.write_new(alias / "source.pdf", b"source", private=True)
                self.assertFalse((destination / "source.pdf").exists())

    def test_source_file_symlink_and_dangling_symlink_rejected(self):
        capture.private_dirs(self.private)
        real = self.root / "real.pdf"
        real.write_bytes(b"source")
        for label, destination in (("source.pdf", real), ("dangling.pdf", self.root / "absent")):
            target = self.private / label
            target.symlink_to(destination)
            with self.subTest(label=label):
                with self.assertRaisesRegex(ValueError, "Symlink file"):
                    capture.write_new(target, b"source", private=True)

    def test_nonregular_existing_targets_rejected_without_reading(self):
        capture.private_dirs(self.private)
        directory = self.private / "directory.pdf"
        directory.mkdir()
        fifo = self.private / "pipe.pdf"
        os.mkfifo(fifo, 0o600)
        for target in (directory, fifo):
            with self.subTest(target=target):
                with self.assertRaisesRegex(ValueError, "Nonregular file"):
                    capture.write_new(target, b"source", private=True)

    def test_existing_private_mode_must_be_exactly_0600(self):
        target = self.private / "source.pdf"
        capture.write_new(target, b"source", private=True)
        for mode in (0o644, 0o640, 0o400):
            target.chmod(mode)
            with self.subTest(mode=oct(mode)):
                with self.assertRaisesRegex(ValueError, "not 0600"):
                    capture.write_new(target, b"source", private=True)
        target.chmod(0o600)

    def test_existing_same_bytes_are_idempotent_and_other_bytes_rejected(self):
        target = self.private / "source.pdf"
        capture.write_new(target, b"source", private=True)
        before = target.stat().st_mtime_ns
        capture.write_new(target, b"source", private=True)
        self.assertEqual(target.stat().st_mtime_ns, before)
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
            capture.write_new(target, b"different", private=True)
        self.assertEqual(target.read_bytes(), b"source")

    def capture_fixture(self, source_ids=("W12",), data=b"synthetic fixture, not evidence"):
        items = [{"id": i, "url": f"https://approved.example/{i}.pdf", "format": "pdf", "access": {"content_length": len(data)}} for i in source_ids]
        policies = {i: {"disposition": "archive_restricted_original", "basis": "synthetic test only"} for i in source_ids}
        preflight = {i: {"sha256": capture.digest(data), "byte_length": len(data), "content_type": "application/pdf", "pages": 1, "drift": []} for i in source_ids}
        return items, policies, preflight, data

    def run_capture(self, fixture, response_data=None):
        items, policies, preflight, data = fixture
        with patch.object(capture, "fetch", return_value=(data if response_data is None else response_data, {"Content-Type": "application/pdf"}, 200)) as fetch, redirect_stdout(io.StringIO()):
            result = capture.capture(items, policies, preflight)
        return result, fetch

    def test_identical_sources_share_snapshot_without_losing_url_aliases(self):
        result, fetch = self.run_capture(self.capture_fixture(("W12", "W115")))
        records = result["records"]
        self.assertEqual([r["status"] for r in records], ["archived_restricted"] * 2)
        self.assertEqual(records[0]["snapshot_id"], records[1]["snapshot_id"])
        self.assertEqual(records[0]["storage_path"], records[1]["storage_path"])
        self.assertEqual(len(list((self.private / "manifests").glob("*.json"))), 1)
        self.assertEqual(len(list((self.private / "raw").rglob("*.pdf"))), 1)
        self.assertEqual([r["inventory_id"] for r in records], ["W12", "W115"])
        self.assertNotEqual(records[0]["url"], records[1]["url"])
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(result["canonical_writes"], 0)

    def test_held_policy_never_fetches_or_creates_private_root(self):
        fixture = self.capture_fixture()
        fixture[1]["W12"]["disposition"] = "pending_rights_review"
        result, fetch = self.run_capture(fixture)
        fetch.assert_not_called()
        self.assertEqual(result["records"][0]["status"], "pending_rights_review")
        self.assertFalse(self.private.exists())

    def test_prior_drift_and_header_length_mismatch_hold_before_fetch(self):
        for kind in ("drift", "header_length"):
            fixture = self.capture_fixture()
            if kind == "drift":
                fixture[2]["W12"]["drift"] = ["page_count"]
            else:
                fixture[0][0]["access"]["content_length"] += 1
            with self.subTest(kind=kind):
                result, fetch = self.run_capture(fixture)
                fetch.assert_not_called()
                self.assertEqual(result["records"][0]["status"], "capture_hold")
                self.assertFalse(self.private.exists())

    def test_new_content_drift_holds_without_retaining_source(self):
        result, _ = self.run_capture(self.capture_fixture(), response_data=b"changed source")
        self.assertEqual(result["records"][0]["status"], "capture_hold")
        self.assertIn("content drift", result["records"][0]["error"])
        self.assertFalse(self.private.exists())

    def test_existing_manifest_bad_mode_is_held(self):
        fixture = self.capture_fixture()
        first, _ = self.run_capture(fixture)
        manifest = self.private / first["records"][0]["source_manifest"]
        manifest.chmod(0o644)
        result, _ = self.run_capture(fixture)
        self.assertEqual(result["records"][0]["status"], "capture_hold")
        self.assertIn("regular 0600", result["records"][0]["error"])

    def test_existing_manifest_file_symlink_is_held(self):
        fixture = self.capture_fixture()
        first, _ = self.run_capture(fixture)
        manifest = self.private / first["records"][0]["source_manifest"]
        moved = self.root / "outside-manifest.json"
        manifest.rename(moved)
        manifest.symlink_to(moved)
        result, _ = self.run_capture(fixture)
        self.assertEqual(result["records"][0]["status"], "capture_hold")
        self.assertIn("Symlink manifest", result["records"][0]["error"])

    def test_existing_manifest_parent_symlink_is_held(self):
        fixture = self.capture_fixture()
        self.run_capture(fixture)
        original = self.private / "manifests"
        moved = self.root / "outside-manifests"
        original.rename(moved)
        original.symlink_to(moved, target_is_directory=True)
        result, _ = self.run_capture(fixture)
        self.assertEqual(result["records"][0]["status"], "capture_hold")
        self.assertIn("Symlink evidence directory", result["records"][0]["error"])


if __name__ == "__main__":
    unittest.main()
