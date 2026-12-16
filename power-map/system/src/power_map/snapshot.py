"""Immutable, content-addressed source snapshots."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from .ids import snapshot_evidence_id, snapshot_id


CONTENT_EXTENSIONS = {
    "application/zip": ".zip",
    "application/xml": ".xml",
    "text/xml": ".xml",
    "text/html": ".html",
    "text/csv": ".csv",
    "application/json": ".json",
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
}


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def capture_bytes(
    payload: bytes,
    *,
    data_root: Path,
    catalog_source_id: str,
    canonical_url: str,
    retrieved_at: str,
    content_type: str,
    adapter_name: str,
    adapter_version: str,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    parsed_time = datetime.fromisoformat(retrieved_at.replace("Z", "+00:00"))
    digest = hashlib.sha256(payload).hexdigest()
    snap_id = snapshot_id(digest)
    extension = CONTENT_EXTENSIONS.get(content_type.split(";", 1)[0].strip(), ".bin")
    relative_path = Path("raw") / catalog_source_id / f"{parsed_time.year:04d}" / f"{parsed_time.month:02d}" / digest[:2] / f"{digest}{extension}"
    destination = data_root / relative_path
    manifest = {
        "snapshot_id": snap_id,
        "evidence_source_id": snapshot_evidence_id(digest),
        "catalog_source_id": catalog_source_id,
        "canonical_url": canonical_url,
        "retrieved_at": retrieved_at,
        "content_type": content_type,
        "sha256": digest,
        "byte_length": len(payload),
        "storage_path": relative_path.as_posix(),
        "adapter_name": adapter_name,
        "adapter_version": adapter_version,
        "metadata": metadata or {},
    }
    manifest_dir = data_root / "manifests"
    manifest_path = manifest_dir / f"{snap_id}.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        invariant_fields = (
            "snapshot_id",
            "evidence_source_id",
            "catalog_source_id",
            "canonical_url",
            "content_type",
            "sha256",
            "byte_length",
        )
        changed = [
            field for field in invariant_fields if existing.get(field) != manifest.get(field)
        ]
        if changed:
            raise ValueError(
                f"Snapshot manifest collision at {manifest_path}: {', '.join(changed)} changed"
            )
        existing_path = data_root / existing["storage_path"]
        if not existing_path.is_file() or existing_path.read_bytes() != payload:
            raise ValueError(f"Snapshot content is missing or changed at {existing_path}")
        return existing

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if destination.read_bytes() != payload:
            raise ValueError(f"Snapshot collision at {destination}")
    else:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
            handle.write(payload)
            temporary = Path(handle.name)
        os.replace(temporary, destination)

    manifest_dir.mkdir(parents=True, exist_ok=True)
    encoded_manifest = _canonical_json(manifest)
    manifest_path.write_text(encoded_manifest, encoding="utf-8")
    return manifest


def capture_file(source_path: Path, **kwargs: Any) -> dict[str, Any]:
    return capture_bytes(source_path.read_bytes(), **kwargs)
