"""Deterministic, stable-ID Obsidian views of a canonical snapshot.

Generated notes are disposable projections of canonical records. Researcher
commentary belongs in the adjacent ``research-notes`` directory and is never
created, edited, or removed by this exporter.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional

from .source_links import source_link as _source_link


GENERATED_MARKER = "<!-- MAW-AUS GENERATED VIEW — DO NOT EDIT -->"
REQUIRED_TABLES = {
    "claim_evidence",
    "claims",
    "entities",
    "entity_aliases",
    "event_participants",
    "event_reforms",
    "events",
    "evidence_anchors",
    "evidence_sources",
    "external_identifiers",
    "record_evidence",
    "reform_components",
    "relationship_events",
    "relationships",
}


def _by_id(records: Iterable[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for record in records:
        record_id = record[key]
        if record_id in result:
            raise ValueError(f"Duplicate {key}: {record_id}")
        result[record_id] = record
    return result


def _group(records: Iterable[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[record[key]].append(record)
    return grouped


def _display(value: Any) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (list, tuple)):
        return ", ".join(_display(item) for item in value) if value else "—"
    return str(value).replace("\n", " ").replace("|", "\\|")


def _link(record_id: str, label: Optional[str] = None) -> str:
    safe_label = (label or record_id).replace("|", "–").replace("]", ")")
    return f"[[{record_id}|{safe_label}]]"


def _frontmatter(
    *,
    record_kind: str,
    record_id: str,
    title: str,
    snapshot_date: str,
    snapshot_sha256: str,
    review_status: Optional[str] = None,
) -> str:
    values = {
        "maw_generated": True,
        "record_kind": record_kind,
        "record_id": record_id,
        "title": title,
        "snapshot_date": snapshot_date,
        "snapshot_sha256": snapshot_sha256,
    }
    if review_status:
        values["review_status"] = review_status
    lines = ["---"]
    for key, value in values.items():
        lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    lines.extend(["---", GENERATED_MARKER, ""])
    return "\n".join(lines)


def _research_link(record_id: str) -> str:
    return (
        "Research commentary: "
        f"[[power-map/07-obsidian/research-notes/{record_id} research|{record_id} research]]"
    )


def _table(rows: list[tuple[str, Any]]) -> str:
    lines = ["| Field | Value |", "| --- | --- |"]
    lines.extend(f"| {field} | {_display(value)} |" for field, value in rows)
    return "\n".join(lines)


def _bullets(items: Iterable[str], *, empty: str) -> str:
    values = list(items)
    return "\n".join(f"- {value}" for value in values) if values else f"- {empty}"


def _json_block(value: Any) -> str:
    return f"```json\n{json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2)}\n```"


class ObsidianSnapshot:
    def __init__(self, snapshot: dict[str, Any], snapshot_sha256: str):
        tables = snapshot.get("tables")
        if not isinstance(tables, dict):
            raise ValueError("Canonical snapshot must contain a tables object")
        missing = sorted(REQUIRED_TABLES - set(tables))
        if missing:
            raise ValueError(f"Canonical snapshot is missing tables: {', '.join(missing)}")
        self.snapshot_date = snapshot.get("snapshot_date")
        if not isinstance(self.snapshot_date, str) or not self.snapshot_date:
            raise ValueError("Canonical snapshot must contain snapshot_date")
        self.snapshot_sha256 = snapshot_sha256
        self.tables = tables
        self.entities = _by_id(tables["entities"], "entity_id")
        self.events = _by_id(tables["events"], "event_id")
        self.relationships = _by_id(tables["relationships"], "relationship_id")
        self.sources = _by_id(tables["evidence_sources"], "evidence_source_id")
        self.anchors = _by_id(tables["evidence_anchors"], "anchor_id")
        self.components = _by_id(tables["reform_components"], "component_id")
        self.claims = _by_id(tables["claims"], "claim_id")
        self.claim_corrections = tables.get("claim_corrections", [])
        self.correction_by_predecessor = {
            item["predecessor_claim_id"]: item for item in self.claim_corrections
        }
        self.correction_by_replacement = {
            item["replacement_claim_id"]: item for item in self.claim_corrections
        }
        self.aliases_by_entity = _group(tables["entity_aliases"], "entity_id")
        self.identifiers_by_entity = _group(tables["external_identifiers"], "entity_id")
        self.participants_by_event = _group(tables["event_participants"], "event_id")
        self.participation_by_entity = _group(tables["event_participants"], "entity_id")
        self.reforms_by_event = _group(tables["event_reforms"], "event_id")
        self.events_by_reform = _group(tables["event_reforms"], "reform_id")
        self.components_by_reform = _group(tables["reform_components"], "reform_id")
        active_claims = [
            claim for claim in tables["claims"] if claim.get("review_status") == "verified"
        ]
        self.claims_by_actor = _group(active_claims, "claimant_id")
        self.claims_by_reform = _group(active_claims, "reform_id")
        self.claims_by_component = _group(active_claims, "component_id")
        self.claim_evidence = _group(tables["claim_evidence"], "claim_id")
        self.events_by_relationship = _group(tables["relationship_events"], "relationship_id")
        self.record_evidence: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for link in tables["record_evidence"]:
            self.record_evidence[(link["record_kind"], link["record_id"])].append(link)
        self.relationships_by_entity: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for relationship in tables["relationships"]:
            self.relationships_by_entity[relationship["subject_id"]].append(relationship)
            self.relationships_by_entity[relationship["object_id"]].append(relationship)

    def entity_name(self, entity_id: str) -> str:
        return self.entities.get(entity_id, {}).get("canonical_name", entity_id)

    def event_name(self, event_id: str) -> str:
        return self.events.get(event_id, {}).get("name", event_id)

    def component_name(self, component_id: str) -> str:
        return self.components.get(component_id, {}).get("name", component_id)

    def source_title(self, source_id: str) -> str:
        return self.sources.get(source_id, {}).get("title", source_id)

    def evidence_lines(self, record_kind: str, record_id: str) -> list[str]:
        links = sorted(
            self.record_evidence.get((record_kind, record_id), []),
            key=lambda item: (item["evidence_source_id"], item.get("anchor_id") or ""),
        )
        return [self.evidence_line(link) for link in links]

    def evidence_line(self, link: Mapping[str, Any]) -> str:
        source_id = str(link["evidence_source_id"])
        anchor_id = link.get("anchor_id")
        source = self.sources.get(source_id)
        if source is None:
            return f"Missing evidence source `{source_id}`"
        source_note = _link(source_id, source["title"])
        if not anchor_id:
            return source_note
        anchor = self.anchors.get(str(anchor_id))
        if anchor is None:
            return f"{source_note} — missing anchor `{anchor_id}`"
        direct = _source_link(source["canonical_url"], anchor["locator"])
        return (
            f"{source_note} — [{_display(anchor['locator'])}]({direct}) — "
            f"`{anchor['anchor_id']}` — {_display(anchor['paraphrase'])}"
        )


def _entity_note(data: ObsidianSnapshot, entity: dict[str, Any]) -> str:
    entity_id = entity["entity_id"]
    relationships = sorted(
        data.relationships_by_entity.get(entity_id, []),
        key=lambda item: (item["predicate"], item["relationship_id"]),
    )
    relationship_lines = []
    for relationship in relationships:
        outgoing = relationship["subject_id"] == entity_id
        other_id = relationship["object_id"] if outgoing else relationship["subject_id"]
        direction = "→" if outgoing else "←"
        relationship_lines.append(
            f"{_link(relationship['relationship_id'], relationship['predicate'])} {direction} "
            f"{_link(other_id, data.entity_name(other_id))} — "
            f"{_display(relationship['valid_from'])} to {_display(relationship['valid_to'])}; "
            f"{relationship['assertion_type']}, {relationship['review_status']}, "
            f"confidence {relationship['confidence']}"
        )
    participation_lines = []
    for participant in sorted(
        data.participation_by_entity.get(entity_id, []),
        key=lambda item: (item["event_id"], item["role"]),
    ):
        participation_lines.append(
            f"{_link(participant['event_id'], data.event_name(participant['event_id']))} — "
            f"role: {_display(participant['role'])}"
        )
    claim_lines = []
    for claim in sorted(
        data.claims_by_actor.get(entity_id, []),
        key=lambda item: (item["reform_id"], item["component_id"], item["claim_id"]),
    ):
        claim_lines.append(
            f"{_link(claim['claim_id'], claim['stance'])} on "
            f"{_link(claim['component_id'], data.component_name(claim['component_id']))} — "
            f"{_display(claim['statement'])}"
        )
    aliases = sorted(data.aliases_by_entity.get(entity_id, []), key=lambda item: item["name"])
    identifiers = sorted(
        data.identifiers_by_entity.get(entity_id, []),
        key=lambda item: (item["system"], item["value"]),
    )
    sections = [
        _frontmatter(
            record_kind="entity",
            record_id=entity_id,
            title=entity["canonical_name"],
            snapshot_date=data.snapshot_date,
            snapshot_sha256=data.snapshot_sha256,
            review_status=entity.get("review_status"),
        ),
        f"# {entity['canonical_name']}",
        "",
        "> [!info] Canonical generated view",
        "> This note is regenerated from the canonical snapshot. A missing item is not evidence of absence.",
        "",
        _research_link(entity_id),
        "",
        "## Identity",
        "",
        _table(
            [
                ("Canonical ID", f"`{entity_id}`"),
                ("Type", entity["entity_type"]),
                ("Subtypes", entity.get("entity_subtypes", [])),
                ("Status", entity["status"]),
                ("Jurisdictions", entity.get("jurisdictions", [])),
                ("Tags", entity.get("tags", [])),
                ("Valid from", entity.get("valid_from")),
                ("Valid to", entity.get("valid_to")),
                ("Review status", entity["review_status"]),
                ("Confidence", entity["confidence"]),
                ("Last canonical update", entity.get("updated_at")),
            ]
        ),
        "",
        _display(entity.get("description")),
        "",
        "## Aliases",
        "",
        _bullets(
            (
                f"{_display(item['name'])} — {item['alias_type']} "
                f"({_display(item.get('valid_from'))} to {_display(item.get('valid_to'))})"
                for item in aliases
            ),
            empty="No canonical alias recorded.",
        ),
        "",
        "## External identifiers",
        "",
        _bullets(
            (f"**{_display(item['system'])}:** `{_display(item['value'])}`" for item in identifiers),
            empty="No external identifier recorded.",
        ),
        "",
        "## Typed relationships",
        "",
        _bullets(relationship_lines, empty="No verified relationship is present in this snapshot."),
        "",
        "## Event participation",
        "",
        _bullets(participation_lines, empty="No event participation is present in this snapshot."),
        "",
        "## Reform positions",
        "",
        _bullets(claim_lines, empty="No verified reform position is present in this snapshot."),
        "",
        "## Record evidence",
        "",
        _bullets(
            data.evidence_lines("entity", entity_id),
            empty="No direct entity-evidence link is present in this snapshot.",
        ),
        "",
    ]
    if entity["entity_type"] == "reform":
        components = sorted(
            data.components_by_reform.get(entity_id, []),
            key=lambda item: (item["sort_order"], item["component_id"]),
        )
        reform_events = [
            _link(link["event_id"], data.event_name(link["event_id"]))
            for link in sorted(
                data.events_by_reform.get(entity_id, []),
                key=lambda item: item["event_id"],
            )
        ]
        reform_relationships = sorted(
            (item for item in data.relationships.values() if item.get("reform_id") == entity_id),
            key=lambda item: (item["predicate"], item["relationship_id"]),
        )
        stance_counts = Counter(
            claim["stance"] for claim in data.claims_by_reform.get(entity_id, [])
        )
        sections.extend(
            [
                "## Reform components",
                "",
                _bullets(
                    (
                        f"{_link(item['component_id'], item['name'])} — "
                        f"{_display(item.get('description'))}"
                        for item in components
                    ),
                    empty="No reform component is present in this snapshot.",
                ),
                "",
                "## Reform position summary",
                "",
                _table(
                    [(stance, count) for stance, count in sorted(stance_counts.items())]
                    or [("Recorded claims", 0)]
                ),
                "",
                "## Reform events",
                "",
                _bullets(reform_events, empty="No event is linked to this reform."),
                "",
                "## Reform-scoped relationships",
                "",
                _bullets(
                    (
                        f"{_link(item['relationship_id'], item['predicate'])} — "
                        f"{_link(item['subject_id'], data.entity_name(item['subject_id']))} → "
                        f"{_link(item['object_id'], data.entity_name(item['object_id']))}"
                        for item in reform_relationships
                    ),
                    empty="No reform-scoped relationship is present.",
                ),
                "",
            ]
        )
    return "\n".join(sections)


def _relationship_note(data: ObsidianSnapshot, relationship: dict[str, Any]) -> str:
    relationship_id = relationship["relationship_id"]
    subject_id = relationship["subject_id"]
    object_id = relationship["object_id"]
    event_lines = [
        _link(link["event_id"], data.event_name(link["event_id"]))
        for link in sorted(
            data.events_by_relationship.get(relationship_id, []),
            key=lambda item: item["event_id"],
        )
    ]
    sections = [
        _frontmatter(
            record_kind="relationship",
            record_id=relationship_id,
            title=f"{data.entity_name(subject_id)} {relationship['predicate']} {data.entity_name(object_id)}",
            snapshot_date=data.snapshot_date,
            snapshot_sha256=data.snapshot_sha256,
            review_status=relationship.get("review_status"),
        ),
        f"# {relationship['predicate']}",
        "",
        f"{_link(subject_id, data.entity_name(subject_id))} **{relationship['predicate']}** "
        f"{_link(object_id, data.entity_name(object_id))}",
        "",
        "> [!warning] Interpretation boundary",
        "> This typed relationship states only the documented predicate. It does not independently establish coordination, control, or causal influence.",
        "",
        _research_link(relationship_id),
        "",
        "## Record",
        "",
        _table(
            [
                ("Relationship ID", f"`{relationship_id}`"),
                ("Valid from", relationship.get("valid_from")),
                ("Valid to", relationship.get("valid_to")),
                ("Recorded at", relationship.get("recorded_at")),
                ("Assertion type", relationship["assertion_type"]),
                ("Review status", relationship["review_status"]),
                ("Confidence", relationship["confidence"]),
                ("Jurisdictions", relationship.get("jurisdictions", [])),
                ("Decision stages", relationship.get("decision_stages", [])),
                ("Resistance channels", relationship.get("resistance_channels", [])),
                (
                    "Reform",
                    _link(relationship["reform_id"], data.entity_name(relationship["reform_id"]))
                    if relationship.get("reform_id")
                    else None,
                ),
            ]
        ),
        "",
        "## Qualifiers",
        "",
        _json_block(relationship.get("qualifiers", {})),
        "",
        "## Linked events",
        "",
        _bullets(event_lines, empty="No linked event is present in this snapshot."),
        "",
        "## Evidence",
        "",
        _bullets(
            data.evidence_lines("relationship", relationship_id),
            empty="No direct relationship-evidence link is present in this snapshot.",
        ),
    ]
    if relationship.get("hypothesis_text"):
        sections.extend(
            [
                "",
                "## Hypothesis controls",
                "",
                _table(
                    [
                        ("Hypothesis", relationship.get("hypothesis_text")),
                        ("Falsification condition", relationship.get("falsification_condition")),
                        ("Alternative explanations", relationship.get("alternative_explanations", [])),
                    ]
                ),
            ]
        )
    sections.append("")
    return "\n".join(sections)


def _event_note(data: ObsidianSnapshot, event: dict[str, Any]) -> str:
    event_id = event["event_id"]
    participant_lines = []
    for participant in sorted(
        data.participants_by_event.get(event_id, []),
        key=lambda item: (data.entity_name(item["entity_id"]), item["role"]),
    ):
        participant_lines.append(
            f"{_link(participant['entity_id'], data.entity_name(participant['entity_id']))} — "
            f"{_display(participant['role'])}"
        )
    reform_lines = [
        _link(link["reform_id"], data.entity_name(link["reform_id"]))
        for link in sorted(data.reforms_by_event.get(event_id, []), key=lambda item: item["reform_id"])
    ]
    return "\n".join(
        [
            _frontmatter(
                record_kind="event",
                record_id=event_id,
                title=event["name"],
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
                review_status=event.get("review_status"),
            ),
            f"# {event['name']}",
            "",
            _research_link(event_id),
            "",
            "## Event",
            "",
            _table(
                [
                    ("Event ID", f"`{event_id}`"),
                    ("Type", event["event_type"]),
                    ("Date", event.get("event_date")),
                    ("End date", event.get("event_end_date")),
                    ("Date precision", event["date_precision"]),
                    ("Decision stage", event.get("decision_stage")),
                    ("Outcome", event["outcome_status"]),
                    ("Jurisdictions", event.get("jurisdictions", [])),
                    ("Review status", event["review_status"]),
                    ("Confidence", event["confidence"]),
                ]
            ),
            "",
            _display(event.get("description")),
            "",
            "## Participants",
            "",
            _bullets(participant_lines, empty="No participant is present in this snapshot."),
            "",
            "## Reforms",
            "",
            _bullets(reform_lines, empty="No reform link is present in this snapshot."),
            "",
            "## Structured attributes",
            "",
            _json_block(event.get("attributes", {})),
            "",
            "## Evidence",
            "",
            _bullets(
                data.evidence_lines("event", event_id),
                empty="No direct event-evidence link is present in this snapshot.",
            ),
            "",
        ]
    )


def _evidence_note(data: ObsidianSnapshot, source: dict[str, Any]) -> str:
    source_id = source["evidence_source_id"]
    anchors = sorted(
        (anchor for anchor in data.anchors.values() if anchor["evidence_source_id"] == source_id),
        key=lambda item: (item["locator"], item["anchor_id"]),
    )
    anchor_lines = []
    for anchor in anchors:
        direct = _source_link(source["canonical_url"], anchor["locator"])
        anchor_lines.append(
            f"`{anchor['anchor_id']}` — [{_display(anchor['locator'])}]({direct}) — "
            f"{_display(anchor['paraphrase'])}"
        )
    return "\n".join(
        [
            _frontmatter(
                record_kind="evidence_source",
                record_id=source_id,
                title=source["title"],
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
                review_status=source.get("review_status"),
            ),
            f"# {source['title']}",
            "",
            _research_link(source_id),
            "",
            "## Source",
            "",
            _table(
                [
                    ("Evidence source ID", f"`{source_id}`"),
                    ("Publisher", source["publisher"]),
                    ("Source type", source["source_type"]),
                    ("Authority tier", source["authority_tier"]),
                    ("Published", source.get("published_at")),
                    ("Retrieved", source["retrieved_at"]),
                    ("Snapshot status", source["snapshot_status"]),
                    ("Review status", source["review_status"]),
                    ("Content hash", source.get("content_hash")),
                    ("Archived location", source.get("archived_location")),
                ]
            ),
            "",
            f"[Open canonical source]({source['canonical_url']})",
            "",
            "## Anchors",
            "",
            _bullets(anchor_lines, empty="No anchor is present in this snapshot."),
            "",
        ]
    )


def _component_note(data: ObsidianSnapshot, component: dict[str, Any]) -> str:
    component_id = component["component_id"]
    reform_id = component["reform_id"]
    source_anchor = data.anchors.get(component["source_anchor_id"])
    evidence_lines = []
    if source_anchor:
        evidence_lines.append(
            data.evidence_line(
                {
                    "evidence_source_id": source_anchor["evidence_source_id"],
                    "anchor_id": source_anchor["anchor_id"],
                }
            )
        )
    claim_lines = []
    for claim in sorted(
        data.claims_by_component.get(component_id, []),
        key=lambda item: (data.entity_name(item["claimant_id"]), item["claim_id"]),
    ):
        claim_lines.append(
            f"{_link(claim['claim_id'], claim['stance'])} — "
            f"{_link(claim['claimant_id'], data.entity_name(claim['claimant_id']))}: "
            f"{_display(claim['statement'])}"
        )
    return "\n".join(
        [
            _frontmatter(
                record_kind="reform_component",
                record_id=component_id,
                title=component["name"],
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
                review_status=component.get("review_status"),
            ),
            f"# {component['name']}",
            "",
            _research_link(component_id),
            "",
            _table(
                [
                    ("Component ID", f"`{component_id}`"),
                    ("Key", component["component_key"]),
                    ("Reform", _link(reform_id, data.entity_name(reform_id))),
                    ("Sort order", component["sort_order"]),
                    ("Status", component["status"]),
                    ("Review status", component["review_status"]),
                ]
            ),
            "",
            _display(component.get("description")),
            "",
            "## Definition evidence",
            "",
            _bullets(evidence_lines, empty="No component-definition evidence is present."),
            "",
            "## Recorded claims",
            "",
            _bullets(claim_lines, empty="No verified claim is present for this component."),
            "",
        ]
    )


def _claim_note(data: ObsidianSnapshot, claim: dict[str, Any]) -> str:
    claim_id = claim["claim_id"]
    evidence_lines = [
        data.evidence_line(link)
        for link in sorted(
            data.claim_evidence.get(claim_id, []),
            key=lambda item: (item["evidence_source_id"], item["anchor_id"]),
        )
    ]
    reason_lines = [_display(reason) for reason in claim.get("reasons", [])]
    correction_lines = []
    if claim_id in data.correction_by_predecessor:
        correction = data.correction_by_predecessor[claim_id]
        correction_lines.append(
            f"Superseded by {_link(correction['replacement_claim_id'])} on "
            f"{_display(correction['applied_at'])} — {_display(correction['reason_code'])}: "
            f"{_display(correction['rationale'])}"
        )
    if claim_id in data.correction_by_replacement:
        correction = data.correction_by_replacement[claim_id]
        correction_lines.append(
            f"Replaces {_link(correction['predecessor_claim_id'])} on "
            f"{_display(correction['applied_at'])} — {_display(correction['reason_code'])}: "
            f"{_display(correction['rationale'])}"
        )
    return "\n".join(
        [
            _frontmatter(
                record_kind="claim",
                record_id=claim_id,
                title=f"{data.entity_name(claim['claimant_id'])} — {claim['stance']} — {data.component_name(claim['component_id'])}",
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
                review_status=claim.get("review_status"),
            ),
            f"# {data.entity_name(claim['claimant_id'])}: {claim['stance']}",
            "",
            "> [!warning] Declared-position boundary",
            "> This note records an evidence-backed claim or position. It does not prove implementation, coordination, or causal influence.",
            "",
            _research_link(claim_id),
            "",
            _table(
                [
                    ("Claim ID", f"`{claim_id}`"),
                    ("Actor", _link(claim["claimant_id"], data.entity_name(claim["claimant_id"]))),
                    ("Reform", _link(claim["reform_id"], data.entity_name(claim["reform_id"]))),
                    (
                        "Component",
                        _link(claim["component_id"], data.component_name(claim["component_id"])),
                    ),
                    (
                        "Submission event",
                        _link(claim["submission_event_id"], data.event_name(claim["submission_event_id"]))
                        if claim.get("submission_event_id")
                        else None,
                    ),
                    ("Kind", claim["claim_kind"]),
                    ("Stance", claim["stance"]),
                    ("Assertion type", claim["assertion_type"]),
                    ("Review status", claim["review_status"]),
                    ("Confidence", claim["confidence"]),
                    ("Valid from", claim.get("valid_from")),
                    ("Valid to", claim.get("valid_to")),
                ]
            ),
            "",
            "## Statement",
            "",
            _display(claim["statement"]),
            "",
            "## Stated reasons",
            "",
            _bullets(reason_lines, empty="No separate reason was encoded."),
            "",
            "## Correction lineage",
            "",
            _bullets(correction_lines, empty="No correction predecessor or successor is recorded."),
            "",
            "## Evidence",
            "",
            _bullets(evidence_lines, empty="No claim-evidence link is present in this snapshot."),
            "",
        ]
    )


def _index_note(data: ObsidianSnapshot) -> str:
    type_counts = Counter(entity["entity_type"] for entity in data.entities.values())
    reform_entities = sorted(
        (entity for entity in data.entities.values() if entity["entity_type"] == "reform"),
        key=lambda item: item["canonical_name"],
    )
    application_links: list[str] = []
    if _historical_outcome_items(data):
        application_links.extend(
            [
                "- [[apra-2021-product-outcomes|APRA 2021 product outcomes]]",
                "- [[apra-2021-product-continuity|APRA 2021 to current product continuity]]",
            ]
        )
    if _procurement_relationship_items(data):
        application_links.append(
            "- [[commonwealth-procurement-landscape|Commonwealth procurement landscape]]"
        )
    application_lines: list[str] = []
    if application_links:
        application_lines = [
            "## Application views",
            "",
            *application_links,
            "",
        ]
    return "\n".join(
        [
            _frontmatter(
                record_kind="generated_index",
                record_id="maw-aus-generated-index",
                title="Australian institutional power map — generated views",
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
            ),
            "# Australian institutional power map — generated views",
            "",
            "> [!info] Canonical projection",
            "> Everything under `generated/` is replaced on regeneration. Put interpretation and working notes under `research-notes/`.",
            "",
            "## Snapshot",
            "",
            _table(
                [
                    ("Snapshot date", data.snapshot_date),
                    ("Snapshot SHA-256", f"`{data.snapshot_sha256}`"),
                    ("Entities", len(data.entities)),
                    ("Relationships", len(data.relationships)),
                    ("Events", len(data.events)),
                    ("Reform components", len(data.components)),
                    ("Claims", len(data.claims)),
                    ("Evidence sources", len(data.sources)),
                    ("Evidence anchors", len(data.anchors)),
                ]
            ),
            "",
            "## Entity types",
            "",
            _bullets(
                (f"**{entity_type}:** {count}" for entity_type, count in sorted(type_counts.items())),
                empty="No entities.",
            ),
            "",
            "## Reforms",
            "",
            _bullets(
                (_link(entity["entity_id"], entity["canonical_name"]) for entity in reform_entities),
                empty="No reform entity is present.",
            ),
            "",
            "## Record indexes",
            "",
            "- [[entities-index|Entities]]",
            "- [[relationships-index|Relationships]]",
            "- [[events-index|Events]]",
            "- [[components-index|Reform components]]",
            "- [[claims-index|Claims]]",
            "- [[evidence-index|Evidence sources]]",
            "",
            *application_lines,
        ]
    )


def _record_index(
    data: ObsidianSnapshot,
    *,
    kind: str,
    title: str,
    rows: Iterable[tuple[str, str, str]],
) -> str:
    return "\n".join(
        [
            _frontmatter(
                record_kind=f"{kind}_index",
                record_id=f"{kind}-index",
                title=title,
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
            ),
            f"# {title}",
            "",
            _bullets(
                (f"{_link(record_id, label)} — {detail}" for record_id, label, detail in rows),
                empty="No records.",
            ),
            "",
        ]
    )


def _historical_outcome_items(data: ObsidianSnapshot) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for event in data.events.values():
        attributes = event.get("attributes") or {}
        if (
            event.get("event_type") != "test_result"
            or event.get("review_status") != "verified"
            or attributes.get("identity_decision_set")
            != "apra-2021-performance-result-product-identities"
        ):
            continue
        participants = [
            item
            for item in data.participants_by_event.get(event["event_id"], [])
            if item.get("role") == "tested_product"
        ]
        if len(participants) != 1:
            raise ValueError(
                f"Historical outcome {event['event_id']} must have exactly one tested product"
            )
        product_id = participants[0]["entity_id"]
        product = data.entities[product_id]
        pui_values = [
            item["value"]
            for item in data.identifiers_by_entity.get(product_id, [])
            if item["system"] == "apra_product_unique_identifier"
        ]
        expected_pui = str(attributes.get("product_unique_identifier") or "")
        if pui_values != [expected_pui]:
            raise ValueError(
                f"Historical outcome {event['event_id']} does not have one matching PUI"
            )
        presence = (
            "present_in_current_snapshot"
            if product["status"] == "current"
            else "not_present_in_current_snapshot"
        )
        items.append(
            {
                "event_id": event["event_id"],
                "product_id": product_id,
                "canonical_name": product["canonical_name"],
                "historical_name": attributes["historical_product_name"],
                "pui": expected_pui,
                "result": attributes["result"],
                "published_result": attributes["published_result_indicator"],
                "short_history": bool(attributes["pass_due_to_short_history"]),
                "product_type": attributes["historical_product_type"],
                "historical_rse": attributes["historical_rse"],
                "match_method": attributes["identity_match_method"],
                "confidence": event["confidence"],
                "presence": presence,
            }
        )
    return sorted(
        items,
        key=lambda item: (item["historical_name"].casefold(), item["pui"]),
    )


def _outcome_table(data: ObsidianSnapshot, items: Iterable[dict[str, Any]]) -> str:
    lines = [
        "| Historical product | PUI | Result | Type | Current-snapshot comparison | Exact result evidence |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for item in items:
        evidence = data.evidence_lines("event", item["event_id"])
        evidence_cell = evidence[0] if evidence else "No direct event evidence link."
        current = (
            f"present as {_link(item['product_id'], item['canonical_name'])}"
            if item["presence"] == "present_in_current_snapshot"
            else f"not present; historical entity {_link(item['product_id'], item['canonical_name'])}"
        )
        lines.append(
            "| "
            + " | ".join(
                _display(value)
                for value in (
                    _link(item["event_id"], item["historical_name"]),
                    f"`{item['pui']}`",
                    item["published_result"],
                    item["product_type"],
                    current,
                    evidence_cell,
                )
            )
            + " |"
        )
    return "\n".join(lines)


def _historical_outcomes_note(data: ObsidianSnapshot) -> str:
    items = _historical_outcome_items(data)
    result_counts = Counter(item["result"] for item in items)
    presence_counts = Counter(item["presence"] for item in items)
    return "\n".join(
        [
            _frontmatter(
                record_kind="application_view",
                record_id="apra-2021-product-outcomes",
                title="APRA 2021 product outcomes",
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
            ),
            "# APRA 2021 product outcomes",
            "",
            "> [!warning] Interpretation boundary",
            "> Current presence is a snapshot comparison only. A product that is not present in the current snapshot is not thereby closed, merged, transferred, renamed or assigned a successor.",
            "",
            "## Summary",
            "",
            _table(
                [
                    ("Tested products", len(items)),
                    ("Pass", result_counts["pass"]),
                    ("Fail", result_counts["fail"]),
                    ("Pass due to short history (Pass*)", sum(1 for item in items if item["short_history"])),
                    ("Present in current snapshot", presence_counts["present_in_current_snapshot"]),
                    ("Not present in current snapshot", presence_counts["not_present_in_current_snapshot"]),
                ]
            ),
            "",
            "Use the canonical event and product links below to inspect full identifiers, dates and evidence. See [[apra-2021-product-continuity|the continuity view]] for the 41/39 comparison.",
            "",
            "## All outcomes",
            "",
            _outcome_table(data, items),
            "",
        ]
    )


def _historical_continuity_note(data: ObsidianSnapshot) -> str:
    items = _historical_outcome_items(data)
    present = [item for item in items if item["presence"] == "present_in_current_snapshot"]
    absent = [
        item for item in items if item["presence"] == "not_present_in_current_snapshot"
    ]
    return "\n".join(
        [
            _frontmatter(
                record_kind="application_view",
                record_id="apra-2021-product-continuity",
                title="APRA 2021 to current product continuity",
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
            ),
            "# APRA 2021 to current product continuity",
            "",
            "> [!warning] No lineage inference",
            "> These lists report only whether the approved 2021 PUI is represented by a current-status product in this canonical snapshot. Official dated evidence is required before encoding a closure, merger, transfer, rename or successor event.",
            "",
            "## Present in the current snapshot",
            "",
            f"**{len(present)} products.**",
            "",
            _outcome_table(data, present),
            "",
            "## Not present in the current snapshot",
            "",
            f"**{len(absent)} products require separate lineage research.**",
            "",
            _outcome_table(data, absent),
            "",
        ]
    )


def _procurement_relationship_items(data: ObsidianSnapshot) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for relationship in data.relationships.values():
        qualifiers = relationship.get("qualifiers") or {}
        if (
            relationship.get("predicate") != "PROCURES_FROM"
            or relationship.get("review_status") != "verified"
            or "SON3751667" not in qualifiers.get("SON_IDs", [])
        ):
            continue
        contracts = qualifiers.get("contracts") or []
        items.append(
            {
                "relationship_id": relationship["relationship_id"],
                "agency_id": relationship["subject_id"],
                "supplier_id": relationship["object_id"],
                "notice_count": int(qualifiers.get("contract_notice_count") or len(contracts)),
                "reported_value": Decimal(
                    str(qualifiers.get("reported_value_aud_total") or "0")
                ),
                "contracts": contracts,
            }
        )
    return sorted(items, key=lambda item: item["relationship_id"])


def _procurement_ranking_table(
    data: ObsidianSnapshot,
    rows: Iterable[tuple[str, int, Decimal]],
    *,
    heading: str,
) -> str:
    lines = [
        f"| {heading} | Notices | Reported notice value |",
        "| --- | ---: | ---: |",
    ]
    for entity_id, notice_count, reported_value in rows:
        lines.append(
            f"| {_link(entity_id, data.entity_name(entity_id))} | "
            f"{notice_count:,} | ${reported_value:,.2f} |"
        )
    return "\n".join(lines)


def _commonwealth_procurement_note(data: ObsidianSnapshot) -> str:
    items = _procurement_relationship_items(data)
    by_agency: dict[str, list[Any]] = defaultdict(lambda: [0, Decimal("0")])
    by_supplier: dict[str, list[Any]] = defaultdict(lambda: [0, Decimal("0")])
    by_category: dict[str, list[Any]] = defaultdict(lambda: [0, Decimal("0")])
    for item in items:
        for entity_id, target in (
            (item["agency_id"], by_agency),
            (item["supplier_id"], by_supplier),
        ):
            target[entity_id][0] += item["notice_count"]
            target[entity_id][1] += item["reported_value"]
        for contract in item["contracts"]:
            category = str(contract.get("category_label") or "Not reported")
            by_category[category][0] += 1
            by_category[category][1] += Decimal(
                str(contract.get("reported_value_aud") or "0")
            )

    ranked_agencies = sorted(
        ((key, int(value[0]), value[1]) for key, value in by_agency.items()),
        key=lambda item: (-item[2], -item[1], data.entity_name(item[0]).casefold()),
    )
    ranked_suppliers = sorted(
        ((key, int(value[0]), value[1]) for key, value in by_supplier.items()),
        key=lambda item: (-item[2], -item[1], data.entity_name(item[0]).casefold()),
    )
    ranked_categories = sorted(
        ((key, int(value[0]), value[1]) for key, value in by_category.items()),
        key=lambda item: (-item[2], -item[1], item[0].casefold()),
    )
    total_notices = sum(item["notice_count"] for item in items)
    total_value = sum((item["reported_value"] for item in items), Decimal("0"))
    top_relationships = sorted(
        items,
        key=lambda item: (
            -item["reported_value"],
            -item["notice_count"],
            item["relationship_id"],
        ),
    )[:15]
    relationship_lines = [
        "| Relationship | Notices | Reported notice value |",
        "| --- | ---: | ---: |",
    ]
    for item in top_relationships:
        label = (
            f"{data.entity_name(item['agency_id'])} → "
            f"{data.entity_name(item['supplier_id'])}"
        )
        relationship_lines.append(
            f"| {_link(item['relationship_id'], label)} | {item['notice_count']:,} | "
            f"${item['reported_value']:,.2f} |"
        )
    category_lines = [
        "| Category | Notices | Reported notice value |",
        "| --- | ---: | ---: |",
    ]
    category_lines.extend(
        f"| {_display(category)} | {notice_count:,} | ${reported_value:,.2f} |"
        for category, notice_count, reported_value in ranked_categories[:10]
    )
    return "\n".join(
        [
            _frontmatter(
                record_kind="application_view",
                record_id="commonwealth-procurement-landscape",
                title="Commonwealth procurement landscape",
                snapshot_date=data.snapshot_date,
                snapshot_sha256=data.snapshot_sha256,
            ),
            "# Commonwealth procurement landscape",
            "",
            "> [!warning] Interpretation boundary",
            "> This view covers verified canonical AusTender contract notices under standing offer SON3751667. Reported notice value is not actual expenditure, payment, supplier revenue, profit, performance, influence or capture.",
            "",
            "## Canonical population",
            "",
            _table(
                [
                    ("Standing offer", "SON3751667 — Management Advisory Services Panel"),
                    ("Included contract notices", f"{total_notices:,}"),
                    ("Canonical agency–supplier relationships", f"{len(items):,}"),
                    ("Agencies", f"{len(by_agency):,}"),
                    ("Suppliers", f"{len(by_supplier):,}"),
                    ("Categories", f"{len(by_category):,}"),
                    ("Reported notice value", f"${total_value:,.2f}"),
                ]
            ),
            "",
            "The counts above describe only records represented in this canonical snapshot. Use the links below to inspect canonical entity, relationship and evidence notes.",
            "",
            "## Agencies by reported notice value",
            "",
            _procurement_ranking_table(data, ranked_agencies[:10], heading="Agency"),
            "",
            "## Suppliers by reported notice value",
            "",
            _procurement_ranking_table(data, ranked_suppliers[:10], heading="Supplier"),
            "",
            "## Categories by reported notice value",
            "",
            "\n".join(category_lines),
            "",
            "## Largest agency–supplier relationships",
            "",
            "\n".join(relationship_lines),
            "",
            "> [!note] Relationship counting",
            "> Four canonical relationships each consolidate two interval-identical notices. Use notice counts for contract frequency; do not substitute the relationship count.",
            "",
        ]
    )


def _files(data: ObsidianSnapshot) -> dict[str, str]:
    files: dict[str, str] = {"index.md": _index_note(data)}
    for entity in sorted(data.entities.values(), key=lambda item: item["entity_id"]):
        files[f"entities/{entity['entity_id']}.md"] = _entity_note(data, entity)
    for relationship in sorted(
        data.relationships.values(), key=lambda item: item["relationship_id"]
    ):
        files[f"relationships/{relationship['relationship_id']}.md"] = _relationship_note(
            data, relationship
        )
    for event in sorted(data.events.values(), key=lambda item: item["event_id"]):
        files[f"events/{event['event_id']}.md"] = _event_note(data, event)
    for source in sorted(data.sources.values(), key=lambda item: item["evidence_source_id"]):
        files[f"evidence/{source['evidence_source_id']}.md"] = _evidence_note(data, source)
    for component in sorted(data.components.values(), key=lambda item: item["component_id"]):
        files[f"components/{component['component_id']}.md"] = _component_note(data, component)
    for claim in sorted(data.claims.values(), key=lambda item: item["claim_id"]):
        files[f"claims/{claim['claim_id']}.md"] = _claim_note(data, claim)
    files["entities/entities-index.md"] = _record_index(
        data,
        kind="entities",
        title="Entities index",
        rows=(
            (item["entity_id"], item["canonical_name"], item["entity_type"])
            for item in sorted(data.entities.values(), key=lambda row: row["canonical_name"])
        ),
    )
    files["relationships/relationships-index.md"] = _record_index(
        data,
        kind="relationships",
        title="Relationships index",
        rows=(
            (
                item["relationship_id"],
                item["predicate"],
                f"{data.entity_name(item['subject_id'])} → {data.entity_name(item['object_id'])}",
            )
            for item in sorted(
                data.relationships.values(),
                key=lambda row: (row["predicate"], row["relationship_id"]),
            )
        ),
    )
    files["events/events-index.md"] = _record_index(
        data,
        kind="events",
        title="Events index",
        rows=(
            (item["event_id"], item["name"], _display(item.get("event_date")))
            for item in sorted(
                data.events.values(), key=lambda row: (row.get("event_date") or "", row["event_id"])
            )
        ),
    )
    files["components/components-index.md"] = _record_index(
        data,
        kind="components",
        title="Reform components index",
        rows=(
            (item["component_id"], item["name"], data.entity_name(item["reform_id"]))
            for item in sorted(
                data.components.values(), key=lambda row: (row["reform_id"], row["sort_order"])
            )
        ),
    )
    files["claims/claims-index.md"] = _record_index(
        data,
        kind="claims",
        title="Claims index",
        rows=(
            (
                item["claim_id"],
                f"{data.entity_name(item['claimant_id'])} — {item['stance']}",
                data.component_name(item["component_id"]),
            )
            for item in sorted(
                data.claims.values(),
                key=lambda row: (data.entity_name(row["claimant_id"]), row["component_id"]),
            )
        ),
    )
    files["evidence/evidence-index.md"] = _record_index(
        data,
        kind="evidence",
        title="Evidence sources index",
        rows=(
            (item["evidence_source_id"], item["title"], item["publisher"])
            for item in sorted(data.sources.values(), key=lambda row: row["title"])
        ),
    )
    historical_outcomes = _historical_outcome_items(data)
    if historical_outcomes:
        files["applications/apra-2021-product-outcomes.md"] = _historical_outcomes_note(data)
        files["applications/apra-2021-product-continuity.md"] = _historical_continuity_note(data)
    if _procurement_relationship_items(data):
        files["applications/commonwealth-procurement-landscape.md"] = (
            _commonwealth_procurement_note(data)
        )
    return files


def _remove_stale_generated_files(generated_root: Path, current_files: set[str]) -> None:
    manifest_path = generated_root / ".manifest.json"
    if not manifest_path.exists():
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    previous_files = manifest.get("files", [])
    root = generated_root.resolve()
    for relative in previous_files:
        if relative in current_files:
            continue
        candidate = (generated_root / relative).resolve()
        if root not in candidate.parents or candidate.suffix != ".md" or not candidate.exists():
            continue
        header_lines = candidate.read_text(encoding="utf-8").splitlines()[0:16]
        if GENERATED_MARKER in header_lines:
            candidate.unlink()


def build_obsidian_export(snapshot_path: Path, output_dir: Path) -> dict[str, Any]:
    """Generate canonical Markdown views while leaving research notes untouched."""
    snapshot_bytes = snapshot_path.read_bytes()
    snapshot = json.loads(snapshot_bytes)
    snapshot_sha256 = hashlib.sha256(snapshot_bytes).hexdigest()
    data = ObsidianSnapshot(snapshot, snapshot_sha256)
    generated_root = output_dir / "generated"
    files = _files(data)
    _remove_stale_generated_files(generated_root, set(files))
    for relative, content in sorted(files.items()):
        path = generated_root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        rendered = content.rstrip() + "\n"
        if not path.exists() or path.read_text(encoding="utf-8") != rendered:
            path.write_text(rendered, encoding="utf-8")
    manifest = {
        "schema_version": "0.1.0",
        "snapshot_date": data.snapshot_date,
        "snapshot_sha256": data.snapshot_sha256,
        "files": sorted(files),
        "counts": {
            "entities": len(data.entities),
            "relationships": len(data.relationships),
            "events": len(data.events),
            "reform_components": len(data.components),
            "claims": len(data.claims),
            "evidence_sources": len(data.sources),
            "evidence_anchors": len(data.anchors),
            "generated_markdown_files": len(files),
        },
    }
    manifest_path = generated_root / ".manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    research_root = output_dir / "research-notes"
    research_root.mkdir(parents=True, exist_ok=True)
    research_readme = research_root / "README.md"
    if not research_readme.exists():
        research_readme.write_text(
            "# Research notes\n\n"
            "This directory is never modified by the generated-view exporter. "
            "Create companion notes as `<canonical-record-id> research.md`; generated "
            "record views already link to that stable name. Commentary here is not "
            "canonical evidence and must pass the normal review workflow before it can "
            "change the database.\n",
            encoding="utf-8",
        )
    return {**manifest["counts"], **{key: manifest[key] for key in ("snapshot_date", "snapshot_sha256")}, "output": output_dir.as_posix()}
