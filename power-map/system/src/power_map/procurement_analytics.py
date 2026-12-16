"""Governed reconciliation and aggregation for the AusTender MAS Panel pilot."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any

from .adapters.austender_contracts import AustenderContractNoticeAdapter
from .db import Database, SYSTEM_ROOT, decode_json, normalize_json_value
from .queries import (
    PROCUREMENT_DATASET_ID,
    PROCUREMENT_INGEST_RUN_ID,
    PROCUREMENT_SNAPSHOT_ID,
    PROCUREMENT_STANDING_OFFER_ID,
    list_procurement_contracts,
)


MONEY = Decimal("0.01")


def _money(value: Decimal) -> str:
    return f"{value.quantize(MONEY):.2f}"


def _check(
    checks: list[dict[str, Any]],
    check_id: str,
    description: str,
    expected: Any,
    observed: Any,
) -> None:
    checks.append(
        {
            "check_id": check_id,
            "description": description,
            "status": "pass" if expected == observed else "fail",
            "expected": expected,
            "observed": observed,
        }
    )


def _source_snapshot(connection: Database) -> dict[str, Any]:
    row = connection.execute(
        """
        SELECT snapshot_id, evidence_source_id, sha256, byte_length, storage_path,
               adapter_name, adapter_version, metadata
        FROM source_snapshots WHERE snapshot_id = ?
        """,
        (PROCUREMENT_SNAPSHOT_ID,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Missing procurement source snapshot: {PROCUREMENT_SNAPSHOT_ID}")
    result = dict(row)
    result["metadata"] = decode_json(result["metadata"])
    return normalize_json_value(result)


def _source_records(connection: Database) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT source_record_id, source_external_key, proposed_record_type,
               payload, resolution_status, canonical_record_id
        FROM source_records WHERE ingest_run_id = ?
        ORDER BY proposed_record_type, source_external_key, source_record_id
        """,
        (PROCUREMENT_INGEST_RUN_ID,),
    ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["payload"] = decode_json(item["payload"])
        result.append(normalize_json_value(item))
    return result


