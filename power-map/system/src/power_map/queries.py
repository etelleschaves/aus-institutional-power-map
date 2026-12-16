"""Read-only, domain-neutral queries over the canonical power-map store.

The functions in this module are the shared contract for the CLI, MCP server,
and future applications. They return JSON-serializable dictionaries, expose
stable record identifiers, and never infer influence or coordination from
similarity, co-participation, or a missing record.
"""

from __future__ import annotations

import re
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Optional, Sequence

from .db import Database, decode_json, normalize_json_value


STANCE_VALUES = {"supports", "opposes", "mixed", "conditional", "neutral", "unclear"}
JSON_FIELDS = {
    "alternative_explanations",
    "attributes",
    "decision_stages",
    "entity_subtypes",
    "input_record_ids",
    "jurisdictions",
    "qualifiers",
    "reasons",
    "resistance_channels",
    "tags",
}
READ_CONTROLS = {
    "record_scope": "verified canonical records",
    "missing_data": "Absence of a record is not evidence that an entity, relationship, event, or position does not exist.",
    "non_inference": "Shared positions, sources, events, or relationships do not by themselves establish coordination, causation, or influence.",
}

APRA_2021_OUTCOME_DATASET = "apra-2021-performance-result-product-identities"
HISTORICAL_PRESENCE_VALUES = {
    "present_in_current_snapshot",
    "not_present_in_current_snapshot",
}

PROCUREMENT_DATASET_ID = "commonwealth-mas-panel-contract-notices-fy2025-26"
PROCUREMENT_STANDING_OFFER_ID = "SON3751667"
PROCUREMENT_SNAPSHOT_ID = "snap-94f3aa7a57d42b4c8780a3ac04569c25"
PROCUREMENT_INGEST_RUN_ID = "run-43f291f9d7cb5a31b6d29fade17e9c3e"
PROCUREMENT_CONTROLS = {
    "record_scope": (
        "Verified canonical contract-award events derived from the FY2025-26 "
        "AusTender Publish Date report for standing offer SON3751667."
    ),
    "reported_value": (
        "Reported value is the AusTender notice value. It is not actual expenditure, "
        "payment, supplier revenue, profit, savings, or value for money."
    ),
    "relationship_semantics": (
        "PROCURES_FROM records a reported contractual relationship only. It does not "
        "establish lobbying, influence, endorsement, policy authorship, coordination, "
        "performance, or institutional capture."
    ),
    "missing_data": (
        "The report omits row-level publish date, consultancy indicator, amendment "
        "sequence, agency identifier, UNSPSC code, cancellation status, confidentiality "
        "fields, options, and maximum end date. Missing values are not inferred."
    ),
    "population_boundary": (
        "Absence from this source-defined report is not evidence that an organisation "
        "has no other Commonwealth contracts or institutional relationships."
    ),
}


def _limit(value: int, *, maximum: int = 200) -> int:
    if value < 1 or value > maximum:
        raise ValueError(f"limit must be between 1 and {maximum}")
    return value


