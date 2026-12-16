"""Approved, offline descriptive intersections of reviewed declared terms.

No database/network access; no identity matching, canonical predicates or scores.
The frozen source model is carried with results so exclusions and record-specific
evidence cannot be lost when a result is inspected outside the browser.
"""
from collections import defaultdict
from copy import deepcopy
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
import re
import unicodedata

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from .db import POWER_MAP_ROOT

ROOT = POWER_MAP_ROOT.parent
APPROVAL = POWER_MAP_ROOT / "06-phase3/appointments-overlap-approval.2026-10-01.json"
CONTRACT = POWER_MAP_ROOT / "06-phase3/contracts/appointments-declared-overlap.v0.1.0.schema.json"
BASE_CONTRACT = POWER_MAP_ROOT / "06-phase3/contracts/appointments-browser.v0.1.0.schema.json"
INPUT_SHA = "2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38"
EXTRA_LIMITS = [
    "Computed declared-term intersections are non-canonical analytical results, not proof of actual concurrent service.",
    "Exact canonical person IDs and distinct body-arrangement IDs only. Same-body roles and all held rows are excluded.",
    "Window results are pairwise: different pairs may overlap at different times, without joint simultaneity.",
    "Empty results/cells mean no qualifying reviewed row or overlap in this selected scope, not proven absence of membership.",
    "Input record verification and confidence remain input metadata; no confidence in a new causal claim is assigned.",
]


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_approval():
    approval = json.loads(APPROVAL.read_bytes())
    require(approval["status"] == "approved_local_implementation_only" and approval["approval_origin"] == "explicit_user_authorization"
            and approval["approved_decisions"] == [f"D{i}" for i in range(1, 9)], "Local overlap implementation lacks D1-D8 approval")
    s = approval["specification"]
    for path_key, hash_key in [("path", "sha256"), ("prose_path", "prose_sha256")]:
        require(sha256((ROOT / s[path_key]).read_bytes()).hexdigest() == s[hash_key], "Approved specification changed")
    packet = ROOT / approval["review_packet"]["path"]
    require(sha256(packet.read_bytes()).hexdigest() == approval["review_packet"]["sha256"], "P review lock changed")
    for item in json.loads(packet.read_bytes())["files"]:
        path = (ROOT / item["path"]).resolve()
        require(path.is_relative_to(ROOT.resolve()) and sha256(path.read_bytes()).hexdigest() == item["sha256"], "P review basis changed")
    return approval


def valid_date(value):
    try:
        return isinstance(value, str) and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value)) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def interval_ok(interval):
    return isinstance(interval, dict) and set(interval) == {"from", "to"} and all(valid_date(interval[k]) for k in interval) and interval["from"] <= interval["to"]


