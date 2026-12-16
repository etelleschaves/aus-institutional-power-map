"""Read-only whole-packet checks; prints a receipt but never writes it or fetches."""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import stat

import validate_research_packet as v


def main():
    parent = v.load_parent()
    example_result = v.validate_example(v.read(v.EXAMPLE), parent)
    authority = v.read(v.RUN / "work-authority.json")
    v.require(authority["design_decisions"] == {f"RC{i}": "proposed_pending_review" for i in range(1, 7)}, "Draft design approval changed")
    ledger = v.read(v.RUN / "source-hold-followup.json")
    v.require(ledger["baseline_capture_receipt_sha256"] == v.sha(v.PARENT / "capture-receipt.json"), "Hold baseline drift")
    v.require(len(ledger["records"]) == 46, "Hold population mismatch")
    indexed = {r["inventory_id"]: r for r in ledger["records"]}
    v.require(set(indexed) == set(parent["sources"]), "Hold IDs mismatch")
    for key, original in parent["sources"].items():
        current = indexed[key]
        v.require(current["status"] == current["baseline_status"] == current["current_disposition"] == original["status"], "Hold silently released")
        v.require(current["status_automatically_changed"] is False, "Automatic reclassification")
        for field in ["url", "snapshot_id", "sha256"]:
            v.require(current[field] == original.get(field), f"Source field drift: {key}/{field}")
        v.require(current["next_action"] and current["requirement"], "Missing follow-up")
        for ref in current["investigation_refs"]:
            v.require((v.RUN / ref).is_file(), "Missing investigation receipt")
    v.require(ledger["hold_releases"] == ledger["new_source_snapshots"] == 0, "New capture wrongly claimed")
    rights = v.read(v.RUN / "rights-investigation.json")
    v.require(rights["scope"]["hold_releases"] == rights["scope"]["archive_changes"] == rights["scope"]["canonical_writes"] == 0, "Rights receipt overreach")
    v.require(all(f["recommended_disposition"] == "remain_pending_rights_review" for f in rights["findings"]), "Rights hold released")
    drift = v.read(v.RUN / "html-drift-investigation.json")
    v.require(drift["method"]["actual_get_requests"] == 4 and not drift["method"]["source_bytes_retained"], "Drift method mismatch")
    v.require(drift["canonical_writes"] == drift["private_archive_writes"] == drift["archive_hold_releases"] == drift["source_population_changes"] == 0, "Drift investigation changed state")
    v.require(v.sha(v.RUN / drift["execution_tool"]["path"]) == drift["execution_tool"]["sha256"], "Drift helper changed")
    for item in drift["sealed_input_basis"]:
        v.require(v.sha(v.DOMAIN / item["path"]) == item["sha256"], "Drift input changed")
    v.require({r["inventory_id"] for r in drift["records"]} == {"X12", "X14"}, "Unexpected drift source")
    for row in drift["records"]:
        v.require(not row["hold_released"] and row["manual_rebaseline_required"], "Drift hold falsely resolved")
        v.require(len(row["current_fetches"]) == 2, "Unexpected drift request count")
        pair = row["current_fetches"]
        v.require(all(r["http_status"] == 200 for r in pair), "Drift retrieval failure")
        v.require(pair[0]["sha256"] != pair[1]["sha256"], "Reported raw drift inconsistent")
        v.require(pair[0]["normalized_text_sha256"] == pair[1]["normalized_text_sha256"], "Reported text stability inconsistent")
    portal = next(r for r in drift["records"] if r["inventory_id"] == "X14")
    for comparison in portal["document_url_reconciliation"]:
        v.require(comparison["current_distinct_document_urls"] == comparison["matched_sealed_urls"] == 119, "Portal source population drift")
        v.require(comparison["matched_approved_primary_count"] == 32 and comparison["matched_unselected_count"] == 87, "Portal selection drift")
        v.require(not comparison["missing_sealed_ids"] and not comparison["unapproved_new_document_urls"], "Portal delta hidden")
    private = v.DOMAIN / ".restricted-evidence"
    v.require(not private.is_symlink(), "Private root symlink")
    for path in [private, *private.rglob("*")]:
        v.require(not path.is_symlink(), "Private path symlink")
        v.require(stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600), "Private permission drift")
    tests = v.read(v.RUN / "compatibility-results.json")
    v.require(tests["status"] == "passed" and tests["tests_run"] == tests["tests_passed"] and not tests["failures"] and not tests["errors"], "Contract tests failed")
    for name, digest in tests["hashes"].items():
        v.require(v.sha(v.RUN / name) == digest, "Tested prototype changed")
    missing = []
    for doc in [*v.RUN.rglob("*.md"), v.DOMAIN / "STATUS.2026-10-04.md"]:
        for angle, plain in re.findall(r"\]\((?:<([^>]+)>|([^\s)]+))\)", doc.read_text()):
            target = angle or plain
            if target.startswith("/"):
                target = re.sub(r":[0-9]+$", "", target)
                if not Path(target).is_file():
                    missing.append(target)
    v.require(not missing, "Missing local document links: " + str(missing))
    print(json.dumps({
        "checked_at": datetime.now(timezone.utc).isoformat(), "status": "passed",
        "example_validation": example_result, "contract_tests_passed": tests["tests_passed"],
        "html_helper_offline_checks_passed": drift["execution_tool"]["offline_checks_passed"],
        "capture_dispositions_unchanged": dict(Counter(r["current_disposition"] for r in ledger["records"])),
        "restricted_permissions": "0700 directories and 0600 files verified",
        "local_links_missing": missing, "design_decisions": authority["design_decisions"],
        "new_source_snapshots": 0, "canonical_writes": 0,
        "limits": "Integrity, draft-schema and explicit safety checks only; not factual verification, rights clearance, legal advice, independent human review or production acceptance."
    }, indent=2))


if __name__ == "__main__":
    main()
