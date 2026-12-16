"""Bounded, file-only Waterloo capture; never imports a database or application."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import urllib.request
from datetime import datetime, timezone

from pypdf import PdfReader

RUN = Path(__file__).resolve().parents[1]
DOMAIN = RUN.parent
REVIEW = DOMAIN / "scope-review.2026-10-03"
PRIVATE = DOMAIN / ".restricted-evidence"
MAX_BYTES = 80 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def private_dirs(path):
    if path != PRIVATE and PRIVATE not in path.parents:
        raise ValueError("Refusing a path outside the dedicated evidence area")
    if ".." in path.parts:
        raise ValueError("Parent traversal in evidence path")
    current = PRIVATE
    current.mkdir(mode=0o700, exist_ok=True)
    if current.is_symlink():
        raise ValueError("Symlink evidence root")
    os.chmod(current, 0o700)
    for part in path.relative_to(PRIVATE).parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Symlink evidence directory")
        current.mkdir(mode=0o700, exist_ok=True)
        os.chmod(current, 0o700)


def write_new(path, data, private=False):
    if private:
        private_dirs(path.parent)
    if path.is_symlink():
        raise ValueError(f"Symlink file: {path}")
    if path.exists():
        if not path.is_file():
            raise ValueError(f"Nonregular file: {path}")
        if private and stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise ValueError(f"Private file mode is not 0600: {path}")
        if path.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite {path}")
        return
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600 if private else 0o644)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def check_approval():
    approval = read_json(RUN / "approval-receipt.json")
    packet = REVIEW / "packet-lock.json"
    if digest(packet.read_bytes()) != approval["scope_review_packet_sha256"]:
        raise ValueError("Scope lock drift")
    for item in read_json(packet)["files"]:
        if digest((REVIEW / item["path"]).read_bytes()) != item["sha256"]:
            raise ValueError(f"Approved input drift: {item['path']}")
    if set(approval["decisions"]) != {f"D{i}" for i in range(1, 9)} or set(approval["decisions"].values()) != {"approved"}:
        raise ValueError("Approval missing")
    scope = read_json(REVIEW / "waterloo-scope.proposed.json")
    inventory = read_json(REVIEW / "source-inventory.proposed.json")
    ids = scope["primary_source_ids"] + scope["context_reference_ids"]
    return [next(r for r in inventory["records"] if r["id"] == item) for item in ids]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"Redirect requires review before contact: {newurl}")


def fetch(item):
    # No alternate URLs, cookies, embedded resources or recursive link traversal.
    request = urllib.request.Request(item["url"], headers={"User-Agent": "MAW-AUS local research source check"})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=60) as response:
        if response.url != item["url"]:
            raise ValueError(f"Redirect requires review: {response.url}")
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Source exceeds bounded download size")
        return data, dict(response.headers), response.status


def inspect(item):
    result = {"inventory_id": item["id"], "url": item["url"], "checked_at": datetime.now(timezone.utc).isoformat()}
    # Do not use another automated endpoint to evade City access-method restrictions.
    if item["id"] in {"X02", "X03", "X04", "X05", "X11"}:
        return result | {"status": "pending_access_method_review", "bytes_retained": False}
    if item["id"] in {"W65", "X01", "X07", "X08", "X09", "X10"}:
        return result | {"status": "pending_rights_review", "bytes_retained": False}
    try:
        data, headers, status = fetch(item)
        result.update(http_status=status, sha256=digest(data), byte_length=len(data), content_type=headers.get("Content-Type", "").split(";")[0], bytes_retained=False)
        if item["format"] == "pdf":
            if not data.startswith(b"%PDF-"):
                raise ValueError("Expected PDF signature")
            pdf = PdfReader(io.BytesIO(data))
            result["pages"] = len(pdf.pages)
            notices = []
            # Inspect only an opening-page rights window, not the whole research corpus.
            for n, page in enumerate(pdf.pages[:5], 1):
                text = re.sub(r"\s+", " ", page.extract_text() or "")
                lower = text.lower()
                flags = {
                    "explicit_copy_download_permission": bool(re.search(r"you may copy.{0,80}download", lower)),
                    "creative_commons_notice": "creative commons" in lower,
                    "state_department_ownership_notice": "state of new south wales" in lower and "department" in lower,
                    "third_party_restriction": any(t in lower for t in ("all rights reserved", "prior written permission", "not be reproduced", "may not reproduce", "sole use", "exclusive use")),
                }
                if any(flags.values()):
                    notices.append({"pdf_page": n, **flags})
            result["rights_notice_signals"] = notices
            result["status"] = "rights_preflight_only"
        else:
            if "Waterloo" not in data.decode("utf-8", errors="replace") and "waterloo" not in data.decode("utf-8", errors="replace"):
                raise ValueError("HTML lacks expected semantic content")
            result["status"] = "native_html_preflight_only"
        old = item["access"]
        result["drift"] = []
        if old.get("pages") and result.get("pages") != old["pages"]:
            result["drift"].append("page_count")
        if old.get("bytes") and len(data) != old["bytes"]:
            result["drift"].append("byte_length")
        if old.get("sha256_inspection_only") and result["sha256"] != old["sha256_inspection_only"]:
            result["drift"].append("previous_hash")
    except Exception as exc:
        result.update(status="retrieval_or_validation_hold", error=str(exc), bytes_retained=False)
    return result


def capture(items, policies, preflight):
    output = []
    # Serialize archive writes so identical content has one immutable manifest.
    for item in items:
        policy = policies[item["id"]]
        result = {"inventory_id": item["id"], "url": item["url"], "archive_policy": policy}
        if policy["disposition"] != "archive_restricted_original":
            output.append(result | {"status": policy["disposition"], "snapshot_id": None})
            continue
        try:
            expected = preflight[item["id"]]
            if expected.get("drift"):
                raise ValueError("Feasibility-to-preflight drift requires review")
            old_length = item["access"].get("bytes", item["access"].get("content_length"))
            if old_length is not None and expected["byte_length"] != old_length:
                raise ValueError("Feasibility length differs from preflight")
            data, headers, status = fetch(item)
            if digest(data) != expected["sha256"]:
                raise ValueError("Preflight-to-capture content drift requires review")
            now = datetime.now(timezone.utc).isoformat()
            sha = digest(data)
            snap = "snap-" + sha[:32]
            ext = "pdf" if item["format"] == "pdf" else "html"
            catalog = "src-waterloo-approved-local-capture"
            relative = Path("raw") / catalog / now[:4] / now[5:7] / sha[:2] / (sha + "." + ext)
            write_new(PRIVATE / relative, data, private=True)
            manifest_path = PRIVATE / "manifests" / (snap + ".json")
            private_dirs(manifest_path.parent)
            if manifest_path.is_symlink():
                raise ValueError("Symlink manifest")
            if manifest_path.exists():
                if not manifest_path.is_file() or stat.S_IMODE(manifest_path.stat().st_mode) != 0o600:
                    raise ValueError("Manifest must be a regular 0600 file")
                manifest = read_json(manifest_path)
                if manifest["sha256"] != sha or manifest["byte_length"] != len(data):
                    raise ValueError("Snapshot collision")
            else:
                manifest = {"snapshot_id": snap, "catalog_source_id": catalog, "canonical_url": item["url"], "retrieved_at": now, "content_type": expected["content_type"], "sha256": sha, "byte_length": len(data), "storage_path": relative.as_posix(), "adapter_name": "waterloo-bounded-file-capture", "adapter_version": "0.1.0", "metadata": {"inventory_id_first_seen": item["id"], "approval_id": "waterloo-d1-d8-2026-10-03", "rights_basis": policy, "canonical_database_registered": False, "unmodified_original": True}}
                write_new(manifest_path, encoded(manifest), private=True)
            result.update(status="archived_restricted", snapshot_id=snap, sha256=sha, byte_length=len(data), pages=expected.get("pages"), retrieved_at=now, storage_path=relative.as_posix(), source_manifest="manifests/" + snap + ".json", http_status=status)
            print(json.dumps({"inventory_id": item["id"], "status": result["status"]}), flush=True)
        except Exception as exc:
            result.update(status="capture_hold", error=str(exc), snapshot_id=None)
        output.append(result)
    return {"run_kind": "approved_file_capture_not_canonical_ingestion", "approval_id": "waterloo-d1-d8-2026-10-03", "created_at": datetime.now(timezone.utc).isoformat(), "private_root": "../.restricted-evidence", "records": output, "canonical_writes": 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["preflight", "capture"])
    args = parser.parse_args()
    os.umask(0o077)
    items = check_approval()
    if args.mode == "preflight":
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            records = list(pool.map(inspect, items))
        write_new(RUN / "rights-preflight.json", encoded({"mode": "in_memory_inspection_no_source_retention", "records": records}))
        print(json.dumps([{k: r.get(k) for k in ("inventory_id", "status", "pages", "rights_notice_signals", "drift", "error")} for r in records], indent=2))
    else:
        policies = {r["inventory_id"]: r for r in read_json(RUN / "archive-policies.json")["records"]}
        preflight = {r["inventory_id"]: r for r in read_json(RUN / "rights-preflight.json")["records"]}
        if set(policies) != {r["id"] for r in items}:
            raise ValueError("Policy population differs from approved scope")
        write_new(RUN / "capture-receipt.json", encoded(capture(items, policies, preflight)))


if __name__ == "__main__":
    main()
