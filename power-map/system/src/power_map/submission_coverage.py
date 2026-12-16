"""Validation and deterministic import queues for submission coverage registers."""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .db import POWER_MAP_ROOT, normalize_json_value
from .submission_batch import validate_submission_batch_manifest


COVERAGE_REGISTER_VERSION = "0.1.0"
IMPORT_QUEUE_VERSION = "0.1.0"
COVERAGE_STATUSES = {
    "ingested",
    "located",
    "confirmed_no_public_copy",
    "inaccessible",
    "not_located",
    "duplicate",
    "excluded",
}
ACTOR_CATEGORIES = {
    "superannuation_fund",
    "industry_peak",
    "professional_body",
    "consumer_advocacy",
    "investment_advocacy",
    "research_institute",
    "joint_arrangement",
    "other",
}
DISCOVERY_METHODS = {
    "treasury_consultation_page",
    "exact_title_web_search",
    "targeted_institutional_site_search",
    "institutional_submission_index",
    "primary_source_snowball",
}
NEXT_ACTIONS_BY_STATUS = {
    "ingested": {"none"},
    "located": {"acquire_and_hash", "resolve_document_url", "review_proposals"},
    "confirmed_no_public_copy": {"locate_public_copy"},
    "inaccessible": {"resolve_access"},
    "not_located": {"recheck_source"},
    "duplicate": {"none"},
    "excluded": {"none"},
}
PRIORITIES = {"high", "normal", "low"}
PRIORITY_ORDER = {"high": 0, "normal": 1, "low": 2}
ENTRY_ID_PATTERN = re.compile(r"^cov-[a-z0-9][a-z0-9-]*$")
SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")


