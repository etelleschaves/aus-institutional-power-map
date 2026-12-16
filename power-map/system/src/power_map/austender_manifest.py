"""Build and dry-run a hash-locked AusTender canonicalization manifest.

This module never writes to the canonical database.  It converts the approved
identity research and held contract proposals into schema-valid canonical
record payloads, records the deliberately excluded identities/contracts, and
checks all relevant live-state preconditions using read-only queries.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator, FormatChecker

from .db import Database, canonical_json, decode_json, normalize_json_value
from .ids import (
    derived_event_id,
    entity_id_from_external,
    identity_resolution_id,
    ingest_run_id,
    normalize_external_id,
    normalize_name,
    relationship_id,
    review_item_id,
    source_record_id,
    stable_id,
)


MANIFEST_VERSION = "0.1.0"
AUSTENDER_SOURCE_ID = "src-snapshot-94f3aa7a57d42b4c8780a3ac04569c25"
AGOR_SOURCE_ID = "src-snapshot-5f26acd7d287def1a0e7c118a27d0611"
AER_URL = (
    "https://www.aer.gov.au/news/articles/news-releases/"
    "australian-energy-regulator-begins-operation-standalone-agency"
)
ESAFETY_URL = "https://www.esafety.gov.au/about-us/our-structure"
NATIONAL_EPA_KEY = "agency:national environmental protection agency"
THINKPLACE_ABN = "28673168244"
SYNERGY_ABNS = ("65119369827", "86693296632")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _sha256_record(value: Any) -> str:
    return _sha256_bytes(canonical_json(value).encode("utf-8"))


def _file_lock(root: Path, path: Path) -> dict[str, str]:
    return {"path": str(path.relative_to(root)), "sha256": _sha256_file(path)}


def _parse_date(value: str | None) -> str | None:
    if not value:
        return None
    for pattern in ("%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"Unsupported date value {value!r}")


def _unique(values: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def _record_action(record: dict[str, Any], **fields: Any) -> dict[str, Any]:
    return {
        **fields,
        "record": record,
        "expected_record_sha256": _sha256_record(record),
    }


def _existing_entity_state(connection: Database, entity_id: str) -> dict[str, Any]:
    entity = connection.execute(
        "SELECT * FROM entities WHERE entity_id = ?", (entity_id,)
    ).fetchone()
    if not entity:
        raise ValueError(f"Expected canonical entity {entity_id} does not exist")
    entity_record = dict(entity)
    for field in ("entity_subtypes", "jurisdictions", "tags"):
        entity_record[field] = decode_json(entity_record[field])
    aliases = connection.execute(
        """
        SELECT alias_id, entity_id, name, normalized_name, alias_type,
               valid_from, valid_to, created_at
        FROM entity_aliases WHERE entity_id = ? ORDER BY alias_id
        """,
        (entity_id,),
    ).fetchall()
    identifiers = connection.execute(
        """
        SELECT external_identifier_id, entity_id, system, value, normalized_value,
               valid_from, valid_to, created_at
        FROM external_identifiers WHERE entity_id = ? ORDER BY external_identifier_id
        """,
        (entity_id,),
    ).fetchall()
    return normalize_json_value(
        {
            "entity": entity_record,
            "aliases": [dict(row) for row in aliases],
            "external_identifiers": [dict(row) for row in identifiers],
        }
    )


def _reference_evidence_record(
    *,
    source_id: str,
    source_type: str,
    publisher: str,
    title: str,
    url: str,
    retrieved_at: str,
    generated_at: str,
    supports_record_ids: list[str],
    paraphrase: str,
) -> dict[str, Any]:
    return {
        "schema_version": "0.1.0",
        "record_type": "evidence",
        "source_id": source_id,
        "source_catalog_id": None,
        "source_type": source_type,
        "authority_tier": 1,
        "publisher": publisher,
        "title": title,
        "canonical_url": url,
        "published_at": None,
        "retrieved_at": retrieved_at,
        "snapshot_status": "reference_only",
        "content_hash": None,
        "archived_location": None,
        "jurisdictions": ["AU-COMMONWEALTH"],
        "anchors": [
            {
                "anchor_id": stable_id("anc", source_id, "whole_document"),
                "anchor_type": "whole_document",
                "locator": url,
                "paraphrase": paraphrase,
                "verbatim_quote": None,
                "supports_record_ids": supports_record_ids,
            }
        ],
        "licence_or_use_notes": "Official public web source; reference-only pending a governed snapshot capture.",
        "review_status": "verified",
        "created_at": generated_at,
        "updated_at": generated_at,
        "notes": "Used to resolve a procurement identity exception.",
    }


def _abr_evidence_record(
    *,
    root: Path,
    abr: dict[str, Any],
    source_id: str,
    entity_id: str,
    generated_at: str,
) -> dict[str, Any]:
    formatted_abn = f"{abr['abn'][:2]} {abr['abn'][2:5]} {abr['abn'][5:8]} {abr['abn'][8:]}"
    return {
        "schema_version": "0.1.0",
        "record_type": "evidence",
        "source_id": source_id,
        "source_catalog_id": None,
        "source_type": "official_register",
        "authority_tier": 1,
        "publisher": "Australian Business Register",
        "title": f"ABN Lookup record — ABN {formatted_abn}",
        "canonical_url": abr["source_url"],
        "published_at": None,
        "retrieved_at": abr["fetched_at"],
        "snapshot_status": "archived",
        "content_hash": f"sha256:{abr['raw_sha256']}",
        "archived_location": str((root / abr["raw_path"]).relative_to(root)),
        "jurisdictions": ["AU-COMMONWEALTH"],
        "anchors": [
            {
                "anchor_id": stable_id("anc", source_id, "register_entry", abr["abn"]),
                "anchor_type": "register_entry",
                "locator": f"ABN {formatted_abn}",
                "paraphrase": (
                    f"ABN Lookup identifies {abr['entity_name']} as the active holder of "
                    f"ABN {formatted_abn}."
                ),
                "verbatim_quote": None,
                "supports_record_ids": [entity_id],
            }
        ],
        "licence_or_use_notes": "Public ABN Lookup register entry archived for identity verification.",
        "review_status": "verified",
        "created_at": generated_at,
        "updated_at": generated_at,
        "notes": f"ABN record extracted {abr.get('record_extracted') or 'date unavailable'}.",
    }


def _history_evidence_record(
    *,
    root: Path,
    raw_path: Path,
    entity_id: str,
    generated_at: str,
) -> dict[str, Any]:
    raw_hash = _sha256_file(raw_path)
    source_id = stable_id("src", "abr_history", THINKPLACE_ABN, raw_hash)
    url = f"https://abr.business.gov.au/AbnHistory/View?id={THINKPLACE_ABN}"
    return {
        "schema_version": "0.1.0",
        "record_type": "evidence",
        "source_id": source_id,
        "source_catalog_id": None,
        "source_type": "official_register",
        "authority_tier": 1,
        "publisher": "Australian Business Register",
        "title": "ABN Lookup historical details — ABN 28 673 168 244",
        "canonical_url": url,
        "published_at": None,
        "retrieved_at": generated_at,
        "snapshot_status": "archived",
        "content_hash": f"sha256:{raw_hash}",
        "archived_location": str(raw_path.relative_to(root)),
        "jurisdictions": ["AU-COMMONWEALTH"],
        "anchors": [
            {
                "anchor_id": stable_id("anc", source_id, "register_entry", THINKPLACE_ABN),
                "anchor_type": "register_entry",
                "locator": "Entity-name history for ABN 28 673 168 244",
                "paraphrase": (
                    "The ABR history records THINKPLACE AUSTRALIA PTY LTD from 18 May 2024 "
                    "to 21 August 2026 and SYNERGY GROUP AUSTRALIA QUEENSLAND PTY LTD from "
                    "21 August 2026."
                ),
                "verbatim_quote": None,
                "supports_record_ids": [entity_id],
            }
        ],
        "licence_or_use_notes": "Public ABN Lookup historical register entry archived for temporal-name verification.",
        "review_status": "verified",
        "created_at": generated_at,
        "updated_at": generated_at,
        "notes": "Locks the historical legal-name decision used in the identity review.",
    }


def _agency_entity(
    decision: dict[str, Any],
    *,
    generated_at: str,
    aer_source_id: str,
    esafety_source_id: str,
) -> tuple[str, dict[str, Any], list[str]]:
    name = decision["source_name"]
    evidence = decision["evidence"]
    if name == "Australian Energy Regulator":
        target_id = entity_id_from_external("official_website", "https://www.aer.gov.au")
        canonical_name = name
        external_ids = [
            {
                "system": "official_website",
                "value": "https://www.aer.gov.au",
                "valid_from": None,
                "valid_to": None,
                "source_ids": [aer_source_id],
            }
        ]
        source_ids = [AUSTENDER_SOURCE_ID, aer_source_id]
    else:
        agor_id = evidence.get("agor_id")
        if not agor_id:
            raise ValueError(f"Approved agency {name!r} has no safe external identifier")
        target_id = entity_id_from_external("agor", agor_id)
        canonical_name = evidence.get("agor_official_name") or name
        source_ids = [AUSTENDER_SOURCE_ID, AGOR_SOURCE_ID]
        if name == "Office of the eSafety Commissioner":
            source_ids.append(esafety_source_id)
        external_ids = [
            {
                "system": "agor",
                "value": agor_id,
                "valid_from": None,
                "valid_to": None,
                "source_ids": [AGOR_SOURCE_ID],
            }
        ]
    aliases = []
    if normalize_name(name) != normalize_name(canonical_name):
        aliases.append(
            {
                "name": name,
                "alias_type": "common_name",
                "valid_from": None,
                "valid_to": None,
                "source_ids": [AUSTENDER_SOURCE_ID],
            }
        )
    subtypes = []
    if name in {"Office of the eSafety Commissioner", "Australian Energy Regulator"}:
        subtypes.append("regulator")
    record = {
        "schema_version": "0.2.0",
        "record_type": "entity",
        "entity_id": target_id,
        "entity_type": "organisation",
        "entity_subtypes": subtypes,
        "canonical_name": canonical_name,
        "description": None,
        "aliases": aliases,
        "external_ids": external_ids,
        "jurisdictions": ["AU-COMMONWEALTH"],
        "tags": ["FISC"],
        "status": "current",
        "valid_from": None,
        "valid_to": None,
        "review_status": "verified",
        "confidence": "high",
        "source_ids": _unique(source_ids),
        "created_at": generated_at,
        "updated_at": generated_at,
        "notes": decision["notes"],
    }
    return target_id, record, record["source_ids"]


def _supplier_entity(
    decision: dict[str, Any],
    abr: dict[str, Any],
    *,
    abr_source_id: str,
    history_source_id: str | None,
    generated_at: str,
) -> tuple[str, dict[str, Any], list[str]]:
    abn = abr["abn"]
    target_id = entity_id_from_external("abn", abn)
    entity_sources = [AUSTENDER_SOURCE_ID, abr_source_id]
    if history_source_id:
        entity_sources.append(history_source_id)
    aliases: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str | None]] = set()

    def add_alias(
        name: str,
        alias_type: str,
        valid_from: str | None,
        valid_to: str | None,
        source_ids: list[str],
    ) -> None:
        if normalize_name(name) == normalize_name(abr["entity_name"]):
            return
        key = (normalize_name(name), alias_type, valid_from)
        if not key[0] or key in seen:
            return
        seen.add(key)
        aliases.append(
            {
                "name": name,
                "alias_type": alias_type,
                "valid_from": valid_from,
                "valid_to": valid_to,
                "source_ids": _unique(source_ids),
            }
        )

    for item in abr.get("business_names", []):
        add_alias(
            item["name"],
            "trading_name",
            _parse_date(item.get("from")),
            None,
            [abr_source_id],
        )
    for item in abr.get("trading_names", []):
        add_alias(
            item["name"],
            "trading_name",
            _parse_date(item.get("from")),
            None,
            [abr_source_id],
        )
    for source_name in abr["source_names"]:
        if abn == THINKPLACE_ABN:
            add_alias(
                source_name,
                "former_name",
                "2024-05-18",
                "2026-08-21",
                [AUSTENDER_SOURCE_ID, history_source_id] if history_source_id else [AUSTENDER_SOURCE_ID],
            )
        else:
            add_alias(source_name, "alternate_spelling", None, None, [AUSTENDER_SOURCE_ID])
    record = {
        "schema_version": "0.2.0",
        "record_type": "entity",
        "entity_id": target_id,
        "entity_type": "organisation",
        "entity_subtypes": [],
        "canonical_name": abr["entity_name"],
        "description": None,
        "aliases": aliases,
        "external_ids": [
            {
                "system": "abn",
                "value": abn,
                "valid_from": _parse_date(abr.get("status_from")),
                "valid_to": None,
                "source_ids": [AUSTENDER_SOURCE_ID, abr_source_id],
            }
        ],
        "jurisdictions": ["AU-COMMONWEALTH"],
        "tags": [],
        "status": "current",
        "valid_from": None,
        "valid_to": None,
        "review_status": "verified",
        "confidence": "high",
        "source_ids": _unique(entity_sources),
        "created_at": generated_at,
        "updated_at": generated_at,
        "notes": decision["notes"],
    }
    return target_id, record, record["source_ids"]


def _build_exclusion_ledger(
    *,
    root: Path,
    generated_at: str,
    decision_package_path: Path,
    contract_package_path: Path,
    held_decisions: list[dict[str, Any]],
    excluded_proposals: list[dict[str, Any]],
) -> dict[str, Any]:
    contract_rows = []
    for proposal in sorted(excluded_proposals, key=lambda item: item["CN_ID"]):
        contract_rows.append(
            {
                "CN_ID": proposal["CN_ID"],
                "event_source_external_key": proposal["event"]["source_external_key"],
                "event_id": proposal["event"]["candidate"]["event_id"],
                "relationship_source_external_key": proposal["relationship"]["source_external_key"],
                "reason": "A contracting-entity endpoint remains on Hold.",
            }
        )
    return normalize_json_value(
        {
            "ledger_version": MANIFEST_VERSION,
            "ledger_type": "austender_procurement_exclusions",
            "scope_id": "commonwealth-mas-panel-contract-notices-fy2025-26",
            "generated_at": generated_at,
            "status": "held_out_of_manifest",
            "canonical_write_authorised": False,
            "source_locks": [
                _file_lock(root, decision_package_path),
                _file_lock(root, contract_package_path),
            ],
            "counts": {
                "held_identities": len(held_decisions),
                "excluded_events": len(contract_rows),
                "excluded_relationships": len(contract_rows),
            },
            "held_identities": [
                {
                    "source_external_key": item["source_external_key"],
                    "source_name": item["source_name"],
                    "decision": item["decision"],
                    "reviewer": item["reviewer"],
                    "rationale": item["notes"],
                    "evidence": item["evidence"],
                }
                for item in held_decisions
            ],
            "excluded_contracts": contract_rows,
        }
    )


def build_manifest(
    connection: Database,
    *,
    root: Path,
    decision_package_path: Path,
    contract_package_path: Path,
    identity_draft_path: Path,
    abr_package_path: Path,
    reviewed_workbook_path: Path,
    exclusion_ledger_path: Path,
    generated_at: str,
) -> dict[str, Any]:
    decisions = _load_json(decision_package_path)
    contracts = _load_json(contract_package_path)
    identity_draft = _load_json(identity_draft_path)
    abr_package = _load_json(abr_package_path)
    exclusion_ledger = _load_json(exclusion_ledger_path)
    decision_by_key = {item["source_external_key"]: item for item in decisions["decisions"]}
    draft_identity_by_key = {
        item["source_external_key"]: item for item in identity_draft["decisions"]
    }
    abr_by_key = {item["source_external_key"]: item for item in abr_package["records"]}
    held_keys = {
        item["source_external_key"]
        for item in decisions["decisions"]
        if item["decision"] == "Hold"
    }
    if held_keys != {NATIONAL_EPA_KEY}:
        raise ValueError(f"Unexpected held identity set: {sorted(held_keys)}")

    aer_id = entity_id_from_external("official_website", "https://www.aer.gov.au")
    esafety_decision = decision_by_key["agency:office of the esafety commissioner"]
    esafety_id = entity_id_from_external("agor", esafety_decision["evidence"]["agor_id"])
    aer_source_id = stable_id("src", "official_url", AER_URL)
    esafety_source_id = stable_id("src", "official_url", ESAFETY_URL)
    evidence_actions: list[dict[str, Any]] = []
    aer_record = _reference_evidence_record(
        source_id=aer_source_id,
        source_type="official_statement",
        publisher="Australian Energy Regulator",
        title="Australian Energy Regulator begins operation as standalone agency",
        url=AER_URL,
        retrieved_at=generated_at,
        generated_at=generated_at,
        supports_record_ids=[aer_id],
        paraphrase=(
            "The AER states that it became a standalone non-corporate Commonwealth entity "
            "on 1 July 2026 while preserving the regulator's institutional continuity."
        ),
    )
    evidence_actions.append(
        _record_action(aer_record, action="create", source_id=aer_source_id)
    )
    esafety_record = _reference_evidence_record(
        source_id=esafety_source_id,
        source_type="organisation_governance_page",
        publisher="eSafety Commissioner",
        title="Our structure",
        url=ESAFETY_URL,
        retrieved_at=generated_at,
        generated_at=generated_at,
        supports_record_ids=[esafety_id],
        paraphrase=(
            "eSafety states that the eSafety Commissioner is an independent statutory office "
            "supported by the Australian Communications and Media Authority."
        ),
    )
    evidence_actions.append(
        _record_action(esafety_record, action="create", source_id=esafety_source_id)
    )

    abr_source_ids: dict[str, str] = {}
    for abr in sorted(abr_package["records"], key=lambda item: item["abn"]):
        entity_id = entity_id_from_external("abn", abr["abn"])
        source_id = stable_id("src", "abr", abr["abn"], abr["raw_sha256"])
        abr_source_ids[abr["source_external_key"]] = source_id
        record = _abr_evidence_record(
            root=root,
            abr=abr,
            source_id=source_id,
            entity_id=entity_id,
            generated_at=generated_at,
        )
        evidence_actions.append(_record_action(record, action="create", source_id=source_id))

    history_path = root / "power-map/08-procurement-consulting/research/abr/2026-09-25/28673168244-history.html"
    history_entity_id = entity_id_from_external("abn", THINKPLACE_ABN)
    history_record = _history_evidence_record(
        root=root,
        raw_path=history_path,
        entity_id=history_entity_id,
        generated_at=generated_at,
    )
    history_source_id = history_record["source_id"]
    evidence_actions.append(
        _record_action(history_record, action="create", source_id=history_source_id)
    )
    evidence_actions.sort(key=lambda item: item["source_id"])

    target_by_source: dict[str, str] = {}
    identity_actions: list[dict[str, Any]] = []
    for decision in sorted(decisions["decisions"], key=lambda item: item["source_external_key"]):
        if decision["decision"] == "Hold":
            continue
        source_key = decision["source_external_key"]
        if decision["decision"] == "Match existing":
            target_id = decision["target_entity_id"]
            current = _existing_entity_state(connection, target_id)
            target_by_source[source_key] = target_id
            identity_actions.append(
                {
                    "source_external_key": source_key,
                    "source_role": decision["source_role"],
                    "action": "match",
                    "target_entity_id": target_id,
                    "record": None,
                    "expected_record_sha256": None,
                    "expected_existing_entity_sha256": _sha256_record(current),
                    "expected_existing_entity_state": current,
                    "evidence_source_ids": [AUSTENDER_SOURCE_ID, AGOR_SOURCE_ID],
                    "rationale": decision["notes"],
                }
            )
            continue
        if decision["source_role"] == "supplier":
            abr = abr_by_key[source_key]
            target_id, record, evidence_ids = _supplier_entity(
                decision,
                abr,
                abr_source_id=abr_source_ids[source_key],
                history_source_id=history_source_id if abr["abn"] == THINKPLACE_ABN else None,
                generated_at=generated_at,
            )
        else:
            target_id, record, evidence_ids = _agency_entity(
                decision,
                generated_at=generated_at,
                aer_source_id=aer_source_id,
                esafety_source_id=esafety_source_id,
            )
        target_by_source[source_key] = target_id
        identity_actions.append(
            _record_action(
                record,
                source_external_key=source_key,
                source_role=decision["source_role"],
                action="create",
                target_entity_id=target_id,
                expected_existing_entity_sha256=None,
                expected_existing_entity_state=None,
                evidence_source_ids=evidence_ids,
                rationale=decision["notes"],
            )
        )

    event_actions: list[dict[str, Any]] = []
    relationship_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for proposal in sorted(contracts["proposals"], key=lambda item: item["CN_ID"]):
        event_candidate = proposal["event"]["candidate"]
        participants_by_role = {
            item["role"]: item["source_external_key"]
            for item in event_candidate["participant_source_keys"]
        }
        if any(key in held_keys for key in participants_by_role.values()):
            continue
        agency_id = target_by_source[participants_by_role["contracting_entity"]]
        supplier_id = target_by_source[participants_by_role["supplier"]]
        event_record = {
            "schema_version": "0.1.0",
            "record_type": "event",
            "event_id": event_candidate["event_id"],
            "event_type": "contract_awarded",
            "name": event_candidate["name"],
            "description": event_candidate.get("description"),
            "event_date": event_candidate.get("event_date"),
            "event_end_date": event_candidate.get("event_end_date"),
            "date_precision": event_candidate["date_precision"],
            "decision_stage": event_candidate.get("decision_stage"),
            "participants": [
                {"entity_id": agency_id, "role": "contracting_entity"},
                {"entity_id": supplier_id, "role": "supplier"},
            ],
            "reform_ids": [],
            "jurisdictions": event_candidate["jurisdictions"],
            "outcome_status": event_candidate["outcome_status"],
            "attributes": event_candidate["attributes"],
            "review_status": "verified",
            "confidence": event_candidate["confidence"],
            "source_ids": [AUSTENDER_SOURCE_ID],
            "created_at": generated_at,
            "updated_at": generated_at,
            "notes": (
                "Canonical event type is contract_awarded; the draft proposal label "
                "contract_award was normalized to the frozen vocabulary."
            ),
        }
        event_actions.append(
            _record_action(
                event_record,
                source_external_key=proposal["event"]["source_external_key"],
                action="create",
                event_id=event_record["event_id"],
                rationale="Create the contract-award event reported by the AusTender contract notice.",
            )
        )
        relationship_candidate = proposal["relationship"]["candidate"]
        rel_id = relationship_id(
            agency_id,
            relationship_candidate["predicate"],
            supplier_id,
            relationship_candidate.get("valid_from"),
            relationship_candidate.get("valid_to"),
        )
        relationship_groups[rel_id].append(
            {
                "proposal": proposal,
                "agency_id": agency_id,
                "supplier_id": supplier_id,
                "candidate": relationship_candidate,
                "event_id": event_record["event_id"],
            }
        )

    relationship_actions: list[dict[str, Any]] = []
    for rel_id, group in sorted(relationship_groups.items()):
        first = group[0]
        candidate = first["candidate"]
        contracts_list = []
        total_value = Decimal("0")
        for item in sorted(group, key=lambda value: value["proposal"]["CN_ID"]):
            qualifiers = item["candidate"]["qualifiers"]
            value = Decimal(str(qualifiers["reported_value_aud"]))
            total_value += value
            contracts_list.append(
                {
                    "CN_ID": qualifiers["CN_ID"],
                    "SON_ID": qualifiers.get("SON_ID"),
                    "reported_value_aud": str(qualifiers["reported_value_aud"]),
                    "category_label": qualifiers.get("category_label"),
                    "start_date": qualifiers.get("start_date"),
                    "end_date": qualifiers.get("end_date"),
                    "consultancy_indicator": qualifiers.get("consultancy_indicator"),
                }
            )
        basis_events = sorted(item["event_id"] for item in group)
        source_keys = sorted(item["proposal"]["relationship"]["source_external_key"] for item in group)
        relationship_record = {
            "schema_version": "0.2.0",
            "record_type": "relationship",
            "relationship_id": rel_id,
            "subject_id": first["agency_id"],
            "predicate": candidate["predicate"],
            "object_id": first["supplier_id"],
            "valid_from": candidate.get("valid_from"),
            "valid_to": candidate.get("valid_to"),
            "recorded_at": generated_at,
            "superseded_at": None,
            "jurisdictions": candidate["jurisdictions"],
            "reform_id": None,
            "assertion_type": candidate["assertion_type"],
            "review_status": "verified",
            "confidence": candidate["confidence"],
            "source_ids": [AUSTENDER_SOURCE_ID],
            "basis_event_ids": basis_events,
            "resistance_channels": [],
            "decision_stages": [],
            "qualifiers": {
                "contract_notice_count": len(contracts_list),
                "CN_IDs": [item["CN_ID"] for item in contracts_list],
                "SON_IDs": sorted({item["SON_ID"] for item in contracts_list if item["SON_ID"]}),
                "reported_value_aud_total": format(total_value, ".2f"),
                "reported_value_semantics": (
                    "Sum of AusTender notice values for the listed contract notices; not actual "
                    "expenditure, payment, revenue, or profit"
                ),
                "contracts": contracts_list,
            },
            "derivation_rule": None,
            "input_record_ids": [],
            "hypothesis_text": None,
            "falsification_condition": None,
            "alternative_explanations": [],
            "created_at": generated_at,
            "updated_at": generated_at,
            "notes": candidate["notes"],
        }
        rationale = (
            "Create one source-backed procurement relationship for the contract notice."
            if len(group) == 1
            else (
                f"Create one interval-identical procurement relationship backed by {len(group)} "
                "distinct contract-award events; preserve every CN ID in qualifiers."
            )
        )
        relationship_actions.append(
            _record_action(
                relationship_record,
                source_external_keys=source_keys,
                action="create",
                relationship_id=rel_id,
                rationale=rationale,
            )
        )

    relationship_by_event_id = {
        event_id: action
        for action in relationship_actions
        for event_id in action["record"]["basis_event_ids"]
    }
    proposal_by_cn = {item["CN_ID"]: item for item in contracts["proposals"]}
    existing_evidence_anchor_actions: list[dict[str, Any]] = []

    for action in identity_actions:
        decision = decision_by_key[action["source_external_key"]]
        if decision["source_role"] != "contracting_entity":
            continue
        if decision["source_name"] == "Australian Energy Regulator":
            continue
        agor_id = decision["evidence"].get("agor_id")
        if not agor_id:
            raise ValueError(
                f"Resolved agency {decision['source_name']!r} has no AGOR row anchor"
            )
        locator = f"AGOR Register; Id={agor_id}"
        anchor = {
            "anchor_id": stable_id("anc", AGOR_SOURCE_ID, "register_entry", locator),
            "anchor_type": "register_entry",
            "locator": locator,
            "paraphrase": (
                f"The 30 June 2026 AGOR snapshot lists {decision['evidence']['agor_official_name']} "
                f"under identifier {agor_id}."
            ),
            "verbatim_quote": None,
            "supports_record_ids": [action["target_entity_id"]],
        }
        existing_evidence_anchor_actions.append(
            {
                "action": "create",
                "evidence_source_id": AGOR_SOURCE_ID,
                "anchor": anchor,
                "expected_anchor_sha256": _sha256_record(anchor),
            }
        )

    for event_action in event_actions:
        event = event_action["record"]
        proposal = proposal_by_cn[event["attributes"]["CN_ID"]]
        source_anchor = proposal["event"]["candidate"]["source_anchor"]
        relationship_action = relationship_by_event_id[event["event_id"]]
        participants = {item["role"]: item["entity_id"] for item in event["participants"]}
        locator = source_anchor["locator"]
        anchor = {
            "anchor_id": stable_id("anc", AUSTENDER_SOURCE_ID, "row", locator),
            "anchor_type": "row",
            "locator": locator,
            "paraphrase": source_anchor["paraphrase"],
            "verbatim_quote": None,
            "supports_record_ids": _unique(
                [
                    participants["contracting_entity"],
                    participants["supplier"],
                    event["event_id"],
                    relationship_action["relationship_id"],
                ]
            ),
        }
        existing_evidence_anchor_actions.append(
            {
                "action": "create",
                "evidence_source_id": AUSTENDER_SOURCE_ID,
                "anchor": anchor,
                "expected_anchor_sha256": _sha256_record(anchor),
            }
        )
    existing_evidence_anchor_actions.sort(
        key=lambda item: (item["evidence_source_id"], item["anchor"]["anchor_id"])
    )

    record_evidence_keys: set[tuple[str, str, str, str]] = set()
    anchor_sources = [
        (action["source_id"], anchor)
        for action in evidence_actions
        for anchor in action["record"]["anchors"]
    ] + [
        (action["evidence_source_id"], action["anchor"])
        for action in existing_evidence_anchor_actions
    ]
    for evidence_source_id, anchor in anchor_sources:
        for record_id in anchor["supports_record_ids"]:
            if record_id.startswith("ent-"):
                record_kind = "entity"
            elif record_id.startswith("evt-"):
                record_kind = "event"
            elif record_id.startswith("rel-"):
                record_kind = "relationship"
            else:
                raise ValueError(f"Unsupported evidence target {record_id}")
            record_evidence_keys.add(
                (record_kind, record_id, evidence_source_id, anchor["anchor_id"])
            )
    record_evidence_actions = [
        {
            "action": "create",
            "record_kind": record_kind,
            "record_id": record_id,
            "evidence_source_id": evidence_source_id,
            "anchor_id": anchor_id,
        }
        for record_kind, record_id, evidence_source_id, anchor_id in sorted(
            record_evidence_keys
        )
    ]

    adapter_name = "austender_contract_notices"
    adapter_version = "0.1.0"
    snapshot = contracts["source"]["snapshot_id"]
    run_id = ingest_run_id(adapter_name, adapter_version, snapshot)
    identity_action_by_key = {
        action["source_external_key"]: action for action in identity_actions
    }
    event_action_by_key = {
        action["source_external_key"]: action for action in event_actions
    }
    relationship_target_by_source: dict[str, tuple[str, str]] = {}
    for action in relationship_actions:
        for index, source_key in enumerate(sorted(action["source_external_keys"])):
            relationship_target_by_source[source_key] = (
                action["relationship_id"],
                "created" if index == 0 else "matched",
            )

    source_record_actions: list[dict[str, Any]] = []
    identity_source_record_ids: dict[str, str] = {}
    for decision in sorted(
        decisions["decisions"], key=lambda item: item["source_external_key"]
    ):
        source_key = decision["source_external_key"]
        source_id = source_record_id(
            adapter_name,
            adapter_version,
            snapshot,
            source_key,
            "entity",
        )
        identity_source_record_ids[source_key] = source_id
        resolved = identity_action_by_key.get(source_key)
        if resolved is None:
            resolution_status = "unmatched"
            canonical_record_id = None
        else:
            resolution_status = "created" if resolved["action"] == "create" else "matched"
            canonical_record_id = resolved["target_entity_id"]
        source_record_actions.append(
            {
                "action": "create",
                "source_record_id": source_id,
                "ingest_run_id": run_id,
                "source_external_key": source_key,
                "proposed_record_type": "entity",
                "payload": {
                    "draft_candidate": draft_identity_by_key[source_key],
                    "reviewed_decision": decision,
                },
                "resolution_status": resolution_status,
                "canonical_record_id": canonical_record_id,
            }
        )

    event_source_record_ids: dict[str, str] = {}
    relationship_source_record_ids: dict[str, str] = {}
    for proposal in sorted(contracts["proposals"], key=lambda item: item["CN_ID"]):
        event_source_key = proposal["event"]["source_external_key"]
        event_source_id = source_record_id(
            adapter_name,
            adapter_version,
            snapshot,
            event_source_key,
            "event",
        )
        event_source_record_ids[event_source_key] = event_source_id
        event_resolved = event_action_by_key.get(event_source_key)
        source_record_actions.append(
            {
                "action": "create",
                "source_record_id": event_source_id,
                "ingest_run_id": run_id,
                "source_external_key": event_source_key,
                "proposed_record_type": "event",
                "payload": proposal["event"]["candidate"],
                "resolution_status": "created" if event_resolved else "unmatched",
                "canonical_record_id": event_resolved["event_id"] if event_resolved else None,
            }
        )

        relationship_source_key = proposal["relationship"]["source_external_key"]
        relationship_source_id = source_record_id(
            adapter_name,
            adapter_version,
            snapshot,
            relationship_source_key,
            "relationship",
        )
        relationship_source_record_ids[relationship_source_key] = relationship_source_id
        relationship_resolved = relationship_target_by_source.get(relationship_source_key)
        source_record_actions.append(
            {
                "action": "create",
                "source_record_id": relationship_source_id,
                "ingest_run_id": run_id,
                "source_external_key": relationship_source_key,
                "proposed_record_type": "relationship",
                "payload": proposal["relationship"]["candidate"],
                "resolution_status": (
                    relationship_resolved[1] if relationship_resolved else "unmatched"
                ),
                "canonical_record_id": (
                    relationship_resolved[0] if relationship_resolved else None
                ),
            }
        )
    source_record_actions.sort(key=lambda item: item["source_record_id"])

    identity_resolution_actions: list[dict[str, Any]] = []
    for action in identity_actions:
        method = "human_create" if action["action"] == "create" else "human_match"
        source_id = identity_source_record_ids[action["source_external_key"]]
        resolution_id = identity_resolution_id(
            source_id,
            method,
            action["target_entity_id"],
        )
        identity_resolution_actions.append(
            {
                "action": "create",
                "resolution_id": resolution_id,
                "source_record_id": source_id,
                "method": method,
                "canonical_entity_id": action["target_entity_id"],
                "confidence": "high",
                "reviewer_source": "manifest_approval",
                "rationale": action["rationale"],
            }
        )
    identity_resolution_actions.sort(key=lambda item: item["resolution_id"])

    review_queue_actions: list[dict[str, Any]] = []
    for held_identity in exclusion_ledger["held_identities"]:
        source_id = identity_source_record_ids[held_identity["source_external_key"]]
        reason_code = "temporal_attribution_unresolved"
        review_queue_actions.append(
            {
                "action": "create_open",
                "queue_item_id": review_item_id(source_id, reason_code),
                "queue_type": "identity",
                "source_record_id": source_id,
                "proposed_action": "resolve_or_reject_identity",
                "reason_code": reason_code,
                "priority": "high",
                "payload": held_identity,
            }
        )
    for excluded_contract in exclusion_ledger["excluded_contracts"]:
        for proposed_record_type, source_key, source_ids in (
            (
                "event",
                excluded_contract["event_source_external_key"],
                event_source_record_ids,
            ),
            (
                "relationship",
                excluded_contract["relationship_source_external_key"],
                relationship_source_record_ids,
            ),
        ):
            source_id = source_ids[source_key]
            reason_code = "unresolved_identity_endpoint"
            review_queue_actions.append(
                {
                    "action": "create_open",
                    "queue_item_id": review_item_id(source_id, reason_code),
                    "queue_type": "assertion",
                    "source_record_id": source_id,
                    "proposed_action": f"reassess_{proposed_record_type}_after_identity_resolution",
                    "reason_code": reason_code,
                    "priority": "normal",
                    "payload": {
                        "excluded_contract": excluded_contract,
                        "blocked_by_source_external_key": NATIONAL_EPA_KEY,
                    },
                }
            )
    review_queue_actions.sort(key=lambda item: item["queue_item_id"])

    resolution_counts = dict(
        sorted(Counter(item["resolution_status"] for item in source_record_actions).items())
    )
    ingest_run_action = {
        "action": "create_completed",
        "ingest_run_id": run_id,
        "adapter_name": adapter_name,
        "adapter_version": adapter_version,
        "snapshot_id": snapshot,
        "counts": {
            "source_records": len(source_record_actions),
            "by_record_type": dict(
                sorted(
                    Counter(
                        item["proposed_record_type"] for item in source_record_actions
                    ).items()
                )
            ),
            "by_resolution_status": resolution_counts,
            "open_review_items": len(review_queue_actions),
        },
    }

    existing_entity_fingerprints = [
        {
            "entity_id": action["target_entity_id"],
            "sha256": action["expected_existing_entity_sha256"],
        }
        for action in identity_actions
        if action["action"] == "match"
    ]
    create_entity_ids = sorted(
        action["target_entity_id"] for action in identity_actions if action["action"] == "create"
    )
    evidence_ids = sorted(action["source_id"] for action in evidence_actions)
    evidence_anchor_ids = sorted(
        anchor["anchor_id"] for _, anchor in anchor_sources
    )
    decision_lock = _file_lock(root, decision_package_path)
    manifest_id = stable_id(
        "man",
        contracts["scope_id"],
        contracts["source"]["sha256"],
        decision_lock["sha256"],
    )
    manifest = {
        "manifest_version": MANIFEST_VERSION,
        "manifest_type": "austender_procurement_canonicalization",
        "manifest_id": manifest_id,
        "scope_id": contracts["scope_id"],
        "generated_at": generated_at,
        "status": "review_ready",
        "approval": None,
        "controls": {
            "canonical_write_authorised": False,
            "apply_requires_explicit_confirmation": True,
            "mcp_deployment_authorised": False,
            "reported_value_semantics": (
                "AusTender notice value; not actual expenditure, payment, revenue, or profit."
            ),
            "relationship_semantics": (
                "PROCURES_FROM records a reported contractual relationship only; it does not "
                "establish lobbying, influence, endorsement, value for money, or capture."
            ),
        },
        "source_locks": [
            _file_lock(root, contract_package_path),
            _file_lock(root, identity_draft_path),
            _file_lock(root, abr_package_path),
            _file_lock(root, reviewed_workbook_path),
        ],
        "decision_set_lock": decision_lock,
        "decision_set_acceptance": {
            "status": "accepted_for_manifest_preparation",
            "accepted_at": generated_at,
            "authorization_note": (
                "The project owner directed implementation steps 1–4 after reporting coworker "
                "approval. This accepts the reviewed identities as the working decision set for "
                "manifest preparation and dry-run validation only."
            ),
            "canonical_write_authorised": False,
        },
        "exclusion_ledger_lock": _file_lock(root, exclusion_ledger_path),
        "preconditions": {
            "existing_entity_fingerprints": existing_entity_fingerprints,
            "expected_absent_entity_ids": create_entity_ids,
            "expected_absent_event_ids": sorted(action["event_id"] for action in event_actions),
            "expected_absent_relationship_ids": sorted(
                action["relationship_id"] for action in relationship_actions
            ),
            "expected_existing_evidence_source_ids": [AGOR_SOURCE_ID, AUSTENDER_SOURCE_ID],
            "expected_absent_evidence_source_ids": evidence_ids,
            "expected_absent_evidence_anchor_ids": evidence_anchor_ids,
            "expected_absent_ingest_run_ids": [run_id],
            "expected_absent_source_record_ids": sorted(
                item["source_record_id"] for item in source_record_actions
            ),
            "expected_absent_identity_resolution_ids": sorted(
                item["resolution_id"] for item in identity_resolution_actions
            ),
            "expected_absent_review_queue_item_ids": sorted(
                item["queue_item_id"] for item in review_queue_actions
            ),
        },
        "counts": {
            "identity_actions": len(identity_actions),
            "identity_create": sum(action["action"] == "create" for action in identity_actions),
            "identity_match": sum(action["action"] == "match" for action in identity_actions),
            "excluded_identities": exclusion_ledger["counts"]["held_identities"],
            "event_create": len(event_actions),
            "excluded_events": exclusion_ledger["counts"]["excluded_events"],
            "relationship_create": len(relationship_actions),
            "relationship_source_proposals": sum(
                len(action["source_external_keys"]) for action in relationship_actions
            ),
            "relationship_consolidations": sum(
                len(action["source_external_keys"]) - 1 for action in relationship_actions
            ),
            "excluded_relationships": exclusion_ledger["counts"]["excluded_relationships"],
            "evidence_source_create": len(evidence_actions),
            "existing_evidence_anchor_create": len(existing_evidence_anchor_actions),
            "evidence_anchor_create_total": len(evidence_anchor_ids),
            "record_evidence_link_create": len(record_evidence_actions),
            "ingest_run_create": 1,
            "source_record_create": len(source_record_actions),
            "identity_resolution_create": len(identity_resolution_actions),
            "open_review_item_create": len(review_queue_actions),
        },
        "evidence_source_actions": evidence_actions,
        "existing_evidence_anchor_actions": existing_evidence_anchor_actions,
        "identity_actions": identity_actions,
        "event_actions": sorted(event_actions, key=lambda item: item["source_external_key"]),
        "relationship_actions": relationship_actions,
        "record_evidence_actions": record_evidence_actions,
        "ingest_run_action": ingest_run_action,
        "source_record_actions": source_record_actions,
        "identity_resolution_actions": identity_resolution_actions,
        "review_queue_actions": review_queue_actions,
    }
    return normalize_json_value(manifest)


def _query_id_set(connection: Database, table: str, column: str, values: list[str]) -> set[str]:
    existing: set[str] = set()
    if not values:
        return existing
    batch_size = 500
    for start in range(0, len(values), batch_size):
        batch = values[start : start + batch_size]
        placeholders = ", ".join("?" for _ in batch)
        rows = connection.execute(
            f"SELECT {column} FROM {table} WHERE {column} IN ({placeholders})",
            batch,
        ).fetchall()
        existing.update(row[column] for row in rows)
    return existing


def _schema_errors(record: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [
        f"{'.'.join(str(part) for part in issue.path) or '<root>'}: {issue.message}"
        for issue in sorted(validator.iter_errors(record), key=lambda item: list(item.path))
    ]


def validate_manifest(
    connection: Database,
    *,
    root: Path,
    manifest: dict[str, Any],
    exclusion_ledger: dict[str, Any],
    manifest_path: Path,
    exclusion_path: Path,
    require_read_only: bool = True,
) -> dict[str, Any]:
    schema_dir = root / "power-map/01-ontology/schemas"
    manifest_schema = _load_json(
        schema_dir / "austender_procurement_manifest.schema.v0.1.0.json"
    )
    entity_schema = _load_json(schema_dir / "entity.schema.v0.2.0.json")
    event_schema = _load_json(schema_dir / "event.schema.v0.1.0.json")
    relationship_schema = _load_json(schema_dir / "relationship.schema.v0.2.0.json")
    evidence_schema = _load_json(schema_dir / "evidence.schema.v0.1.0.json")
    vocabulary = _load_json(root / "power-map/01-ontology/controlled-vocabulary.v0.2.0.json")
    checks: list[dict[str, Any]] = []

    def check(name: str, passed: bool, details: Any) -> None:
        checks.append({"name": name, "status": "pass" if passed else "fail", "details": details})

    affected_tables = (
        "evidence_sources",
        "evidence_anchors",
        "entities",
        "entity_aliases",
        "external_identifiers",
        "events",
        "event_participants",
        "event_reforms",
        "relationships",
        "relationship_events",
        "record_evidence",
        "ingest_runs",
        "source_records",
        "identity_resolutions",
        "review_queue",
        "source_snapshots",
    )
    database_counts_before = {
        table: connection.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()["count"]
        for table in affected_tables
    }
    transaction_read_only = None
    if connection.backend == "postgresql":
        transaction_read_only = connection.execute("SHOW transaction_read_only").fetchone()[
            "transaction_read_only"
        ]
    check(
        "database_transaction_read_only",
        (
            connection.backend == "postgresql"
            and (not require_read_only or transaction_read_only == "on")
        )
        or (not require_read_only and connection.backend == "sqlite"),
        {
            "backend": connection.backend,
            "transaction_read_only": transaction_read_only,
            "read_only_required": require_read_only,
        },
    )

    manifest_errors = _schema_errors(manifest, manifest_schema)
    check("manifest_schema", not manifest_errors, manifest_errors or "Manifest schema valid.")
    record_errors: list[str] = []
    for action in manifest["evidence_source_actions"]:
        record_errors.extend(
            f"{action['source_id']}: {message}"
            for message in _schema_errors(action["record"], evidence_schema)
        )
    for action in manifest["identity_actions"]:
        if action["record"] is not None:
            record_errors.extend(
                f"{action['target_entity_id']}: {message}"
                for message in _schema_errors(action["record"], entity_schema)
            )
    for action in manifest["event_actions"]:
        record_errors.extend(
            f"{action['event_id']}: {message}"
            for message in _schema_errors(action["record"], event_schema)
        )
    for action in manifest["relationship_actions"]:
        record_errors.extend(
            f"{action['relationship_id']}: {message}"
            for message in _schema_errors(action["record"], relationship_schema)
        )
    check("canonical_record_schemas", not record_errors, record_errors or "All canonical payloads are schema valid.")

    allowed_subtypes = set(vocabulary["entity_subtypes"])
    allowed_tags = set(vocabulary["node_tags"])
    predicates = {item["name"]: item for item in vocabulary["predicates"]}
    vocabulary_errors: list[str] = []
    entity_types: dict[str, str] = {}
    for action in manifest["identity_actions"]:
        if action["record"] is not None:
            record = action["record"]
            entity_types[action["target_entity_id"]] = record["entity_type"]
            unknown_subtypes = set(record["entity_subtypes"]) - allowed_subtypes
            unknown_tags = set(record["tags"]) - allowed_tags
            if unknown_subtypes:
                vocabulary_errors.append(
                    f"{action['target_entity_id']} has unknown subtypes {sorted(unknown_subtypes)}"
                )
            if unknown_tags:
                vocabulary_errors.append(
                    f"{action['target_entity_id']} has unknown tags {sorted(unknown_tags)}"
                )
        else:
            row = connection.execute(
                "SELECT entity_type FROM entities WHERE entity_id = ?",
                (action["target_entity_id"],),
            ).fetchone()
            if row:
                entity_types[action["target_entity_id"]] = row["entity_type"]
    for action in manifest["relationship_actions"]:
        record = action["record"]
        definition = predicates.get(record["predicate"])
        if definition is None:
            vocabulary_errors.append(
                f"{action['relationship_id']} uses unknown predicate {record['predicate']}"
            )
            continue
        subject_type = entity_types.get(record["subject_id"])
        object_type = entity_types.get(record["object_id"])
        if subject_type not in definition["subject_types"]:
            vocabulary_errors.append(
                f"{action['relationship_id']} disallows subject type {subject_type}"
            )
        if object_type not in definition["object_types"]:
            vocabulary_errors.append(
                f"{action['relationship_id']} disallows object type {object_type}"
            )
    check(
        "controlled_vocabulary_and_predicate_types",
        not vocabulary_errors,
        vocabulary_errors
        or "All subtypes, tags and typed relationship endpoints conform to vocabulary 0.2.0.",
    )

    action_hash_errors: list[str] = []
    for group_name in (
        "evidence_source_actions",
        "identity_actions",
        "event_actions",
        "relationship_actions",
    ):
        for action in manifest[group_name]:
            record = action.get("record")
            expected = action.get("expected_record_sha256")
            if record is None:
                if expected is not None:
                    action_hash_errors.append(f"{group_name} match action has a record hash")
            elif _sha256_record(record) != expected:
                action_hash_errors.append(
                    f"{group_name} {action.get('source_external_key') or action.get('source_id') or action.get('relationship_id')} record hash mismatch"
                )
    for action in manifest["existing_evidence_anchor_actions"]:
        if _sha256_record(action["anchor"]) != action["expected_anchor_sha256"]:
            action_hash_errors.append(
                f"evidence anchor {action['anchor']['anchor_id']} record hash mismatch"
            )
    check(
        "record_payload_hash_locks",
        not action_hash_errors,
        action_hash_errors or "Every proposed canonical payload matches its embedded SHA-256 lock.",
    )

    file_lock_errors: list[str] = []
    for lock in [
        *manifest["source_locks"],
        manifest["decision_set_lock"],
        manifest["exclusion_ledger_lock"],
    ]:
        path = root / lock["path"]
        if not path.is_file():
            file_lock_errors.append(f"missing {lock['path']}")
        elif _sha256_file(path) != lock["sha256"]:
            file_lock_errors.append(f"hash mismatch {lock['path']}")
    check(
        "input_file_hash_locks",
        not file_lock_errors,
        file_lock_errors or "Every locked input and exclusion file exists and matches its SHA-256.",
    )

    archive_errors: list[str] = []
    for action in manifest["evidence_source_actions"]:
        record = action["record"]
        if record["snapshot_status"] != "archived":
            continue
        path = root / record["archived_location"]
        expected = record["content_hash"].removeprefix("sha256:")
        if not path.is_file():
            archive_errors.append(f"{action['source_id']} missing {record['archived_location']}")
        elif _sha256_file(path) != expected:
            archive_errors.append(f"{action['source_id']} archived content hash mismatch")
    check(
        "archived_evidence_integrity",
        not archive_errors,
        archive_errors or "All archived ABR evidence files exist and match their content hashes.",
    )

    counts = manifest["counts"]
    expected_counts = {
        "identity_actions": 320,
        "identity_create": 319,
        "identity_match": 1,
        "excluded_identities": 1,
        "event_create": 1023,
        "excluded_events": 5,
        "relationship_create": 1019,
        "relationship_source_proposals": 1023,
        "relationship_consolidations": 4,
        "excluded_relationships": 5,
        "evidence_source_create": 220,
        "existing_evidence_anchor_create": 1125,
        "evidence_anchor_create_total": 1345,
        "record_evidence_link_create": 4414,
        "ingest_run_create": 1,
        "source_record_create": 2377,
        "identity_resolution_create": 320,
        "open_review_item_create": 11,
    }
    check("expected_population_counts", counts == expected_counts, {"actual": counts, "expected": expected_counts})

    identity_ids = [item["target_entity_id"] for item in manifest["identity_actions"]]
    event_ids = [item["event_id"] for item in manifest["event_actions"]]
    relationship_ids = [item["relationship_id"] for item in manifest["relationship_actions"]]
    evidence_ids = [item["source_id"] for item in manifest["evidence_source_actions"]]
    evidence_anchor_ids = [
        anchor["anchor_id"]
        for action in manifest["evidence_source_actions"]
        for anchor in action["record"]["anchors"]
    ] + [
        action["anchor"]["anchor_id"]
        for action in manifest["existing_evidence_anchor_actions"]
    ]
    record_evidence_keys = [
        (
            item["record_kind"],
            item["record_id"],
            item["evidence_source_id"],
            item["anchor_id"],
        )
        for item in manifest["record_evidence_actions"]
    ]
    source_record_ids = [
        item["source_record_id"] for item in manifest["source_record_actions"]
    ]
    identity_resolution_ids = [
        item["resolution_id"] for item in manifest["identity_resolution_actions"]
    ]
    review_item_ids = [
        item["queue_item_id"] for item in manifest["review_queue_actions"]
    ]
    check(
        "unique_manifest_ids",
        all(
            len(values) == len(set(values))
            for values in (
                identity_ids,
                event_ids,
                relationship_ids,
                evidence_ids,
                evidence_anchor_ids,
                record_evidence_keys,
                source_record_ids,
                identity_resolution_ids,
                review_item_ids,
            )
        ),
        {
            "identities": len(identity_ids),
            "events": len(event_ids),
            "relationships": len(relationship_ids),
            "evidence_sources": len(evidence_ids),
            "evidence_anchors": len(evidence_anchor_ids),
            "record_evidence_links": len(record_evidence_keys),
            "source_records": len(source_record_ids),
            "identity_resolutions": len(identity_resolution_ids),
            "open_review_items": len(review_item_ids),
        },
    )

    deterministic_id_errors: list[str] = []
    for action in manifest["identity_actions"]:
        if action["action"] != "create":
            continue
        external_ids = action["record"]["external_ids"]
        if len(external_ids) != 1:
            deterministic_id_errors.append(
                f"{action['source_external_key']} has {len(external_ids)} external identifiers"
            )
            continue
        external = external_ids[0]
        expected = entity_id_from_external(external["system"], external["value"])
        if expected != action["target_entity_id"]:
            deterministic_id_errors.append(
                f"{action['source_external_key']} entity ID is not derived from its external identifier"
            )
    for action in manifest["event_actions"]:
        expected = derived_event_id("austender_cn", action["record"]["attributes"]["CN_ID"])
        if expected != action["event_id"]:
            deterministic_id_errors.append(f"{action['event_id']} is not the deterministic CN ID")
    for action in manifest["relationship_actions"]:
        record = action["record"]
        expected = relationship_id(
            record["subject_id"],
            record["predicate"],
            record["object_id"],
            record["valid_from"],
            record["valid_to"],
        )
        if expected != action["relationship_id"]:
            deterministic_id_errors.append(
                f"{action['relationship_id']} is not derived from its typed endpoints and interval"
            )
    check(
        "deterministic_canonical_ids",
        not deterministic_id_errors,
        deterministic_id_errors
        or "All create-entity, contract-event and relationship IDs recompute deterministically.",
    )

    audit_errors: list[str] = []
    ingest_action = manifest["ingest_run_action"]
    expected_run_id = ingest_run_id(
        ingest_action["adapter_name"],
        ingest_action["adapter_version"],
        ingest_action["snapshot_id"],
    )
    if ingest_action["ingest_run_id"] != expected_run_id:
        audit_errors.append("Ingest-run ID is not deterministic")
    snapshot_row = connection.execute(
        "SELECT adapter_name, adapter_version FROM source_snapshots WHERE snapshot_id = ?",
        (ingest_action["snapshot_id"],),
    ).fetchone()
    if not snapshot_row:
        audit_errors.append("Ingest run references a missing source snapshot")
    elif (
        snapshot_row["adapter_name"] != ingest_action["adapter_name"]
        or snapshot_row["adapter_version"] != ingest_action["adapter_version"]
    ):
        audit_errors.append("Ingest run adapter identity differs from the source snapshot")

    source_record_by_id = {
        item["source_record_id"]: item for item in manifest["source_record_actions"]
    }
    canonical_targets = set(identity_ids) | set(event_ids) | set(relationship_ids)
    for item in manifest["source_record_actions"]:
        expected_source_id = source_record_id(
            ingest_action["adapter_name"],
            ingest_action["adapter_version"],
            ingest_action["snapshot_id"],
            item["source_external_key"],
            item["proposed_record_type"],
        )
        if item["source_record_id"] != expected_source_id:
            audit_errors.append(
                f"{item['source_external_key']} source-record ID is not deterministic"
            )
        if item["ingest_run_id"] != ingest_action["ingest_run_id"]:
            audit_errors.append(
                f"{item['source_external_key']} references the wrong ingest run"
            )
        if item["resolution_status"] == "unmatched":
            if item["canonical_record_id"] is not None:
                audit_errors.append(
                    f"{item['source_external_key']} unmatched record has a canonical target"
                )
        elif item["canonical_record_id"] not in canonical_targets:
            audit_errors.append(
                f"{item['source_external_key']} has an unknown canonical target"
            )

    for item in manifest["identity_resolution_actions"]:
        source_record = source_record_by_id.get(item["source_record_id"])
        expected_resolution_id = identity_resolution_id(
            item["source_record_id"],
            item["method"],
            item["canonical_entity_id"],
        )
        if item["resolution_id"] != expected_resolution_id:
            audit_errors.append(f"{item['resolution_id']} is not deterministic")
        if not source_record or source_record["proposed_record_type"] != "entity":
            audit_errors.append(
                f"{item['resolution_id']} does not reference an entity source record"
            )
        elif source_record["canonical_record_id"] != item["canonical_entity_id"]:
            audit_errors.append(
                f"{item['resolution_id']} target differs from its source-record disposition"
            )

    unmatched_source_ids = {
        item["source_record_id"]
        for item in manifest["source_record_actions"]
        if item["resolution_status"] == "unmatched"
    }
    queued_source_ids = {
        item["source_record_id"] for item in manifest["review_queue_actions"]
    }
    if unmatched_source_ids != queued_source_ids:
        audit_errors.append(
            "Unmatched source records and open review-queue actions are not one-to-one"
        )
    for item in manifest["review_queue_actions"]:
        expected_review_id = review_item_id(
            item["source_record_id"], item["reason_code"]
        )
        if item["queue_item_id"] != expected_review_id:
            audit_errors.append(f"{item['queue_item_id']} is not deterministic")

    actual_audit_counts = {
        "source_records": len(manifest["source_record_actions"]),
        "by_record_type": dict(
            sorted(
                Counter(
                    item["proposed_record_type"]
                    for item in manifest["source_record_actions"]
                ).items()
            )
        ),
        "by_resolution_status": dict(
            sorted(
                Counter(
                    item["resolution_status"]
                    for item in manifest["source_record_actions"]
                ).items()
            )
        ),
        "open_review_items": len(manifest["review_queue_actions"]),
    }
    if ingest_action["counts"] != actual_audit_counts:
        audit_errors.append("Declared ingest-run counts do not match source-record actions")
    check(
        "ingest_audit_completeness",
        not audit_errors,
        audit_errors
        or {
            **actual_audit_counts,
            "identity_resolutions": len(manifest["identity_resolution_actions"]),
        },
    )

    resolved_entities = set(identity_ids)
    referential_errors = []
    event_set = set(event_ids)
    for action in manifest["event_actions"]:
        for participant in action["record"]["participants"]:
            if participant["entity_id"] not in resolved_entities:
                referential_errors.append(f"{action['event_id']} missing participant {participant['entity_id']}")
    for action in manifest["relationship_actions"]:
        record = action["record"]
        if record["subject_id"] not in resolved_entities or record["object_id"] not in resolved_entities:
            referential_errors.append(f"{action['relationship_id']} has unresolved endpoint")
        for event_id in record["basis_event_ids"]:
            if event_id not in event_set:
                referential_errors.append(f"{action['relationship_id']} missing event {event_id}")
    check("referential_integrity", not referential_errors, referential_errors or "All event participants, relationship endpoints and basis events resolve.")

    available_source_ids = set(evidence_ids) | set(
        manifest["preconditions"]["expected_existing_evidence_source_ids"]
    )
    source_reference_errors: list[str] = []
    canonical_record_ids = set(identity_ids) | event_set | set(relationship_ids)
    for action in manifest["identity_actions"]:
        record = action["record"]
        referenced = set(action["evidence_source_ids"])
        if record:
            referenced.update(record["source_ids"])
            for alias in record["aliases"]:
                referenced.update(alias["source_ids"])
            for external in record["external_ids"]:
                referenced.update(external["source_ids"])
        missing = referenced - available_source_ids
        if missing:
            source_reference_errors.append(
                f"{action['target_entity_id']} has unknown source IDs {sorted(missing)}"
            )
    for group_name in ("event_actions", "relationship_actions"):
        for action in manifest[group_name]:
            missing = set(action["record"]["source_ids"]) - available_source_ids
            if missing:
                source_reference_errors.append(
                    f"{action['record']['record_type']} has unknown source IDs {sorted(missing)}"
                )
    anchor_sources: dict[str, tuple[str, dict[str, Any]]] = {}
    for action in manifest["evidence_source_actions"]:
        for anchor in action["record"]["anchors"]:
            anchor_sources[anchor["anchor_id"]] = (action["source_id"], anchor)
    for action in manifest["existing_evidence_anchor_actions"]:
        anchor_sources[action["anchor"]["anchor_id"]] = (
            action["evidence_source_id"],
            action["anchor"],
        )
    expected_record_evidence: set[tuple[str, str, str, str]] = set()
    for anchor_id, (evidence_source_id, anchor) in anchor_sources.items():
        if evidence_source_id not in available_source_ids:
            source_reference_errors.append(
                f"{anchor_id} uses unknown evidence source {evidence_source_id}"
            )
        missing = set(anchor["supports_record_ids"]) - canonical_record_ids
        if missing:
            source_reference_errors.append(
                f"{evidence_source_id} anchor supports unknown records {sorted(missing)}"
            )
        for record_id in anchor["supports_record_ids"]:
            record_kind = {
                "ent": "entity",
                "evt": "event",
                "rel": "relationship",
            }[record_id.split("-", 1)[0]]
            expected_record_evidence.add(
                (record_kind, record_id, evidence_source_id, anchor_id)
            )
    actual_record_evidence = set(record_evidence_keys)
    if actual_record_evidence != expected_record_evidence:
        source_reference_errors.append(
            "Explicit record-evidence actions do not exactly match anchor support declarations"
        )
    unsupported_records = canonical_record_ids - {
        item[1] for item in actual_record_evidence
    }
    if unsupported_records:
        source_reference_errors.append(
            f"Canonical records without claim-level evidence: {sorted(unsupported_records)}"
        )
    check(
        "evidence_reference_integrity",
        not source_reference_errors,
        source_reference_errors
        or "Every evidence reference and supported record resolves within canonical state or the manifest.",
    )

    temporal_errors: list[str] = []
    for action in manifest["identity_actions"]:
        record = action["record"]
        if not record:
            continue
        for alias in record["aliases"]:
            if alias["valid_from"] and alias["valid_to"] and alias["valid_to"] < alias["valid_from"]:
                temporal_errors.append(
                    f"{action['target_entity_id']} alias {alias['name']} ends before it begins"
                )
    event_by_id = {action["event_id"]: action["record"] for action in manifest["event_actions"]}
    for event_id, record in event_by_id.items():
        if record["event_date"] and record["event_end_date"] and record["event_end_date"] < record["event_date"]:
            temporal_errors.append(f"{event_id} ends before it begins")
    for action in manifest["relationship_actions"]:
        record = action["record"]
        if record["valid_from"] and record["valid_to"] and record["valid_to"] < record["valid_from"]:
            temporal_errors.append(f"{action['relationship_id']} ends before it begins")
    check(
        "temporal_validity",
        not temporal_errors,
        temporal_errors or "All bounded aliases, events and relationships have valid date ordering.",
    )

    relationship_mapping_errors: list[str] = []
    for action in manifest["relationship_actions"]:
        record = action["record"]
        basis_events = [event_by_id[event_id] for event_id in record["basis_event_ids"]]
        cn_ids = sorted(event["attributes"]["CN_ID"] for event in basis_events)
        qualifier_cn_ids = sorted(record["qualifiers"]["CN_IDs"])
        contract_cn_ids = sorted(item["CN_ID"] for item in record["qualifiers"]["contracts"])
        expected_source_keys = sorted(f"procures:{cn_id}" for cn_id in cn_ids)
        reported_total = sum(
            Decimal(event["attributes"]["reported_value_aud"]) for event in basis_events
        )
        participants = [
            {item["role"]: item["entity_id"] for item in event["participants"]}
            for event in basis_events
        ]
        same_edge = all(
            item.get("contracting_entity") == record["subject_id"]
            and item.get("supplier") == record["object_id"]
            for item in participants
        )
        same_interval = all(
            event["event_date"] == record["valid_from"]
            and event["event_end_date"] == record["valid_to"]
            for event in basis_events
        )
        if not (
            cn_ids == qualifier_cn_ids == contract_cn_ids
            and action["source_external_keys"] == expected_source_keys
            and Decimal(record["qualifiers"]["reported_value_aud_total"]) == reported_total
            and same_edge
            and same_interval
        ):
            relationship_mapping_errors.append(action["relationship_id"])
    check(
        "event_relationship_semantic_mapping",
        not relationship_mapping_errors,
        relationship_mapping_errors
        or "Each relationship preserves the exact CNs, values, endpoints, intervals and basis events it consolidates.",
    )

    external_owners: dict[tuple[str, str], str] = {}
    identifier_errors = []
    for action in manifest["identity_actions"]:
        record = action["record"]
        if not record:
            continue
        for external in record["external_ids"]:
            key = (external["system"], normalize_external_id(external["system"], external["value"]))
            previous = external_owners.get(key)
            if previous and previous != action["target_entity_id"]:
                identifier_errors.append(f"{key[0]}:{key[1]} assigned to {previous} and {action['target_entity_id']}")
            external_owners[key] = action["target_entity_id"]
            rows = connection.execute(
                "SELECT entity_id FROM external_identifiers WHERE system = ? AND normalized_value = ?",
                key,
            ).fetchall()
            conflicts = {row["entity_id"] for row in rows} - {action["target_entity_id"]}
            if conflicts:
                identifier_errors.append(f"{key[0]}:{key[1]} conflicts with {sorted(conflicts)}")
    check("external_identifier_uniqueness", not identifier_errors, identifier_errors or f"{len(external_owners)} identifiers are unique within the manifest and conflict-free in canonical state.")

    absent_entity_conflicts = _query_id_set(
        connection, "entities", "entity_id", manifest["preconditions"]["expected_absent_entity_ids"]
    )
    absent_event_conflicts = _query_id_set(
        connection, "events", "event_id", manifest["preconditions"]["expected_absent_event_ids"]
    )
    absent_relationship_conflicts = _query_id_set(
        connection,
        "relationships",
        "relationship_id",
        manifest["preconditions"]["expected_absent_relationship_ids"],
    )
    absent_evidence_conflicts = _query_id_set(
        connection,
        "evidence_sources",
        "evidence_source_id",
        manifest["preconditions"]["expected_absent_evidence_source_ids"],
    )
    absent_anchor_conflicts = _query_id_set(
        connection,
        "evidence_anchors",
        "anchor_id",
        manifest["preconditions"]["expected_absent_evidence_anchor_ids"],
    )
    absent_ingest_run_conflicts = _query_id_set(
        connection,
        "ingest_runs",
        "ingest_run_id",
        manifest["preconditions"]["expected_absent_ingest_run_ids"],
    )
    absent_source_record_conflicts = _query_id_set(
        connection,
        "source_records",
        "source_record_id",
        manifest["preconditions"]["expected_absent_source_record_ids"],
    )
    absent_resolution_conflicts = _query_id_set(
        connection,
        "identity_resolutions",
        "resolution_id",
        manifest["preconditions"]["expected_absent_identity_resolution_ids"],
    )
    absent_review_conflicts = _query_id_set(
        connection,
        "review_queue",
        "queue_item_id",
        manifest["preconditions"]["expected_absent_review_queue_item_ids"],
    )
    check(
        "expected_absence_in_canonical_state",
        not any(
            (
                absent_entity_conflicts,
                absent_event_conflicts,
                absent_relationship_conflicts,
                absent_evidence_conflicts,
                absent_anchor_conflicts,
                absent_ingest_run_conflicts,
                absent_source_record_conflicts,
                absent_resolution_conflicts,
                absent_review_conflicts,
            )
        ),
        {
            "entities": sorted(absent_entity_conflicts),
            "events": sorted(absent_event_conflicts),
            "relationships": sorted(absent_relationship_conflicts),
            "evidence_sources": sorted(absent_evidence_conflicts),
            "evidence_anchors": sorted(absent_anchor_conflicts),
            "ingest_runs": sorted(absent_ingest_run_conflicts),
            "source_records": sorted(absent_source_record_conflicts),
            "identity_resolutions": sorted(absent_resolution_conflicts),
            "review_queue": sorted(absent_review_conflicts),
        },
    )

    existing_sources = _query_id_set(
        connection,
        "evidence_sources",
        "evidence_source_id",
        manifest["preconditions"]["expected_existing_evidence_source_ids"],
    )
    check("required_existing_sources", existing_sources == set(manifest["preconditions"]["expected_existing_evidence_source_ids"]), {"found": sorted(existing_sources)})

    fingerprint_errors = []
    for expected in manifest["preconditions"]["existing_entity_fingerprints"]:
        actual = _sha256_record(_existing_entity_state(connection, expected["entity_id"]))
        if actual != expected["sha256"]:
            fingerprint_errors.append({"entity_id": expected["entity_id"], "expected": expected["sha256"], "actual": actual})
    check("matched_entity_drift_lock", not fingerprint_errors, fingerprint_errors or "APRA target fingerprint matches current canonical state.")

    synergy_targets = {
        action["source_external_key"]: action["target_entity_id"]
        for action in manifest["identity_actions"]
        if action["source_external_key"] in {f"supplier:abn:{abn}" for abn in SYNERGY_ABNS}
    }
    check("synergy_abns_remain_separate", len(synergy_targets) == 2 and len(set(synergy_targets.values())) == 2, synergy_targets)

    thinkplace = next(
        action for action in manifest["identity_actions"] if action["source_external_key"] == f"supplier:abn:{THINKPLACE_ABN}"
    )
    former_names = [
        alias for alias in thinkplace["record"]["aliases"]
        if alias["alias_type"] == "former_name" and normalize_name(alias["name"]) == normalize_name("THINKPLACE AUSTRALIA PTY LTD")
    ]
    thinkplace_ok = (
        thinkplace["record"]["canonical_name"] == "SYNERGY GROUP AUSTRALIA QUEENSLAND PTY LTD"
        and any(alias["valid_from"] == "2024-05-18" and alias["valid_to"] == "2026-08-21" for alias in former_names)
    )
    check("thinkplace_temporal_name", thinkplace_ok, {"canonical_name": thinkplace["record"]["canonical_name"], "former_names": former_names})

    consolidations = [
        {
            "relationship_id": action["relationship_id"],
            "CN_IDs": action["record"]["qualifiers"]["CN_IDs"],
            "basis_event_ids": action["record"]["basis_event_ids"],
        }
        for action in manifest["relationship_actions"]
        if len(action["source_external_keys"]) > 1
    ]
    check("relationship_interval_consolidation", len(consolidations) == 4 and all(len(item["CN_IDs"]) == 2 for item in consolidations), consolidations)

    contract_lock = next(
        item
        for item in manifest["source_locks"]
        if item["path"].endswith("austender-contract-proposals.2026-09-21.json")
    )
    contracts = _load_json(root / contract_lock["path"])
    decisions = _load_json(root / manifest["decision_set_lock"]["path"])
    all_identity_keys = {item["source_external_key"] for item in decisions["decisions"]}
    eligible_identity_keys = {item["source_external_key"] for item in manifest["identity_actions"]}
    held_identity_keys = {item["source_external_key"] for item in exclusion_ledger["held_identities"]}
    all_event_keys = {item["event"]["source_external_key"] for item in contracts["proposals"]}
    eligible_event_keys = {item["source_external_key"] for item in manifest["event_actions"]}
    excluded_event_keys = {
        item["event_source_external_key"] for item in exclusion_ledger["excluded_contracts"]
    }
    all_relationship_keys = {
        item["relationship"]["source_external_key"] for item in contracts["proposals"]
    }
    eligible_relationship_keys = {
        key for item in manifest["relationship_actions"] for key in item["source_external_keys"]
    }
    excluded_relationship_keys = {
        item["relationship_source_external_key"]
        for item in exclusion_ledger["excluded_contracts"]
    }
    complete_accounting = (
        all_identity_keys == eligible_identity_keys | held_identity_keys
        and not eligible_identity_keys & held_identity_keys
        and all_event_keys == eligible_event_keys | excluded_event_keys
        and not eligible_event_keys & excluded_event_keys
        and all_relationship_keys == eligible_relationship_keys | excluded_relationship_keys
        and not eligible_relationship_keys & excluded_relationship_keys
    )
    check(
        "complete_source_accounting",
        complete_accounting,
        {
            "identities": {
                "eligible": len(eligible_identity_keys),
                "excluded": len(held_identity_keys),
                "total": len(all_identity_keys),
            },
            "events": {
                "eligible": len(eligible_event_keys),
                "excluded": len(excluded_event_keys),
                "total": len(all_event_keys),
            },
            "relationships": {
                "eligible": len(eligible_relationship_keys),
                "excluded": len(excluded_relationship_keys),
                "total": len(all_relationship_keys),
            },
        },
    )

    regenerated_manifest_hash = _sha256_record(manifest)
    persisted_manifest_hash = _sha256_file(manifest_path)
    check("deterministic_manifest_serialization", persisted_manifest_hash == _sha256_bytes((json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")), {"canonical_record_sha256": regenerated_manifest_hash, "file_sha256": persisted_manifest_hash})
    check("exclusion_ledger_lock", manifest["exclusion_ledger_lock"]["sha256"] == _sha256_file(exclusion_path), manifest["exclusion_ledger_lock"])

    exact_preconditions = (
        set(manifest["preconditions"]["expected_absent_entity_ids"])
        == {item["target_entity_id"] for item in manifest["identity_actions"] if item["action"] == "create"}
        and set(manifest["preconditions"]["expected_absent_event_ids"]) == set(event_ids)
        and set(manifest["preconditions"]["expected_absent_relationship_ids"])
        == set(relationship_ids)
        and set(manifest["preconditions"]["expected_absent_evidence_source_ids"])
        == set(evidence_ids)
        and set(manifest["preconditions"]["expected_absent_evidence_anchor_ids"])
        == set(evidence_anchor_ids)
        and set(manifest["preconditions"]["expected_absent_ingest_run_ids"])
        == {manifest["ingest_run_action"]["ingest_run_id"]}
        and set(manifest["preconditions"]["expected_absent_source_record_ids"])
        == set(source_record_ids)
        and set(
            manifest["preconditions"]["expected_absent_identity_resolution_ids"]
        )
        == set(identity_resolution_ids)
        and set(manifest["preconditions"]["expected_absent_review_queue_item_ids"])
        == set(review_item_ids)
    )
    simulated_replay_conflicts = sum(
        len(manifest["preconditions"][name])
        for name in (
            "expected_absent_entity_ids",
            "expected_absent_event_ids",
            "expected_absent_relationship_ids",
            "expected_absent_evidence_source_ids",
            "expected_absent_evidence_anchor_ids",
            "expected_absent_ingest_run_ids",
            "expected_absent_source_record_ids",
            "expected_absent_identity_resolution_ids",
            "expected_absent_review_queue_item_ids",
        )
    )
    replay_guard = {
        "first_application": "all create IDs must be absent and the APRA fingerprint must match",
        "second_application": "the same manifest must fail the expected-absence precondition before any write",
        "simulated_second_run_conflicts": simulated_replay_conflicts,
        "duplicate_insertions_possible": not exact_preconditions or simulated_replay_conflicts == 0,
    }
    check(
        "idempotency_and_replay_guard",
        exact_preconditions and simulated_replay_conflicts > 0,
        replay_guard,
    )

    database_counts_after = {
        table: connection.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()["count"]
        for table in affected_tables
    }
    check(
        "canonical_database_unchanged",
        database_counts_before == database_counts_after,
        {"before": database_counts_before, "after": database_counts_after},
    )
    failed = [item for item in checks if item["status"] != "pass"]
    return normalize_json_value(
        {
            "validation_version": MANIFEST_VERSION,
            "validation_type": "austender_procurement_manifest_dry_run",
            "generated_at": manifest["generated_at"],
            "status": "pass" if not failed else "fail",
            "canonical_write_performed": False,
            "manifest_path": str(manifest_path.relative_to(root)),
            "manifest_sha256": _sha256_file(manifest_path),
            "exclusion_ledger_path": str(exclusion_path.relative_to(root)),
            "exclusion_ledger_sha256": _sha256_file(exclusion_path),
            "database_state_before": database_counts_before,
            "database_state_after": database_counts_after,
            "counts": manifest["counts"],
            "checks": checks,
            "failures": failed,
        }
    )


def review_markdown(
    manifest: dict[str, Any],
    exclusion: dict[str, Any],
    validation: dict[str, Any],
) -> str:
    def cell(value: Any) -> str:
        return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")

    lines = [
        "# AusTender procurement manifest review",
        "",
        f"**Manifest:** `{manifest['manifest_id']}`  ",
        f"**Scope:** `{manifest['scope_id']}`  ",
        f"**Status:** `{manifest['status']}`  ",
        f"**Dry-run validation:** `{validation['status']}`  ",
        "**Identity decision set:** `accepted_for_manifest_preparation`  ",
        "**Canonical writes performed:** `no`  ",
        "**MCP deployment authorized:** `no`",
        "",
        "## Outcome",
        "",
        "The package is ready for human review. It does not authorize application. The single held identity and all contracts that depend on it are excluded rather than silently accepted.",
        "",
        "| Planned action | Count |",
        "|---|---:|",
        f"| Create entities | {manifest['counts']['identity_create']} |",
        f"| Match existing entities | {manifest['counts']['identity_match']} |",
        f"| Held identities excluded | {manifest['counts']['excluded_identities']} |",
        f"| Create contract events | {manifest['counts']['event_create']} |",
        f"| Contract events excluded | {manifest['counts']['excluded_events']} |",
        f"| Create unique `PROCURES_FROM` relationships | {manifest['counts']['relationship_create']} |",
        f"| Source relationship proposals represented | {manifest['counts']['relationship_source_proposals']} |",
        f"| Interval-identical relationship consolidations | {manifest['counts']['relationship_consolidations']} |",
        f"| Relationships excluded | {manifest['counts']['excluded_relationships']} |",
        f"| Create evidence-source records | {manifest['counts']['evidence_source_create']} |",
        f"| Create evidence anchors | {manifest['counts']['evidence_anchor_create_total']} |",
        f"| Create record-to-evidence links | {manifest['counts']['record_evidence_link_create']} |",
        f"| Register completed ingest runs | {manifest['counts']['ingest_run_create']} |",
        f"| Register source-record audit rows | {manifest['counts']['source_record_create']} |",
        f"| Register identity resolutions | {manifest['counts']['identity_resolution_create']} |",
        f"| Keep unresolved review items open | {manifest['counts']['open_review_item_create']} |",
        "",
        "## Important adjudications",
        "",
        "- APRA is matched to the existing canonical entity and protected by a current-state fingerprint.",
        "- The Australian Energy Regulator is created as a continuous institution; its 1 July 2026 standalone status is preserved in the rationale and not backdated as a body-type claim.",
        "- eSafety is created as an operational organisation with a `statutory_office_agency` subtype and its ACMA support relationship documented in evidence notes.",
        "- ThinkPlace is represented by the current ABR legal entity, with its former legal name and validity dates preserved.",
        "- The two Synergy ABNs produce two distinct entity IDs. No name-only merge occurs.",
        "- Four pairs of contract notices share the same typed endpoints and validity interval. Each pair becomes one canonical relationship backed by two independent contract events; all CN IDs and values remain in qualifiers.",
        "- Each accepted AGOR identity and AusTender contract notice has a deterministic claim-level anchor. Every proposed canonical record is covered by at least one explicit record-to-evidence link.",
        "- All 2,377 source proposals enter the ingest audit. The held identity and its ten dependent event/relationship proposals remain unmatched with eleven open review items.",
        "",
        "## Exclusions",
        "",
    ]
    for identity in exclusion["held_identities"]:
        lines.extend(
            [
                f"### {identity['source_name']}",
                "",
                f"Source key: `{identity['source_external_key']}`  ",
                f"Decision: `{identity['decision']}`  ",
                f"Reason: {identity['rationale']}",
                "",
            ]
        )
    lines.extend(
        [
            "| CN ID | Event ID | Relationship proposal | Exclusion reason |",
            "|---|---|---|---|",
        ]
    )
    for item in exclusion["excluded_contracts"]:
        lines.append(
            f"| `{cell(item['CN_ID'])}` | `{cell(item['event_id'])}` | `{cell(item['relationship_source_external_key'])}` | {cell(item['reason'])} |"
        )
    lines.extend(
        [
            "",
            "## Dry-run checks",
            "",
            "| Check | Result | Details |",
            "|---|---|---|",
        ]
    )
    for check in validation["checks"]:
        details = check["details"]
        if not isinstance(details, str):
            details = json.dumps(details, ensure_ascii=False, sort_keys=True)
        if len(details) > 240:
            details = details[:237] + "..."
        lines.append(f"| {cell(check['name'])} | {cell(check['status'])} | {cell(details)} |")

    lines.extend(
        [
            "",
            "## Identity actions — complete list",
            "",
            "| Action | Role | Source key | Target entity ID | Canonical name | Rationale |",
            "|---|---|---|---|---|---|",
        ]
    )
    for action in manifest["identity_actions"]:
        canonical_name = (
            action["record"]["canonical_name"]
            if action["record"]
            else "Australian Prudential Regulation Authority"
        )
        lines.append(
            "| "
            + " | ".join(
                cell(value)
                for value in (
                    action["action"],
                    action["source_role"],
                    f"`{action['source_external_key']}`",
                    f"`{action['target_entity_id']}`",
                    canonical_name,
                    action["rationale"],
                )
            )
            + " |"
        )

    relationship_by_event = {}
    for action in manifest["relationship_actions"]:
        for event_id in action["record"]["basis_event_ids"]:
            relationship_by_event[event_id] = action
    lines.extend(
        [
            "",
            "## Contract-event and relationship actions — complete list",
            "",
            "| CN ID | Event ID | Relationship ID | Agency entity | Supplier entity | Relationship group size |",
            "|---|---|---|---|---|---:|",
        ]
    )
    for event_action in manifest["event_actions"]:
        event = event_action["record"]
        relationship = relationship_by_event[event["event_id"]]
        participants = {item["role"]: item["entity_id"] for item in event["participants"]}
        lines.append(
            f"| `{cell(event['attributes']['CN_ID'])}` | `{cell(event['event_id'])}` | "
            f"`{cell(relationship['relationship_id'])}` | `{cell(participants['contracting_entity'])}` | "
            f"`{cell(participants['supplier'])}` | {len(relationship['source_external_keys'])} |"
        )
    lines.extend(
        [
            "",
            "## Approval boundary",
            "",
            "Approval of this report should authorize only the construction of an approved manifest version. Application still requires a separate explicit confirmation after all drift locks are revalidated. This package does not authorize a canonical database write or MCP deployment.",
            "",
        ]
    )
    return "\n".join(lines)


def write_package(
    connection: Database,
    *,
    root: Path,
    output_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    review_dir = root / "power-map/08-procurement-consulting/review"
    decision_path = review_dir / "austender-identity-adjudication-research.2026-09-25.json"
    identity_draft_path = review_dir / "austender-identity-review.2026-09-21.json"
    contract_path = review_dir / "austender-contract-proposals.2026-09-21.json"
    abr_path = review_dir / "austender-supplier-abr-research.2026-09-25.json"
    workbook_path = review_dir / "outputs/austender-identity-adjudication-reviewed/Austender_identity_adjudication_research_review_2026-09-25.xlsx"
    exclusion_path = output_dir / "austender-procurement-exclusions.2026-09-25.json"
    manifest_path = output_dir / "austender-procurement-manifest.review-ready.2026-09-25.json"
    validation_path = output_dir / "austender-procurement-dry-run-validation.2026-09-25.json"
    report_path = output_dir / "austender-procurement-manifest-review.2026-09-25.md"
    lock_path = output_dir / "austender-procurement-package-lock.2026-09-25.json"
    output_dir.mkdir(parents=True, exist_ok=True)

    decisions = _load_json(decision_path)
    contracts = _load_json(contract_path)
    held = [item for item in decisions["decisions"] if item["decision"] == "Hold"]
    held_keys = {item["source_external_key"] for item in held}
    excluded = [
        proposal
        for proposal in contracts["proposals"]
        if any(
            participant["source_external_key"] in held_keys
            for participant in proposal["event"]["candidate"]["participant_source_keys"]
        )
    ]
    exclusion = _build_exclusion_ledger(
        root=root,
        generated_at=generated_at,
        decision_package_path=decision_path,
        contract_package_path=contract_path,
        held_decisions=held,
        excluded_proposals=excluded,
    )
    exclusion_path.write_text(
        json.dumps(exclusion, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    manifest = build_manifest(
        connection,
        root=root,
        decision_package_path=decision_path,
        contract_package_path=contract_path,
        identity_draft_path=identity_draft_path,
        abr_package_path=abr_path,
        reviewed_workbook_path=workbook_path,
        exclusion_ledger_path=exclusion_path,
        generated_at=generated_at,
    )
    duplicate = build_manifest(
        connection,
        root=root,
        decision_package_path=decision_path,
        contract_package_path=contract_path,
        identity_draft_path=identity_draft_path,
        abr_package_path=abr_path,
        reviewed_workbook_path=workbook_path,
        exclusion_ledger_path=exclusion_path,
        generated_at=generated_at,
    )
    if canonical_json(manifest) != canonical_json(duplicate):
        raise ValueError("Manifest generation is not deterministic")
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    validation = validate_manifest(
        connection,
        root=root,
        manifest=manifest,
        exclusion_ledger=exclusion,
        manifest_path=manifest_path,
        exclusion_path=exclusion_path,
    )
    validation_path.write_text(
        json.dumps(validation, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(review_markdown(manifest, exclusion, validation), encoding="utf-8")
    schema_path = root / "power-map/01-ontology/schemas/austender_procurement_manifest.schema.v0.1.0.json"
    package_lock = normalize_json_value(
        {
            "lock_version": MANIFEST_VERSION,
            "lock_type": "austender_procurement_manifest_package",
            "manifest_id": manifest["manifest_id"],
            "generated_at": generated_at,
            "status": "review_ready",
            "canonical_write_authorised": False,
            "files": [
                _file_lock(root, manifest_path),
                _file_lock(root, exclusion_path),
                _file_lock(root, validation_path),
                _file_lock(root, report_path),
                _file_lock(root, schema_path),
            ],
        }
    )
    lock_path.write_text(
        json.dumps(package_lock, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "manifest": manifest,
        "exclusion": exclusion,
        "validation": validation,
        "package_lock": package_lock,
        "paths": {
            "manifest": manifest_path,
            "exclusion": exclusion_path,
            "validation": validation_path,
            "report": report_path,
            "lock": lock_path,
        },
    }
