#!/usr/bin/env python3
"""Offline validation and optional unsealed checkpoint receipts; no source fetches."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import stat

import capture_baselines as cap


def require(value, message):
    if not value:
        raise ValueError(message)


def private_file(root, relative):
    path = root / relative
    require(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "Unsafe evidence path")
    current = root
    require(not current.is_symlink() and stat.S_IMODE(current.stat().st_mode) == 0o700, "Unsafe evidence root")
    for part in path.relative_to(root).parts[:-1]:
        current /= part
        require(not current.is_symlink() and stat.S_IMODE(current.stat().st_mode) == 0o700, "Unsafe evidence directory")
    require(not path.is_symlink() and path.is_file() and stat.S_IMODE(path.stat().st_mode) == 0o600, "Unsafe private file")
    return path


def validate():
    entries, old, parser = cap.approved_inputs()
    policies = cap.read(cap.RUN / "archive-decisions.json")
    reviews = cap.read(cap.RUN / "baseline-review.json")
    require(reviews["H1_H6_closed"] == [] and reviews["canonical_writes"] == 0 and reviews["independent_human_signoff"] is False, "Review boundary changed")
    accepted = {r["inventory_id"]: r for r in reviews["records"]}
    require(len(accepted) == len(reviews["records"]), "Duplicate reviews")
    captures = {}
    for path in sorted(cap.RUN.glob("capture-*.json")):
        receipt = cap.read(path)
        key = receipt["inventory_id"]
        require(key not in captures and key in entries and key in cap.ALLOWED, "Unexpected capture")
        require(receipt["url"] == entries[key]["url"], "Unapproved URL")
        require(receipt["canonical_writes"] == 0 and receipt["single_fetch"] is True and receipt["review_refetch_permitted"] is False, "Capture boundary changed")
        policy = cap.validate_policy(key, policies)
        original = private_file(old.PRIVATE, receipt["storage_path"]).read_bytes()
        require(cap.sha(original) == receipt["sha256"] and len(original) == receipt["byte_length"], "Original drift")
        manifest = cap.read(private_file(old.PRIVATE, receipt["source_manifest"]))
        for field in ("snapshot_id", "sha256", "byte_length", "storage_path"):
            require(manifest[field] == receipt[field], f"Manifest mismatch: {field}")
        require(manifest["metadata"]["canonical_database_registered"] is False, "Canonical registration")
        require(receipt["metadata_from_same_buffer"] == cap.inspect_bytes(entries[key], original, policy, parser), "Derived metadata drift")
        require(key in accepted and accepted[key]["sha256"] == receipt["sha256"] and accepted[key]["capture_receipt"] == path.name, "Missing exact-hash review")
        require(accepted[key]["disposition"] == "accepted_new_restricted_baseline" and accepted[key]["historical_drift_explained"] is False, "Improper acceptance")
        captures[key] = receipt
    require(set(captures) == set(accepted) and {"X12", "X14"} <= set(captures), "Acceptance/capture population mismatch")

    supplement = cap.read(cap.RUN / "model-supplement.json")
    require(supplement["parent"]["packet_lock_sha256"] == cap.LOCKS["research-contract.2026-10-04"], "Parent lock mismatch")
    example_path = cap.RUN / supplement["parent"]["example"]
    require(cap.sha(example_path.read_bytes()) == supplement["parent"]["example_sha256"], "Parent example changed")
    seeds = {r["seed_record_key"]: r for r in cap.read(example_path)["records"]}
    controls = supplement["controls"]
    require(controls["canonical_writes"] == 0 and controls["resident_profiles_created"] == 0, "Write boundary changed")
    for field in ("import_ready", "production_extraction_authorized", "ontology_change_authorized", "independent_human_signoff"):
        require(controls[field] is False, "Expanded authority")
    assertion_count = 0
    seen = set()
    for delta in supplement["deltas"]:
        require(delta["delta_id"] not in seen, "Duplicate delta")
        seen.add(delta["delta_id"])
        seed = seeds[delta["seed_record_key"]]
        require(delta["seed_record_sha256"] == seed["seed_record_sha256"] and delta["research_id"] == seed["research_id"], "Wrong seed link")
        require(delta["evidence_state"] == "source_backed_partial" and delta["historical_knowledge_verified"] is False, "Unreviewed promotion")
        require(delta["operation"] == "append_source_specific_assertions_preserve_parent", "Destructive supplement")
        if delta["kind"] == "date_conflict_evidence_supplement":
            require(delta["conflict_resolved"] is False and delta["selected_assertion"] is None and "H2" in delta["remaining_holds"], "Conflict silently resolved")
            require([a["event_end_reported"] for a in delta["assertions"]] == ["2022-04-29", "2022-04-29", "2022-04-30", "2022-04-29"], "Date assertions changed")
        elif delta["kind"] != "exhibited_provision_evidence_supplement":
            raise ValueError("Unsupported bounded supplement kind")
        for assertion in delta["assertions"]:
            source = captures[assertion["inventory_id"]]
            require(assertion["content_sha256"] == source["sha256"] and assertion["snapshot_reference"] == source["snapshot_id"], "Assertion source mismatch")
            require(bool(assertion["locator"]) and assertion["source_ref"] == "local:source:" + assertion["inventory_id"].lower(), "Missing locator/source")
            require(assertion["assertion_id"] not in seen, "Duplicate assertion")
            seen.add(assertion["assertion_id"])
            assertion_count += 1

    prior = cap.read(cap.DOMAIN / "capture-model-trial.2026-10-03/capture-receipt.json")
    dispositions = []
    for row in prior["records"]:
        key = row["inventory_id"]
        replacement = captures.get(key)
        dispositions.append({"inventory_id": key, "previous_status": row["status"], "current_status": "archived_restricted" if replacement else row["status"], "current_snapshot_id": replacement["snapshot_id"] if replacement else row.get("snapshot_id"), "current_sha256": replacement["sha256"] if replacement else row.get("sha256"), "successor_receipt": f"capture-{key.lower()}.json" if replacement else None, "historical_receipt_unchanged": True})
    require(len(dispositions) == 46 and {r["inventory_id"] for r in dispositions} == set(entries), "Source population changed")
    counts = dict(Counter(r["current_status"] for r in dispositions))
    report = {"status": "passed", "network_requests": 0, "historical_locked_files_verified": sum(cap.verify_lock(cap.DOMAIN / folder, expected) for folder, expected in cap.LOCKS.items()), "approved_decisions": 6, "selected_source_references": 46, "new_captures": len(captures), "accepted_baselines": len(accepted), "new_bounded_assertions": assertion_count, "supplemented_trial_slots": len(supplement["deltas"]), "unchanged_seed_records": 12, "source_dispositions": counts, "H1_H6_closed": [], "canonical_writes": 0, "validation_is_not_factual_or_legal_signoff": True}
    lock_path = cap.RUN / "packet-lock.json"
    if lock_path.exists():
        lock = cap.read(lock_path)
        for entry in lock["files"]:
            require(cap.sha((cap.RUN / entry["path"]).read_bytes()) == entry["sha256"], "Successor packet drift: " + entry["path"])
    return report, {"kind": "successor_disposition_overlay_not_historical_rewrite", "records": dispositions, "counts": counts, "canonical_writes": 0}, old


if __name__ == "__main__":
    arguments = argparse.ArgumentParser()
    arguments.add_argument("--write-receipts", action="store_true")
    args = arguments.parse_args()
    if args.write_receipts and (cap.RUN / "packet-lock.json").exists():
        raise ValueError("Refusing to rewrite sealed receipts")
    result, dispositions, old = validate()
    if args.write_receipts:
        old.write_new(cap.RUN / "validation-results.json", old.encoded(result))
        old.write_new(cap.RUN / "source-dispositions.json", old.encoded(dispositions))
    print(json.dumps(result, indent=2))
