"""Preserve roadmap before/after and seal the local audit; no database access."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from audit_links import HERE, ROOT, PATHS, audit, encoded, load_basis, require

DOCS = ["Australian_institutional_power_map_implementation_plan.md", "power-map/Phase_3_index.md"]
LOCK = HERE / "audit-checkpoint-lock.json"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)


def protected_fingerprints():
    paths = set(PATHS.values())
    for relative in ["power-map/09-appointments-interlocks/review/outputs/overlap-implemented.2026-10-01/overlap-release-lock.json",
                     "power-map/06-phase3/local-refresh.2026-10-01/local-refresh-lock.json"]:
        lock_path = ROOT / relative
        paths.add(lock_path)
        for item in json.loads(lock_path.read_bytes())["files"]:
            path = ROOT / item["path"]
            require(digest(path) == item["sha256"], "Prior lock drift")
            paths.add(path)
    for folder in ["power-map/apps/appointments-browser", "power-map/07-obsidian/generated", "power-map/07-obsidian/research-notes"]:
        paths.update(p for p in (ROOT / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}


def capture():
    require(not (HERE / "before").exists(), "Baseline already captured")
    for relative in DOCS:
        once(HERE / "before" / relative, (ROOT / relative).read_bytes())
    once(HERE / "before/protected-fingerprints.json", encoded(protected_fingerprints()))


def verify_protected():
    baseline = json.loads((HERE / "before/protected-fingerprints.json").read_bytes())
    for relative, expected in baseline.items():
        require(digest(ROOT / relative) == expected, "Protected artifact changed: " + relative)
    return len(baseline)


def test_and_seal():
    require(not LOCK.exists(), "Already sealed; use --check")
    expected = encoded(audit(load_basis()))
    require((HERE / "cross-domain-audit.json").read_bytes() == expected, "Audit not reproducible")
    tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(HERE), "-p", "test_audit_links.py", "-v"], capture_output=True, text=True)
    output = tests.stdout + tests.stderr
    print(output)
    require(tests.returncode == 0 and "Ran 10 tests" in output and "\nOK\n" in output, "Audit tests failed")
    protected = verify_protected()
    for relative in DOCS + ["power-map/Project_checkpoint.2026-10-03.md"]:
        once(HERE / "after" / relative, (ROOT / relative).read_bytes())
    once(HERE / "audit-tests.txt", output.encode())
    once(HERE / "verification.json", encoded({"status": "pass", "checked_at": datetime.now(timezone.utc).isoformat(), "audit_tests": 10,
        "audit_reproducible": True, "protected_files_unchanged": protected,
        "previous_application_suite": {"python_tests": 216, "javascript_tests": 13, "rerun_for_this_documentation_and_audit_task": False},
        "canonical_database_connected": False, "canonical_writes": 0, "new_identity_decisions": 0, "new_canonical_review_items": 0,
        "profile_implemented": False, "deployment_performed": False}))
    files = sorted(p for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p != LOCK)
    once(LOCK, encoded({"status": "sealed_steps_1_and_2_only", "files": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in files],
        "note": "Before/after roadmap copies are immutable audit evidence. Working roadmap files may advance through a later authorized successor."}))
    print(json.dumps({"status": "sealed", "files": len(files), "protected_files_unchanged": protected}))


def check():
    lock = json.loads(LOCK.read_bytes())
    for item in lock["files"]:
        require(digest(ROOT / item["path"]) == item["sha256"], "Audit packet changed")
    require((HERE / "cross-domain-audit.json").read_bytes() == encoded(audit(load_basis())), "Audit drift")
    print(json.dumps({"status": "verified", "packet_files": len(lock["files"]), "protected_files_unchanged": verify_protected()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("capture", "seal", "check"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.capture:
        capture()
    elif args.seal:
        test_and_seal()
    else:
        check()
