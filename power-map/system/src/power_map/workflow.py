"""End-to-end Phase 1 build helpers."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Any, Optional

from .adapters import (
    ApraGovernanceAdapter,
    ApraMySuperAdapter,
    ApraPerformanceResults2021Adapter,
    ApraRseAdapter,
    AustenderContractNoticeAdapter,
    PolicyDocumentAdapter,
    TreasuryConsultationAdapter,
    TreasuryConsultationCaptureAdapter,
)
from .adapters.policy_document import load_policy_package
from .apra_2021_crosswalk import (
    APRA_2021_MYSUPER_REGISTER_URL,
    apra_mysuper_register_metadata,
)
from .apra_2021_product_results import (
    ApraProductResults2021Adapter,
    ApraTestedProducts2021Adapter,
    load_apra_2021_identity_decisions,
)
from .apra_scope import APRA_WORKBOOK_URL, extract_mysuper_scope, registrations_from_scope
from .db import POWER_MAP_ROOT, DatabaseTarget, decode_json, initialize
from .export import write_exports
from .fixture_loader import load_fixture
from .pipeline import ingest_result, register_snapshot
from .review import accept_entity_create
from .snapshot import capture_file


PHASE0_FIXTURE = POWER_MAP_ROOT / "03-pilots" / "fixtures" / "phase0-sample-records.v0.1.0.json"
TEST_FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures"
TREASURY_URL = "https://consult.treasury.gov.au/c2026-763205"


def capture_austender_report_file(
    connection,
    *,
    source_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    """Validate and hash-lock the scoped report without ingesting proposals."""
    adapter = AustenderContractNoticeAdapter()
    result = adapter.parse(source_path.read_bytes())
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_procurement_report_workbook",
        timestamp=retrieved_at,
    )
    return {"manifest": manifest, "result": result}


def load_apra_scope(scope_path: Path) -> dict[str, Any]:
    scope = json.loads(scope_path.read_text(encoding="utf-8"))
    registrations_from_scope(scope)
    return scope


def prepare_apra_scope(
    connection,
    *,
    source_path: Path,
    output_path: Path,
    data_root: Path,
    extract_date: str,
    retrieved_at: str,
) -> dict[str, Any]:
    scope = extract_mysuper_scope(source_path, extract_date=extract_date)
    metadata = {
        "extract_date": extract_date,
        "scope_id": scope["scope_id"],
        "scope_rule": scope["scope_rule"],
        "worksheets": scope["source"]["worksheets"],
        "coverage": scope["coverage"],
        "data_minimisation": scope["data_minimisation"],
    }
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=ApraRseAdapter.catalog_source_id,
        canonical_url=APRA_WORKBOOK_URL,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name="apra_mysuper_scope",
        adapter_version=scope["scope_version"],
        metadata=metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_register_workbook",
        timestamp=retrieved_at,
    )
    scope["source"].update(
        {
            "snapshot_id": manifest["snapshot_id"],
            "evidence_source_id": manifest["evidence_source_id"],
            "storage_path": manifest["storage_path"],
        }
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(scope, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "scope_id": scope["scope_id"],
        "scope_path": output_path.as_posix(),
        "snapshot_id": manifest["snapshot_id"],
        "sha256": manifest["sha256"],
        **scope["coverage"],
    }


def ingest_apra_file(
    connection,
    *,
    source_path: Path,
    data_root: Path,
    retrieved_at: str,
    scope_path: Path | None = None,
) -> dict[str, int]:
    adapter = ApraRseAdapter()
    payload = source_path.read_bytes()
    scope = load_apra_scope(scope_path) if scope_path is not None else None
    result = adapter.parse(
        payload,
        registration_scope=registrations_from_scope(scope) if scope is not None else None,
        selection_scope_id=scope["scope_id"] if scope is not None else None,
    )
    adapter_version = adapter.scoped_version if scope is not None else adapter.version
    if scope is not None:
        result.source_metadata.update(
            {
                "selection_workbook_snapshot_id": scope["source"].get("snapshot_id"),
                "selection_workbook_sha256": scope["source"]["workbook_sha256"],
            }
        )
    content_type = "application/zip" if payload.startswith(b"PK") else "application/xml"
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type=content_type,
        adapter_name=adapter.name,
        adapter_version=adapter_version,
        metadata=result.source_metadata,
    )
    register_snapshot(connection, manifest, source_type="official_register", timestamp=retrieved_at)
    return ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter_version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )


def ingest_apra_governance_file(
    connection,
    *,
    source_path: Path,
    scope_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, int]:
    scope = load_apra_scope(scope_path)
    payload = source_path.read_bytes()
    manifest = _verified_apra_workbook_manifest(
        scope=scope,
        payload=payload,
        data_root=data_root,
        purpose="governance",
    )
    adapter = ApraGovernanceAdapter()
    result = adapter.parse(
        payload,
        registration_scope=registrations_from_scope(scope),
        selection_scope_id=scope["scope_id"],
        extract_date=scope["source"]["extract_date"],
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_register_workbook",
        timestamp=retrieved_at,
    )
    return ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )


def _verified_apra_workbook_manifest(
    *,
    scope: dict[str, Any],
    payload: bytes,
    data_root: Path,
    purpose: str,
) -> dict[str, Any]:
    digest = hashlib.sha256(payload).hexdigest()
    if digest != scope["source"]["workbook_sha256"]:
        raise ValueError(f"APRA {purpose} workbook hash does not match the scope manifest")
    snapshot_id = scope["source"].get("snapshot_id")
    if not snapshot_id:
        raise ValueError("APRA scope does not identify its archived workbook snapshot")
    manifest_path = data_root / "manifests" / f"{snapshot_id}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["sha256"] != digest or manifest["storage_path"] != scope["source"].get(
        "storage_path"
    ):
        raise ValueError("Archived APRA workbook manifest does not match the scope manifest")
    return manifest


def ingest_apra_mysuper_file(
    connection,
    *,
    source_path: Path,
    scope_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, int]:
    scope = load_apra_scope(scope_path)
    payload = source_path.read_bytes()
    manifest = _verified_apra_workbook_manifest(
        scope=scope,
        payload=payload,
        data_root=data_root,
        purpose="MySuper product",
    )
    adapter = ApraMySuperAdapter()
    result = adapter.parse(
        payload,
        registration_scope=registrations_from_scope(scope),
        selection_scope_id=scope["scope_id"],
        extract_date=scope["source"]["extract_date"],
        expected_product_count=scope["coverage"]["all_mysuper_products"],
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_register_workbook",
        timestamp=retrieved_at,
    )
    return ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )


def ingest_treasury_file(
    connection,
    *,
    source_path: Path,
    canonical_url: str,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, int]:
    adapter = TreasuryConsultationAdapter()
    result = adapter.parse(source_path.read_bytes(), canonical_url=canonical_url)
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=canonical_url,
        retrieved_at=retrieved_at,
        content_type="text/html",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(connection, manifest, source_type="consultation_page", timestamp=retrieved_at)
    return ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )


def ingest_policy_document_file(
    connection,
    *,
    source_path: Path,
    package_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    adapter = PolicyDocumentAdapter()
    package = load_policy_package(package_path)
    payload = source_path.read_bytes()
    result = adapter.parse(payload, package=package)
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=package["catalog_source_id"],
        canonical_url=package["canonical_url"],
        retrieved_at=retrieved_at,
        content_type="application/pdf",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type=package.get("source_type", "official_publication"),
        timestamp=retrieved_at,
    )
    counts = ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )
    return {
        "package_id": package["package_id"],
        "manifest": manifest,
        "processing": {
            "adapter_name": adapter.name,
            "adapter_version": adapter.version,
            "source_metadata": result.source_metadata,
        },
        "counts": counts,
    }


def ingest_treasury_capture_file(
    connection,
    *,
    source_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    adapter = TreasuryConsultationCaptureAdapter()
    result = adapter.parse(source_path.read_bytes())
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type="application/json",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(connection, manifest, source_type="consultation_page", timestamp=retrieved_at)
    counts = ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )
    return {"scope_id": adapter.scope_id, "manifest": manifest, "counts": counts}


def ingest_apra_performance_results_2021_file(
    connection,
    *,
    source_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    adapter = ApraPerformanceResults2021Adapter()
    result = adapter.parse(source_path.read_bytes())
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_performance_results_workbook",
        timestamp=retrieved_at,
    )
    counts = ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )
    return {"scope_id": adapter.scope_id, "manifest": manifest, "counts": counts}


def capture_apra_mysuper_register_2021_file(
    connection,
    *,
    source_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    """Validate and hash-lock APRA's identifier-bearing 30 August 2021 register."""
    payload = source_path.read_bytes()
    metadata = {
        "as_of": "2021-08-30",
        **apra_mysuper_register_metadata(payload),
    }
    if metadata["row_count"] != 93 or metadata["unique_product_identifier_count"] != 87:
        raise ValueError(
            "APRA 30 August 2021 register controls failed; expected 93 rows and 87 unique PUIs"
        )
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id="src-apra-mysuper-register-2021",
        canonical_url=APRA_2021_MYSUPER_REGISTER_URL,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name="apra_mysuper_historical_register_2021",
        adapter_version="0.1.0",
        metadata=metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_historical_register_workbook",
        timestamp=retrieved_at,
    )
    return {"manifest": manifest, "metadata": metadata}