def _project_path(value: Any, *, field: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ValueError(f"Coverage register requires {field}")
    path = Path(value)
    if not path.is_absolute():
        path = POWER_MAP_ROOT.parent / path
    if not path.is_file():
        raise ValueError(f"Coverage register {field} does not exist: {path}")
    return path


def _iso_date(value: Any, *, field: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"Coverage register {field} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Coverage register {field} must be an ISO date") from exc


def _https_url(value: Any, *, field: str, required: bool = True) -> str | None:
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(f"Coverage register requires {field}")
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Coverage register {field} must be an HTTPS URL")
    return value


def _linked_batches(manifest: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    linked = manifest.get("linked_batches")
    if not isinstance(linked, list) or not linked:
        raise ValueError("Coverage register contains no linked submission batches")

    batches: list[dict[str, Any]] = []
    packages: dict[str, dict[str, Any]] = {}
    seen_batch_ids: set[str] = set()
    for item in linked:
        batch_id = item.get("batch_id")
        if not batch_id or batch_id in seen_batch_ids:
            raise ValueError(f"Duplicate or missing linked batch ID {batch_id!r}")
        seen_batch_ids.add(batch_id)
        path = _project_path(item.get("manifest_path"), field="linked batch manifest_path")
        result = validate_submission_batch_manifest(path)
        if result.get("batch_id") != batch_id:
            raise ValueError(f"Linked batch ID mismatch for {path}")
        batches.append(
            {
                "batch_id": batch_id,
                "manifest_path": path.as_posix(),
                "totals": result["totals"],
            }
        )
        for source in result["sources"]:
            package_id = source["package_id"]
            if package_id in packages:
                raise ValueError(f"Package {package_id!r} appears in multiple linked batches")
            packages[package_id] = {"batch_id": batch_id, **source}
    return batches, packages


def validate_submission_coverage_register(path: Path) -> dict[str, Any]:
    """Validate a coverage register and its links to canonical or staged batches."""
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("coverage_register_version") != COVERAGE_REGISTER_VERSION:
        raise ValueError(
            f"Unsupported coverage register version {manifest.get('coverage_register_version')!r}"
        )
    register_id = manifest.get("register_id")
    if not isinstance(register_id, str) or not register_id:
        raise ValueError("Coverage register requires register_id")
    snapshot_date = _iso_date(manifest.get("snapshot_date"), field="snapshot_date")

    reform = manifest.get("reform") or {}
    external_id = reform.get("external_id") or {}
    if not external_id.get("system") or not external_id.get("value"):
        raise ValueError("Coverage register requires the reform external identifier")
    _https_url(reform.get("canonical_url"), field="reform canonical_url")
    opened = _iso_date(reform.get("opened"), field="reform opened")
    closed = _iso_date(reform.get("closed"), field="reform closed")
    if closed < opened:
        raise ValueError("Coverage register reform closed date precedes opened date")

    coverage = manifest.get("coverage") or {}
    if coverage.get("is_complete_submission_universe") is not False:
        raise ValueError("Coverage register must explicitly state that this is not a complete universe")
    if coverage.get("official_submission_list_available") is not False:
        raise ValueError("Coverage register must record the current official-list availability")
    if not coverage.get("selection_rule") or not coverage.get("non_inference"):
        raise ValueError("Coverage register requires selection_rule and non_inference boundaries")
    limitations = coverage.get("known_limitations")
    if not isinstance(limitations, list) or not limitations:
        raise ValueError("Coverage register requires at least one known limitation")

    discovery = manifest.get("discovery") or {}
    performed_at = _iso_date(discovery.get("performed_at"), field="discovery performed_at")
    if performed_at > snapshot_date:
        raise ValueError("Coverage register discovery date is after its snapshot date")
    methods = discovery.get("methods")
    if (
        not isinstance(methods, list)
        or not methods
        or not all(isinstance(method, str) for method in methods)
    ):
        raise ValueError("Coverage register requires discovery methods")
    unknown_methods = set(methods) - DISCOVERY_METHODS
    if unknown_methods:
        raise ValueError(f"Unknown coverage discovery methods: {sorted(unknown_methods)}")
    if not discovery.get("source_policy"):
        raise ValueError("Coverage register requires a discovery source policy")

    batches, linked_packages = _linked_batches(manifest)
    entries = manifest.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Coverage register contains no entries")

    seen_entry_ids: set[str] = set()
    seen_actors: set[str] = set()
    seen_document_urls: dict[str, str] = {}
    represented_packages: set[str] = set()
    counts: Counter[str] = Counter(total=len(entries))
    queue_counts: Counter[str] = Counter()
    validated_entries: list[dict[str, Any]] = []

    for entry in entries:
        entry_id = entry.get("entry_id")
        if not isinstance(entry_id, str) or not ENTRY_ID_PATTERN.fullmatch(entry_id):
            raise ValueError(f"Invalid coverage entry ID {entry_id!r}")
        if entry_id in seen_entry_ids:
            raise ValueError(f"Duplicate coverage entry ID {entry_id!r}")
        seen_entry_ids.add(entry_id)

        actor_name = entry.get("actor_name")
        if not isinstance(actor_name, str) or not actor_name.strip():
            raise ValueError(f"Coverage entry {entry_id} requires actor_name")
        normalized_actor = " ".join(actor_name.casefold().split())
        if normalized_actor in seen_actors and entry.get("status") != "duplicate":
            raise ValueError(f"Duplicate non-duplicate actor entry {actor_name!r}")
        seen_actors.add(normalized_actor)
        if entry.get("actor_category") not in ACTOR_CATEGORIES:
            raise ValueError(f"Coverage entry {entry_id} has invalid actor_category")

        status = entry.get("status")
        if status not in COVERAGE_STATUSES:
            raise ValueError(f"Coverage entry {entry_id} has invalid status {status!r}")
        priority = entry.get("priority")
        if priority not in PRIORITIES:
            raise ValueError(f"Coverage entry {entry_id} has invalid priority {priority!r}")
        next_action = entry.get("next_action")
        if next_action not in NEXT_ACTIONS_BY_STATUS[status]:
            raise ValueError(
                f"Coverage entry {entry_id} has next_action {next_action!r} invalid for {status}"
            )
        if not entry.get("status_reason"):
            raise ValueError(f"Coverage entry {entry_id} requires status_reason")

        checked_at = _iso_date(entry.get("checked_at"), field=f"{entry_id} checked_at")
        if checked_at > snapshot_date:
            raise ValueError(f"Coverage entry {entry_id} was checked after the snapshot date")
        for optional_date_field in ("submission_date", "published_at"):
            if entry.get(optional_date_field) is not None:
                optional_date = _iso_date(
                    entry[optional_date_field],
                    field=f"{entry_id} {optional_date_field}",
                )
                if optional_date > snapshot_date:
                    raise ValueError(
                        f"Coverage entry {entry_id} {optional_date_field} is after the snapshot date"
                    )
        entry_methods = entry.get("discovery_methods")
        if (
            not isinstance(entry_methods, list)
            or not entry_methods
            or not all(isinstance(method, str) for method in entry_methods)
        ):
            raise ValueError(f"Coverage entry {entry_id} requires discovery_methods")
        unknown_entry_methods = set(entry_methods) - DISCOVERY_METHODS
        if unknown_entry_methods:
            raise ValueError(
                f"Coverage entry {entry_id} uses unknown discovery methods: {sorted(unknown_entry_methods)}"
            )

        institutional_page_url = _https_url(
            entry.get("institutional_page_url"),
            field=f"{entry_id} institutional_page_url",
        )
        document_url = _https_url(
            entry.get("document_url"),
            field=f"{entry_id} document_url",
            required=False,
        )
        if document_url:
            prior_entry = seen_document_urls.get(document_url)
            if prior_entry and status != "duplicate":
                raise ValueError(
                    f"Coverage document URL is reused by {prior_entry} and {entry_id}"
                )
            seen_document_urls[document_url] = entry_id

        ingest_summary = None
        staging_summary = None
        ingest_ref = entry.get("ingest_ref")
        staging_ref = entry.get("staging_ref")
        if status == "ingested":
            if staging_ref is not None:
                raise ValueError(f"Ingested coverage entry {entry_id} must not have staging_ref")
            if not isinstance(ingest_ref, dict):
                raise ValueError(f"Ingested coverage entry {entry_id} requires ingest_ref")
            batch_id = ingest_ref.get("batch_id")
            package_id = ingest_ref.get("package_id")
            package = linked_packages.get(package_id)
            if not package or package.get("batch_id") != batch_id:
                raise ValueError(f"Coverage entry {entry_id} has an invalid ingest_ref")
            if package_id in represented_packages:
                raise ValueError(f"Ingested package {package_id!r} is represented more than once")
            represented_packages.add(package_id)
            if not document_url:
                raise ValueError(f"Ingested coverage entry {entry_id} requires document_url")
            if document_url != json.loads(
                Path(package["package_path"]).read_text(encoding="utf-8")
            ).get("canonical_url"):
                raise ValueError(f"Coverage document URL does not match package {package_id}")
            if not SHA256_PATTERN.fullmatch(package["sha256"]):
                raise ValueError(f"Coverage package {package_id} has an invalid SHA-256")
            ingest_summary = {
                "batch_id": batch_id,
                "package_id": package_id,
                "package_path": package["package_path"],
                "sha256": package["sha256"],
            }
        elif status == "located" and next_action == "review_proposals":
            if ingest_ref is not None:
                raise ValueError(f"Staged coverage entry {entry_id} must not have ingest_ref")
            if not isinstance(staging_ref, dict):
                raise ValueError(f"Staged coverage entry {entry_id} requires staging_ref")
            batch_id = staging_ref.get("batch_id")
            package_id = staging_ref.get("package_id")
            package = linked_packages.get(package_id)
            if not package or package.get("batch_id") != batch_id:
                raise ValueError(f"Coverage entry {entry_id} has an invalid staging_ref")
            if package_id in represented_packages:
                raise ValueError(f"Staged package {package_id!r} is represented more than once")
            represented_packages.add(package_id)
            if not document_url:
                raise ValueError(f"Staged coverage entry {entry_id} requires document_url")
            package_manifest = json.loads(
                Path(package["package_path"]).read_text(encoding="utf-8")
            )
            if document_url != package_manifest.get("canonical_url"):
                raise ValueError(f"Coverage document URL does not match package {package_id}")
            if staging_ref.get("sha256") != package["sha256"]:
                raise ValueError(f"Coverage staging SHA-256 does not match package {package_id}")
            staging_summary = {
                "batch_id": batch_id,
                "package_id": package_id,
                "package_path": package["package_path"],
                "sha256": package["sha256"],
            }
        else:
            if ingest_ref is not None:
                raise ValueError(f"Non-ingested coverage entry {entry_id} must not have ingest_ref")
            if staging_ref is not None:
                raise ValueError(f"Unstaged coverage entry {entry_id} must not have staging_ref")

        if status == "located" and next_action == "acquire_and_hash" and not document_url:
            raise ValueError(
                f"Coverage entry {entry_id} cannot acquire_and_hash without document_url"
            )
        if status == "located" and next_action == "resolve_document_url" and document_url:
            raise ValueError(
                f"Coverage entry {entry_id} already has a document URL to acquire"
            )

        counts[status] += 1
        if next_action != "none":
            queue_counts[next_action] += 1
        validated_entries.append(
            normalize_json_value(
                {
                    "entry_id": entry_id,
                    "actor_name": actor_name,
                    "actor_category": entry["actor_category"],
                    "status": status,
                    "priority": priority,
                    "next_action": next_action,
                    "institutional_page_url": institutional_page_url,
                    "document_url": document_url,
                    "checked_at": checked_at,
                    "ingest": ingest_summary,
                    "staging": staging_summary,
                }
            )
        )

    missing_packages = set(linked_packages) - represented_packages
    if missing_packages:
        raise ValueError(
            f"Linked batch packages missing from coverage register: {sorted(missing_packages)}"
        )
    expected_counts = manifest.get("expected_counts")
    actual_counts = {
        "total": counts["total"],
        **{status: counts[status] for status in sorted(COVERAGE_STATUSES)},
    }
    if expected_counts != actual_counts:
        raise ValueError(
            f"Coverage register counts changed: expected {expected_counts}, found {actual_counts}"
        )

    return normalize_json_value(
        {
            "register_id": register_id,
            "snapshot_date": snapshot_date,
            "status": "valid",
            "coverage": coverage,
            "counts": actual_counts,
            "queue_counts": dict(sorted(queue_counts.items())),
            "linked_batches": batches,
            "entries": validated_entries,
        }
    )


def build_submission_import_queue(path: Path) -> dict[str, Any]:
    """Build a deterministic, non-approving action queue from a valid register."""
    manifest = json.loads(path.read_text(encoding="utf-8"))
    validated = validate_submission_coverage_register(path)
    by_id = {entry["entry_id"]: entry for entry in manifest["entries"]}
    items = [
        {
            "entry_id": entry["entry_id"],
            "actor_name": entry["actor_name"],
            "actor_category": entry["actor_category"],
            "status": entry["status"],
            "priority": entry["priority"],
            "next_action": entry["next_action"],
            "institutional_page_url": entry["institutional_page_url"],
            "document_url": entry.get("document_url"),
            "submission_title": entry.get("submission_title"),
            "submission_date": entry.get("submission_date"),
            "status_reason": entry["status_reason"],
            "staging_ref": entry.get("staging_ref"),
            "notes": entry.get("notes", []),
        }
        for entry in by_id.values()
        if entry["next_action"] != "none"
    ]
    items.sort(
        key=lambda item: (
            PRIORITY_ORDER[item["priority"]],
            item["next_action"],
            item["actor_name"].casefold(),
            item["entry_id"],
        )
    )
    return normalize_json_value(
        {
            "import_queue_version": IMPORT_QUEUE_VERSION,
            "register_id": validated["register_id"],
            "register_snapshot_date": validated["snapshot_date"],
            "controls": {
                "auto_approves_semantic_records": False,
                "requires_hash_before_package_drafting": True,
                "requires_human_claim_review": True,
                "non_inference": validated["coverage"]["non_inference"],
            },
            "counts": {
                "items": len(items),
                "by_action": validated["queue_counts"],
                "by_priority": {
                    priority: sum(item["priority"] == priority for item in items)
                    for priority in ["high", "normal", "low"]
                },
            },
            "items": items,
        }
    )
