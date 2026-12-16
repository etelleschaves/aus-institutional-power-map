#!/usr/bin/env python3
"""Read-only, fail-closed explorer for the bounded joint-arrangement fixture.

Q1--Q6 are fixed review questions, not a natural-language or current-law service.
All normal invocations validate the local fixture; there is no validation bypass.
"""

import sys

sys.dont_write_bytecode = True

import argparse
from copy import deepcopy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIDECAR = HERE / "sidecar.json"
QUESTION_SPECS = {
    "Q1": ("Does National Cabinet create a second Prime Minister office?", ("JI1",), "role-class observation"),
    "Q2": ("Does the first-minister fragment establish eight occupied member posts?", ("JI2",), "selected source-class fragment"),
    "Q3": ("Is every water minister automatically a Basin Council member?", ("JI4",), "dated selection-rule description"),
    "Q4": ("Should the Basin chair be counted in addition to all members as another independently occupied post?", ("JI3", "JI4"), "overlapping role-class descriptions"),
    "Q5": ("Which government owns the whole joint arrangement?", ("JI1", "JI3"), "source-scoped arrangement"),
    "Q6": ("What can we say is current today?", ("JI1", "JI2", "JI3", "JI4"), "dated source claim"),
}
# These are CLI selectors only, not approved identity aliases or catalogue links.
SELECTORS = {"national-cabinet": "ja-arrangement-1", "basin-council": "ja-arrangement-2"}
COMMON_UNKNOWNS = [
    "Current participation, actual appointments, office validity and current law are not certified.",
    "Home-office identities are unresolved; no accepted catalogue identity link is asserted.",
    "Government scope and role classes are not a roster, occupied-post headcount or fixed establishment.",
    "Chair and member descriptions may overlap; counts across layers are not additive.",
    "Source hashes bind curated local observations, not unarchived remote HTML editions.",
]


class QueryError(ValueError):
    """An invalid selector or a fixture that cannot safely be queried."""