def ingest_apra_tested_products_2021_file(
    connection,
    *,
    source_path: Path,
    decisions_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    """Ingest approved tested-product identities from the historical APRA register."""
    decisions = load_apra_2021_identity_decisions(decisions_path)
    adapter = ApraTestedProducts2021Adapter(decisions)
    result = adapter.parse(source_path.read_bytes())
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_historical_register_workbook",
        timestamp=retrieved_at,
    )
    counts = ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )
    return {"scope_id": adapter.scope_id, "manifest": manifest, "counts": counts}


def ingest_apra_product_results_2021_file(
    connection,
    *,
    source_path: Path,
    decisions_path: Path,
    data_root: Path,
    retrieved_at: str,
) -> dict[str, Any]:
    """Ingest approved per-product 2021 APRA performance-test result events."""
    decisions = load_apra_2021_identity_decisions(decisions_path)
    adapter = ApraProductResults2021Adapter(decisions)
    result = adapter.parse(source_path.read_bytes())
    manifest = capture_file(
        source_path,
        data_root=data_root,
        catalog_source_id=adapter.catalog_source_id,
        canonical_url=adapter.canonical_url,
        retrieved_at=retrieved_at,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        metadata=result.source_metadata,
    )
    register_snapshot(
        connection,
        manifest,
        source_type="official_performance_results_workbook",
        timestamp=retrieved_at,
    )
    counts = ingest_result(
        connection,
        adapter_name=adapter.name,
        adapter_version=adapter.version,
        manifest=manifest,
        result=result,
        timestamp=retrieved_at,
    )
    return {"scope_id": adapter.scope_id, "manifest": manifest, "counts": counts}


