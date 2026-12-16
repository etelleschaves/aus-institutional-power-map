"""Application read models composed from the shared canonical query contract."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any, Optional

from .db import Database, decode_json, normalize_json_value
from .queries import (
    PROCUREMENT_CONTROLS,
    PROCUREMENT_DATASET_ID,
    PROCUREMENT_INGEST_RUN_ID,
    PROCUREMENT_SNAPSHOT_ID,
    PROCUREMENT_STANDING_OFFER_ID,
    get_actor_positions,
    get_entity_profile,
    get_record_evidence_refs,
    list_historical_product_outcomes,
    list_procurement_contracts,
    get_reform_components,
    trace_claim_evidence,
)
from .procurement_analytics import (
    build_procurement_reconciliation,
    concentration_metrics,
)


ACTOR_TYPE_LABELS = {
    "advocacy_network": "Advocacy network",
    "consumer_advocacy_organisation": "Consumer advocate",
    "industry_peak_body": "Industry peak",
    "joint_policy_submission": "Joint submission",
    "professional_body": "Professional body",
    "research_institute": "Research institute",
    "superannuation_entity": "Super fund",
}


def _type_label(entity_type: str, subtypes: list[str]) -> str:
    key = subtypes[0] if subtypes else entity_type
    return ACTOR_TYPE_LABELS.get(key, key.replace("_", " ").title())


def build_reform_position_explorer_model(
    connection: Database,
    reform_id: str,
    *,
    snapshot_date: str,
    snapshot_sha256: str,
    as_of: Optional[str] = None,
) -> dict[str, Any]:
    """Compose the explorer payload from the same operations exposed through MCP.

    This is intentionally transport-neutral. A future authenticated HTTP layer can
    serialize the result without changing the application-facing contract.
    """
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", snapshot_date):
        raise ValueError("snapshot_date must use YYYY-MM-DD")
    if not re.fullmatch(r"[a-f0-9]{64}", snapshot_sha256):
        raise ValueError("snapshot_sha256 must be 64 lowercase hexadecimal characters")

    component_result = get_reform_components(connection, reform_id)
    position_result = get_actor_positions(
        connection,
        reform_id,
        as_of=as_of,
        limit=200,
    )
    if position_result["truncated"]:
        raise ValueError(
            "The reform has more than 200 matching positions; the explorer contract requires pagination before generation"
        )

    actor_ids = sorted(
        {position["actor_id"] for position in position_result["positions"]},
        key=lambda actor_id: next(
            position["actor_name"]
            for position in position_result["positions"]
            if position["actor_id"] == actor_id
        ).casefold(),
    )
    actors = []
    actor_profiles: dict[str, dict[str, Any]] = {}
    for actor_id in actor_ids:
        profile = get_entity_profile(
            connection,
            actor_id,
            as_of=as_of,
            relationship_limit=1,
            event_limit=1,
            claim_limit=1,
        )["entity"]
        actor_profiles[actor_id] = profile
        actors.append(
            {
                "actorId": actor_id,
                "name": profile["canonical_name"],
                "aliases": [alias["name"] for alias in profile["aliases"]],
                "entityType": profile["entity_type"],
                "entitySubtypes": profile["entity_subtypes"],
                "type": _type_label(profile["entity_type"], profile["entity_subtypes"]),
            }
        )

    evidence_anchor_count = 0
    claims = []
    for position in position_result["positions"]:
        trace = trace_claim_evidence(connection, position["claim_id"])
        if not trace["evidence"]:
            raise ValueError(f"Verified claim has no evidence: {position['claim_id']}")
        evidence = []
        for item in trace["evidence"]:
            evidence.append(
                {
                    "evidenceSourceId": item["evidence_source_id"],
                    "anchorId": item["anchor_id"],
                    "locator": item["locator"],
                    "paraphrase": item["paraphrase"],
                    "excerpt": item.get("text_excerpt"),
                    "sourceTitle": item["source_title"],
                    "publisher": item["publisher"],
                    "sourceUrl": item["source_link"],
                    "contentHash": item.get("content_hash"),
                    "publishedAt": item.get("published_at"),
                    "retrievedAt": item["retrieved_at"],
                }
            )
        evidence.sort(key=lambda item: (item["evidenceSourceId"], item["locator"], item["anchorId"]))
        evidence_anchor_count += len(evidence)
        profile = actor_profiles[position["actor_id"]]
        claims.append(
            {
                "claimId": position["claim_id"],
                "actorId": position["actor_id"],
                "actorName": position["actor_name"],
                "actorAliases": [alias["name"] for alias in profile["aliases"]],
                "actorType": _type_label(profile["entity_type"], profile["entity_subtypes"]),
                "componentId": position["component_id"],
                "componentKey": position["component_key"],
                "componentName": position["component_name"],
                "submissionEventId": position["submission_event_id"],
                "submissionEventName": position["submission_event_name"],
                "submissionDate": position["submission_date"],
                "stance": position["stance"],
                "statement": position["statement"],
                "reasons": position["reasons"],
                "claimKind": position["claim_kind"],
                "assertionType": position["assertion_type"],
                "confidence": position["confidence"],
                "reviewStatus": "verified",
                "validFrom": position["valid_from"],
                "validTo": position["valid_to"],
                "evidence": evidence,
            }
        )

    components = [
        {
            "componentId": component["component_id"],
            "key": component["component_key"],
            "name": component["name"],
            "description": component["description"],
            "sortOrder": component["sort_order"],
            "definitionEvidence": {
                "evidenceSourceId": component["evidence_source_id"],
                "anchorId": component["source_anchor_id"],
                "locator": component["source_locator"],
                "sourceUrl": component["source_url"],
            },
        }
        for component in component_result["components"]
    ]
    reform = component_result["reform"]
    return normalize_json_value(
        {
            "schemaVersion": "0.2.0",
            "snapshotDate": snapshot_date,
            "snapshotSha256": snapshot_sha256,
            "dataSource": {
                "kind": "canonical_query_contract",
                "reformId": reform_id,
                "asOf": as_of,
                "operations": [
                    "get_reform_components",
                    "get_actor_positions",
                    "get_entity_profile",
                    "trace_claim_evidence",
                ],
            },
            "reform": {
                "reformId": reform_id,
                "title": reform["canonical_name"],
                "subtitle": "Verified public institutional positions",
            },
            "stats": {
                "actors": len(actors),
                "claims": len(claims),
                "components": len(components),
                "evidenceAnchors": evidence_anchor_count,
            },
            "components": components,
            "actors": actors,
            "claims": claims,
            "controls": position_result["controls"],
        }
    )


def _validate_snapshot_metadata(snapshot_date: str, snapshot_sha256: str) -> None:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", snapshot_date):
        raise ValueError("snapshot_date must use YYYY-MM-DD")
    if not re.fullmatch(r"[a-f0-9]{64}", snapshot_sha256):
        raise ValueError("snapshot_sha256 must be 64 lowercase hexadecimal characters")


def _historical_evidence_model(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "evidenceKind": item["evidence_kind"],
        "evidenceSourceId": item["evidence_source_id"],
        "anchorId": item.get("anchor_id") or None,
        "anchorType": item.get("anchor_type"),
        "locator": item.get("locator"),
        "paraphrase": item.get("paraphrase"),
        "sourceType": item["source_type"],
        "sourceTitle": item["source_title"],
        "publisher": item["publisher"],
        "sourceUrl": item["source_link"],
        "contentHash": item.get("content_hash"),
        "publishedAt": item.get("published_at"),
        "retrievedAt": item["retrieved_at"],
        "archivedLocation": item.get("archived_location"),
    }


def _historical_outcome_model(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "eventId": item["event_id"],
        "eventDate": item["event_date"],
        "productId": item["product_id"],
        "productUniqueIdentifier": item["product_unique_identifier"],
        "historicalProductName": item["historical_product_name"],
        "canonicalProductName": item["canonical_product_name"],
        "currentProductName": item["current_product_name"],
        "canonicalProductStatus": item["canonical_product_status"],
        "currentPresence": item["current_presence"],
        "historicalProductType": item["historical_product_type"],
        "historicalRse": item["historical_rse"],
        "historicalResultSourceRow": item["historical_result_source_row"],
        "result": item["result"],
        "publishedResultIndicator": item["published_result_indicator"],
        "passDueToShortHistory": item["pass_due_to_short_history"],
        "identity": {
            "decisionSet": item["identity_decision_set"],
            "matchMethod": item["identity_match_method"],
            "confidence": item["confidence"],
        },
        "evidence": [_historical_evidence_model(evidence) for evidence in item["evidence"]],
    }


def build_historical_product_outcomes_model(
    connection: Database,
    *,
    snapshot_date: str,
    snapshot_sha256: str,
) -> dict[str, Any]:
    """Build the complete APRA 2021 outcome/continuity application payload."""
    _validate_snapshot_metadata(snapshot_date, snapshot_sha256)
    result = list_historical_product_outcomes(connection, limit=200)
    if result["truncated"]:
        raise ValueError("Historical outcome read model requires all matching records")
    outcomes = [_historical_outcome_model(item) for item in result["outcomes"]]
    normalized_results = Counter(item["result"] for item in outcomes)
    presence = Counter(item["currentPresence"] for item in outcomes)
    match_methods = Counter(item["identity"]["matchMethod"] for item in outcomes)
    confidence = Counter(item["identity"]["confidence"] for item in outcomes)
    product_types = Counter(item["historicalProductType"] for item in outcomes)
    evidence_anchor_count = sum(
        1 for item in outcomes for evidence in item["evidence"] if evidence["anchorId"]
    )
    return normalize_json_value(
        {
            "schemaVersion": "0.1.0",
            "snapshotDate": snapshot_date,
            "snapshotSha256": snapshot_sha256,
            "dataSource": {
                "kind": "canonical_query_contract",
                "datasetId": result["dataset_id"],
                "operations": [
                    "list_historical_product_outcomes",
                    "get_historical_product_outcome",
                ],
            },
            "collection": {
                "title": "APRA 2021 MySuper performance-test product outcomes",
                "eventDate": "2021-08-31",
                "description": (
                    "Verified product-level results linked through approved contemporary "
                    "Product Unique Identifiers and compared with the current canonical snapshot."
                ),
            },
            "stats": {
                "total": len(outcomes),
                "pass": normalized_results["pass"],
                "fail": normalized_results["fail"],
                "passDueToShortHistory": sum(
                    1 for item in outcomes if item["passDueToShortHistory"]
                ),
                "presentInCurrentSnapshot": presence["present_in_current_snapshot"],
                "notPresentInCurrentSnapshot": presence[
                    "not_present_in_current_snapshot"
                ],
                "exactNameMappings": match_methods["exact_fund_and_product_name"],
                "reviewedLabelVariants": len(outcomes)
                - match_methods["exact_fund_and_product_name"],
                "highConfidenceMappings": confidence["high"],
                "mediumConfidenceMappings": confidence["medium"],
                "evidenceAnchors": evidence_anchor_count,
            },
            "filterValues": {
                "results": sorted(normalized_results),
                "currentPresence": sorted(presence),
                "productTypes": sorted(product_types),
                "matchConfidence": sorted(confidence),
            },
            "outcomes": outcomes,
            "controls": result["controls"],
        }
    )


def _procurement_evidence_model(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "evidenceSourceId": item["evidence_source_id"],
        "anchorId": item["anchor_id"],
        "anchorType": item["anchor_type"],
        "locator": item["locator"],
        "paraphrase": item["paraphrase"],
        "sourceType": item["source_type"],
        "sourceTitle": item["source_title"],
        "publisher": item["publisher"],
        "sourceUrl": item["source_url"],
        "contentHash": item["content_hash"],
        "reviewStatus": item["source_review_status"],
    }


def _percent(part: Decimal, total: Decimal) -> str:
    if not total:
        return "0.000000"
    return f"{(part / total) * Decimal('100'):.6f}"


def build_procurement_landscape_model(
    connection: Database,
    *,
    snapshot_date: str,
    snapshot_sha256: str,
    generated_at: str,
) -> dict[str, Any]:
    """Build the complete, evidence-linked MAS Panel procurement read model."""
    _validate_snapshot_metadata(snapshot_date, snapshot_sha256)
    reconciliation = build_procurement_reconciliation(
        connection, generated_at=generated_at
    )
    if reconciliation["status"] != "pass":
        raise ValueError(
            "Procurement read model requires a passing analytical reconciliation"
        )
    result = list_procurement_contracts(connection, limit=2000)
    if result["truncated"]:
        raise ValueError("Procurement read model requires the complete contract population")
    raw_contracts = result["contracts"]
    total_value = sum(
        (Decimal(item["reported_value_aud"]) for item in raw_contracts),
        Decimal("0"),
    )

    contracts = []
    for item in raw_contracts:
        contracts.append(
            {
                "contractNoticeId": item["contract_notice_id"],
                "eventId": item["event_id"],
                "relationshipId": item["relationship_id"],
                "agencyId": item["agency_id"],
                "agencyName": item["agency_name"],
                "supplierId": item["supplier_id"],
                "supplierName": item["supplier_name"],
                "description": item["description"],
                "category": item["category"],
                "startDate": item["start_date"],
                "endDate": item["end_date"],
                "reportedValueAud": item["reported_value_aud"],
                "standingOfferId": item["standing_offer_id"],
                "standingOfferTitle": item["standing_offer_title"],
                "standingOfferProcurementMethod": item[
                    "standing_offer_procurement_method"
                ],
                "contractProcurementMethod": item["contract_procurement_method"],
                "agencyReferenceId": item["agency_reference_id"],
                "panelArrangement": item["panel_arrangement"],
                "panelId": item["panel_id"],
                "publishDate": item["publish_date"],
                "consultancyIndicator": item["consultancy_indicator"],
                "amendmentState": item["amendment_state"],
                "sourceRow": item["source_row"],
                "reviewStatus": item["review_status"],
                "confidence": item["confidence"],
                "evidence": [
                    _procurement_evidence_model(evidence)
                    for evidence in item["evidence"]
                ],
            }
        )

    entity_roles: dict[str, set[str]] = defaultdict(set)
    contracts_by_entity: dict[str, list[dict[str, Any]]] = defaultdict(list)
    entity_names: dict[str, str] = {}
    for item in raw_contracts:
        entity_roles[item["agency_id"]].add("agency")
        entity_roles[item["supplier_id"]].add("supplier")
        contracts_by_entity[item["agency_id"]].append(item)
        contracts_by_entity[item["supplier_id"]].append(item)
        entity_names[item["agency_id"]] = item["agency_name"]
        entity_names[item["supplier_id"]] = item["supplier_name"]
    entity_ids = set(entity_roles)
    entity_evidence = get_record_evidence_refs(
        connection, record_kind="entity", record_ids=entity_ids
    )
    entity_rows = {
        row["entity_id"]: dict(row)
        for row in connection.execute(
            """
            SELECT entity_id, entity_type, entity_subtypes, canonical_name,
                   jurisdictions, status, review_status, confidence
            FROM entities ORDER BY entity_id
            """
        ).fetchall()
        if row["entity_id"] in entity_ids
    }
    aliases: dict[str, list[str]] = defaultdict(list)
    for row in connection.execute(
        "SELECT entity_id, name FROM entity_aliases ORDER BY entity_id, lower(name), alias_id"
    ).fetchall():
        if row["entity_id"] in entity_ids:
            aliases[row["entity_id"]].append(row["name"])
    identifiers: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in connection.execute(
        """
        SELECT entity_id, system, value FROM external_identifiers
        ORDER BY entity_id, lower(system), lower(value), external_identifier_id
        """
    ).fetchall():
        if row["entity_id"] in entity_ids:
            identifiers[row["entity_id"]].append(
                {"system": row["system"], "value": row["value"]}
            )

    entity_profiles = []
    for entity_id in sorted(entity_ids, key=lambda key: (entity_names[key].casefold(), key)):
        row = entity_rows[entity_id]
        roles = sorted(entity_roles[entity_id])
        profile_contracts = contracts_by_entity[entity_id]
        profile_total = sum(
            (Decimal(item["reported_value_aud"]) for item in profile_contracts),
            Decimal("0"),
        )
        counterparties = {
            item["supplier_id"] if item["agency_id"] == entity_id else item["agency_id"]
            for item in profile_contracts
        }
        agency_contracts = [
            item for item in profile_contracts if item["agency_id"] == entity_id
        ]
        supplier_contracts = [
            item for item in profile_contracts if item["supplier_id"] == entity_id
        ]
        entity_profiles.append(
            {
                "entityId": entity_id,
                "name": row["canonical_name"],
                "roles": roles,
                "entityType": row["entity_type"],
                "entitySubtypes": decode_json(row["entity_subtypes"]),
                "jurisdictions": decode_json(row["jurisdictions"]),
                "status": row["status"],
                "reviewStatus": row["review_status"],
                "confidence": row["confidence"],
                "aliases": aliases[entity_id],
                "externalIdentifiers": identifiers[entity_id],
                "noticeCount": len(profile_contracts),
                "uniqueCounterparties": len(counterparties),
                "totalReportedValueAud": f"{profile_total:.2f}",
                "reportedValueSharePercent": _percent(profile_total, total_value),
                "agencySupplierConcentration": (
                    concentration_metrics(agency_contracts, grouping_key="supplier_id")
                    if agency_contracts
                    else None
                ),
                "supplierAgencyConcentration": (
                    concentration_metrics(supplier_contracts, grouping_key="agency_id")
                    if supplier_contracts
                    else None
                ),
                "evidence": [
                    _procurement_evidence_model(evidence)
                    for evidence in entity_evidence[entity_id]
                ],
            }
        )

    relationship_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in raw_contracts:
        relationship_groups[item["relationship_id"]].append(item)
    relationship_evidence = get_record_evidence_refs(
        connection,
        record_kind="relationship",
        record_ids=set(relationship_groups),
    )
    relationships = []
    for relationship_id, items in sorted(relationship_groups.items()):
        relationship_total = sum(
            (Decimal(item["reported_value_aud"]) for item in items), Decimal("0")
        )
        first = items[0]
        relationships.append(
            {
                "relationshipId": relationship_id,
                "predicate": "PROCURES_FROM",
                "agencyId": first["agency_id"],
                "agencyName": first["agency_name"],
                "supplierId": first["supplier_id"],
                "supplierName": first["supplier_name"],
                "validFrom": min(item["start_date"] for item in items),
                "validTo": max(item["end_date"] for item in items),
                "contractNoticeIds": sorted(
                    item["contract_notice_id"] for item in items
                ),
                "basisEventIds": sorted(item["event_id"] for item in items),
                "noticeCount": len(items),
                "totalReportedValueAud": f"{relationship_total:.2f}",
                "reviewStatus": "verified",
                "confidence": "high",
                "evidence": [
                    _procurement_evidence_model(evidence)
                    for evidence in relationship_evidence[relationship_id]
                ],
            }
        )

    category_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in raw_contracts:
        category_groups[item["category"]].append(item)
    categories = []
    for category, items in sorted(category_groups.items(), key=lambda pair: pair[0].casefold()):
        category_total = sum(
            (Decimal(item["reported_value_aud"]) for item in items), Decimal("0")
        )
        categories.append(
            {
                "category": category,
                "noticeCount": len(items),
                "agencyCount": len({item["agency_id"] for item in items}),
                "supplierCount": len({item["supplier_id"] for item in items}),
                "totalReportedValueAud": f"{category_total:.2f}",
                "reportedValueSharePercent": _percent(category_total, total_value),
            }
        )

    unresolved_rows = connection.execute(
        """
        SELECT sr.source_record_id, sr.source_external_key,
               sr.proposed_record_type, sr.payload, sr.resolution_status,
               rq.queue_item_id, rq.reason_code, rq.proposed_action, rq.status
        FROM source_records sr
        JOIN review_queue rq ON rq.source_record_id = sr.source_record_id
        WHERE sr.ingest_run_id = ? AND sr.resolution_status = 'unmatched'
        ORDER BY sr.proposed_record_type, sr.source_external_key, sr.source_record_id
        """,
        (PROCUREMENT_INGEST_RUN_ID,),
    ).fetchall()
    unresolved = []
    for row in unresolved_rows:
        payload = decode_json(row["payload"])
        cn_id = None
        label = row["source_external_key"]
        if row["proposed_record_type"] == "event":
            cn_id = payload["attributes"]["CN_ID"]
            label = payload["name"]
        elif row["proposed_record_type"] == "relationship":
            cn_id = payload["qualifiers"]["CN_ID"]
            label = f"PROCURES_FROM proposal for {cn_id}"
        elif row["proposed_record_type"] == "entity":
            label = payload.get("canonical_name") or payload.get(
                "reviewed_decision", {}
            ).get("source_name") or payload.get("draft_candidate", {}).get(
                "canonical_name"
            ) or row["source_external_key"]
        unresolved.append(
            {
                "sourceRecordId": row["source_record_id"],
                "sourceExternalKey": row["source_external_key"],
                "proposedRecordType": row["proposed_record_type"],
                "label": label,
                "contractNoticeId": cn_id,
                "resolutionStatus": row["resolution_status"],
                "queueItemId": row["queue_item_id"],
                "reasonCode": row["reason_code"],
                "proposedAction": row["proposed_action"],
                "reviewStatus": row["status"],
            }
        )

    agencies = [item for item in entity_profiles if "agency" in item["roles"]]
    suppliers = [item for item in entity_profiles if "supplier" in item["roles"]]
    overall_concentration = concentration_metrics(
        raw_contracts, grouping_key="supplier_id"
    )
    accounting = reconciliation["accounting"]
    values = reconciliation["reportedValueAud"]
    model = {
        "schemaVersion": "0.1.0",
        "generatedAt": generated_at,
        "snapshotDate": snapshot_date,
        "snapshotSha256": snapshot_sha256,
        "dataSource": {
            "kind": "canonical_query_contract",
            "datasetId": PROCUREMENT_DATASET_ID,
            "scopeId": PROCUREMENT_DATASET_ID,
            "standingOfferId": PROCUREMENT_STANDING_OFFER_ID,
            "sourceSnapshotId": PROCUREMENT_SNAPSHOT_ID,
            "ingestRunId": PROCUREMENT_INGEST_RUN_ID,
            "operations": [
                "list_procurement_contracts",
                "get_procurement_contract",
                "get_record_evidence_refs",
                "build_procurement_reconciliation",
            ],
        },
        "collection": {
            "title": "Commonwealth MAS Panel procurement landscape, FY2025-26",
            "description": (
                "A source-defined census of AusTender contract notices published in "
                "FY2025-26 under standing offer SON3751667."
            ),
            "populationDateBasis": "Publish Date",
            "populationDateFrom": "2025-07-01",
            "populationDateTo": "2026-06-30",
        },
        "metricDefinitions": {
            "noticeCount": (
                "Count of distinct AusTender Contract Notice IDs in the included canonical population."
            ),
            "reportedValueAud": PROCUREMENT_CONTROLS["reported_value"],
            "reportedValueSharePercent": (
                "Entity or category reported notice value divided by the included population total."
            ),
            "supplierConcentrationHhi": (
                "Herfindahl-Hirschman Index on a 0-10,000 scale, calculated separately "
                "from supplier shares of reported notice value and notice count. It "
                "describes this bounded report population, not a legally defined market."
            ),
            "relationshipCount": (
                "Count of canonical agency-supplier-time interval edges. Four pairs of "
                "notices consolidate while retaining both source notices and basis events."
            ),
        },
        "reconciliation": {
            "status": reconciliation["status"],
            "checkCount": len(reconciliation["checks"]),
            "failures": reconciliation["failures"],
            "sourceNotices": accounting["sourceNotices"],
            "canonicalContractEvents": accounting["canonicalContractEvents"],
            "excludedContractNotices": accounting["excludedContractNotices"],
            "resolvedRelationshipProposals": accounting[
                "resolvedRelationshipProposals"
            ],
            "canonicalRelationships": accounting["canonicalRelationships"],
            "relationshipConsolidations": accounting[
                "relationshipConsolidations"
            ],
            "originalReportedValueAud": values["originalWorkbook"],
            "includedReportedValueAud": values["canonicalIncluded"],
            "excludedReportedValueAud": values["excludedHeldNotices"],
        },
        "stats": {
            "contractNotices": len(contracts),
            "agencies": len(agencies),
            "suppliers": len(suppliers),
            "relationships": len(relationships),
            "categories": len(categories),
            "totalReportedValueAud": f"{total_value:.2f}",
            "evidenceLinks": sum(len(item["evidence"]) for item in contracts),
            "unresolvedSourceRecords": len(unresolved),
        },
        "concentration": overall_concentration,
        "filterValues": {
            "agencies": [
                {"entityId": item["entityId"], "name": item["name"]}
                for item in agencies
            ],
            "suppliers": [
                {"entityId": item["entityId"], "name": item["name"]}
                for item in suppliers
            ],
            "categories": [item["category"] for item in categories],
            "startDateMin": min(item["startDate"] for item in contracts),
            "startDateMax": max(item["startDate"] for item in contracts),
            "endDateMin": min(item["endDate"] for item in contracts),
            "endDateMax": max(item["endDate"] for item in contracts),
            "reportedValueAudMin": min(
                (item["reportedValueAud"] for item in contracts),
                key=Decimal,
            ),
            "reportedValueAudMax": max(
                (item["reportedValueAud"] for item in contracts),
                key=Decimal,
            ),
        },
        "entities": entity_profiles,
        "categories": categories,
        "relationships": relationships,
        "contracts": contracts,
        "unresolved": unresolved,
        "controls": {
            **PROCUREMENT_CONTROLS,
            "concentration": (
                "Concentration metrics are descriptive of this bounded notice population "
                "and are not evidence of competition effects, dependence, influence, or capture."
            ),
            "exclusions": (
                "Five National Environmental Protection Agency notices remain excluded "
                "pending temporal identity or novation evidence."
            ),
            "relationship_consolidation": (
                "Canonical relationship counts must not be used as notice counts; use "
                "contractNoticeIds or the contract event population."
            ),
        },
    }
    return normalize_json_value(model)