def load_data():
    """Read the fixed local fixture; no arbitrary file or URL input is exposed."""
    try:
        return json.loads(SIDECAR.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise QueryError(f"Cannot read local sidecar: {exc}") from exc


def _validated(data):
    # Import lazily so help and argument errors work without importing dependencies.
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    try:
        from validate_sidecar import validate_data

        errors = validate_data(data)
    except Exception as exc:
        raise QueryError(f"Sidecar validation could not complete: {type(exc).__name__}: {exc}") from exc
    if errors:
        raise QueryError("Sidecar validation failed: " + "; ".join(str(error) for error in errors))
    return deepcopy(data)


def resolve_arrangement(arrangements, selector):
    """Resolve an exact stable ID, source label or documented CLI selector only."""
    if not isinstance(selector, str) or not selector.strip():
        raise QueryError("Arrangement selector must be a nonempty string")
    exact = [row for row in arrangements if row["id"] == selector]
    if len(exact) == 1:
        return exact[0]["id"]
    normalized = selector.casefold().strip()
    matches = {row["id"] for row in arrangements if row["label"].casefold() == normalized}
    if normalized in SELECTORS:
        matches.update(row["id"] for row in arrangements if row["id"] == SELECTORS[normalized])
    if len(matches) == 1:
        return next(iter(matches))
    if matches or len(exact) > 1:
        raise QueryError(f"Ambiguous arrangement selector: {selector!r}")
    raise QueryError(f"Unknown arrangement selector: {selector!r}; use --list for exact IDs and labels")


def _indexes(data):
    return {key: {row["id"]: row for row in data[key]} for key in (
        "arrangements", "participant_scopes", "office_eligibilities", "role_capacities",
        "selection_rules", "source_universes", "sources",
    )}


def _role_view(role, indexes):
    result = deepcopy(role)
    result["underlying_office"] = deepcopy(indexes["office_eligibilities"][role["office_eligibility_ref"]])
    rule = indexes["selection_rules"][role["selection_rule_ref"]]
    result["selection_rule"] = deepcopy(rule)
    dependencies = []
    seen = {rule["id"]}
    while rule["depends_on_rule"] is not None:
        dependency_id = rule["depends_on_rule"]
        if dependency_id in seen:
            raise QueryError("Selection-rule dependency cycle")
        seen.add(dependency_id)
        rule = indexes["selection_rules"][dependency_id]
        dependencies.append(deepcopy(rule))
    result["dependency_rules"] = dependencies
    return result


def _evidence(rows):
    refs = []
    for layer, row in rows:
        evidence = row.get("evidence", [])
        if isinstance(evidence, dict):
            evidence = [evidence]
        for reference in evidence:
            entry = {"claim_layer": layer, "claim_id": row["id"], **deepcopy(reference)}
            if entry not in refs:
                refs.append(entry)
    return refs


def _question_answer(question, arrangements, roles):
    """Build bounded interpretations from joined records, never stored answers."""
    if question == "Q1":
        office = roles[0]["underlying_office"]
        return [
            f"The chair role uses this home-office eligibility expression: {office['eligibility_expression']}",
            f"Office resolution is {office['resolution_status']}; its accepted reference is {office['accepted_reference']!r}. No additional catalogue office is established by this role description.",
            roles[0]["selection_rule"]["description"],
        ]
    if question == "Q2":
        scope = arrangements[0]["participant_scopes"][0]
        return [
            f"The selected result contains {len(roles)} plural role-class description, not an expansion into occupied posts.",
            roles[0]["underlying_office"]["eligibility_expression"],
            f"Participation basis: {scope['basis_kind']}. {scope['basis']}",
            roles[0]["overlap"]["qualification"],
        ]
    if question == "Q3":
        rule = roles[0]["selection_rule"]
        return [
            rule["description"],
            roles[0]["underlying_office"]["eligibility_expression"],
            f"The {rule['kind']} has {len(rule['qualifying_assignment_evidence'])} qualifying assignment evidence items here. A portfolio title does not establish an appointment.",
        ]
    if question == "Q4":
        chair = next(role for role in roles if role["role_capacity_kind"] == "chair")
        return [
            chair["selection_rule"]["description"],
            f"Its dependency is {chair['selection_rule']['depends_on_rule']}: " + " ".join(rule["description"] for rule in chair["dependency_rules"]),
            chair["overlap"]["qualification"],
            "These overlapping role descriptions do not establish an extra independently occupied post or exclude chair membership.",
        ]
    if question == "Q5":
        return [
            f"{arrangement['label']}: sovereign jurisdiction is {arrangement['sovereign_jurisdiction_id']!r}; legal identity is {arrangement['legal_identity_status']}. Government ownership is not asserted."
            for arrangement in arrangements
        ] + ["Participation, chairing, secretariat support and web hosting do not establish ownership; AUS is not treated as an office-bearing government."]
    return [
        "No current participation, appointment, office-validity or current-law finding is certified by this fixture.",
        "Role current-status fields: " + "; ".join(f"{role['decision_id']}={role['current_status']}" for role in roles) + ".",
        "The source editions and date observations below retain their original meanings; observation and arrangement-event dates do not become role validity or rule effectiveness.",
    ]


def query(data=None, *, arrangement=None, capacity=None, question=None):
    """Return a deterministic JSON-compatible result; all fixtures are validated."""
    if capacity not in (None, "chair", "member"):
        raise QueryError("Unknown capacity; use chair or member")
    if question is not None and question not in QUESTION_SPECS:
        raise QueryError("Unknown question; only the frozen Q1--Q6 prompts are supported")
    if question is not None and (arrangement is not None or capacity is not None):
        raise QueryError("A frozen question cannot be combined with arrangement or capacity filters")
    data = _validated(load_data() if data is None else data)
    indexes = _indexes(data)
    arrangement_ids = list(indexes["arrangements"])
    if arrangement is not None:
        arrangement_ids = [resolve_arrangement(data["arrangements"], arrangement)]
    roles = [row for row in data["role_capacities"] if row["arrangement_ref"] in arrangement_ids]
    if capacity:
        roles = [row for row in roles if row["role_capacity_kind"] == capacity]
    if question:
        roles = [row for row in roles if row["decision_id"] in QUESTION_SPECS[question][1]]
        selected = {row["arrangement_ref"] for row in roles}
        arrangement_ids = [key for key in arrangement_ids if key in selected]
    role_views = [_role_view(row, indexes) for row in roles]
    arrangements = []
    for arrangement_id in arrangement_ids:
        row = deepcopy(indexes["arrangements"][arrangement_id])
        row["participant_scopes"] = [deepcopy(scope) for scope in data["participant_scopes"] if scope["arrangement_ref"] == arrangement_id]
        row["roles"] = [role for role in role_views if role["arrangement_ref"] == arrangement_id]
        arrangements.append(row)
    edition_ids = {row["source_universe_id"] for row in arrangements}
    editions = [deepcopy(row) for row in data["source_universes"] if row["id"] in edition_ids]
    evidence_rows = []
    for row in arrangements:
        evidence_rows.append(("arrangement_description", row))
        evidence_rows.extend(("participant_scope_assertion", scope) for scope in row["participant_scopes"])
    for role in role_views:
        evidence_rows.extend((("role_capacity_description", role), ("office_eligibility_expression", role["underlying_office"]), ("selection_rule_description", role["selection_rule"])))
        evidence_rows.extend(("selection_rule_dependency", rule) for rule in role["dependency_rules"])
    evidence = _evidence(evidence_rows)
    source_ids = {row["source_id"] for row in evidence}
    sources = [deepcopy(row) for row in data["sources"] if row["id"] in source_ids]
    rule_ids = {role["selection_rule_ref"] for role in role_views}
    dependency_ids = {rule["id"] for role in role_views for rule in role["dependency_rules"]}
    result = {
        "document_type": "joint_arrangement_read_only_query_result",
        "operation": "question" if question else "inspect" if arrangement is not None else "list",
        "layer": "separate_joint_arrangement_research_sidecar",
        "unit": QUESTION_SPECS[question][2] if question else "source-scoped research descriptions, not jobs or people",
        "source_basis": data["source_basis"],
        "review_scope": {
            "implementation": data["review_scope"],
            "fixture_status": data["status"],
            "case_scope": "JI1--JI4 remain held; implementation does not admit descriptions or accept identity links",
            "currentness": "not_assessed; no fresh retrieval or current-law certification",
            "selector_scope": "CLI selectors are not approved identity aliases",
        },
        "filters": {"arrangement": arrangement, "capacity": capacity},
        "counts": {
            "arrangement_descriptions": len(arrangements),
            "participant_scope_assertions": sum(len(row["participant_scopes"]) for row in arrangements),
            "selected_role_capacity_descriptions": len(role_views),
            "office_eligibility_descriptions": len({role["office_eligibility_ref"] for role in role_views}),
            "selected_selection_rules": len(rule_ids),
            "additional_dependency_rules": len(dependency_ids - rule_ids),
            "accepted_underlying_office_links": len(data["accepted_underlying_office_links"]),
            "actual_assignments": len(data["actual_assignments"]),
            "government_membership_edges": len(data["government_membership_edges"]),
        },
        "counting_caution": "Separate nonadditive units. No grand total, people, occupied posts, seat inventory or catalogue coverage is inferred.",
        "retained_holds": deepcopy(data["retained_holds"]),
        "arrangements": arrangements,
        "source_editions": editions,
        "evidence": evidence,
        "sources": sources,
        "unknowns": COMMON_UNKNOWNS + [source["limits"] for source in sources],
    }
    if question:
        result["question"] = {"id": question, "prompt": QUESTION_SPECS[question][0], "bounded_prompt": True}
        result["answer"] = _question_answer(question, arrangements, role_views)
    return result


def render_text(result):
    lines = ["Joint-arrangement research prototype", f"Layer: {result['layer']}", f"Unit: {result['unit']}"]
    lines.append("Source basis: " + result["source_basis"])
    lines.extend(f"Review scope ({key}): {value}" for key, value in result["review_scope"].items())
    if "question" in result:
        lines.append(f"\n{result['question']['id']}: {result['question']['prompt']}")
        lines.extend("- " + answer for answer in result["answer"])
    lines.append("\nSeparate counts (nonadditive):")
    lines.extend(f"- {key}: {value}" for key, value in result["counts"].items())
    lines.append(result["counting_caution"])
    lines.append("Retained holds: " + ", ".join(result["retained_holds"]))
    for arrangement in result["arrangements"]:
        lines.append(f"\n{arrangement['id']} | {arrangement['label']}")
        for scope in arrangement["participant_scopes"]:
            lines.append(f"  Scope labels ({scope['basis_kind']}): {', '.join(scope['government_scope_ids'])}")
            lines.append(f"  Basis: {scope['basis']}")
            lines.append(f"  Universe relation: {scope['source_universe_relation']}; the role-fragment extraction is not a participant-government census")
        for role in arrangement["roles"]:
            lines.append(f"  {role['id']} | {role['decision_id']} HELD | {role['role_capacity_kind']} | {role['source_label']}")
            lines.append("    Office eligibility: " + role["underlying_office"]["eligibility_expression"])
            lines.append("    Office reference: unresolved; no accepted identity link")
            lines.append("    Rule: " + role["selection_rule"]["description"])
            for rule in role["dependency_rules"]:
                lines.append(f"    Dependency {rule['id']}: {rule['description']}")
            lines.append("    Overlap limit: " + role["overlap"]["qualification"])
    lines.append("\nFrozen source editions:")
    for edition in result["source_editions"]:
        lines.extend((f"- {edition['id']}: {edition['edition']}", "  Extraction scope: " + edition["extraction_scope"]))
    lines.append("\nSources and claim locators:")
    for source in result["sources"]:
        lines.extend((f"- {source['id']}: {source['label']}", "  " + source["url"], "  Observation: " + source["read_on"], "  Curated source reference: " + json.dumps(source["origin_ref"], sort_keys=True, ensure_ascii=False)))
        for reference in result["evidence"]:
            if reference["source_id"] == source["id"]:
                lines.append(f"  {reference['claim_layer']} {reference['claim_id']}: {reference['locator']}")
        for date in source["date_observations"]:
            lines.append(f"  Date observation ({date['kind']}): {date['value']}; {date['locator']}; not role validity")
    lines.append("\nUnknowns and limits:")
    lines.extend("- " + unknown for unknown in result["unknowns"])
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--list", action="store_true", help="List both source-scoped arrangements (default)")
    selection.add_argument("--arrangement", help="Exact ID, source label, national-cabinet or basin-council; selectors are not identity aliases")
    selection.add_argument("--question", choices=tuple(QUESTION_SPECS), help="Answer one of the six frozen review prompts; not arbitrary natural language")
    parser.add_argument("--capacity", choices=("chair", "member"), help="Filter role descriptions, not people or fixed seats")
    parser.add_argument("--json", action="store_true", help="Return deterministic structured JSON")
    args = parser.parse_args(argv)
    try:
        result = query(arrangement=args.arrangement, capacity=args.capacity, question=args.question)
    except (QueryError, KeyError, TypeError) as exc:
        print(f"Query rejected: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print(render_text(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
