#!/usr/bin/env python3
"""Validate the historical House sidecar, not a current seat register.

No network or writes. Read the supplied packet rather than substituting a known
good copy. Evidence bindings and semantic checks complement the strict schema.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
COUNTS = {"NSW": 46, "VIC": 38, "QLD": 30, "WA": 16,
          "SA": 10, "TAS": 5, "ACT": 3, "NT": 2}
SCHEMA_SHA256 = "af314c4c43645fae311c0058d5b1462639f4ef3aecca274c4eb8a07d9d6fd73d"
SCHEMA_DIGEST = "63979a0e1be8bee1568cb12b0ec42482aeca4776d2b519b2408a772f75004370"
RESEARCH_DIGEST = "8d986a9cbccf9c0a73ef2e0f901d5932fbf1f16823937fc3f5de030ddbbbd89d"
PRIMARY_DIGEST = "c6ba230fc9fc6dd34026b656328aa641c3f6e0d570c48833e20b5b5368a5b003"
CROSS_DIGEST = "7edac9242f1888f1dca1f2d47437cf02e4a0bcb84ec0bfb3f85668582b363f6d"
ASSIGNMENT_DIGEST = "692ccfad11660e98e0edee2e4d93edf38c88cf7ec62321fedfde89f7c9b01c91"
PARENT_SHA256 = "5a4b9e996cff9f5833af049c5c96df26604d870b4c4add55b46ec41fb3bd37cd"
REVIEW_SHA256 = "ac118f0dbe61107c9bc5b78cc154a8675f1a034beeb3c9d3bf3e328c14270949"
PROTOCOL_SHA256 = "f58adca728d2372bd38af35d0ec5781b04e810166197a1bc47d00ae22fb3a9d2"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
        separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text())


def unique_index(rows, key, label):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows), f"Duplicate {label}")
    return result


def validate(document=None, research=None, schema=None, *, check_files=True,
             directory=HERE):
    directory = Path(directory)
    document = read(directory / "house-contexts.json") if document is None else document
    research = read(directory / "house-research.json") if research is None else research
    schema_path = directory / "house-context-schema.json"
    schema = read(schema_path) if schema is None else schema
    # Bind the actual contract argument as well as the file receipt. A caller
    # must not relax scope/authority gates by supplying a different schema.
    require(digest(schema) == SCHEMA_DIGEST, "Changed loaded strict schema contract")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(document)
    research_schema = dict(schema, **{"$ref": "#/$defs/research"})
    Draft202012Validator(research_schema).validate(research)

    # Bind the loaded research object, not the original on-disk packet. Both
    # source tables were separately read; coordinated invented labels must fail.
    require(digest(research) == RESEARCH_DIGEST, "Changed source research receipt")
    primary = research["extraction"]["primary_rows"]
    cross = research["extraction"]["cross_check_rows"]
    require(digest(primary) == PRIMARY_DIGEST, "Changed primary source extraction")
    require(digest(cross) == CROSS_DIGEST, "Changed cross-check extraction")
    require([r["row"] for r in primary] == list(range(1, 151)), "Primary source row sequence")
    require([r["row"] for r in cross] == list(range(1, 151)), "Cross-check source row sequence")
    p_index = unique_index(primary, "row", "primary source row")
    c_index = unique_index(cross, "row", "cross-check source row")
    pairs = lambda rows: [(r["reporting_group"], r["division_label"].casefold()) for r in rows]
    require(len(set(pairs(primary))) == 150, "Duplicate primary pair")
    require(len(set(pairs(cross))) == 150, "Duplicate cross-check pair")
    require(set(pairs(primary)) == set(pairs(cross)), "Source label-pair mismatch")
    for rows in (primary, cross):
        require(dict(Counter(r["reporting_group"] for r in rows)) == COUNTS,
                "Source reporting-group counts mismatch")

    contexts = document["contexts"]
    members = document["membership_descriptions"]
    reconciliation = document["reconciliation"]
    context_index = unique_index(contexts, "id", "geography context ID")
    member_index = unique_index(members, "id", "membership description ID")
    unique_index(reconciliation, "primary_row", "reconciled primary row")
    unique_index(reconciliation, "cross_check_row", "reconciled cross-check row")
    require(set(context_index).isdisjoint(member_index), "Geography and membership IDs overlap")
    require({x["geography_context_id"] for x in members} == set(context_index),
            "Missing or repeated membership-geography links")
    require({x["context_id"] for x in reconciliation} == set(context_index),
            "Missing or repeated context dispositions")
    require({x["membership_description_id"] for x in reconciliation} == set(member_index),
            "Missing or repeated membership dispositions")
    universe_id = document["source_universe"]["id"]
    election_id = document["election_context"]["id"]
    derivation_id = document["derivation_rule"]["id"]
    decomposition = document["decomposition_mapping"]
    require(set(decomposition["component_ids"]) == set(member_index), "Incomplete decomposition")
    require(len(decomposition["component_ids"]) == len(set(decomposition["component_ids"])),
            "Duplicate decomposition component")
    assignments = []
    for rec in reconciliation:
        p, c = p_index[rec["primary_row"]], c_index[rec["cross_check_row"]]
        require(p["reporting_group"] == c["reporting_group"] == rec["reporting_group"],
                "Cross-source reporting group mismatch")
        require(p["division_label"].casefold() == c["division_label"].casefold(),
                "Cross-source label mismatch")
        require(rec["primary_exact_label"] == p["division_label"], "Lost exact primary label")
        require(rec["cross_check_exact_label"] == c["division_label"], "Lost exact cross-check label")
        geo, member = context_index[rec["context_id"]], member_index[rec["membership_description_id"]]
        require(geo["source_universe_id"] == universe_id, "Wrong source universe")
        require(geo["exact_division_label"] == p["division_label"], "Geography label not source exact")
        require(geo["source_reporting_group"] == p["reporting_group"], "Geography reporting group mismatch")
        require(geo["source_evidence"]["source_row"] == p["row"], "Geography evidence row mismatch")
        require(geo["source_evidence"]["locator"] == p["locator"], "Geography locator mismatch")
        require(not geo["external_identifiers"], "No external identifier evidenced in this pilot")
        require(member["geography_context_id"] == geo["id"], "Membership points to wrong geography")
        require(member["description"] == "Member for " + p["division_label"],
                "Generated title differs from reviewed derivation")
        require(member["election_scope_ref"] == election_id, "Wrong election context")
        require(member["derivation_ref"] == derivation_id, "Wrong derivation reference")
        require(member["decomposition_mapping_ref"] == decomposition["id"], "Wrong decomposition reference")
        assignments.append([geo["id"], geo["exact_division_label"],
                            geo["source_reporting_group"], member["id"]])
    require(digest(assignments) == ASSIGNMENT_DIGEST,
            "Immutable local ID assignments changed; do not recycle or regenerate IDs")

    if check_files:
        require(hashlib.sha256(schema_path.read_bytes()).hexdigest() == SCHEMA_SHA256,
                "Changed strict schema; a new contract version is required")
        protected = [(AREA / "population-batch-16.2026-10-07/catalog.json", PARENT_SHA256),
                     (AREA / "identity-review.2026-10-07/decisions.json", REVIEW_SHA256),
                     (AREA / "coverage-foundations.2026-10-07/protocol.json", PROTOCOL_SHA256)]
        for path, expected in protected:
            require(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
                    f"Preservation failure: {path}")
        parent = read(protected[0][0])
        aggregate = next(x for x in parent["positions"] if x["id"] == "gpo-0005")
        require(aggregate["record_kind"] == "position_pool" and aggregate["body_id"] == "gpb-0004"
                and aggregate["capacity"] is None, "Wrong inherited House aggregate")
        body = next(x for x in parent["bodies"] if x["id"] == "gpb-0004")
        require(body["context_kind"] == "institutional_context", "House is not geography")
        approval = read(AREA / "identity-implementation.2026-10-07/approval.json")
        decision = approval["decisions"][2]
        require(decision["proposal_id"] == "b16-ip-03" and decision["decision"] == "approved",
                "Missing user model approval; this is not individual row approval")

    return {"status": "passed", "historical_division_contexts": len(contexts),
            "derived_membership_descriptions": len(members), "matched_source_pairs": 150,
            "source_observations": 3, "catalogue_positions_added": 0,
            "individual_identity_decisions": 0, "counts_by_reporting_group": COUNTS,
            "preservation_and_approval_checked": check_files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=HERE)
    args = parser.parse_args()
    try:
        result = validate(directory=args.directory)
    except (ValueError, KeyError, OSError, StopIteration, ValidationError) as error:
        print(f"House validation failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
