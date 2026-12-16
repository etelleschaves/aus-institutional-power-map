#!/usr/bin/env python3
"""Deterministically project frozen design examples into a local research sidecar.

Reads local curated observations only; emits JSON to stdout and never writes,
retrieves, resolves identities, admits catalogue records or releases holds.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AREA = "power-map/13-government-positions/"
INPUTS = {
    "design_proposal": (AREA + "joint-arrangement-design.2026-10-12/model-proposal.json", "78f2d1144c36c01a52a0f54e0f738dd503a5aeaf067f9c41f2be74fd6ffb062c"),
    "worked_examples": (AREA + "joint-arrangement-design.2026-10-12/worked-examples.json", "c233ce79f8316511d6b862dd30302e8d6253b902ce2b147dfe160d662b193341"),
    "source_observations": (AREA + "joint-inquiry-review.2026-10-12/sources.json", "29cc7ce0d2cadd7d33c830640dfad75d3d90a6e92ccd1385aa509d23bd9be55c"),
    "source_universes": (AREA + "joint-inquiry-review.2026-10-12/source-universes.json", "a4f19b7c9a3e12f3dc280406725d97239446c893f0f155f5441fe4950172379a"),
    "base_catalogue": (AREA + "population-batch-23.2026-10-12/catalog.json", "6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8"),
}


def reference(key, pointer=""):
    path, digest = INPUTS[key]
    return {"path": path, "sha256": digest, "pointer": pointer}


def read_inputs():
    documents = {}
    for key, (relative, expected) in INPUTS.items():
        raw = (ROOT / relative).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Frozen input changed: {relative}")
        documents[key] = json.loads(raw)
    return documents


def build():
    documents = read_inputs()
    examples = documents["worked_examples"]
    universes = documents["source_universes"]["universes"][:2]
    source_rows = documents["source_observations"]["observations"]
    boundaries = deepcopy(examples["boundaries"])
    boundaries["existing_catalogue_schema_changed"] = boundaries.pop("schema_changed")
    boundaries["new_local_sidecar_schema"] = True
    result = {
        "document_type": "joint_arrangement_research_sidecar",
        "prototype_version": "0.1.0",
        "recorded_on": "2026-10-12",
        "status": "prototype_fixture_not_catalogue_admitted",
        "review_scope": "User-approved JM1–JM8 design implemented as bounded local fixtures; not case admission, current participation, actual appointment, office identity or legal-currentness approval.",
        "provenance": {key: reference(key) for key in INPUTS},
        "source_basis": "Frozen curated observations reused without a new source read; file hashes bind local records, not unarchived remote HTML bytes.",
        "retained_holds": deepcopy(examples["retained_holds"]),
        "boundaries": boundaries,
        "arrangements": [],
        "participant_scopes": [],
        "office_eligibilities": [],
        "role_capacities": [],
        "selection_rules": [],
        "sources": [],
        "source_universes": [],
        "actual_assignments": [],
        "accepted_underlying_office_links": [],
        "government_membership_edges": [],
        "counts": {
            "arrangement_descriptions": 2,
            "participant_scope_assertions": 2,
            "office_eligibility_descriptions": 4,
            "held_role_class_descriptions": 4,
            "selection_rule_descriptions": 4,
            "selected_occurrences_reused": 4,
            "source_observations_reused": 4,
            "source_universes_reused": 2,
            "actual_assignments": 0,
            "accepted_office_links": 0,
            "new_catalogue_records": 0,
            "new_coverage_cells": 0,
            "independently_occupied_posts": None,
            "additive_grand_total": None,
        },
    }
    for index, example in enumerate(examples["arrangements"]):
        number = index + 1
        arrangement_id = f"ja-arrangement-{number}"
        universe_id = universes[index]["id"]
        arrangement = {key: deepcopy(value) for key, value in example.items() if key not in {"id", "status", "participant_scope"}}
        arrangement.update({
            "id": arrangement_id,
            "status": "prototype_fixture_not_catalogue_admitted",
            "source_universe_id": universe_id,
            "origin_ref": reference("worked_examples", f"/arrangements/{index}"),
        })
        result["arrangements"].append(arrangement)
        scope = deepcopy(example["participant_scope"])
        scope.update({
            "id": f"ja-scope-{number}",
            "arrangement_ref": arrangement_id,
            "source_universe_id": universe_id,
            "source_universe_relation": "context_association_not_participant_enumeration",
            "origin_ref": reference("worked_examples", f"/arrangements/{index}/participant_scope"),
            "evidence": {
                "source_id": universes[index]["source_ids"][0],
                "source_universe_id": universe_id,
                "origin_ref": deepcopy(example["evidence"][0]["origin_ref"]),
                "locator": "Paragraph 1: first-minister office classes mapped to home-government scope" if index == 0 else "Schedule 1 opening parties: contracting-government scope in the inspected compilation",
            },
        })
        result["participant_scopes"].append(scope)
    for index, example in enumerate(examples["role_examples"]):
        number = index + 1
        arrangement_number = 1 if number <= 2 else 2
        arrangement_id = f"ja-arrangement-{arrangement_number}"
        universe = universes[arrangement_number - 1]
        evidence = {
            "source_id": universe["source_ids"][0],
            "source_universe_id": universe["id"],
            "origin_ref": deepcopy(example["primary_source_ref"]),
            "locator": example["locator"],
        }
        office = deepcopy(example["underlying_office"])
        office.update({
            "id": f"ja-office-{number}",
            "decision_id": example["decision_id"],
            "arrangement_ref": arrangement_id,
            "record_layer": "office_eligibility_description_not_new_office",
            "origin_ref": reference("worked_examples", f"/role_examples/{index}/underlying_office"),
            "evidence": deepcopy(evidence),
        })
        result["office_eligibilities"].append(office)
        rule = deepcopy(example["selection_rule"])
        dependent = rule.pop("depends_on_example")
        rule.update({
            "id": f"ja-rule-{number}",
            "decision_id": example["decision_id"],
            "arrangement_ref": arrangement_id,
            "office_eligibility_ref": office["id"],
            "depends_on_rule": "ja-rule-4" if dependent == "design-role-4" else None,
            "source_universe_id": universe["id"],
            "origin_ref": reference("worked_examples", f"/role_examples/{index}/selection_rule"),
            "evidence": deepcopy(evidence),
            "rule_effect_status": "not_assessed",
            "rule_effect_from": None,
            "rule_effect_to": None,
        })
        result["selection_rules"].append(rule)
        role = {key: deepcopy(value) for key, value in example.items() if key not in {"id", "arrangement_ref", "underlying_office", "selection_rule", "approval_actor", "applied"}}
        role.update({
            "id": f"ja-role-{number}",
            "arrangement_ref": arrangement_id,
            "office_eligibility_ref": office["id"],
            "selection_rule_ref": rule["id"],
            "source_universe_id": universe["id"],
            "evidence": deepcopy(evidence),
            "design_example_ref": reference("worked_examples", f"/role_examples/{index}"),
            "admission_approval_actor": None,
            "case_admitted": False,
        })
        result["role_capacities"].append(role)
    for index in (0, 1, 2, 7):
        source = deepcopy(source_rows[index])
        source["origin_ref"] = reference("source_observations", f"/observations/{index}")
        result["sources"].append(source)
    for index, item in enumerate(universes):
        universe = deepcopy(item)
        universe["origin_ref"] = reference("source_universes", f"/universes/{index}")
        result["source_universes"].append(universe)
    return result


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, ensure_ascii=False))
