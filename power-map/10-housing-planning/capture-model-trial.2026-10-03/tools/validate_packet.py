"""Offline integrity/guardrail validation; not factual or canonical import validation."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import stat

RUN = Path(__file__).resolve().parents[1]
DOMAIN = RUN.parent


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_rows(trial, receipts):
    require(trial["record_type"] == "noncanonical_model_trial_packet", "Not a trial")
    require(trial["canonical_writes"] == 0 and not trial["import_ready"], "Authority overreach")
    require(not trial["full_extraction_completed"], "Unsupported completeness")
    rows = trial["rows"]
    require(len(rows) == 12, "Expected twelve trial slots")
    require({r["trial_id"] for r in rows} == {f"T{i:02}" for i in range(1, 13)}, "Trial IDs")
    for row in rows:
        require(not row["canonical_import_ready"] and not row["canonical_ids"], "Canonical assertion")
        require(row["holds"] and row["interpretation_limits"], "Limits missing")
        require(row["trial_state"] in {"blocked_evidence", "source_backed_partial"}, "Unrecognized state")
        archived = 0
        for anchor in row["source_anchors"]:
            rec = receipts[anchor["inventory_id"]]
            require(anchor["archive_status"] == rec["status"], "Archive state mismatch")
            require(anchor["sha256"] == rec.get("sha256"), "Anchor hash mismatch")
            require(anchor["snapshot_id"] == rec.get("snapshot_id"), "Snapshot mismatch")
            if rec["status"] == "archived_restricted":
                archived += 1
                require(anchor["locator"], "Missing locator")
                if rec["pages"] is not None:
                    require(isinstance(anchor["pdf_page"], int) and 1 <= anchor["pdf_page"] <= rec["pages"], "Bad page")
            else:
                require(anchor["text_check"] == "not_read_in_trial", "Held source falsely verified")
        if row["trial_state"] == "blocked_evidence":
            require(row["observation"] is None and archived == 0, "Blocked row claims evidence")
        else:
            require(archived > 0 and row["observation"], "No evidence for observation")
        for source in row.get("reference_only_source_ids", []):
            require(source in receipts, "Reference beyond approved scope")
    indexed = {r["trial_id"]: r for r in rows}
    require(indexed["T01"]["observation"]["condition"], "Conditional referral lost")
    require(not indexed["T02"]["observation"]["grant_instrument_verified"], "Authority overclaim")
    require(not indexed["T03"]["observation"]["legal_commencement_verified_in_trial"], "Legal overclaim")
    require(not indexed["T07"]["observation"]["aggregation_performed"], "Counts silently combined")
    require(indexed["T07"]["observation"]["unique_people"] is None, "People denominator invented")
    require(not indexed["T09"]["observation"]["performance_verified"], "Obligation conflated with delivery")
    require(not indexed["T10"]["observation"]["conflict_resolved"], "Date conflict silently resolved")
    require(not indexed["T11"]["ocr_completed"], "Unperformed OCR claimed")
    require(not indexed["T12"]["observation"]["geographic_equivalence_asserted"], "Extents conflated")


def main():
    approval = read(RUN / "approval-receipt.json")
    review = DOMAIN / "scope-review.2026-10-03"
    require(sha(review / "packet-lock.json") == approval["scope_review_packet_sha256"], "Scope lock drift")
    lock = read(review / "packet-lock.json")
    for entry in lock["files"]:
        require(sha(review / entry["path"]) == entry["sha256"], "Approved scope file changed")
    scope = read(review / "waterloo-scope.proposed.json")
    selected = set(scope["primary_source_ids"] + scope["context_reference_ids"])
    records = read(RUN / "capture-receipt.json")["records"]
    receipts = {r["inventory_id"]: r for r in records}
    require(len(records) == len(receipts) == 46 and set(receipts) == selected, "Capture population mismatch")
    policies = read(RUN / "archive-policies.json")["records"]
    require(len(policies) == 46 and {p["inventory_id"] for p in policies} == selected, "Policy population mismatch")
    require(all(p == receipts[p["inventory_id"]]["archive_policy"] for p in policies), "Policy receipt mismatch")
    private = DOMAIN / ".restricted-evidence"
    require(not private.is_symlink(), "Private root symlink")
    for path in [private, *private.rglob("*")]:
        require(not path.is_symlink(), "Private symlink")
        require(stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600), "Private permissions")
    for rec in records:
        if rec["status"] != "archived_restricted":
            require(rec["snapshot_id"] is None, "Held source has snapshot")
            continue
        source = private / rec["storage_path"]
        require(private.resolve() in source.resolve().parents, "Source path escapes private root")
        require(sha(source) == rec["sha256"] and source.stat().st_size == rec["byte_length"], "Source drift")
        manifest = read(private / rec["source_manifest"])
        require(manifest["sha256"] == rec["sha256"] and manifest["storage_path"] == rec["storage_path"], "Manifest mismatch")
        require(manifest["metadata"]["canonical_database_registered"] is False, "Canonical registration")
    require(receipts["W12"]["snapshot_id"] == receipts["W115"]["snapshot_id"], "Duplicate alias lost")
    trial = read(RUN / "model-trial.json")
    validate_rows(trial, receipts)
    probes = read(RUN / "model-compatibility-results.json")
    require(len(probes["checks"]) == 13 and all(c["expectation_met"] for c in probes["checks"]), "Compatibility probe failures")
    for item in probes["input_files"].values():
        require(sha(DOMAIN.parent / item["path_relative_to_power_map"]) == item["sha256"] == item["frozen_release_sha256"], "Frozen input drift")
    result = {"checked_at": datetime.now(timezone.utc).isoformat(), "status": "passed", "scope_files_unchanged": len(lock["files"]), "selected_source_references": len(records), "capture_status_counts": dict(Counter(r["status"] for r in records)), "distinct_archived_snapshots": len({r["snapshot_id"] for r in records if r["snapshot_id"]}), "trial_state_counts": dict(Counter(r["trial_state"] for r in trial["rows"])), "restricted_original_hashes_sizes_modes": "passed", "scope_and_policy_population": "passed", "trial_guardrails": "passed", "compatibility_receipt_present": bool(probes), "canonical_writes": 0, "limits": "Integrity and explicit guardrails only; not evidence completeness, legal review, identity approval, production/runtime QA or canonical import validation."}
    (RUN / "validation-results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
