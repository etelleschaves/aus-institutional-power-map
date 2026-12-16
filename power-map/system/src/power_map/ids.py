"""Deterministic identifiers and conservative normalization helpers."""

from __future__ import annotations

import re
import unicodedata
import uuid
from typing import Optional


NAMESPACE = uuid.UUID("58c03f82-2a92-5ae3-9402-0f4e93402c68")


def stable_id(prefix: str, *parts: object) -> str:
    material = "\x1f".join(str(part).strip() for part in parts)
    return f"{prefix}-{uuid.uuid5(NAMESPACE, material).hex}"


def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def normalize_external_id(system: str, value: str) -> str:
    system_key = normalize_name(system).replace(" ", "_")
    normalized = unicodedata.normalize("NFKC", value).strip()
    if system_key in {"abn", "acn"}:
        return re.sub(r"\D", "", normalized)
    if system_key in {
        "apra_rse_registration",
        "apra_rse_licensee",
        "apra_product_unique_identifier",
    }:
        return re.sub(r"\s+", "", normalized).upper()
    return normalized.casefold()


def entity_id_from_external(system: str, value: str) -> str:
    return stable_id("ent", "external", normalize_name(system), normalize_external_id(system, value))


def alias_id(entity_id: str, name: str, alias_type: str, valid_from: Optional[str]) -> str:
    return stable_id("als", entity_id, normalize_name(name), alias_type, valid_from or "")


def external_identifier_id(entity_id: str, system: str, value: str) -> str:
    return stable_id("xid", entity_id, normalize_name(system), normalize_external_id(system, value))


def snapshot_id(sha256_hex: str) -> str:
    return f"snap-{sha256_hex[:32]}"


def snapshot_evidence_id(sha256_hex: str) -> str:
    return f"src-snapshot-{sha256_hex[:32]}"


def source_record_id(
    adapter_name: str,
    adapter_version: str,
    snapshot: str,
    source_external_key: str,
    record_type: str,
) -> str:
    return stable_id("srec", adapter_name, adapter_version, snapshot, source_external_key, record_type)


def ingest_run_id(adapter_name: str, adapter_version: str, snapshot: str) -> str:
    return stable_id("run", adapter_name, adapter_version, snapshot)


def review_item_id(source_record: str, reason_code: str) -> str:
    return stable_id("rev", source_record, reason_code)


def identity_resolution_id(source_record: str, method: str, canonical_entity_id: Optional[str]) -> str:
    return stable_id("ires", source_record, method, canonical_entity_id or "")


def relationship_id(
    subject_id: str,
    predicate: str,
    object_id: str,
    valid_from: Optional[str] = None,
    valid_to: Optional[str] = None,
) -> str:
    return stable_id("rel", subject_id, predicate, object_id, valid_from or "", valid_to or "")


def derived_event_id(source_system: str, external_key: str) -> str:
    return stable_id("evt", source_system, external_key)


def reform_component_id(reform_id: str, component_key: str) -> str:
    return stable_id("cmp", reform_id, normalize_name(component_key))


def claim_id_from_external(source_system: str, external_key: str) -> str:
    return stable_id("clm", source_system, external_key)


def export_run_id(snapshot_date: str, sha256_hex: str) -> str:
    return stable_id("exp", snapshot_date, sha256_hex)
