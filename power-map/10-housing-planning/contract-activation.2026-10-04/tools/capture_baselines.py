#!/usr/bin/env python3
"""Single-fetch, immutable restricted candidates; content acceptance is a separate receipt.

No database, application, script execution, linked-resource fetch or automatic review.
This successor does not modify the approved historical capture procedure or its results.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import stat
from urllib.request import Request, build_opener

RUN = Path(__file__).resolve().parents[1]
DOMAIN = RUN.parent
LIMIT = 8 * 1024 * 1024
LOCKS = {
    "scope-review.2026-10-03": "a11a3dde3670d1aefea54309a3ee9bd3b461bbbf06c3cfb7e5071529a34d35f1",
    "capture-model-trial.2026-10-03": "a1350b3c6bbaed750cf3f1e69fa6e7ef25a3ab7d3910f7f8cf1b68048e514d52",
    "research-contract.2026-10-04": "80071eddee2b5e534b0c0690c43633fa52d24c8bae544cdb55f3f094d0d56b50",
}
ALLOWED = {"X12", "X14", "W75", "X01"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text())


def verify_lock(folder, expected):
    data = (folder / "packet-lock.json").read_bytes()
    if sha(data) != expected:
        raise ValueError(f"Lock changed: {folder.name}")
    lock = json.loads(data)
    for entry in lock["files"]:
        if sha((folder / entry["path"]).read_bytes()) != entry["sha256"]:
            raise ValueError(f"Sealed file changed: {entry['path']}")
    return len(lock["files"])


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def approved_inputs():
    for folder, expected in LOCKS.items():
        verify_lock(DOMAIN / folder, expected)
    approval = read(RUN / "approval-receipt.json")
    if approval["contract_packet_sha256"] != LOCKS["research-contract.2026-10-04"]:
        raise ValueError("Wrong contract approval")
    if approval["decisions"] != {f"RC{i}": "approved" for i in range(1, 7)}:
        raise ValueError("RC approval missing")
    old = load_module("waterloo_sealed_capture", DOMAIN / "capture-model-trial.2026-10-03/tools/capture_sources.py")
    entries = {item["id"]: item for item in old.check_approval()}
    parser = load_module("waterloo_sealed_parser", DOMAIN / "research-contract.2026-10-04/tools/inspect_html_drift.py")
    return entries, old, parser


def validate_policy(target, policies):
    if target not in ALLOWED:
        raise ValueError("Target outside bounded successor")
    matches = [row for row in policies["records"] if row["inventory_id"] == target]
    if len(matches) != 1 or matches[0]["disposition"] != "archive_restricted_original":
        raise ValueError("No unique positive source-specific retention decision")
    policy = matches[0]
    if target in {"W75", "X01"}:
        review = RUN / policy["rights_review_file"]
        if review.parent != RUN or sha(review.read_bytes()) != policy["rights_review_sha256"]:
            raise ValueError("PDF rights-review basis changed or escaped run")
        if not policy.get("expected_sha256"):
            raise ValueError("PDF requires reviewed byte hash")
    return policy


def fetch_once(item, old):
    req = Request(item["url"], headers={"User-Agent": "MAW-AUS-bounded-approved-capture/0.2", "Accept-Encoding": "identity"})
    with build_opener(old.NoRedirect()).open(req, timeout=30) as response:
        expected_type = "application/pdf" if item["format"] == "pdf" else "text/html"
        if response.url != item["url"] or response.status != 200 or response.headers.get_content_type() != expected_type:
            raise ValueError("Unexpected URL, status or media type")
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("Response exceeds 8 MiB limit")
        return data, expected_type


def inspect_bytes(item, data, policy, parser):
    if policy.get("expected_sha256") and sha(data) != policy["expected_sha256"]:
        raise ValueError("Reviewed PDF bytes changed; fresh rights/content review required")
    if item["format"] == "pdf":
        from pypdf import PdfReader
        if not data.startswith(b"%PDF-"):
            raise ValueError("Missing PDF signature")
        return {"pages": len(PdfReader(io.BytesIO(data)).pages)}
    metadata = parser.parse_html(data, item["url"])
    if "waterloo" not in metadata["title"].lower():
        raise ValueError("Expected Waterloo page title missing")
    if item["id"] == "X14":
        inventory = read(DOMAIN / "scope-review.2026-10-03/source-inventory.proposed.json")
        approved = {r["url"] for r in inventory["records"] if r["id"].startswith("W")}
        actual = {r["url"] for r in metadata["_links"] if r["url"] in approved or re.search(r"\.pdf(?:[?#]|$)|/PublicDocuments/", r["url"], re.I)}
        if actual != approved or len(approved) != 119:
            raise ValueError("Portal document URL population changed")
        metadata["document_reconciliation"] = {"matched_inventory_urls": 119, "selected_primary_urls": 32, "unselected_urls": 87, "missing_urls": 0, "new_document_urls": 0, "linked_documents_fetched": 0}
    # No query-token values, whole body, link bodies or long source excerpts in public metadata.
    return {k: metadata[k] for k in ("title", "normalized_text_sha256", "normalized_text_characters", "normalized_links_sha256", "structured_exhibition_fields", "document_reconciliation") if k in metadata}


def capture(target):
    if (RUN / "packet-lock.json").exists() or (RUN / "packet-lock.json").is_symlink():
        raise ValueError("Sealed run cannot capture again")
    entries, old, parser = approved_inputs()
    policy = validate_policy(target, read(RUN / "archive-decisions.json"))
    receipt_path = RUN / f"capture-{target.lower()}.json"
    if receipt_path.exists() or receipt_path.is_symlink():
        raise ValueError("Existing capture receipt: no refetch or overwrite")
    item = entries[target]
    data, media = fetch_once(item, old)
    metadata = inspect_bytes(item, data, policy, parser)
    now = datetime.now(timezone.utc).isoformat()
    content_hash = sha(data)
    snapshot = "snap-" + content_hash[:32]
    catalog = "src-waterloo-approved-local-capture"
    path = Path("raw") / catalog / now[:4] / now[5:7] / content_hash[:2] / (content_hash + (".pdf" if item["format"] == "pdf" else ".html"))
    old.write_new(old.PRIVATE / path, data, private=True)
    manifest = {"snapshot_id": snapshot, "catalog_source_id": catalog, "canonical_url": item["url"], "retrieved_at": now, "content_type": media, "sha256": content_hash, "byte_length": len(data), "storage_path": path.as_posix(), "adapter_name": "waterloo-single-fetch-candidate", "adapter_version": "0.2.0", "metadata": {"inventory_id_first_seen": target, "approval_id": "waterloo-rc1-rc6-2026-10-04", "rights_basis": policy, "canonical_database_registered": False, "unmodified_original": True, "content_acceptance": "requires_separate_hash_bound_review"}}
    manifest_path = old.PRIVATE / "manifests" / (snapshot + ".json")
    old.private_dirs(manifest_path.parent)
    if manifest_path.is_symlink():
        raise ValueError("Symlink manifest")
    if manifest_path.exists():
        if not manifest_path.is_file() or stat.S_IMODE(manifest_path.stat().st_mode) != 0o600:
            raise ValueError("Manifest must be a regular 0600 file")
        prior = read(manifest_path)
        if any(prior[k] != manifest[k] for k in ("sha256", "byte_length", "storage_path")):
            raise ValueError("Snapshot collision")
        old.write_new(manifest_path, manifest_path.read_bytes(), private=True)
    else:
        old.write_new(manifest_path, old.encoded(manifest), private=True)
    receipt = {"inventory_id": target, "url": item["url"], "status": "retained_restricted_pending_content_review", "approval_id": "waterloo-rc1-rc6-2026-10-04", "sha256": content_hash, "snapshot_id": snapshot, "byte_length": len(data), "storage_path": path.as_posix(), "source_manifest": "manifests/" + snapshot + ".json", "retrieved_at": now, "content_type": media, "single_fetch": True, "review_refetch_permitted": False, "original_bytes_retained": True, "original_unmodified": True, "metadata_from_same_buffer": metadata, "normalized_hash_is_not_acceptance": True, "historical_hold_unchanged": True, "canonical_writes": 0}
    old.write_new(receipt_path, old.encoded(receipt))
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=sorted(ALLOWED))
    args = parser.parse_args()
    os.umask(0o077)
    capture(args.target)