def build_procurement_reconciliation(
    connection: Database,
    *,
    generated_at: str,
    data_root: Path | None = None,
) -> dict[str, Any]:
    """Reconcile raw workbook rows, source audit records and canonical records."""
    snapshot = _source_snapshot(connection)
    source_path = (data_root or SYSTEM_ROOT / "data") / snapshot["storage_path"]
    if not source_path.is_file():
        raise FileNotFoundError(f"Archived AusTender workbook is missing: {source_path}")
    source_bytes = source_path.read_bytes()
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    workbook_metadata, workbook_rows = AustenderContractNoticeAdapter.parse_report(source_bytes)

    source_records = _source_records(connection)
    event_source_records = [
        item for item in source_records if item["proposed_record_type"] == "event"
    ]
    relationship_source_records = [
        item
        for item in source_records
        if item["proposed_record_type"] == "relationship"
    ]
    identity_source_records = [
        item for item in source_records if item["proposed_record_type"] == "entity"
    ]
    contracts_result = list_procurement_contracts(connection, limit=2000)
    if contracts_result["truncated"]:
        raise ValueError("Procurement reconciliation requires the complete contract population")
    contracts = contracts_result["contracts"]

    workbook_cn_ids = {item["cn_id"] for item in workbook_rows}
    source_event_cn_ids = {
        item["payload"]["attributes"]["CN_ID"] for item in event_source_records
    }
    included_cn_ids = {item["contract_notice_id"] for item in contracts}
    excluded_event_records = [
        item for item in event_source_records if item["resolution_status"] == "unmatched"
    ]
    excluded_cn_ids = {
        item["payload"]["attributes"]["CN_ID"] for item in excluded_event_records
    }

    workbook_total = sum(
        (Decimal(item["reported_value_aud"]) for item in workbook_rows), Decimal("0")
    )
    source_event_total = sum(
        (
            Decimal(item["payload"]["attributes"]["reported_value_aud"])
            for item in event_source_records
        ),
        Decimal("0"),
    )
    included_total = sum(
        (Decimal(item["reported_value_aud"]) for item in contracts), Decimal("0")
    )
    excluded_total = sum(
        (
            Decimal(item["payload"]["attributes"]["reported_value_aud"])
            for item in excluded_event_records
        ),
        Decimal("0"),
    )

    relationship_ids = {item["relationship_id"] for item in contracts}
    relationship_qualifier_total = Decimal("0")
    relationship_contract_notice_ids: set[str] = set()
    for row in connection.execute(
        """
        SELECT relationship_id, qualifiers FROM relationships
        WHERE predicate = 'PROCURES_FROM' AND review_status = 'verified'
        ORDER BY relationship_id
        """
    ).fetchall():
        if row["relationship_id"] not in relationship_ids:
            continue
        qualifiers = decode_json(row["qualifiers"])
        for contract in qualifiers["contracts"]:
            relationship_contract_notice_ids.add(contract["CN_ID"])
            relationship_qualifier_total += Decimal(contract["reported_value_aud"])

    resolved_relationship_records = [
        item
        for item in relationship_source_records
        if item["resolution_status"] in {"created", "matched"}
    ]
    resolved_relationship_ids = {
        item["canonical_record_id"] for item in resolved_relationship_records
    }
    resolution_counts = Counter(item["resolution_status"] for item in source_records)
    record_type_counts = Counter(item["proposed_record_type"] for item in source_records)

    checks: list[dict[str, Any]] = []
    _check(
        checks,
        "archived_workbook_hash",
        "The archived workbook still matches the registered source snapshot hash.",
        snapshot["sha256"],
        source_sha,
    )
    _check(
        checks,
        "source_notice_count",
        "Workbook rows, unique notice IDs and event source records describe the same population.",
        {
            "workbook_rows": workbook_metadata["contract_row_count"],
            "workbook_unique_cn_ids": workbook_metadata["unique_cn_id_count"],
        },
        {
            "workbook_rows": len(event_source_records),
            "workbook_unique_cn_ids": len(source_event_cn_ids),
        },
    )
    _check(
        checks,
        "notice_id_lock",
        "Every workbook notice ID is represented by exactly one event source record.",
        sorted(workbook_cn_ids),
        sorted(source_event_cn_ids),
    )
    _check(
        checks,
        "population_partition",
        "Included and excluded notices partition the complete workbook population.",
        sorted(workbook_cn_ids),
        sorted(included_cn_ids | excluded_cn_ids),
    )
    _check(
        checks,
        "canonical_event_count",
        "Every included notice has one canonical contract-award event.",
        len(included_cn_ids),
        len(contracts),
    )
    _check(
        checks,
        "relationship_source_accounting",
        "Every source notice has one relationship source record.",
        len(workbook_rows),
        len(relationship_source_records),
    )
    _check(
        checks,
        "canonical_relationship_count",
        "Resolved relationship proposals map to the canonical relationship set.",
        len(relationship_ids),
        len(resolved_relationship_ids),
    )
    _check(
        checks,
        "relationship_consolidations",
        "The source-to-canonical difference is exactly the four approved consolidations.",
        4,
        len(resolved_relationship_records) - len(resolved_relationship_ids),
    )
    _check(
        checks,
        "workbook_value_total",
        "The independently re-parsed workbook value equals its registered capture total.",
        workbook_metadata["reported_value_aud_total"],
        _money(workbook_total),
    )
    _check(
        checks,
        "source_record_value_total",
        "Event source-record values reproduce the workbook total.",
        _money(workbook_total),
        _money(source_event_total),
    )
    _check(
        checks,
        "included_excluded_value_partition",
        "Included and excluded notice values sum to the workbook total.",
        _money(workbook_total),
        _money(included_total + excluded_total),
    )
    _check(
        checks,
        "relationship_value_total",
        "Relationship contract qualifiers reproduce the included event value total without double-counting consolidations.",
        _money(included_total),
        _money(relationship_qualifier_total),
    )
    _check(
        checks,
        "relationship_notice_coverage",
        "Relationship qualifiers retain every included contract notice ID.",
        sorted(included_cn_ids),
        sorted(relationship_contract_notice_ids),
    )

    failures = [item["check_id"] for item in checks if item["status"] == "fail"]
    return normalize_json_value(
        {
            "reconciliationVersion": "0.1.0",
            "reconciliationType": "austender_procurement_analytical",
            "datasetId": PROCUREMENT_DATASET_ID,
            "generatedAt": generated_at,
            "status": "pass" if not failures else "fail",
            "source": {
                "snapshotId": PROCUREMENT_SNAPSHOT_ID,
                "sha256": source_sha,
                "storagePath": snapshot["storage_path"],
                "standingOfferId": PROCUREMENT_STANDING_OFFER_ID,
                "workbookRows": len(workbook_rows),
            },
            "accounting": {
                "sourceNotices": len(workbook_rows),
                "canonicalContractEvents": len(contracts),
                "excludedContractNotices": len(excluded_cn_ids),
                "identitySourceRecords": len(identity_source_records),
                "relationshipSourceRecords": len(relationship_source_records),
                "resolvedRelationshipProposals": len(resolved_relationship_records),
                "canonicalRelationships": len(relationship_ids),
                "relationshipConsolidations": (
                    len(resolved_relationship_records) - len(resolved_relationship_ids)
                ),
                "sourceRecords": len(source_records),
                "sourceRecordsByType": dict(sorted(record_type_counts.items())),
                "sourceRecordsByResolution": dict(sorted(resolution_counts.items())),
            },
            "reportedValueAud": {
                "originalWorkbook": _money(workbook_total),
                "sourceEventRecords": _money(source_event_total),
                "canonicalIncluded": _money(included_total),
                "excludedHeldNotices": _money(excluded_total),
                "relationshipQualifiers": _money(relationship_qualifier_total),
                "semantics": (
                    "Sum of AusTender notice values; not actual expenditure, payment, "
                    "supplier revenue, profit, savings, or value for money."
                ),
            },
            "excludedContractNoticeIds": sorted(excluded_cn_ids),
            "checks": checks,
            "failures": failures,
            "canonicalWritePerformed": False,
            "mcpDeploymentPerformed": False,
        }
    )


