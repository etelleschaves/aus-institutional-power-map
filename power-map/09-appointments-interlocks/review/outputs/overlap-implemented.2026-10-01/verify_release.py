"""Record tests and seal/verify this approved local release without canonical access.

--run-tests uses only the existing isolated verification database. --seal and
--check are filesystem-only. Every output is write-once; later work is a successor.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
PACKET = Path(__file__).resolve().parent
APP = ROOT / "power-map/apps/appointments-browser"
SYSTEM = ROOT / "power-map/system"
NODE = Path(os.environ.get("NODE_BIN", "node"))
LOCK = PACKET / "overlap-release-lock.json"
sys.path.insert(0, str(SYSTEM / "src"))
from power_map.appointments_browser import load_inputs
from power_map.appointments_overlap import verify_approval


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def write_once(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)


def run_tests():
    assert not (PACKET / "test-verification.json").exists(), "Tests already recorded; preserve this run"
    assert not (PACKET / "python-tests.txt").exists(), "Choose a successor packet for a new run"
    started = datetime.now(timezone.utc).isoformat()
    command = [str(SYSTEM / ".venv/bin/python"), "-m", "unittest", "discover", "-s", "tests"]
    env = {**os.environ, "POWER_MAP_TEST_DATABASE_URL": "postgresql:///maw_aus_phase1_verify"}
    python = subprocess.run(command, cwd=SYSTEM, env=env, capture_output=True, text=True)
    output = python.stdout + python.stderr
    write_once(PACKET / "python-tests.txt", output.encode())
    print(output, flush=True)
    assert python.returncode == 0 and re.search(r"Ran 216 tests in ([0-9.]+)s", output) and "\nOK\n" in output and "skipped=" not in output
    js_command = [str(NODE), "--test", str(APP / "tests/core.test.cjs"), str(APP / "tests/overlap.test.cjs")]
    javascript = subprocess.run(js_command, cwd=ROOT, capture_output=True, text=True)
    js_output = javascript.stdout + javascript.stderr
    write_once(PACKET / "javascript-tests.txt", js_output.encode())
    print(js_output, flush=True)
    assert javascript.returncode == 0 and "tests 13" in js_output and "pass 13" in js_output and "skipped 0" in js_output
    report = {"status": "pass", "started_at": started, "completed_at": datetime.now(timezone.utc).isoformat(),
        "python": {"tests": 216, "skips": 0, "postgresql_enabled": True, "database": "maw_aus_phase1_verify",
                   "command": command, "cwd": str(SYSTEM), "output": "python-tests.txt"},
        "javascript": {"tests": 13, "skips": 0, "production_parity_cases": 19, "synthetic_parity_cases": 6,
                       "command": js_command, "output": "javascript-tests.txt"},
        "canonical_database_connected": False, "canonical_writes": 0, "deployment_performed": False}
    write_once(PACKET / "test-verification.json", encoded(report))


def verify_basis():
    _, _, frozen = load_inputs()
    assert len(frozen) == 95
    verify_approval()  # Also rechecks all 26 files in the prior P packet.
    assert digest(APP / "data/appointments.v0.1.0.json") == "2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38"
    generated = load(ROOT / "power-map/06-phase3/local-refresh.2026-10-01/refresh-verification.final.json")["generated_file_hashes"]
    for relative, expected in generated.items():
        assert digest(ROOT / "power-map/07-obsidian/generated" / relative) == expected, relative
    assert len(generated) == 3194
    assert digest(ROOT / "power-map/07-obsidian/research-notes/README.md") == "e33009656499cff834839aa251183fd4798e29121ee4dceda9bb347e4940bc1d"
    audit = load(PACKET / "frozen-data-audit.2026-10-03/data-acceptance.json")
    assert audit["status"] == "pass"
    for source in audit["sources"]:
        if source["archived_location"]:
            assert digest(ROOT / source["archived_location"]) == source["content_hash"].removeprefix("sha256:")
    return {"frozen_input_files": 95, "prior_review_files": 26, "generated_notes_and_manifest": 3194,
            "archived_sources": 7, "reference_only_sources": 17, "protected_research_note_unchanged": True}


def seal():
    assert not LOCK.exists(), "Release already sealed; use --check"
    basis = verify_basis()
    env = {**os.environ, "PYTHONPATH": str(SYSTEM / "src")}
    subprocess.run([str(SYSTEM / ".venv/bin/python"), "-m", "power_map.appointments_browser", "--check"], cwd=ROOT, env=env, check=True)
    tests = load(PACKET / "test-verification.json")
    browser = load(PACKET / "overlap-browser.2026-10-03/overlap-browser-acceptance.json")
    baseline = load(PACKET / "baseline-browser.2026-10-03/browser-verification.json")
    rows = load(PACKET / "record-browser-regression/browser-acceptance.json")
    assert tests["status"] == browser["status"] == baseline["status"] == rows["status"] == "pass"
    assert len(browser["checks"]) == len(baseline["checks"]) == 7 and rows["counts"]["row_checks"] == 42
    assert len(rows["scenarios"]) == 8 and rows["counts"]["term_boundary_checks"] == 144
    for relative, expected in rows["input_hashes"].items():
        assert digest(APP / relative) == expected, "Application changed since expanded browser regression"
    assert not browser["javascript_errors"] and not browser["http_requests"] and not baseline["errors"] and not baseline["requests"]
    assert (PACKET / "P_overlap_acceptance_review.md").is_file()
    build = load(APP / "build-verification.json")
    paths = {ROOT / item["path"] for item in build["implementation"]}
    paths.update(APP / item["path"] for item in build["artifacts"])
    paths.update(APP / relative for relative in ["build-verification.json", "README.md", "tests/core.test.cjs", "tests/overlap.test.cjs",
        "tests/browser.cjs", "tests/overlap-browser.cjs", "tests/reference_overlap.py"])
    paths.update(ROOT / relative for relative in ["power-map/system/tests/test_appointments_browser.py", "power-map/system/tests/test_appointments_overlap.py",
        "power-map/Phase_3_index.md", "power-map/07-obsidian/README.md", "power-map/09-appointments-interlocks/STATUS.overlap.2026-10-03.md"])
    originals = []
    for path in sorted(paths):
        relative = path.relative_to(ROOT)
        archive = PACKET / "reviewed-release" / relative
        write_once(archive, path.read_bytes())
        originals.append({"path": str(relative), "sha256": digest(path), "archive": str(archive.relative_to(ROOT))})
    release = {"version": "0.2.0", "status": "accepted_local_only", "completed_at": datetime.now(timezone.utc).isoformat(),
        "reviewer_codename": "P", "actual_actor": "assistant", "independent_human_signoff": False,
        "authorization": "power-map/06-phase3/appointments-overlap-approval.2026-10-01.json",
        "decisions_implemented": [f"D{i}" for i in range(1, 9)], "blocking_findings": 0,
        "P-01": "closed_conditional_sentinel_warning", "basis_verification": basis,
        "counts": build["counts"], "overlap_snapshot_counts": build["overlap_snapshot_counts"],
        "browser_checks": {"analytical_groups": 7, "baseline_groups": 7, "expanded_groups": 8, **rows["counts"]},
        "test_record": "test-verification.json", "accepted_screenshots": "overlap-browser.2026-10-03/",
        "source_content_substantively_rereviewed": False, "live_source_availability_rechecked": False,
        "canonical_database_connected": False, "canonical_writes": 0, "holds_released": 0, "deployment_performed": False,
        "working_file_fingerprints": originals}
    write_once(PACKET / "release-verification.json", encoded(release))
    files = sorted(p for p in PACKET.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p != LOCK)
    lock = {"version": "0.1.0", "status": "sealed_approved_local_release", "sealed_at": release["completed_at"],
        "note": "Working files are archived under reviewed-release. Future successors do not rewrite this packet. Original resized screenshots are diagnostic history, not final accepted captures.",
        "files": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in files]}
    write_once(LOCK, encoded(lock))
    print(json.dumps({"status": "sealed", "locked_files": len(files), "archived_working_files": len(originals)}))


def check():
    lock = load(LOCK)
    for item in lock["files"]:
        path = (ROOT / item["path"]).resolve()
        assert path.is_relative_to(ROOT) and digest(path) == item["sha256"], item["path"]
    release = load(PACKET / "release-verification.json")
    current = all(digest(ROOT / item["path"]) == item["sha256"] for item in release["working_file_fingerprints"])
    print(json.dumps({"status": "release_packet_verified", "locked_files": len(lock["files"]), "current_working_files_match": current, "basis": verify_basis()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run-tests", action="store_true")
    mode.add_argument("--seal", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.run_tests:
        run_tests()
    elif args.seal:
        seal()
    else:
        check()