def _as_of(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as exc:
        raise ValueError("as_of must be an ISO date in YYYY-MM-DD form") from exc


def _decode_record(row: Any) -> dict[str, Any]:
    record = dict(row)
    for field in JSON_FIELDS.intersection(record):
        if record[field] is not None:
            record[field] = decode_json(record[field])
    return normalize_json_value(record)


def _decode_records(rows: Iterable[Any]) -> list[dict[str, Any]]:
    return [_decode_record(row) for row in rows]


def _entity_summary(connection: Database, entity_id: str) -> dict[str, Any]:
    row = connection.execute(
        """
        SELECT entity_id, entity_type, entity_subtypes, canonical_name, description,
               jurisdictions, tags, status, valid_from, valid_to, review_status,
               confidence
        FROM entities
        WHERE entity_id = ?
        """,
        (entity_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Unknown entity_id: {entity_id}")
    entity = _decode_record(row)
    entity["aliases"] = _decode_records(
        connection.execute(
            """
            SELECT alias_id, name, alias_type, valid_from, valid_to
            FROM entity_aliases
            WHERE entity_id = ?
            ORDER BY lower(name), alias_id
            """,
            (entity_id,),
        ).fetchall()
    )
    entity["external_identifiers"] = _decode_records(
        connection.execute(
            """
            SELECT external_identifier_id, system, value, valid_from, valid_to
            FROM external_identifiers
            WHERE entity_id = ?
            ORDER BY lower(system), lower(value), external_identifier_id
            """,
            (entity_id,),
        ).fetchall()
    )
    return entity


def search_entities(
    connection: Database,
    query: str,
    *,
    entity_type: Optional[str] = None,
    limit: int = 20,
) -> dict[str, Any]:
    """Find verified entities by canonical name, alias, or external identifier."""
    term = query.strip().casefold()
    if not term:
        raise ValueError("query must contain at least one non-whitespace character")
    limit = _limit(limit)
    parameters: list[Any] = [f"%{term}%", f"%{term}%", f"%{term}%", f"%{term}%"]
    type_filter = ""
    if entity_type:
        type_filter = " AND e.entity_type = ?"
        parameters.append(entity_type)
    parameters.append(limit)
    rows = connection.execute(
        f"""
        SELECT e.entity_id
        FROM entities e
        WHERE e.review_status = 'verified'
          AND (
              lower(e.canonical_name) LIKE ?
              OR EXISTS (
                  SELECT 1 FROM entity_aliases a
                  WHERE a.entity_id = e.entity_id AND lower(a.name) LIKE ?
              )
              OR EXISTS (
                  SELECT 1 FROM external_identifiers x
                  WHERE x.entity_id = e.entity_id
                    AND (lower(x.value) LIKE ? OR lower(x.normalized_value) LIKE ?)
              )
          )
          {type_filter}
        ORDER BY lower(e.canonical_name), e.entity_id
        LIMIT ?
        """,
        parameters,
    ).fetchall()
    entities = [_entity_summary(connection, row["entity_id"]) for row in rows]
    return {
        "query": query,
        "filters": {"entity_type": entity_type},
        "count": len(entities),
        "entities": entities,
        "controls": READ_CONTROLS,
    }


def get_entity_profile(
    connection: Database,
    entity_id: str,
    *,
    as_of: Optional[str] = None,
    relationship_limit: int = 100,
    event_limit: int = 50,
    claim_limit: int = 100,
) -> dict[str, Any]:
    """Return identity, network, event, and reform-position context for an entity."""
    as_of = _as_of(as_of)
    relationship_limit = _limit(relationship_limit)
    event_limit = _limit(event_limit)
    claim_limit = _limit(claim_limit)
    entity = _entity_summary(connection, entity_id)

    temporal_relationship = ""
    relationship_parameters: list[Any] = [entity_id, entity_id]
    if as_of:
        temporal_relationship = (
            " AND (r.valid_from IS NULL OR r.valid_from <= ?)"
            " AND (r.valid_to IS NULL OR r.valid_to >= ?)"
        )
        relationship_parameters.extend([as_of, as_of])
    relationship_parameters.append(relationship_limit)
    relationship_rows = connection.execute(
        f"""
        SELECT r.relationship_id, r.subject_id, s.canonical_name AS subject_name,
               r.predicate, r.object_id, o.canonical_name AS object_name,
               r.valid_from, r.valid_to, r.recorded_at, r.jurisdictions,
               r.reform_id, rf.canonical_name AS reform_name, r.assertion_type,
               r.review_status, r.confidence, r.resistance_channels,
               r.decision_stages, r.qualifiers, r.derivation_rule,
               r.input_record_ids, r.hypothesis_text, r.falsification_condition,
               r.alternative_explanations
        FROM relationships r
        JOIN entities s ON s.entity_id = r.subject_id
        JOIN entities o ON o.entity_id = r.object_id
        LEFT JOIN entities rf ON rf.entity_id = r.reform_id
        WHERE (r.subject_id = ? OR r.object_id = ?)
          AND r.review_status = 'verified'
          {temporal_relationship}
        ORDER BY r.predicate, lower(s.canonical_name), lower(o.canonical_name),
                 r.relationship_id
        LIMIT ?
        """,
        relationship_parameters,
    ).fetchall()
    relationships = _decode_records(relationship_rows)
    for relationship in relationships:
        relationship["direction"] = (
            "outgoing" if relationship["subject_id"] == entity_id else "incoming"
        )

    temporal_event = ""
    event_parameters: list[Any] = [entity_id]
    if as_of:
        temporal_event = " AND (ev.event_date IS NULL OR ev.event_date <= ?)"
        event_parameters.append(as_of)
    event_parameters.append(event_limit)
    events = _decode_records(
        connection.execute(
            f"""
            SELECT ev.event_id, ev.event_type, ev.name, ev.description,
                   ev.event_date, ev.event_end_date, ev.date_precision,
                   ev.decision_stage, ev.jurisdictions, ev.outcome_status,
                   ev.review_status, ev.confidence, ev.attributes, ep.role
            FROM event_participants ep
            JOIN events ev ON ev.event_id = ep.event_id
            WHERE ep.entity_id = ? AND ev.review_status = 'verified'
              {temporal_event}
            ORDER BY ev.event_date DESC, ev.event_id, ep.role
            LIMIT ?
            """,
            event_parameters,
        ).fetchall()
    )

    temporal_claim = ""
    claim_parameters: list[Any] = [entity_id]
    if as_of:
        temporal_claim = (
            " AND (c.valid_from IS NULL OR c.valid_from <= ?)"
            " AND (c.valid_to IS NULL OR c.valid_to >= ?)"
        )
        claim_parameters.extend([as_of, as_of])
    claim_parameters.append(claim_limit)
    claims = _decode_records(
        connection.execute(
            f"""
            SELECT c.claim_id, c.reform_id, rf.canonical_name AS reform_name,
                   c.component_id, rc.component_key, rc.name AS component_name,
                   c.submission_event_id, c.claim_kind, c.stance, c.statement,
                   c.reasons, c.valid_from, c.valid_to, c.assertion_type,
                   c.confidence
            FROM claims c
            JOIN entities rf ON rf.entity_id = c.reform_id
            JOIN reform_components rc ON rc.component_id = c.component_id
            WHERE c.claimant_id = ? AND c.review_status = 'verified'
              AND rc.review_status = 'verified'
              {temporal_claim}
            ORDER BY lower(rf.canonical_name), rc.sort_order, c.claim_kind, c.claim_id
            LIMIT ?
            """,
            claim_parameters,
        ).fetchall()
    )
    return {
        "entity": entity,
        "as_of": as_of,
        "relationships": relationships,
        "events": events,
        "claims": claims,
        "counts": {
            "relationships": len(relationships),
            "events": len(events),
            "claims": len(claims),
        },
        "controls": READ_CONTROLS,
    }


def list_reforms(
    connection: Database,
    *,
    query: Optional[str] = None,
    limit: int = 50,
) -> dict[str, Any]:
    """List verified entities that have a verified reform-component taxonomy."""
    limit = _limit(limit)
    parameters: list[Any] = []
    name_filter = ""
    if query is not None:
        term = query.strip().casefold()
        if not term:
            raise ValueError("query must contain at least one non-whitespace character")
        name_filter = " AND lower(e.canonical_name) LIKE ?"
        parameters.append(f"%{term}%")
    parameters.append(limit)
    rows = connection.execute(
        f"""
        SELECT e.entity_id
        FROM entities e
        WHERE e.review_status = 'verified'
          AND EXISTS (
              SELECT 1 FROM reform_components rc
              WHERE rc.reform_id = e.entity_id AND rc.review_status = 'verified'
          )
          {name_filter}
        ORDER BY lower(e.canonical_name), e.entity_id
        LIMIT ?
        """,
        parameters,
    ).fetchall()
    reforms = []
    for row in rows:
        reform = _entity_summary(connection, row["entity_id"])
        reform["component_count"] = connection.execute(
            """
            SELECT COUNT(*) AS count FROM reform_components
            WHERE reform_id = ? AND review_status = 'verified'
            """,
            (row["entity_id"],),
        ).fetchone()["count"]
        reform["claim_count"] = connection.execute(
            """
            SELECT COUNT(*) AS count FROM claims
            WHERE reform_id = ? AND review_status = 'verified'
            """,
            (row["entity_id"],),
        ).fetchone()["count"]
        reforms.append(normalize_json_value(reform))
    return {
        "query": query,
        "count": len(reforms),
        "reforms": reforms,
        "controls": READ_CONTROLS,
    }


def get_reform_components(connection: Database, reform_id: str) -> dict[str, Any]:
    """Return a reform's verified component taxonomy and observed stance counts."""
    reform = _entity_summary(connection, reform_id)
    rows = connection.execute(
        """
        SELECT rc.component_id, rc.component_key, rc.name, rc.description,
               rc.sort_order, rc.status, rc.review_status, rc.source_anchor_id,
               a.locator AS source_locator, a.paraphrase AS source_paraphrase,
               es.evidence_source_id, es.title AS source_title,
               es.canonical_url AS source_url
        FROM reform_components rc
        JOIN evidence_anchors a ON a.anchor_id = rc.source_anchor_id
        JOIN evidence_sources es ON es.evidence_source_id = a.evidence_source_id
        WHERE rc.reform_id = ? AND rc.review_status = 'verified'
        ORDER BY rc.sort_order, rc.component_id
        """,
        (reform_id,),
    ).fetchall()
    components = _decode_records(rows)
    if not components:
        raise ValueError(f"Entity has no verified reform components: {reform_id}")
    for component in components:
        stance_rows = connection.execute(
            """
            SELECT stance, COUNT(*) AS count
            FROM claims
            WHERE component_id = ? AND review_status = 'verified'
            GROUP BY stance
            ORDER BY stance
            """,
            (component["component_id"],),
        ).fetchall()
        component["stance_counts"] = {
            row["stance"]: row["count"] for row in stance_rows
        }
        component["claim_count"] = sum(component["stance_counts"].values())
    return {
        "reform": reform,
        "count": len(components),
        "components": components,
        "controls": READ_CONTROLS,
    }


def get_actor_positions(
    connection: Database,
    reform_id: str,
    *,
    actor_id: Optional[str] = None,
    component_key: Optional[str] = None,
    stance: Optional[str] = None,
    as_of: Optional[str] = None,
    limit: int = 200,
) -> dict[str, Any]:
    """Return verified, evidence-backed actor claims about a reform."""
    _entity_summary(connection, reform_id)
    as_of = _as_of(as_of)
    limit = _limit(limit)
    if stance is not None and stance not in STANCE_VALUES:
        raise ValueError(f"stance must be one of: {', '.join(sorted(STANCE_VALUES))}")
    filters = ["c.reform_id = ?", "c.review_status = 'verified'", "rc.review_status = 'verified'"]
    parameters: list[Any] = [reform_id]
    if actor_id:
        filters.append("c.claimant_id = ?")
        parameters.append(actor_id)
    if component_key:
        filters.append("rc.component_key = ?")
        parameters.append(component_key)
    if stance:
        filters.append("c.stance = ?")
        parameters.append(stance)
    if as_of:
        filters.extend(
            [
                "(c.valid_from IS NULL OR c.valid_from <= ?)",
                "(c.valid_to IS NULL OR c.valid_to >= ?)",
            ]
        )
        parameters.extend([as_of, as_of])
    total_count = connection.execute(
        f"""
        SELECT COUNT(*) AS count
        FROM claims c
        JOIN reform_components rc ON rc.component_id = c.component_id
        WHERE {' AND '.join(filters)}
        """,
        parameters,
    ).fetchone()["count"]
    parameters.append(limit)
    positions = _decode_records(
        connection.execute(
            f"""
            SELECT c.claim_id, c.claimant_id AS actor_id,
                   actor.canonical_name AS actor_name, actor.entity_type AS actor_type,
                   actor.entity_subtypes AS actor_subtypes, c.reform_id,
                   reform.canonical_name AS reform_name, c.component_id,
                   rc.component_key, rc.name AS component_name, rc.sort_order,
                   c.submission_event_id, ev.name AS submission_event_name,
                   ev.event_date AS submission_date, c.claim_kind, c.stance,
                   c.statement, c.reasons, c.valid_from, c.valid_to,
                   c.assertion_type, c.confidence,
                   (SELECT COUNT(*) FROM claim_evidence ce WHERE ce.claim_id = c.claim_id)
                       AS evidence_count
            FROM claims c
            JOIN entities actor ON actor.entity_id = c.claimant_id
            JOIN entities reform ON reform.entity_id = c.reform_id
            JOIN reform_components rc ON rc.component_id = c.component_id
            LEFT JOIN events ev ON ev.event_id = c.submission_event_id
            WHERE {' AND '.join(filters)}
            ORDER BY lower(actor.canonical_name), rc.sort_order, c.claim_kind, c.claim_id
            LIMIT ?
            """,
            parameters,
        ).fetchall()
    )
    return {
        "reform_id": reform_id,
        "filters": {
            "actor_id": actor_id,
            "component_key": component_key,
            "stance": stance,
            "as_of": as_of,
        },
        "count": len(positions),
        "total_count": total_count,
        "truncated": total_count > len(positions),
        "positions": positions,
        "controls": READ_CONTROLS,
    }


def compare_actor_positions(
    connection: Database,
    reform_id: str,
    actor_ids: Sequence[str],
    *,
    component_keys: Optional[Sequence[str]] = None,
    as_of: Optional[str] = None,
) -> dict[str, Any]:
    """Build an explicit actor-by-component comparison without inferring influence."""
    as_of = _as_of(as_of)
    unique_actor_ids = list(dict.fromkeys(actor_ids))
    if len(unique_actor_ids) < 2 or len(unique_actor_ids) > 20:
        raise ValueError("actor_ids must contain between 2 and 20 distinct IDs")
    actors = [_entity_summary(connection, actor_id) for actor_id in unique_actor_ids]
    component_result = get_reform_components(connection, reform_id)
    components = component_result["components"]
    if component_keys is not None:
        requested = list(dict.fromkeys(component_keys))
        known = {component["component_key"] for component in components}
        unknown = sorted(set(requested) - known)
        if unknown:
            raise ValueError(f"Unknown component_key values: {', '.join(unknown)}")
        components = [
            component for component in components if component["component_key"] in requested
        ]
    positions = []
    for actor_id in unique_actor_ids:
        actor_result = get_actor_positions(
            connection,
            reform_id,
            actor_id=actor_id,
            as_of=as_of,
            limit=200,
        )
        if actor_result["truncated"]:
            raise ValueError(
                f"Actor {actor_id} has more than 200 matching claims; use a narrower comparison"
            )
        positions.extend(actor_result["positions"])
    cells: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for position in positions:
        cells.setdefault((position["actor_id"], position["component_key"]), []).append(position)

    rows = []
    classifications: Counter[str] = Counter()
    for component in components:
        actor_cells = []
        recorded_stances: set[str] = set()
        recorded_actor_count = 0
        for actor in actors:
            cell_claims = cells.get((actor["entity_id"], component["component_key"]), [])
            stances = sorted({claim["stance"] for claim in cell_claims})
            if stances:
                recorded_actor_count += 1
                recorded_stances.update(stances)
            actor_cells.append(
                {
                    "actor_id": actor["entity_id"],
                    "actor_name": actor["canonical_name"],
                    "stances": stances,
                    "claims": cell_claims,
                }
            )
        if recorded_actor_count == 0:
            classification = "unrecorded"
        elif recorded_actor_count < len(actors):
            classification = "partial"
        elif len(recorded_stances) == 1:
            classification = "aligned"
        else:
            classification = "divergent"
        classifications[classification] += 1
        rows.append(
            {
                "component_id": component["component_id"],
                "component_key": component["component_key"],
                "component_name": component["name"],
                "classification": classification,
                "actors": actor_cells,
            }
        )
    return {
        "reform": component_result["reform"],
        "as_of": as_of,
        "actors": actors,
        "component_count": len(rows),
        "classification_counts": dict(sorted(classifications.items())),
        "components": rows,
        "controls": {
            **READ_CONTROLS,
            "comparison": "Aligned means only that every selected actor has the same recorded stance for that component; it is not evidence of coordination or influence.",
        },
    }


def _source_link(canonical_url: str, locator: str) -> str:
    from .source_links import source_link

    return source_link(canonical_url, locator)


def trace_claim_evidence(
    connection: Database,
    claim_id: str,
    *,
    include_superseded: bool = False,
    include_extracted_text: bool = False,
    excerpt_chars: int = 600,
) -> dict[str, Any]:
    """Trace an active claim, or an explicitly requested superseded claim, to evidence."""
    if excerpt_chars < 100 or excerpt_chars > 5000:
        raise ValueError("excerpt_chars must be between 100 and 5000")
    row = connection.execute(
        """
        SELECT c.claim_id, c.claimant_id AS actor_id,
               actor.canonical_name AS actor_name, c.reform_id,
               reform.canonical_name AS reform_name, c.component_id,
               rc.component_key, rc.name AS component_name, c.submission_event_id,
               ev.name AS submission_event_name, ev.event_date AS submission_date,
               c.claim_kind, c.stance, c.statement, c.reasons, c.valid_from,
               c.valid_to, c.assertion_type, c.review_status, c.confidence
        FROM claims c
        JOIN entities actor ON actor.entity_id = c.claimant_id
        JOIN entities reform ON reform.entity_id = c.reform_id
        JOIN reform_components rc ON rc.component_id = c.component_id
        LEFT JOIN events ev ON ev.event_id = c.submission_event_id
        WHERE c.claim_id = ?
        """,
        (claim_id,),
    ).fetchone()
    if row is None or (
        row["review_status"] != "verified"
        and not (include_superseded and row["review_status"] == "superseded")
    ):
        qualifier = "verified or superseded" if include_superseded else "verified"
        raise ValueError(f"Unknown {qualifier} claim_id: {claim_id}")
    claim = _decode_record(row)
    evidence_rows = connection.execute(
        """
        SELECT ce.evidence_source_id, es.source_type, es.authority_tier,
               es.publisher, es.title AS source_title, es.canonical_url,
               es.published_at, es.retrieved_at, es.snapshot_status,
               es.content_hash, es.archived_location, ce.anchor_id,
               a.anchor_type, a.locator, a.paraphrase, a.extracted_text
        FROM claim_evidence ce
        JOIN evidence_sources es ON es.evidence_source_id = ce.evidence_source_id
        JOIN evidence_anchors a ON a.anchor_id = ce.anchor_id
        WHERE ce.claim_id = ?
        ORDER BY es.evidence_source_id, a.locator, a.anchor_id
        """,
        (claim_id,),
    ).fetchall()
    evidence = _decode_records(evidence_rows)
    for item in evidence:
        item["source_link"] = _source_link(item["canonical_url"], item["locator"])
        text = item.pop("extracted_text", None)
        if include_extracted_text:
            item["extracted_text"] = text
        elif text:
            item["text_excerpt"] = text[:excerpt_chars]
    correction_row = connection.execute(
        """
        SELECT correction_id, predecessor_claim_id, replacement_claim_id,
               reason_code, rationale, reviewer, approved_at, authorization_note,
               predecessor_sha256, replacement_sha256, manifest_sha256, applied_at
        FROM claim_corrections
        WHERE predecessor_claim_id = ? OR replacement_claim_id = ?
        """,
        (claim_id, claim_id),
    ).fetchone()
    correction_lineage = None
    if correction_row:
        correction_lineage = normalize_json_value(dict(correction_row))
        correction_lineage["role"] = (
            "predecessor"
            if correction_lineage["predecessor_claim_id"] == claim_id
            else "replacement"
        )
    return {
        "claim": claim,
        "evidence_count": len(evidence),
        "evidence": evidence,
        "correction_lineage": correction_lineage,
        "controls": {
            **READ_CONTROLS,
            "quotation": "Paraphrases and excerpts are evidence aids; use the linked primary source and exact locator for publication or adjudication.",
            "corrections": "Superseded claims are excluded by default. When explicitly requested, their original evidence and correction lineage remain inspectable.",
        },
    }


def _record_evidence_trace(
    connection: Database,
    record_kind: str,
    record_id: str,
    *,
    evidence_kind: str,
) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT re.evidence_source_id, es.source_type, es.authority_tier,
               es.publisher, es.title AS source_title, es.canonical_url,
               es.published_at, es.retrieved_at, es.snapshot_status,
               es.content_hash, es.archived_location, re.anchor_id,
               a.anchor_type, a.locator, a.paraphrase
        FROM record_evidence re
        JOIN evidence_sources es ON es.evidence_source_id = re.evidence_source_id
        LEFT JOIN evidence_anchors a
          ON a.anchor_id = re.anchor_id
         AND a.evidence_source_id = re.evidence_source_id
        WHERE re.record_kind = ? AND re.record_id = ?
        ORDER BY re.evidence_source_id, a.locator, re.anchor_id
        """,
        (record_kind, record_id),
    ).fetchall()
    evidence = _decode_records(rows)
    for item in evidence:
        item["evidence_kind"] = evidence_kind
        locator = item.get("locator")
        item["source_link"] = (
            _source_link(item["canonical_url"], locator)
            if locator
            else item["canonical_url"]
        )
    return evidence


def _historical_product_outcome_rows(connection: Database) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT ev.event_id, ev.event_type, ev.name, ev.description,
               ev.event_date, ev.date_precision, ev.outcome_status,
               ev.review_status, ev.confidence, ev.attributes,
               ep.entity_id AS product_id, ep.role,
               e.canonical_name AS canonical_product_name,
               e.status AS canonical_product_status,
               e.review_status AS product_review_status,
               e.confidence AS product_confidence
        FROM events ev
        JOIN event_participants ep ON ep.event_id = ev.event_id
        JOIN entities e ON e.entity_id = ep.entity_id
        WHERE ev.event_type = 'test_result'
          AND ev.review_status = 'verified'
          AND ep.role = 'tested_product'
          AND e.review_status = 'verified'
        ORDER BY lower(e.canonical_name), ev.event_id
        """
    ).fetchall()
    outcomes: list[dict[str, Any]] = []
    for row in rows:
        event = _decode_record(row)
        attributes = event.pop("attributes")
        if attributes.get("identity_decision_set") != APRA_2021_OUTCOME_DATASET:
            continue
        pui = str(attributes.get("product_unique_identifier") or "")
        identifiers = _decode_records(
            connection.execute(
                """
                SELECT external_identifier_id, system, value, valid_from, valid_to
                FROM external_identifiers
                WHERE entity_id = ?
                ORDER BY lower(system), lower(value), external_identifier_id
                """,
                (event["product_id"],),
            ).fetchall()
        )
        canonical_puis = [
            item["value"]
            for item in identifiers
            if item["system"] == "apra_product_unique_identifier"
        ]
        if canonical_puis != [pui]:
            raise ValueError(
                f"Historical outcome {event['event_id']} does not resolve to exactly one matching APRA PUI"
            )
        presence = (
            "present_in_current_snapshot"
            if event["canonical_product_status"] == "current"
            else "not_present_in_current_snapshot"
        )
        outcome_evidence = _record_evidence_trace(
            connection,
            "event",
            event["event_id"],
            evidence_kind="outcome",
        )
        identity_evidence = _record_evidence_trace(
            connection,
            "entity",
            event["product_id"],
            evidence_kind="product_identity",
        )
        outcome = {
            **event,
            "product_unique_identifier": pui,
            "historical_product_name": attributes.get("historical_product_name"),
            "historical_product_type": attributes.get("historical_product_type"),
            "historical_rse": attributes.get("historical_rse"),
            "historical_result_source_row": attributes.get("historical_result_source_row"),
            "result": attributes.get("result"),
            "published_result_indicator": attributes.get("published_result_indicator"),
            "pass_due_to_short_history": bool(attributes.get("pass_due_to_short_history")),
            "identity_match_method": attributes.get("identity_match_method"),
            "identity_decision_set": attributes.get("identity_decision_set"),
            "aggregate_event_id": attributes.get("aggregate_event_id"),
            "current_presence": presence,
            "current_product_name": (
                event["canonical_product_name"]
                if presence == "present_in_current_snapshot"
                else None
            ),
            "external_identifiers": identifiers,
            "evidence": outcome_evidence + identity_evidence,
        }
        outcomes.append(normalize_json_value(outcome))
    return outcomes


def list_historical_product_outcomes(
    connection: Database,
    *,
    result: Optional[str] = None,
    current_presence: Optional[str] = None,
    product_type: Optional[str] = None,
    match_confidence: Optional[str] = None,
    limit: int = 200,
) -> dict[str, Any]:
    """List the APRA 2021 product outcomes without inferring later lineage."""
    limit = _limit(limit)
    if result not in {None, "pass", "fail"}:
        raise ValueError("result must be pass or fail")
    if current_presence not in {None, *HISTORICAL_PRESENCE_VALUES}:
        raise ValueError(
            "current_presence must be present_in_current_snapshot or not_present_in_current_snapshot"
        )
    if match_confidence not in {None, "high", "medium", "low"}:
        raise ValueError("match_confidence must be high, medium, or low")
    normalized_type = product_type.strip().casefold() if product_type else None

    outcomes = []
    for outcome in _historical_product_outcome_rows(connection):
        if result and outcome["result"] != result:
            continue
        if current_presence and outcome["current_presence"] != current_presence:
            continue
        if normalized_type and str(outcome["historical_product_type"]).casefold() != normalized_type:
            continue
        if match_confidence and outcome["confidence"] != match_confidence:
            continue
        outcomes.append(outcome)
    outcomes.sort(
        key=lambda item: (
            str(item["historical_product_name"]).casefold(),
            item["product_unique_identifier"],
            item["event_id"],
        )
    )
    matched_count = len(outcomes)
    returned = outcomes[:limit]
    return {
        "dataset_id": APRA_2021_OUTCOME_DATASET,
        "filters": {
            "result": result,
            "current_presence": current_presence,
            "product_type": product_type,
            "match_confidence": match_confidence,
        },
        "matched_count": matched_count,
        "returned_count": len(returned),
        "truncated": matched_count > limit,
        "outcomes": returned,
        "controls": {
            **READ_CONTROLS,
            "continuity": "Current presence is a snapshot comparison only. Not-present status does not establish closure, merger, transfer, renaming, or a successor.",
            "result_semantics": "Pass* is preserved through published_result_indicator and pass_due_to_short_history; the normalized result remains pass.",
        },
    }


def get_historical_product_outcome(
    connection: Database,
    *,
    product_id: Optional[str] = None,
    product_unique_identifier: Optional[str] = None,
    event_id: Optional[str] = None,
) -> dict[str, Any]:
    """Return one exact APRA 2021 product outcome by stable ID or PUI."""
    supplied = [
        value
        for value in (product_id, product_unique_identifier, event_id)
        if value is not None
    ]
    if len(supplied) != 1:
        raise ValueError(
            "Provide exactly one of product_id, product_unique_identifier, or event_id"
        )
    outcomes = _historical_product_outcome_rows(connection)
    matches = [
        outcome
        for outcome in outcomes
        if (product_id is not None and outcome["product_id"] == product_id)
        or (
            product_unique_identifier is not None
            and outcome["product_unique_identifier"] == product_unique_identifier
        )
        or (event_id is not None and outcome["event_id"] == event_id)
    ]
    if not matches:
        identifier = product_id or product_unique_identifier or event_id
        raise ValueError(f"Unknown APRA 2021 product outcome identifier: {identifier}")
    if len(matches) != 1:
        raise ValueError("Historical product outcome identifier is not unique")
    return {
        "dataset_id": APRA_2021_OUTCOME_DATASET,
        "outcome": matches[0],
        "controls": {
            **READ_CONTROLS,
            "continuity": "Current presence is a snapshot comparison only. Not-present status does not establish closure, merger, transfer, renaming, or a successor.",
        },
    }


def _procurement_decimal(value: Any, *, field: str) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a decimal value") from exc


def get_record_evidence_refs(
    connection: Database,
    *,
    record_kind: str,
    record_ids: set[str],
) -> dict[str, list[dict[str, Any]]]:
    evidence: dict[str, list[dict[str, Any]]] = {record_id: [] for record_id in record_ids}
    if not record_ids:
        return evidence
    rows = connection.execute(
        """
        SELECT re.record_id, re.evidence_source_id, re.anchor_id,
               a.anchor_type, a.locator, a.paraphrase,
               es.source_type, es.title AS source_title, es.publisher,
               es.canonical_url AS source_url, es.content_hash,
               es.review_status AS source_review_status
        FROM record_evidence re
        JOIN evidence_anchors a ON a.anchor_id = re.anchor_id
        JOIN evidence_sources es ON es.evidence_source_id = re.evidence_source_id
        WHERE re.record_kind = ?
        ORDER BY re.record_id, re.evidence_source_id, re.anchor_id
        """,
        (record_kind,),
    ).fetchall()
    for row in rows:
        if row["record_id"] not in evidence:
            continue
        evidence[row["record_id"]].append(
            normalize_json_value(
                {
                    "evidence_source_id": row["evidence_source_id"],
                    "anchor_id": row["anchor_id"],
                    "anchor_type": row["anchor_type"],
                    "locator": row["locator"],
                    "paraphrase": row["paraphrase"],
                    "source_type": row["source_type"],
                    "source_title": row["source_title"],
                    "publisher": row["publisher"],
                    "source_url": row["source_url"],
                    "content_hash": row["content_hash"],
                    "source_review_status": row["source_review_status"],
                }
            )
        )
    return evidence


def _procurement_contract_rows(connection: Database) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT ev.event_id, ev.name, ev.description, ev.event_date,
               ev.event_end_date, ev.review_status, ev.confidence, ev.attributes,
               agency.entity_id AS agency_id, agency.canonical_name AS agency_name,
               supplier.entity_id AS supplier_id,
               supplier.canonical_name AS supplier_name,
               procurement.relationship_id
        FROM events ev
        JOIN event_participants agency_participant
          ON agency_participant.event_id = ev.event_id
         AND agency_participant.role = 'contracting_entity'
        JOIN entities agency ON agency.entity_id = agency_participant.entity_id
        JOIN event_participants supplier_participant
          ON supplier_participant.event_id = ev.event_id
         AND supplier_participant.role = 'supplier'
        JOIN entities supplier ON supplier.entity_id = supplier_participant.entity_id
        LEFT JOIN (
            SELECT relationship_event.event_id, relationship.relationship_id
            FROM relationship_events relationship_event
            JOIN relationships relationship
              ON relationship.relationship_id = relationship_event.relationship_id
             AND relationship.predicate = 'PROCURES_FROM'
             AND relationship.review_status = 'verified'
        ) procurement ON procurement.event_id = ev.event_id
        WHERE ev.event_type = 'contract_awarded'
          AND ev.review_status = 'verified'
        ORDER BY ev.event_id
        """
    ).fetchall()
    contracts = []
    for row in rows:
        attributes = decode_json(row["attributes"])
        if attributes.get("SON_ID") != PROCUREMENT_STANDING_OFFER_ID:
            continue
        if row["relationship_id"] is None:
            raise ValueError(
                f"Procurement event has no verified PROCURES_FROM relationship: {row['event_id']}"
            )
        value = _procurement_decimal(
            attributes.get("reported_value_aud"), field="reported_value_aud"
        )
        contracts.append(
            normalize_json_value(
                {
                    "contract_notice_id": attributes["CN_ID"],
                    "event_id": row["event_id"],
                    "relationship_id": row["relationship_id"],
                    "agency_id": row["agency_id"],
                    "agency_name": row["agency_name"],
                    "supplier_id": row["supplier_id"],
                    "supplier_name": row["supplier_name"],
                    "description": attributes.get("description") or row["description"],
                    "category": attributes.get("category_label"),
                    "start_date": attributes.get("start_date") or row["event_date"],
                    "end_date": attributes.get("end_date") or row["event_end_date"],
                    "reported_value_aud": f"{value:.2f}",
                    "standing_offer_id": attributes.get("SON_ID"),
                    "standing_offer_title": attributes.get("SON_title"),
                    "standing_offer_procurement_method": attributes.get(
                        "SON_procurement_method"
                    ),
                    "contract_procurement_method": attributes.get(
                        "CN_procurement_method"
                    ),
                    "agency_reference_id": attributes.get("agency_reference_id"),
                    "panel_arrangement": attributes.get("panel_arrangement"),
                    "panel_id": attributes.get("panel_id"),
                    "publish_date": attributes.get("publish_date"),
                    "consultancy_indicator": attributes.get("consultancy_indicator"),
                    "amendment_state": attributes.get("amendment_state"),
                    "source_row": attributes.get("source_row"),
                    "review_status": row["review_status"],
                    "confidence": row["confidence"],
                }
            )
        )
    event_evidence = get_record_evidence_refs(
        connection,
        record_kind="event",
        record_ids={item["event_id"] for item in contracts},
    )
    for contract in contracts:
        contract["evidence"] = event_evidence[contract["event_id"]]
        if not contract["evidence"]:
            raise ValueError(
                f"Verified procurement event has no evidence: {contract['event_id']}"
            )
    contracts.sort(key=lambda item: (item["contract_notice_id"], item["event_id"]))
    return contracts


def list_procurement_contracts(
    connection: Database,
    *,
    agency_id: Optional[str] = None,
    supplier_id: Optional[str] = None,
    category: Optional[str] = None,
    start_date_from: Optional[str] = None,
    start_date_to: Optional[str] = None,
    active_on: Optional[str] = None,
    min_value_aud: Optional[str] = None,
    max_value_aud: Optional[str] = None,
    limit: int = 200,
) -> dict[str, Any]:
    """List source-backed contracts in the bounded MAS Panel pilot population."""
    limit = _limit(limit, maximum=2000)
    start_from = _as_of(start_date_from)
    start_to = _as_of(start_date_to)
    active_date = _as_of(active_on)
    if start_from and start_to and start_from > start_to:
        raise ValueError("start_date_from must not be after start_date_to")
    minimum = (
        _procurement_decimal(min_value_aud, field="min_value_aud")
        if min_value_aud is not None
        else None
    )
    maximum = (
        _procurement_decimal(max_value_aud, field="max_value_aud")
        if max_value_aud is not None
        else None
    )
    if minimum is not None and maximum is not None and minimum > maximum:
        raise ValueError("min_value_aud must not exceed max_value_aud")
    normalized_category = category.strip().casefold() if category else None

    matching = []
    for contract in _procurement_contract_rows(connection):
        value = Decimal(contract["reported_value_aud"])
        if agency_id and contract["agency_id"] != agency_id:
            continue
        if supplier_id and contract["supplier_id"] != supplier_id:
            continue
        if normalized_category and str(contract["category"]).casefold() != normalized_category:
            continue
        if start_from and contract["start_date"] < start_from:
            continue
        if start_to and contract["start_date"] > start_to:
            continue
        if active_date and not (
            contract["start_date"] <= active_date
            and (contract["end_date"] is None or contract["end_date"] >= active_date)
        ):
            continue
        if minimum is not None and value < minimum:
            continue
        if maximum is not None and value > maximum:
            continue
        matching.append(contract)
    returned = matching[:limit]
    return normalize_json_value(
        {
            "dataset_id": PROCUREMENT_DATASET_ID,
            "filters": {
                "agency_id": agency_id,
                "supplier_id": supplier_id,
                "category": category,
                "start_date_from": start_from,
                "start_date_to": start_to,
                "active_on": active_date,
                "min_value_aud": f"{minimum:.2f}" if minimum is not None else None,
                "max_value_aud": f"{maximum:.2f}" if maximum is not None else None,
            },
            "matched_count": len(matching),
            "returned_count": len(returned),
            "truncated": len(matching) > limit,
            "contracts": returned,
            "controls": PROCUREMENT_CONTROLS,
        }
    )


def get_procurement_contract(
    connection: Database, contract_notice_id: str
) -> dict[str, Any]:
    """Return one exact procurement contract notice from the bounded pilot."""
    normalized = contract_notice_id.strip().upper()
    matches = [
        item
        for item in _procurement_contract_rows(connection)
        if item["contract_notice_id"] == normalized
    ]
    if len(matches) != 1:
        raise ValueError(f"Unknown procurement contract notice: {contract_notice_id}")
    return {
        "dataset_id": PROCUREMENT_DATASET_ID,
        "contract": matches[0],
        "controls": PROCUREMENT_CONTROLS,
    }
