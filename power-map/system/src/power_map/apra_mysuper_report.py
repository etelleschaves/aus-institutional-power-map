"""Coverage and integrity report for APRA MySuper product records."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from .db import Database, decode_json, normalize_json_value


def _mysuper_run(connection: Database, scope_id: str) -> dict[str, Any]:
    rows = connection.execute(
        """
        SELECT ir.*, ss.metadata AS snapshot_metadata, ss.sha256 AS snapshot_sha256,
               ss.storage_path AS snapshot_storage_path
        FROM ingest_runs ir
        JOIN source_snapshots ss ON ss.snapshot_id = ir.snapshot_id
        WHERE ir.adapter_name = ? AND ir.status = 'completed'
        ORDER BY ir.completed_at DESC, ir.ingest_run_id DESC
        """,
        ("apra_mysuper_products",),
    ).fetchall()
    for row in rows:
        run = dict(row)
        metadata = decode_json(run["snapshot_metadata"])
        if metadata.get("scope_id") == scope_id or metadata.get("selection_scope_id") == scope_id:
            run["snapshot_metadata"] = metadata
            run["counts"] = decode_json(run["counts"])
            return run
    raise ValueError(f"No completed APRA MySuper product ingest found for scope {scope_id!r}")


def _external_id(connection: Database, entity_id: str, system: str) -> str | None:
    row = connection.execute(
        """
        SELECT value FROM external_identifiers
        WHERE entity_id = ? AND system = ?
        ORDER BY external_identifier_id
        """,
        (entity_id, system),
    ).fetchone()
    return row["value"] if row else None


def build_apra_mysuper_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    generated_at: str,
) -> dict[str, Any]:
    run = _mysuper_run(connection, scope["scope_id"])
    source_rows = connection.execute(
        """
        SELECT source_record_id, source_external_key, proposed_record_type, payload,
               resolution_status, canonical_record_id
        FROM source_records
        WHERE ingest_run_id = ?
        ORDER BY proposed_record_type, source_external_key
        """,
        (run["ingest_run_id"],),
    ).fetchall()
    source_records = []
    for row in source_rows:
        item = dict(row)
        item["payload"] = decode_json(item["payload"])
        source_records.append(item)

    entity_records = [row for row in source_records if row["proposed_record_type"] == "entity"]
    relationship_records = [
        row for row in source_records if row["proposed_record_type"] == "relationship"
    ]
    product_entities: list[dict[str, Any]] = []
    for source in entity_records:
        entity_id = source["canonical_record_id"]
        if not entity_id:
            continue
        row = connection.execute(
            "SELECT * FROM entities WHERE entity_id = ?",
            (entity_id,),
        ).fetchone()
        if not row:
            continue
        product_entities.append(
            {
                "entity_id": entity_id,
                "canonical_name": row["canonical_name"],
                "entity_type": row["entity_type"],
                "entity_subtypes": decode_json(row["entity_subtypes"]),
                "review_status": row["review_status"],
                "pui": _external_id(
                    connection, entity_id, "apra_product_unique_identifier"
                ),
            }
        )

    mappings: list[dict[str, Any]] = []
    for source in relationship_records:
        canonical_id = source["canonical_record_id"]
        if not canonical_id:
            continue
        row = connection.execute(
            """
            SELECT r.*, subject.canonical_name AS rse_name,
                   object.canonical_name AS product_name
            FROM relationships r
            JOIN entities subject ON subject.entity_id = r.subject_id
            JOIN entities object ON object.entity_id = r.object_id
            WHERE r.relationship_id = ?
            """,
            (canonical_id,),
        ).fetchone()
        if not row:
            continue
        qualifiers = decode_json(row["qualifiers"])
        mappings.append(
            {
                "relationship_id": canonical_id,
                "rse_entity_id": row["subject_id"],
                "rse_name": row["rse_name"],
                "rse_registration": _external_id(
                    connection, row["subject_id"], "apra_rse_registration"
                ),
                "predicate": row["predicate"],
                "product_entity_id": row["object_id"],
                "product_name": row["product_name"],
                "pui": _external_id(
                    connection, row["object_id"], "apra_product_unique_identifier"
                ),
                "mysuper_product_type": qualifiers.get("mysuper_product_type"),
                "as_of": qualifiers.get("as_of"),
                "review_status": row["review_status"],
                "confidence": row["confidence"],
            }
        )

    mappings.sort(key=lambda row: (row["rse_registration"] or "", row["pui"] or ""))
    product_entities.sort(key=lambda row: row["pui"] or "")
    product_type_counts = Counter(row["mysuper_product_type"] for row in mappings)
    products_by_rse = Counter(row["rse_entity_id"] for row in mappings)
    product_count_distribution = Counter(products_by_rse.values())
    offers_by_product = Counter(row["product_entity_id"] for row in mappings)
    puis = [row["pui"] for row in product_entities]
    scope_registrations = set(scope["selection"]["rse_registrations"])
    persisted_payload = json.dumps(
        [row["payload"] for row in source_records],
        ensure_ascii=False,
        sort_keys=True,
    )

    open_reviews = connection.execute(
        """
        SELECT COUNT(*) AS count
        FROM review_queue q
        JOIN source_records sr ON sr.source_record_id = q.source_record_id
        WHERE sr.ingest_run_id = ? AND q.status = 'open'
        """,
        (run["ingest_run_id"],),
    ).fetchone()["count"]
    entity_evidence = connection.execute(
        """
        SELECT COUNT(DISTINCT sr.source_record_id) AS count
        FROM source_records sr
        JOIN record_evidence re ON re.record_id = sr.canonical_record_id
        WHERE sr.ingest_run_id = ? AND sr.proposed_record_type = 'entity'
          AND re.record_kind = 'entity'
        """,
        (run["ingest_run_id"],),
    ).fetchone()["count"]
    relationship_evidence = connection.execute(
        """
        SELECT COUNT(DISTINCT sr.source_record_id) AS count
        FROM source_records sr
        JOIN record_evidence re ON re.record_id = sr.canonical_record_id
        WHERE sr.ingest_run_id = ? AND sr.proposed_record_type = 'relationship'
          AND re.record_kind = 'relationship'
        """,
        (run["ingest_run_id"],),
    ).fetchone()["count"]

    expected_products = scope["coverage"]["all_mysuper_products"]
    expected_rses = scope["coverage"]["selected_rses"]
    scoped_product_type_counts = scope.get("selection", {}).get("product_type_counts")
    checks = {
        "product_count_matches_scope": len(entity_records) == expected_products,
        "offer_count_matches_scope": len(relationship_records) == expected_products,
        "rse_count_matches_scope": len(products_by_rse) == expected_rses,
        "product_type_counts_match_scope": (
            scoped_product_type_counts is None
            or dict(sorted(product_type_counts.items())) == scoped_product_type_counts
        ),
        "all_source_records_resolved": all(
            row["resolution_status"] in {"created", "matched"} for row in source_records
        ),
        "all_products_materialised": len(product_entities) == len(entity_records),
        "all_products_are_product_entities": all(
            row["entity_type"] == "product" for row in product_entities
        ),
        "all_products_have_mysuper_subtype": all(
            "mysuper_product" in row["entity_subtypes"] for row in product_entities
        ),
        "all_products_verified": all(
            row["review_status"] == "verified" for row in product_entities
        ),
        "all_puis_present_and_unique": (
            len(puis) == expected_products
            and all(isinstance(value, str) and value for value in puis)
            and len(set(puis)) == len(puis)
        ),
        "all_offers_materialised": len(mappings) == len(relationship_records),
        "all_relationships_use_offers": all(
            row["predicate"] == "OFFERS" for row in mappings
        ),
        "all_offers_verified": all(
            row["review_status"] == "verified" for row in mappings
        ),
        "every_product_has_one_offering_rse": (
            set(offers_by_product) == {row["entity_id"] for row in product_entities}
            and all(count == 1 for count in offers_by_product.values())
        ),
        "all_offering_rses_are_in_scope": {
            row["rse_registration"] for row in mappings
        }
        == scope_registrations,
        "all_products_have_evidence": entity_evidence == len(product_entities),
        "all_offers_have_evidence": relationship_evidence == len(mappings),
        "employer_fields_not_persisted": (
            "Employer Name" not in persisted_payload and "Employer ABN" not in persisted_payload
        ),
        "open_review_items": open_reviews,
    }
    return normalize_json_value(
        {
            "report_version": "0.1.0",
            "report_id": f"apra-mysuper-products-{scope['source']['extract_date']}",
            "generated_at": generated_at,
            "scope_id": scope["scope_id"],
            "source": {
                "snapshot_id": run["snapshot_id"],
                "sha256": run["snapshot_sha256"],
                "storage_path": run["snapshot_storage_path"],
                "worksheet": "MySuper Products!A1:I51",
            },
            "ingest": {
                "ingest_run_id": run["ingest_run_id"],
                "adapter_name": run["adapter_name"],
                "adapter_version": run["adapter_version"],
                "declared_counts": run["counts"],
                "current_resolution_counts": dict(
                    sorted(Counter(row["resolution_status"] for row in source_records).items())
                ),
            },
            "coverage": {
                "canonical_products": len(product_entities),
                "canonical_offers": len(mappings),
                "offering_rses": len(products_by_rse),
                "product_type_counts": dict(sorted(product_type_counts.items())),
                "products_per_rse_distribution": {
                    str(count): rse_count
                    for count, rse_count in sorted(product_count_distribution.items())
                },
            },
            "semantic_boundary": {
                "entity_type": "product",
                "entity_subtype": "mysuper_product",
                "predicate": "OFFERS",
                "identifier_system": "apra_product_unique_identifier",
                "validity": (
                    "Current as of the APRA extract date; no authorisation commencement "
                    "date is inferred."
                ),
                "trustee_relationship": (
                    "No direct trustee-to-product responsibility is asserted from worksheet "
                    "adjacency alone."
                ),
            },
            "checks": checks,
            "products": product_entities,
            "mappings": mappings,
        }
    )


def _cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def report_markdown(report: dict[str, Any]) -> str:
    coverage = report["coverage"]
    lines = [
        "# APRA MySuper product report",
        "",
        f"**Scope:** `{report['scope_id']}`  ",
        f"**Generated:** `{report['generated_at']}`  ",
        f"**Ingest run:** `{report['ingest']['ingest_run_id']}`",
        "",
        "## Result",
        "",
        f"- Canonical MySuper products: **{coverage['canonical_products']}**",
        f"- Verified RSE-to-product `OFFERS` relationships: **{coverage['canonical_offers']}**",
        f"- Offering RSEs: **{coverage['offering_rses']}**",
        f"- Open review items: **{report['checks']['open_review_items']}**",
        "",
        "Products are separate canonical entities identified by APRA Product Unique Identifier. The extract date is an `as_of` qualifier, not an inferred authorisation commencement date.",
        "",
        "## Product types",
        "",
        "| MySuper product type | Products |",
        "|---|---:|",
    ]
    for product_type, count in coverage["product_type_counts"].items():
        lines.append(f"| {_cell(product_type)} | {count} |")
    lines.extend(
        [
            "",
            "## Products per RSE",
            "",
            "| Products offered | RSEs |",
            "|---:|---:|",
        ]
    )
    for product_count, rse_count in coverage["products_per_rse_distribution"].items():
        lines.append(f"| {product_count} | {rse_count} |")
    lines.extend(
        [
            "",
            "## RSE-to-product mappings",
            "",
            "| RSE registration | RSE | Product unique identifier | Product | Type |",
            "|---|---|---|---|---|",
        ]
    )
    for row in report["mappings"]:
        lines.append(
            "| "
            + " | ".join(
                _cell(row[key])
                for key in (
                    "rse_registration",
                    "rse_name",
                    "pui",
                    "product_name",
                    "mysuper_product_type",
                )
            )
            + " |"
        )
    lines.extend(["", "## Integrity checks", ""])
    for name, result in report["checks"].items():
        lines.append(f"- `{name}`: **{result}**")
    lines.append("")
    return "\n".join(lines)


def write_apra_mysuper_report(
    connection: Database,
    *,
    scope: dict[str, Any],
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    report = build_apra_mysuper_report(
        connection,
        scope=scope,
        generated_at=generated_at,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    date = scope["source"]["extract_date"]
    json_path = output_dir / f"apra-mysuper-product-report.{date}.json"
    markdown_path = output_dir / f"apra-mysuper-product-report.{date}.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    markdown_path.write_text(report_markdown(report), encoding="utf-8")
    return {"report": report, "json_path": json_path, "markdown_path": markdown_path}
