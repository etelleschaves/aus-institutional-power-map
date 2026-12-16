"""Record regression tests and seal the ACCC-only local release; preserve prior work."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SYSTEM = ROOT / "power-map/system"
APP = ROOT / "power-map/apps/accc-institutional-profile"
NODE = Path(os.environ.get("NODE_BIN", "node"))
LOCK = HERE / "accc-profile-release-lock.json"
sys.path.insert(0, str(SYSTEM / "src"))
from power_map.accc_institutional_profile import load_basis, build_model, encode, require


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def tests():
    require(not (HERE / "test-verification.json").exists(), "Tests already recorded")
    start = datetime.now(timezone.utc).isoformat()
    python_command = [str(SYSTEM / ".venv/bin/python"), "-m", "unittest", "discover", "-s", "tests"]
    result = subprocess.run(python_command, cwd=SYSTEM, env={**os.environ, "POWER_MAP_TEST_DATABASE_URL": "postgresql:///maw_aus_phase1_verify"}, capture_output=True, text=True)
    output = result.stdout + result.stderr
    once(HERE / "python-tests.txt", output.encode()); print(output, flush=True)
    require(result.returncode == 0 and "Ran 244 tests" in output and "\nOK\n" in output and "skipped=" not in output, "Full regression failed")
    javascript_command = [str(NODE), "--test", str(APP / "tests/core.test.cjs"), str(ROOT / "power-map/apps/institutional-profile/tests/core.test.cjs"),
        str(ROOT / "power-map/apps/appointments-browser/tests/core.test.cjs"), str(ROOT / "power-map/apps/appointments-browser/tests/overlap.test.cjs")]
    result = subprocess.run(javascript_command, cwd=ROOT, capture_output=True, text=True)
    output = result.stdout + result.stderr
    once(HERE / "javascript-tests.txt", output.encode()); print(output, flush=True)
    require(result.returncode == 0 and "tests 24" in output and "pass 24" in output and "skipped 0" in output, "JS regression failed")
    once(HERE / "test-verification.json", encode({"status": "pass", "started_at": start, "completed_at": datetime.now(timezone.utc).isoformat(),
        "python_tests": 244, "python_skips": 0, "new_profile_python_tests": 16, "javascript_tests": 24, "new_profile_javascript_tests": 6,
        "python_command": python_command, "javascript_command": javascript_command, "test_database": "maw_aus_phase1_verify", "canonical_database_connected": False}))


def protected_check():
    baseline = load(ROOT / "power-map/06-phase3/cross-domain-audit.2026-10-03/before/protected-fingerprints.json")
    for relative, expected in baseline.items():
        require(digest(ROOT / relative) == expected, "Protected file changed: " + relative)
    return len(baseline)


def seal():
    require(not LOCK.exists(), "Already sealed")
    model = build_model(*load_basis())
    require(encode(model) == (APP / "data/accc-profile.v0.1.0.json").read_bytes(), "Model drift")
    subprocess.run([str(SYSTEM / ".venv/bin/python"), "-m", "power_map.accc_institutional_profile", "--check"], cwd=ROOT,
                   env={**os.environ, "PYTHONPATH": str(SYSTEM / "src")}, check=True)
    tests = load(HERE / "test-verification.json"); browser = load(HERE / "browser/browser-acceptance.json")
    require(tests["status"] == browser["status"] == "pass" and not browser["errors"] and not browser["requests"], "Acceptance failed")
    require((HERE / "P_acceptance_review.md").exists() and (HERE / "Reusable_template_assessment.md").exists(), "Missing review or comparison assessment")
    unchanged = protected_check()
    build = load(APP / "build-verification.json")
    paths = {ROOT / item["path"] for item in build["implementation"]}
    paths.update(APP / item["path"] for item in build["artifacts"])
    paths.update(APP / r for r in ("README.md", "build-verification.json", "tests/core.test.cjs", "tests/browser.cjs"))
    paths.update(ROOT / r for r in ("power-map/system/tests/test_accc_institutional_profile.py", "power-map/Phase_3_index.md", "Australian_institutional_power_map_implementation_plan.md"))
    fingerprints = []
    for path in sorted(paths):
        archive = HERE / "reviewed-release" / path.relative_to(ROOT)
        once(archive, path.read_bytes())
        fingerprints.append({"path": str(path.relative_to(ROOT)), "sha256": digest(path), "archive": str(archive.relative_to(ROOT))})
    once(HERE / "release-verification.json", encode({"status": "accepted_local_only", "completed_at": datetime.now(timezone.utc).isoformat(),
        "counts": build["counts"], "protected_files_unchanged": unchanged, "browser_scenario_groups": len(browser["checks"]),
        "evidence_cards_checked": browser["evidence_cards_checked"], "unique_inspected_record_note_targets": browser["unique_inspected_record_note_targets"],
        "reviewer_codename": "P", "actual_actor": "assistant", "independent_human_signoff": False, "blocking_findings": 0,
        "canonical_database_connected": False, "canonical_writes": 0, "holds_released": 0, "deployment_performed": False,
        "working_file_fingerprints": fingerprints}))
    files = sorted(p for p in HERE.rglob("*") if p.is_file() and p != LOCK and "__pycache__" not in p.parts)
    once(LOCK, encode({"status": "sealed_approved_local_ACCC_profile", "files": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in files],
        "note": "Exact working app and implementation copies are archived; later authorized work must preserve this packet."}))
    print(json.dumps({"status": "sealed", "files": len(files), "protected_files_unchanged": unchanged}))


def check():
    lock = load(LOCK)
    for item in lock["files"]:
        require(digest(ROOT / item["path"]) == item["sha256"], "Release packet drift")
    release = load(HERE / "release-verification.json")
    current = all(digest(ROOT / item["path"]) == item["sha256"] for item in release["working_file_fingerprints"])
    load_basis()  # Verify all prior APRA working implementation and immutable packet hashes.
    print(json.dumps({"status": "verified", "locked_files": len(lock["files"]), "current_working_files_match": current, "protected_files_unchanged": protected_check()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("tests", "seal", "check"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.tests: tests()
    elif args.seal: seal()
    else: check()
