#!/usr/bin/env python3
"""Build the local Institutional Atlas payload from explicitly pinned files.

Checking is the default. --write replaces only the generated atlas JSON.
This adapter does not query a database, acquire sources, or create graph facts.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile


ROOT = Path(__file__).absolute().parents[4]
APP = "power-map/apps/institutional-atlas"
OUTPUT = f"{APP}/data/atlas.v0.1.0.json"
PREFIX = "power-map/13-government-positions"
INPUTS = {
    "release": (
        "power-map/01-ontology/releases/ontology-release.v0.3.0.json",
        "18c5b4364d2516e27fc694655b7d6a314cece64f02be0f56aae48fa9ab2d3d8e",
    ),
    "vocabulary": (
        "power-map/01-ontology/controlled-vocabulary.v0.2.0.json",
        "ec2107d851e85522b445de36adb96faece667d6d219c3b63107400cbf6ccd609",
    ),
    "glossary": (
        "power-map/01-ontology/Canonical_glossary.md",
        "8f827df26b83020df411318917c97902b4bfb811b88acacd47f1f6d4e1f98b28",
    ),
    "apra_profile": (
        "power-map/apps/institutional-profile/data/apra-profile.v0.1.0.json",
        "65c46bac03d783408372f93c2fb203e835eeb6926a6462e51610a1ec5ebdce55",
    ),
    "catalogue": (
        f"{PREFIX}/population-batch-23.2026-10-12/catalog.json",
        "6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8",
    ),
    "yfys_case": (
        "power-map/11-institutional-explanations/case-format.2026-10-05/cases/yfys-2021.case.json",
        "61ad483f288d797e7f7b76981f7421c43bbdc99aa99a8951fa17c033cab862bc",
    ),
    "initial_acceptance": (
        f"{PREFIX}/authority-identity-acceptance.2026-10-14/acceptance-ledger.json",
        "9ae8f360bd415ec18c38f0613404bace336cbee21557e9a8bbd17bd2fe72afc4",
    ),
    "nt_acceptance": (
        f"{PREFIX}/nt-health-information-acceptance.2026-10-14/acceptance-ledger.json",
        "4fc37e3834d78d39731667e7c8e470b7b670d0767b6e43b09381f958e5df7e37",
    ),
    "court_albury_acceptance": (
        f"{PREFIX}/court-albury-acceptance.2026-10-14/acceptance-ledger.json",
        "ffd3c71b35124fc138ea2a7375b60b620011bec286bc4f50026a221389c616db",
    ),
    "albury_operational_acceptance": (
        f"{PREFIX}/albury-operational-acceptance.2026-10-14/acceptance-ledger.json",
        "4d84a62bc717d85d974148d08c178e330be5cdd37818d192450a3a3e4c52a126",
    ),
    "assembly_acceptance": (
        f"{PREFIX}/assembly-exercise-acceptance.2026-10-15/acceptance-ledger.json",
        "27c01aec420db01a5de8da6d172d12e54964c5cf9ef309f8e2055d3ef9f04bdb",
    ),
}
ACCEPTANCE_KEYS = tuple(key for key in INPUTS if key.endswith("_acceptance"))
BOUNDARIES = [
    "Local-only frozen teaching and research view; not a live register or a current-law service.",
    "Ontology types and allowed predicates describe the model, not proof of populated instances.",
    "Only APRA's existing frozen profile supplies the institutional graph; the catalogue supplies summary counts only.",
    "Executive Board review context is separate from the APRA neighbourhood: no canonical parent edge is created.",
    "Research acceptance is claim-specific and is not catalogue admission or canonical application.",
    "Source review state and canonical record review state are different fields.",
    "No new identities, authority assertions, holders, evidence, imports, outreach or deployment.",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def safe_path(root: Path, relative: str) -> Path:
    """Reject traversal and symlinks, including ancestors, without following them."""
    root = Path(os.path.abspath(root))
    rel = Path(relative)
    require(not rel.is_absolute() and ".." not in rel.parts, "Unsafe relative path")
    target = root / rel
    for candidate in (target, *target.parents):
        require(not candidate.is_symlink(), f"Symlink path rejected: {candidate}")
    return target


def load_inputs(root: Path = ROOT) -> dict:
    result = {}
    for key, (relative, expected) in INPUTS.items():
        content = safe_path(root, relative).read_bytes()
        require(hashlib.sha256(content).hexdigest() == expected, f"Input drift: {relative}")
        result[key] = content.decode("utf-8") if key == "glossary" else json.loads(content)
    return result


def glossary_definition(glossary: str, heading: str) -> str:
    match = re.search(
        rf"^### {re.escape(heading)}\n\n(.*?)(?=\n##? |\n### |\Z)",
        glossary,
        re.M | re.S,
    )
    require(match is not None, f"Missing glossary definition: {heading}")
    return match.group(1).strip()


def source_ref(key: str, pointer: str = "") -> dict:
    relative, digest = INPUTS[key]
    return {"path": relative, "sha256": digest, "pointer": pointer}


def node_wrapper(entity: dict) -> dict:
    return {
        "id": entity["id"],
        "label": entity["name"],
        "type": entity["type"],
        "evidence": deepcopy(entity["record"]["evidence"]),
        "review_status": entity["record"]["review_status"],
        "confidence": entity["record"]["confidence"],
        "raw": deepcopy(entity),
    }


def validate_narrative(narrative: dict, neighborhood: dict, case: dict) -> None:
    """Validate local citation references without converting them into graph facts."""
    require(narrative["raw_case"] == case, "Narrative raw case parity failed")
    require(narrative["canonical_record"] is False, "Narrative cannot be canonical")
    require(case["canonical_record"] is False, "Expected local decision case")
    require(narrative["case_id"] == case["case_id"], "Narrative case ID mismatch")
    require(narrative["source_ref"] == source_ref("yfys_case"), "Narrative source binding drift")
    require(case["controls"]["canonical_promotion_allowed"] is False, "Case forbids promotion")
    require(case["controls"]["staging_import_allowed"] is False, "Case forbids staging import")
    records = {row["id"]: row for row in case["records"]}
    sources = {row["id"]: row for row in case["sources"]}
    actors = {row["id"]: row for row in case["actors"]}
    profile_records = {row["id"]: row for row in neighborhood["records"]}
    require(len(records) == len(case["records"]), "Duplicate case record")
    require(len(sources) == len(case["sources"]), "Duplicate case source")
    require(len(actors) == len(case["actors"]), "Duplicate case actor")
    paragraph_ids = [row["id"] for row in narrative["paragraphs"]]
    require(len(paragraph_ids) == len(set(paragraph_ids)), "Duplicate narrative paragraph")
    player_ids = [row["actor_id"] for row in narrative["players"]]
    require(len(player_ids) == len(set(player_ids)), "Duplicate narrative player")
    require(set(player_ids) == set(actors), "Narrative players must match case-local actors")

    for row in [*narrative["paragraphs"], *narrative["players"]]:
        require(bool(row["citations"]), "Narrative statement without citations")
        for citation in row["citations"]:
            require(set(citation) == {"kind", "record_id", "evidence_index"},
                    "Unexpected narrative citation fields")
            require(citation["kind"] in {"case", "profile"}, "Unknown narrative citation kind")
            index = records if citation["kind"] == "case" else profile_records
            require(citation["record_id"] in index, "Unknown narrative citation record")
            evidence = index[citation["record_id"]]["evidence"]
            number = citation["evidence_index"]
            require(type(number) is int and 0 <= number < len(evidence),
                    "Invalid narrative evidence index")
            if citation["kind"] == "case":
                anchor = evidence[number]
                require(anchor["source_id"] in sources, "Unknown narrative source")
                require(bool(anchor["locators"]), "Narrative source locator missing")
            else:
                require(bool(evidence[number]["anchor_id"]), "Profile anchor ID missing")


def make_narrative(case: dict, neighborhood: dict) -> dict:
    """Explanatory prose over unchanged frozen research, not a new claim corpus."""
    def cite(record_id: str, evidence_index: int = 0, kind: str = "case") -> dict:
        return {"kind": kind, "record_id": record_id, "evidence_index": evidence_index}

    result_id = "evt-apra-first-performance-test-results-2021-08-31"
    narrative = {
        "id": "yfys-2021",
        "case_id": case["case_id"],
        "title": "What happened in 2021?",
        "subtitle": "The superannuation performance test",
        "kind": "local_evidence_based_explanation",
        "basis_label": "Historical case: canonical milestones + local research",
        "canonical_record": False,
        "source_ref": source_ref("yfys_case"),
        "paragraphs": [
            {
                "id": "overview",
                "heading": "A test with consequences",
                "text": (
                    "The performance-test component of Your Future, Your Super introduced "
                    "an annual check of superannuation product performance. The selected "
                    "2021 rules compared investment returns against a benchmark and included "
                    "an administration-fee adjustment. The framework combined assessment "
                    "and public results with notices after failure and conditional "
                    "restrictions on accepting new beneficiaries."
                ),
                "citations": [
                    cite("authority", 0), cite("Y4-rule"), cite("Y2-rule"),
                    cite(result_id, 0, "profile"),
                ],
            },
            {
                "id": "design",
                "heading": "Who had to do what?",
                "text": (
                    "The historical Act gave APRA assessment duties and ASIC a notice-timing "
                    "role. Relevant amendments applied to MySuper from 1 July 2021, subject to "
                    "an item-specific qualification. Failure brought notice duties; restrictions "
                    "on accepting new beneficiaries required two consecutive failures. A "
                    "first-year failure alone did not trigger that restriction."
                ),
                "citations": [
                    cite("authority", 0), cite("authority", 1), cite("Y1-rule"), cite("Y2-rule"),
                ],
            },
            {
                "id": "selected-requests",
                "heading": "What participants asked for",
                "text": (
                    "Super Consumers Australia's request not to delay MySuper testing was "
                    "consistent with the enacted application date. ASFA's proposed two-year "
                    "trial without failure consequences was not reflected in the selected "
                    "provisions, which required notices after failure and restricted new "
                    "beneficiaries after two consecutive failures. These are comparisons—not "
                    "evidence that government accepted or rejected either submission, or "
                    "that advocacy caused the outcome."
                ),
                "citations": [
                    cite("Y1-comparison", 0), cite("Y1-comparison", 1),
                    cite("Y2-comparison", 0), cite("Y2-comparison", 1),
                ],
            },
            {
                "id": "first-results",
                "heading": "The first published results",
                "text": (
                    "APRA published the first MySuper outcomes on 31 August 2021: 80 products, "
                    "67 passes and 13 failures. The passes included four short-history passes. "
                    "These are product results, not a count of unique people helped."
                ),
                "citations": [cite(result_id, 0, "profile"), cite(result_id, 1, "profile")],
            },
            {
                "id": "follow-up",
                "heading": "What was later reported?",
                "text": (
                    "ASIC's retrospective report, published on 24 June 2022, described notices "
                    "sent by 11 trustees concerning 12 products after one trustee received "
                    "relief, and corrective website disclosure from six trustees. This later "
                    "report was not evidence available at the August 2021 cutoff; exact "
                    "individual action dates and universal member receipt are not established."
                ),
                "citations": [cite("Y6"), cite("Y7")],
            },
        ],
        "players": [
            {
                "actor_id": "apra",
                "summary": "Had statutory assessment duties and published the first MySuper performance-test outcomes.",
                "citations": [cite("authority"), cite(result_id, 0, "profile")],
            },
            {
                "actor_id": "asic",
                "summary": "Had a notice-timing role and later reported on trustee notices and corrective website disclosure.",
                "citations": [cite("authority"), cite("Y6"), cite("Y7")],
            },
            {
                "actor_id": "sca",
                "summary": (
                    "Requested no delay to MySuper testing, and testing or a like test for "
                    "single-sector and retirement account-based-pension options, with nuanced "
                    "treatment of emerging comprehensive income products for retirement."
                ),
                "citations": [cite("Y1"), cite("Y5")],
            },
            {
                "actor_id": "asfa",
                "summary": "Requested a two-year test trial without failure consequences.",
                "citations": [cite("Y2")],
            },
            {
                "actor_id": "actu",
                "summary": "Requested benchmarking of all superannuation funds; this broad wording is not a complete product-category position.",
                "citations": [cite("Y3")],
            },
            {
                "actor_id": "conexus",
                "summary": "Requested an additional historical risk-adjusted-return metric.",
                "citations": [cite("Y4")],
            },
            {
                "actor_id": "statutory_trustees",
                "summary": (
                    "The legal obligor category subject to conditional failure-notice and "
                    "consecutive-failure restrictions, not a list of identified trustees."
                ),
                "citations": [cite("Y2-rule")],
            },
            {
                "actor_id": "trustees",
                "summary": (
                    "The aggregate group in ASIC's later account: 11 trustees sent notices "
                    "concerning 12 products, and six trustees made corrective website "
                    "disclosures. This is not a list of individual organisations."
                ),
                "citations": [cite("Y6"), cite("Y7")],
            },
        ],
        "boundaries": [
            "This is a local explanatory summary of frozen canonical milestones and local research, not new evidence or a canonical narrative record.",
            "The selected players and requests are not an exhaustive consultation population or whole-organisation policy labels.",
            "Comparing a request with an enacted rule does not establish an individual government response, persuasion or causal influence.",
            "The account does not establish current law, 2026 reform positions, universal member receipt or member-welfare effects.",
            "APRA procurement records are outside this historical reform account; no contract is attributed to the reform.",
            "Source inspection and visual-verification limitations are preserved. The retrospective ASIC report is not decision-cutoff evidence.",
            "Additional players are case-local explanatory references, not new canonical graph nodes, relationships or identity decisions.",
        ],
        "raw_case": deepcopy(case),
    }
    validate_narrative(narrative, neighborhood, case)
    return narrative


def make_payload(inputs: dict) -> dict:
    release, vocabulary = inputs["release"], inputs["vocabulary"]
    profile, catalogue = inputs["apra_profile"], inputs["catalogue"]
    require(release["release_version"] == "0.3.0", "Unexpected release")
    require(vocabulary["vocabulary_version"] == "0.2.0", "Unexpected vocabulary")
    components = {item["path"]: item["sha256"] for item in release["components"]}
    for key in ("vocabulary", "glossary"):
        path, digest = INPUTS[key]
        require(components[path.removeprefix("power-map/")] == digest, "Release mismatch")

    types = [
        {
            "id": kind,
            "label": kind.replace("_", " ").title(),
            "description": glossary_definition(inputs["glossary"], kind.title()),
        }
        for kind in vocabulary["entity_types"]
    ]
    require(len(types) == 9, "Unexpected entity-type population")
    predicates = deepcopy(vocabulary["predicates"])
    require(len({p["name"] for p in predicates}) == len(predicates), "Duplicate predicate")
    predicate_index = {item["name"]: item for item in predicates}
    center = profile["organisation"]["id"]
    nodes = {center: node_wrapper(profile["organisation"])}
    edges, records = [], []

    def add_node(entity: dict) -> None:
        wrapper = node_wrapper(entity)
        if entity["id"] in nodes:
            require(nodes[entity["id"]] == wrapper, "Conflicting same-ID entity")
        nodes[entity["id"]] = wrapper

    for index, relation in enumerate(profile["historical_reform"]["relationships"]):
        require(relation["subject_id"] == center, "Off-scope historical subject")
        add_node(relation["object"])
        record = relation["record"]
        edges.append({
            "id": record["id"],
            "source": relation["subject_id"],
            "target": relation["object"]["id"],
            "predicate": relation["predicate"],
            "summary": "; ".join(relation["functions"]),
            "valid_from": relation["valid_from"],
            "valid_to": relation["valid_to"],
            "date_meaning": "Recorded historical relationship interval; a null end is not proof of current validity.",
            "evidence": deepcopy(record["evidence"]),
            "review_status": record["review_status"],
            "confidence": record["confidence"],
            "assertion_type": relation["assertion_type"],
            "record_ids": [],
            "source_ref": source_ref("apra_profile", f"/historical_reform/relationships/{index}"),
            "raw": deepcopy(relation),
        })

    for index, event in enumerate(profile["historical_reform"]["events"]):
        record = event["record"]
        records.append({
            "id": record["id"],
            "kind": "event",
            "label": event["name"],
            "description": event["description"],
            "event_type": event["event_type"],
            "event_date": event["event_date"],
            "event_end_date": event["event_end_date"],
            "date_meaning": "Historical event date as preserved in the profile, not a retrieval or present-validity date.",
            "evidence": deepcopy(record["evidence"]),
            "relationship_ids": [],
            "linkage_limit": "The profile includes this event in historical context but does not supply a basis-event edge join here.",
            "source_ref": source_ref("apra_profile", f"/historical_reform/events/{index}"),
            "raw": deepcopy(event),
        })

    for index, notice in enumerate(profile["procurement"]["notices"]):
        require(notice["agency_id"] == center, "Off-scope procurement agency")
        add_node(notice["supplier"])
        record, event = notice["relationship_record"], notice["event_record"]
        edges.append({
            "id": record["id"],
            "source": notice["agency_id"],
            "target": notice["supplier"]["id"],
            "predicate": "PROCURES_FROM",
            "summary": f"{notice['notice_id']}: {notice['description']}",
            "valid_from": notice["start_date"],
            "valid_to": notice["end_date"],
            "date_meaning": "Reported contract start and end dates, not payment dates or proof of delivery.",
            "evidence": deepcopy(record["evidence"]),
            "review_status": record["review_status"],
            "confidence": record["confidence"],
            "assertion_type": None,
            "record_ids": [event["id"]],
            "reported_value_aud": notice["reported_value_aud"],
            "value_semantics": profile["procurement"]["value_semantics"],
            "source_ref": source_ref("apra_profile", f"/procurement/notices/{index}"),
            "raw": deepcopy(notice),
        })
        records.append({
            "id": event["id"],
            "kind": "event",
            "label": f"Contract notice {notice['notice_id']}",
            "description": notice["description"],
            "event_type": None,
            "event_date": None,
            "event_end_date": None,
            "date_meaning": "The profile supplies reported contract dates and an unknown publish date; no event date is invented.",
            "reported_dates": {
                "contract_start": notice["start_date"],
                "contract_end": notice["end_date"],
                "publish_date": notice["publish_date"],
            },
            "evidence": deepcopy(event["evidence"]),
            "relationship_ids": [record["id"]],
            "source_ref": source_ref("apra_profile", f"/procurement/notices/{index}"),
            "raw": deepcopy(notice),
        })
    require(len(edges) == 12 and len(records) == 12, "Unexpected APRA population")
    require(len({item["id"] for item in edges}) == len(edges), "Duplicate relationship ID")
    require(len({item["id"] for item in records}) == len(records), "Duplicate event ID")
    require(len(profile["procurement"]["notices"]) == profile["procurement"]["relationship_count"],
            "This bounded adapter requires one notice per relationship")
    for edge in edges:
        predicate = predicate_index[edge["predicate"]]
        require(nodes[edge["source"]]["type"] in predicate["subject_types"], "Invalid subject type")
        require(nodes[edge["target"]]["type"] in predicate["object_types"], "Invalid object type")
        require(bool(edge["evidence"]), "Relationship without evidence")
    board = profile["board_review_context"]
    require(board["canonical_relationship"] is False, "Board context is not a graph edge")
    forbidden = {board["body"]["id"], *(row["person"]["id"] for row in board["rows"])}
    require(not forbidden.intersection(nodes), "Board context leaked into graph")

    rows = catalogue["positions"]
    position_kinds = Counter(row["record_kind"] for row in rows)
    coverage_states = Counter(cell["status"] for cell in catalogue["coverage"])
    holds = None
    cohorts, decision_ids = [], []
    for key in ACCEPTANCE_KEYS:
        ledger = inputs[key]
        require(ledger["approval_actor"] == "user", "Unexpected approval actor")
        require(ledger["status"] == "accepted_research_only_not_applied_to_catalogue_or_canonical_data",
                "Unexpected acceptance boundary")
        cohort_ids = [row["decision_id"] for row in ledger["rows"]]
        decision_ids.extend(cohort_ids)
        if holds is None:
            holds = ledger["retained_global_holds"]
        require(ledger["retained_global_holds"] == holds, "Hold-set drift")
        cohorts.append({
            "key": key,
            "recorded_on": ledger["recorded_on"],
            "status": ledger["status"],
            "decision_ids": cohort_ids,
            "decision_count": len(cohort_ids),
            "source_ref": source_ref(key),
        })
    require(len(decision_ids) == len(set(decision_ids)) == 33, "Decision-count drift")
    require(len(rows) == 675 and len(holds) == 11, "Research population drift")
    require(all(row["canonical_entity_id"] is None for row in rows), "Unexpected catalogue identity import")

    payload = {
        "schema_version": "0.1.0",
        "metadata": {
            "title": "Institutional Atlas",
            "built_on": "2026-10-20",
            "local_only": True,
            "canonical_record": False,
            "snapshot_date": profile["provenance"]["snapshot_date"],
            "snapshot_sha256": profile["provenance"]["snapshot_sha256"],
            "ontology_release_version": release["release_version"],
            "vocabulary_version": vocabulary["vocabulary_version"],
            "input_files": [{"key": key, **source_ref(key)} for key in INPUTS],
            "boundaries": BOUNDARIES,
        },
        "ontology": {
            "types": types,
            "predicates": predicates,
            "node_tags": deepcopy(vocabulary["node_tags"]),
            "record_kinds": [
                {"id": key, "label": label, "description": glossary_definition(inputs["glossary"], heading)}
                for key, label, heading in [
                    ("event", "Event", "Event"),
                    ("claim", "Claim", "Claim"),
                    ("reform_component", "Reform component", "Reform component"),
                    ("source_document", "Source document", "Source document"),
                ]
            ],
            "boundary": "Event, claim, reform component and source document are supporting record kinds, not additional institutional entity types.",
        },
        "neighborhood": {
            "label": "APRA",
            "center_id": center,
            "snapshot_date": profile["provenance"]["snapshot_date"],
            "snapshot_sha256": profile["provenance"]["snapshot_sha256"],
            "nodes": sorted(nodes.values(), key=lambda node: node["id"]),
            "edges": sorted(edges, key=lambda edge: edge["id"]),
            "records": sorted(records, key=lambda record: record["id"]),
            "counts": {"nodes": len(nodes), "edges": len(edges), "events": len(records)},
            "context": {
                "board_review": {
                    "canonical_relationship": False,
                    "label": "Separate Executive Board review context — not an APRA parent edge",
                    "raw": deepcopy(board),
                },
            },
            "empty_sections": {"positions_2026": deepcopy(profile["positions_2026"])},
            "boundaries": deepcopy(profile["limits"]),
        },
        "research": {
            "summary": {
                "position_descriptions": len(rows),
                "identifiable_descriptions": position_kinds["identifiable_position"],
                "pools": len(rows) - position_kinds["identifiable_position"],
                "institutional_contexts": len(catalogue["bodies"]),
                "role_templates": len(catalogue["role_types"]),
                "source_observations_and_routes": len(catalogue["sources"]),
                "coverage_cells": len(catalogue["coverage"]),
                "accepted_decisions": len(decision_ids),
                "retained_holds": len(holds),
                "canonical_ids_assigned": 0,
            },
            "coverage": {
                "states": dict(sorted(coverage_states.items())),
                "by_level": dict(sorted(Counter(row["government_level"] for row in rows).items())),
                "national_completion_percentage": None,
            },
            "acceptance_summary": cohorts,
            "retained_hold_ids": deepcopy(holds),
            "catalogue_source_ref": source_ref("catalogue"),
            "boundaries": [
                "Summary only: no spine records, accepted authority conclusions or identity edges are added to the APRA graph.",
                "675 descriptions include pools, not a count of permanent offices or people; all canonical identity fields remain null.",
                "33 distinct accepted decisions are research dispositions, not 33 new offices or complete authority chains.",
                "Sampled coverage is not completeness; source observations include failed routes and discovery records.",
                "Later acceptance does not rewrite historical catalogue review flags or establish present legal validity.",
            ],
        },
        "raw": {
            "apra_profile": deepcopy(profile),
            "vocabulary": deepcopy(vocabulary),
            "release": deepcopy(release),
        },
    }
    payload["narrative"] = make_narrative(inputs["yfys_case"], payload["neighborhood"])
    return payload


def encode(payload: dict) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def build(root: Path = ROOT) -> bytes:
    return encode(make_payload(load_inputs(root)))


def check(root: Path = ROOT) -> None:
    expected = build(root)
    target = safe_path(root, OUTPUT)
    require(target.is_file(), f"Missing generated payload: {OUTPUT}")
    require(target.read_bytes() == expected, "Generated payload drift; inspect changes before --write")


def write(root: Path = ROOT) -> None:
    content = build(root)
    target = safe_path(root, OUTPUT)
    target.parent.mkdir(parents=True, exist_ok=True)
    safe_path(root, OUTPUT)
    fd, temporary = tempfile.mkstemp(prefix=".atlas-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
        safe_path(root, OUTPUT)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Read-only deterministic check (default)")
    mode.add_argument("--write", action="store_true", help="Generate only the fixed atlas JSON path")
    args = parser.parse_args()
    if args.write:
        write()
    check()
    payload = json.loads(safe_path(ROOT, OUTPUT).read_bytes())
    print(json.dumps({
        "status": "passed",
        "mode": "write_and_check" if args.write else "check",
        "output": OUTPUT,
        "ontology_types": len(payload["ontology"]["types"]),
        "ontology_predicates": len(payload["ontology"]["predicates"]),
        **payload["neighborhood"]["counts"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