def _review_item_for_name(connection, canonical_name: str) -> str:
    rows = connection.execute(
        "SELECT queue_item_id, payload FROM review_queue WHERE status = 'open' AND queue_type = 'identity'"
    ).fetchall()
    for row in rows:
        payload = decode_json(row["payload"])
        if payload["candidate"].get("canonical_name") == canonical_name:
            return row["queue_item_id"]
    raise ValueError(f"No open identity review item for {canonical_name}")


def build_demo(
    *,
    database_target: DatabaseTarget,
    data_root: Path,
    output_dir: Path,
    timestamp: str = "2026-09-10T15:00:00Z",
    snapshot_date: str = "2026-09-10",
    schema: Optional[str] = None,
) -> dict[str, Any]:
    if isinstance(database_target, Path) and database_target.exists():
        raise FileExistsError(f"Refusing to overwrite existing database: {database_target}")
    connection = initialize(database_target, timestamp=timestamp, schema=schema)
    try:
        existing_entities = connection.execute("SELECT COUNT(*) AS count FROM entities").fetchone()["count"]
        if existing_entities:
            raise ValueError("The demonstration requires an empty canonical entity store")
        load_fixture(connection, PHASE0_FIXTURE)
        apra_counts = ingest_apra_file(
            connection,
            source_path=TEST_FIXTURES / "apra-rse-register-sample.xml",
            data_root=data_root,
            retrieved_at=timestamp,
        )
        treasury_counts = ingest_treasury_file(
            connection,
            source_path=TEST_FIXTURES / "treasury-performance-test-consultation-sample.html",
            canonical_url=TREASURY_URL,
            data_root=data_root,
            retrieved_at=timestamp,
        )
        australian_super_review = _review_item_for_name(connection, "AustralianSuper")
        created_entity_id = accept_entity_create(
            connection,
            australian_super_review,
            reviewer="phase1-fixture-reviewer",
            timestamp=timestamp,
            notes="Accepted against the APRA RSE registration identifier for the deterministic Phase 1 fixture.",
        )
        exported = write_exports(
            connection,
            output_dir=output_dir,
            snapshot_date=snapshot_date,
            generated_at=timestamp,
        )
        return {
            "apra_counts": apra_counts,
            "treasury_counts": treasury_counts,
            "created_entity_id": created_entity_id,
            "sha256": exported["sha256"],
            "canonical_path": exported["canonical_path"].as_posix(),
            "audit_path": exported["audit_path"].as_posix(),
        }
    finally:
        connection.close()