def derive_witnesses(rows, body_ids, record_evidence):
    """Pure algorithm; synthetic tests call it without altering the approved input."""
    require(len({r["row_id"] for r in rows}) == len(rows), "Duplicate appointment row")
    links = defaultdict(set)
    for link in record_evidence:
        links[(link["record_kind"], link["record_id"])].add(link["anchor_id"])
    for row in rows:
        c = row.get("canonical")
        require(not row.get("held") and c is not None, "Held/incomplete row cannot enter reviewed computation")
        require(row["body_id"] in body_ids and c["predicate"] == "MEMBER_OF" and c["assertion_type"] == "declared"
                and c["review_status"] == "verified" and c["confidence"] == "medium"
                and c["date_semantics"] == "reviewed_register_declaration_not_guaranteed_tenure", "Ineligible reviewed record")
        require(interval_ok(row.get("interval")) and all(not value.startswith("2099-") for value in row["interval"].values()), "Invalid/unknown/sentinel reviewed interval")

    def backing(row):
        c = row["canonical"]
        evidence = []
        for purpose, kind, record in [("person_identity", "entity", c["person_id"]), ("appointment", "event", c["event_id"]),
                                      ("membership", "relationship", c["relationship_id"]), ("body_context", "entity", row["body_id"])]:
            require(bool(links[(kind, record)]), "Backing record has no anchored evidence")
            evidence.append({"purpose": purpose, "record_kind": kind, "record_id": record, "anchor_ids": sorted(links[(kind, record)])})
        return {"row_id": row["row_id"], "person_id": c["person_id"], "body_id": row["body_id"], "event_id": c["event_id"],
            "membership_id": c["relationship_id"], "role": row["role"], "reviewed_term": deepcopy(row["interval"]),
            "source": deepcopy(row["source"]), "input_review_status": c["review_status"], "input_confidence": c["confidence"],
            "review_assessment": row["review_assessment"], "research_rationale": row["research_rationale"],
            "identity_rationale": row["identity_rationale"], "identity_group_assessment": row["identity_group_assessment"],
            "record_specific_evidence": evidence}

    witnesses = []
    for a, b in combinations(sorted(rows, key=lambda r: (r["body_id"], r["row_id"])), 2):
        if a["canonical"]["person_id"] != b["canonical"]["person_id"] or a["body_id"] == b["body_id"]:
            continue
        full = {"from": max(a["interval"]["from"], b["interval"]["from"]), "to": min(a["interval"]["to"], b["interval"]["to"])}
        if full["from"] > full["to"]:
            continue
        witnesses.append({"witness_key": a["row_id"] + "|" + b["row_id"], "person_id": a["canonical"]["person_id"],
            "person_name": a["name"], "body_ids": [a["body_id"], b["body_id"]], "full_overlap": full, "backing_rows": [backing(a), backing(b)]})
    return sorted(witnesses, key=lambda w: (w["person_id"], w["body_ids"], w["full_overlap"]["from"], w["witness_key"]))


def validate_contract(value):
    base = json.loads(BASE_CONTRACT.read_bytes())
    registry = Registry().with_resource(base["$id"], Resource.from_contents(base))
    validator = Draft202012Validator(json.loads(CONTRACT.read_bytes()), registry=registry, format_checker=FormatChecker())
    validator.validate(value)


def build_inventory(model):
    approval = verify_approval()
    require(sha256(encoded(model)).hexdigest() == INPUT_SHA, "Overlap input differs from the D1-D8 approved model")
    witnesses = derive_witnesses(model["reviewed_rows"], {b["entity_id"] for b in model["bodies"]}, model["record_evidence"])
    result = {"schema_version": "0.1.0", "kind": "appointments_declared_overlap_inventory",
        "result_kind": "computed_declared_term_overlap", "canonical_record": False,
        "provenance": {"snapshot_date": model["provenance"]["snapshot_date"], "snapshot_sha256": model["provenance"]["snapshot_sha256"],
            "manifest_id": model["provenance"]["manifest_id"], "manifest_sha256": model["provenance"]["manifest_sha256"],
            "input_model_sha256": INPUT_SHA, "specification_sha256": approval["specification"]["sha256"], "approval_sha256": sha256(APPROVAL.read_bytes()).hexdigest()},
        "basis": deepcopy(model), "limits": model["limits"] + EXTRA_LIMITS, "witnesses": witnesses}
    validate_contract(result)
    return result


def normalize(value):
    return "".join(char for char in unicodedata.normalize("NFD", value) if not "\u0300" <= char <= "\u036f").lower()


def normalize_query(query, body_ids):
    require(isinstance(query, dict) and set(query) == {"mode", "from", "to", "body_ids", "search"}, "Unexpected or missing query fields")
    require(query["mode"] in ("on_date", "within_window") and interval_ok({k: query[k] for k in ("from", "to")}), "Enter valid ordered calendar dates")
    require(query["mode"] != "on_date" or query["from"] == query["to"], "On-date endpoints must agree")
    selected = query["body_ids"]
    require(isinstance(selected, list) and len(selected) <= 2 and all(isinstance(b, str) for b in selected) and len(set(selected)) == len(selected)
            and all(b in body_ids for b in selected), "Choose zero, one or two distinct scoped bodies")
    require(isinstance(query["search"], str) and len(query["search"]) <= 200, "Person search must be at most 200 characters")
    return {**query, "body_ids": sorted(selected), "search": query["search"].strip()}


