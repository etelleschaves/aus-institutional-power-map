"""Seal or verify the agent-assisted P browser review and proposed specification.

Archives the reviewed implementation so later authorized app edits do not rewrite
this historical review. Never edits the working browser or any canonical data.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PACKET = Path(__file__).resolve().parent
APP = ROOT / "power-map/apps/appointments-browser"
SPEC = ROOT / "power-map/06-phase3/appointments-overlap-specification.v0.1.0.proposed.json"
SPEC_TEXT = SPEC.with_suffix(".md")
STATUS = ROOT / "power-map/09-appointments-interlocks/STATUS.browser-review.2026-10-01.md"
LOCK = PACKET / "browser-review-lock.json"


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_once(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(content)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        lock = load(LOCK)
        for item in lock["files"]:
            target = (ROOT / item["path"]).resolve()
            assert target.is_relative_to(ROOT) and digest(target) == item["sha256"], item["path"]
        current = all(digest(APP / relative) == expected for relative, expected in load(PACKET / "browser-run/browser-acceptance.json")["input_hashes"].items())
        print(json.dumps({"status": "review_packet_verified", "locked_files": len(lock["files"]),
            "current_browser_matches_reviewed_version": current, "implementation_approval_recorded_in_this_packet": False}))
        return
    assert not LOCK.exists(), "Review already sealed; verify it, do not overwrite history"
    browser = load(PACKET / "browser-run/browser-acceptance.json")
    audit = load(PACKET / "data-run/data-acceptance.json")
    examples = load(PACKET / "data-run/overlap-examples.proposed.json")
    specification = load(SPEC)
    assert browser["status"] == audit["status"] == "pass"
    assert browser["counts"]["row_checks"] == 42 and browser["counts"]["term_boundary_checks"] == 144
    assert specification["approval"] is None and specification["implementation_started"] is False
    assert specification["decision_ids"] == [f"D{i}" for i in range(1, 9)]
    assert specification["input"]["sha256"] == digest(APP / "data/appointments.v0.1.0.json") == examples["input_model_sha256"]
    assert specification["input"]["snapshot_sha256"] == audit["input_hashes"]["snapshot"] == browser["snapshot_sha256"]
    for relative, expected in browser["input_hashes"].items():
        assert digest(APP / relative) == expected, "Working app changed since review"
        write_once(PACKET / "reviewed-browser" / relative, (APP / relative).read_bytes())
    for relative in ("tests/core.test.cjs", "tests/browser.cjs", "README.md"):
        write_once(PACKET / "reviewed-browser" / relative, (APP / relative).read_bytes())
    for relative, archive_name in [
        ("power-map/system/src/power_map/appointments_browser.py", "appointments_browser.py"),
        ("power-map/system/tests/test_appointments_browser.py", "test_appointments_browser.py"),
        ("power-map/06-phase3/contracts/appointments-browser.v0.1.0.schema.json", "appointments-browser.v0.1.0.schema.json"),
    ]:
        write_once(PACKET / "reviewed-implementation" / archive_name, (ROOT / relative).read_bytes())
    reviewed_at = datetime.now(timezone.utc).isoformat()
    report = {"version": "0.1.0", "review_kind": "agent_assisted_P_browser_acceptance", "completed_at": reviewed_at,
        "reviewer_codename": "P", "actual_actor": "assistant", "independent_human_signoff": False,
        "recommendation": "accept_bounded_local_browser_with_nonblocking_copy_finding", "blocking_findings": 0,
        "findings": [{"id": "P-01", "priority": 3, "status": "open_nonblocking", "category": "presentation_copy",
            "summary": "2099-specific warning also appears on ordinary-date conflict holds", "planned_disposition": "conditional_warning_in_next_approved_local_build"}],
        "fresh_verification": {"python_browser_model_tests": 11, "javascript_unit_tests": 7, "browser_scenario_groups": 8,
            "browser_row_checks": 42, "pure_filter_boundary_checks": 144, "displayed_row_evidence_cards": 130,
            "unique_canonical_note_targets": 110, "unique_evidence_anchors": 111, "archive_hashes_verified": 7,
            "reference_only_sources_not_retrieved": 17, "frozen_basis_files_verified": 95, "generated_notes_and_manifest_unchanged": 3194},
        "prior_full_suite": {"tests": 200, "rerun_in_this_review": False,
            "record": "power-map/apps/appointments-browser/verification/test-verification.json"},
        "overlap_specification": {"path": str(SPEC.relative_to(ROOT)), "sha256": digest(SPEC),
            "prose_path": str(SPEC_TEXT.relative_to(ROOT)), "prose_sha256": digest(SPEC_TEXT),
            "status": specification["status"], "approval": None, "implementation_started": False},
        "source_content_substantively_rereviewed": False, "live_source_availability_rechecked": False,
        "canonical_database_connected": False, "canonical_writes": 0, "existing_browser_changed": False,
        "hold_release": False, "deployment_performed": False}
    write_once(PACKET / "p-browser-review.json", encoded(report))
    paths = sorted(p for p in PACKET.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p != LOCK)
    paths += [SPEC, SPEC_TEXT, STATUS]
    lock = {"version": "0.1.0", "status": "sealed_agent_assisted_review_and_proposed_specification", "recorded_at": reviewed_at,
        "approval": None, "implementation_authorized": False, "deployment_authorized": False,
        "working_browser_fingerprints_note": "The original working browser fingerprints are in browser-acceptance.json; immutable reviewed copies are under reviewed-browser. Future local application changes require a successor and do not rewrite this review.",
        "files": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in paths]}
    write_once(LOCK, encoded(lock))
    print(json.dumps({"status": "sealed", "files": len(paths), "blocking_findings": 0, "nonblocking_findings": 1, "implementation_approved": False}))


if __name__ == "__main__":
    main()