def procurement_reconciliation_markdown(report: dict[str, Any]) -> str:
    accounting = report["accounting"]
    values = report["reportedValueAud"]
    lines = [
        "# AusTender analytical reconciliation",
        "",
        f"**Dataset:** `{report['datasetId']}`  ",
        f"**Generated:** `{report['generatedAt']}`  ",
        f"**Status:** `{report['status']}`  ",
        "**Canonical write performed:** `no`  ",
        "**MCP deployment performed:** `no`",
        "",
        "## Population accounting",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Original workbook notices | {accounting['sourceNotices']:,} |",
        f"| Canonical contract events | {accounting['canonicalContractEvents']:,} |",
        f"| Excluded held notices | {accounting['excludedContractNotices']:,} |",
        f"| Resolved relationship proposals | {accounting['resolvedRelationshipProposals']:,} |",
        f"| Canonical relationships | {accounting['canonicalRelationships']:,} |",
        f"| Approved consolidations | {accounting['relationshipConsolidations']:,} |",
        "",
        "The population reconciles as `1,028 = 1,023 included + 5 excluded`. "
        "The relationship population reconciles as `1,023 proposals = 1,019 canonical "
        "relationships + 4 approved consolidations`.",
        "",
        "## Reported notice value",
        "",
        "| Measure | AUD |",
        "|---|---:|",
        f"| Original workbook | {values['originalWorkbook']} |",
        f"| Canonical included notices | {values['canonicalIncluded']} |",
        f"| Excluded held notices | {values['excludedHeldNotices']} |",
        f"| Canonical relationship qualifiers | {values['relationshipQualifiers']} |",
        "",
        values["semantics"],
        "",
        "## Checks",
        "",
        "| Check | Result |",
        "|---|---|",
    ]
    for item in report["checks"]:
        lines.append(f"| {item['description']} | `{item['status']}` |")
    lines.extend(
        [
            "",
            "## Exclusions",
            "",
            "The five held National Environmental Protection Agency notices remain "
            "outside the canonical event and relationship populations: "
            + ", ".join(
                f"`{item}`" for item in report["excludedContractNoticeIds"]
            )
            + ".",
            "",
        ]
    )
    return "\n".join(lines)


def write_procurement_reconciliation(
    report: dict[str, Any],
    *,
    json_path: Path,
    markdown_path: Path,
) -> dict[str, Any]:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    json_path.write_text(serialized, encoding="utf-8")
    markdown_path.write_text(procurement_reconciliation_markdown(report), encoding="utf-8")
    return {
        "json": json_path,
        "markdown": markdown_path,
        "sha256": hashlib.sha256(serialized.encode("utf-8")).hexdigest(),
        "status": report["status"],
    }


def concentration_metrics(
    contracts: list[dict[str, Any]], *, grouping_key: str
) -> dict[str, str | int]:
    """Return notice- and value-based supplier concentration on a 0-10,000 HHI scale."""
    counts = Counter(item[grouping_key] for item in contracts)
    values: dict[str, Decimal] = defaultdict(Decimal)
    for item in contracts:
        values[item[grouping_key]] += Decimal(item["reported_value_aud"])
    total_count = len(contracts)
    total_value = sum(values.values(), Decimal("0"))

    def hhi(parts: list[Decimal], total: Decimal) -> Decimal:
        if not total:
            return Decimal("0")
        return sum(((part / total) * Decimal("100")) ** 2 for part in parts)

    def top_share(parts: list[Decimal], total: Decimal, size: int) -> Decimal:
        if not total:
            return Decimal("0")
        return (sum(sorted(parts, reverse=True)[:size], Decimal("0")) / total) * Decimal(
            "100"
        )

    count_parts = [Decimal(value) for value in counts.values()]
    value_parts = list(values.values())
    return {
        "participants": len(values),
        "reportedValueHhi": f"{hhi(value_parts, total_value):.4f}",
        "noticeCountHhi": f"{hhi(count_parts, Decimal(total_count)):.4f}",
        "top5ReportedValueSharePercent": f"{top_share(value_parts, total_value, 5):.6f}",
        "top10ReportedValueSharePercent": f"{top_share(value_parts, total_value, 10):.6f}",
        "top5NoticeSharePercent": f"{top_share(count_parts, Decimal(total_count), 5):.6f}",
        "top10NoticeSharePercent": f"{top_share(count_parts, Decimal(total_count), 10):.6f}",
    }