def union_intervals(intervals):
    result = []
    for interval in sorted(intervals, key=lambda i: (i["from"], i["to"])):
        if result and date.fromisoformat(interval["from"]).toordinal() <= date.fromisoformat(result[-1]["to"]).toordinal() + 1:
            result[-1]["to"] = max(result[-1]["to"], interval["to"])
        else:
            result.append(deepcopy(interval))
    return result


def query_groups(witnesses, query, person_names=None):
    """Pure grouping/query algorithm, also exercised by synthetic fixtures."""
    groups = {}
    tokens = normalize(query["search"]).split()
    for witness in witnesses:
        selected = query["body_ids"]
        if (len(selected) == 1 and selected[0] not in witness["body_ids"]) or (len(selected) == 2 and selected != witness["body_ids"]):
            continue
        # A name filter selects this already-resolved person, never creates identity.
        searchable = normalize(person_names[witness["person_id"]] if person_names is not None else " ".join([witness["person_name"], *[r["source"]["cells"][1] for r in witness["backing_rows"]]]))
        if not all(token in searchable for token in tokens):
            continue
        effective = {"from": max(witness["full_overlap"]["from"], query["from"]), "to": min(witness["full_overlap"]["to"], query["to"])}
        if effective["from"] > effective["to"]:
            continue
        key = "|".join([witness["person_id"], *witness["body_ids"]])
        if key not in groups:
            groups[key] = {"group_key": key, "person_id": witness["person_id"], "person_name": witness["person_name"], "body_ids": witness["body_ids"], "witnesses": []}
        groups[key]["witnesses"].append({**deepcopy(witness), "effective_overlap": effective})
    ordered = []
    for key in sorted(groups):
        group = groups[key]
        group["witnesses"].sort(key=lambda w: (w["full_overlap"]["from"], w["witness_key"]))
        group["coverage_intervals"] = union_intervals([w["effective_overlap"] for w in group["witnesses"]])
        ordered.append(group)
    counts = {"distinct_people": len({g["person_id"] for g in ordered}), "distinct_body_pairs": len({tuple(g["body_ids"]) for g in ordered}),
              "person_body_pair_results": len(ordered), "witness_row_pairs": sum(len(g["witnesses"]) for g in ordered)}
    return ordered, counts


def query_inventory(inventory, query):
    validate_contract(inventory)
    require(inventory["kind"] == "appointments_declared_overlap_inventory", "Expected an inventory, not a query response")
    require(sha256(encoded(inventory["basis"])).hexdigest() == INPUT_SHA == inventory["provenance"]["input_model_sha256"], "Inventory basis drift")
    for key in ("snapshot_date", "snapshot_sha256", "manifest_id", "manifest_sha256"):
        require(inventory["provenance"][key] == inventory["basis"]["provenance"][key], "Inventory provenance drift")
    approval = json.loads(APPROVAL.read_bytes())
    require(inventory["provenance"]["approval_sha256"] == sha256(APPROVAL.read_bytes()).hexdigest()
            and inventory["provenance"]["specification_sha256"] == approval["specification"]["sha256"], "Inventory approval drift")
    expected = derive_witnesses(inventory["basis"]["reviewed_rows"], {b["entity_id"] for b in inventory["basis"]["bodies"]}, inventory["basis"]["record_evidence"])
    require(expected == inventory["witnesses"], "Inventory witness/evidence drift")
    query = normalize_query(query, {b["entity_id"] for b in inventory["basis"]["bodies"]})
    names = defaultdict(str)
    for row in inventory["basis"]["reviewed_rows"]:
        names[row["canonical"]["person_id"]] += " " + row["name"] + " " + row["source"]["cells"][1]
    groups, counts = query_groups(inventory["witnesses"], query, names)
    result = {k: deepcopy(v) for k, v in inventory.items() if k != "witnesses"}
    result.update(kind="appointments_declared_overlap_response", query=query, groups=groups, result_counts=counts)
    validate_contract(result)
    return result
