#!/usr/bin/env python3
"""Read-only validation of bounded claim-time and continuity sidecars.

There is deliberately no clock-driven transition, rewrite or apply operation.
check_files=False is for isolated semantic mutation tests, not release validation.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
DATA_NAMES = ("retrieval-clarifications.json", "temporal-claims.json", "continuity-proposals.json")
SCHEMA_NAMES = ("temporal-schema.json", "continuity-schema.json")
EXPECTED_ATTEMPTS = {
    11: "b16-committee-attempt-house-alias",
    12: "b16-committee-attempt-senate-membership",
    13: "b16-committee-attempt-jcpaa-home",
    14: "b16-committee-attempt-house-home",
    15: "b16-committee-attempt-house-membership",
    16: "b16-committee-attempt-jcpaa-membership",
    17: "b16-committee-attempt-senate-alias",
    19: "b16-identity-aph-infosheet-attempt",
    20: "b16-identity-aph-practice-attempt",
}
PARENT_TEMPORAL = "../population-batch-16.2026-10-07/source-temporality.json"
PARENT_HASH = "ffc319450ed1296b18692b0ef2648b7d1d7a7c00f75bcfbb17fcb606bc1ca42d"
CATALOG_PATH = "../population-batch-16.2026-10-07/catalog.json"
CATALOG_HASH = "5a4b9e996cff9f5833af049c5c96df26604d870b4c4add55b46ec41fb3bd37cd"
FIELD_MEANINGS = {
    "page_updated_on": ("page_update", "source_description", "source_metadata"),
    "linked_data_as_at": ("document_as_at", "source_description", "source_metadata"),
    "planned_determination_on": ("determination", "formal_determination", "schedule"),
    "electoral_use_event": ("effective_from", "ordinary_federal_election_use", "effective_rule"),
    "electoral_use_on": ("effective_from", "ordinary_federal_election_use", "effective_rule"),
    "electoral_use_until": ("effective_to", "ordinary_federal_election_use", "effective_rule"),
    "enrolment_effective_from": ("effective_from", "enrolment", "effective_rule"),
    "enrolment_effective_to": ("effective_to", "enrolment", "effective_rule"),
    "determination_completed_on": ("determination", "formal_determination", None),
}
SCHEMA_SEALS = {"temporal-schema.json":"f707f63b12b4a08ccc0f4549c077fcc51a38ee94dcdf52681c38090bb520db8f","continuity-schema.json":"8c854e5ac3fd12d005d5bef3413c2c356e6efb4375d6cd7327ff4113d87a2365"}
PILOT_BINDINGS = json.loads(r'''{
  "itp-001": {
    "subject_id": "its-cert-statistics-page",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/5"
    },
    "subject_layer": "source_edition",
    "claim_scope": "The certified-list statistics page displays this update date; neither publication nor membership commencement is inferred.",
    "applicability_scope": {
      "jurisdiction_scope": null,
      "chamber_scope": null
    },
    "purpose": "source_description",
    "temporal_kind": "page_update",
    "claim_basis": "source_metadata",
    "value_state": "known",
    "precision": "day"
  },
  "itp-002": {
    "subject_id": "its-linked-geography-description",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/6"
    },
    "subject_layer": "source_edition",
    "claim_scope": "The index describes linked data as at this date. The linked dataset itself was not read; this is not a determination, membership-validity or currentness claim.",
    "applicability_scope": {
      "jurisdiction_scope": null,
      "chamber_scope": null
    },
    "purpose": "source_description",
    "temporal_kind": "document_as_at",
    "claim_basis": "source_metadata",
    "value_state": "known",
    "precision": "day"
  },
  "itp-003": {
    "subject_id": "its-act-announcement-page",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/3"
    },
    "subject_layer": "source_edition",
    "claim_scope": "The ACT announcement displays this page-update date; it is not the determination or election-use date.",
    "applicability_scope": {
      "jurisdiction_scope": null,
      "chamber_scope": null
    },
    "purpose": "source_description",
    "temporal_kind": "page_update",
    "claim_basis": "source_metadata",
    "value_state": "known",
    "precision": "day"
  },
  "itp-004": {
    "subject_id": "its-act-determination-event",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/3"
    },
    "subject_layer": "geographic_context",
    "claim_scope": "The inspected announcement schedules formal determination on this date. It does not establish completion or an operative boundary edition.",
    "applicability_scope": {
      "jurisdiction_scope": "ACT announced redistribution only",
      "chamber_scope": "House of Representatives"
    },
    "purpose": "formal_determination",
    "temporal_kind": "determination",
    "claim_basis": "schedule",
    "value_state": "known",
    "precision": "day"
  },
  "itp-005": {
    "subject_id": "its-act-announced-electoral-use",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/3"
    },
    "subject_layer": "rule",
    "claim_scope": "The announced changes are described for the next federal election. No calendar date, by-election applicability or role validity is inferred.",
    "applicability_scope": {
      "jurisdiction_scope": "ACT announced redistribution only",
      "chamber_scope": "House of Representatives"
    },
    "purpose": "ordinary_federal_election_use",
    "temporal_kind": "effective_from",
    "claim_basis": "effective_rule",
    "value_state": "known",
    "precision": "event_only"
  },
  "itp-006": {
    "subject_id": "its-act-determination-event",
    "subject_ref": {
      "file": "../identity-review.2026-10-07/research-electoral.json",
      "sha256": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
      "pointer": "/source_time_observations/3"
    },
    "subject_layer": "geographic_context",
    "claim_scope": "Completion was not established by the inspected announcement. A null assessment is not evidence of non-occurrence or an instruction to complete the event when its scheduled date passes.",
    "applicability_scope": {
      "jurisdiction_scope": "ACT announced redistribution only",
      "chamber_scope": "House of Representatives"
    },
    "purpose": "formal_determination",
    "temporal_kind": "determination",
    "claim_basis": "assessment",
    "value_state": "not_assessed",
    "precision": "unknown"
  }
}''')



def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_documents(path=HERE):
    path = Path(path)
    return {name: json.loads((path / name).read_text()) for name in DATA_NAMES + SCHEMA_NAMES}


def pointer_get(value, pointer):
    require(pointer.startswith("/"), "A non-root JSON pointer is required")
    for piece in pointer[1:].split("/"):
        piece = piece.replace("~1", "/").replace("~0", "~")
        value = value[int(piece)] if isinstance(value, list) else value[piece]
    return value


def resolve(reference, base, cache):
    file = (Path(base) / reference["file"]).resolve()
    allowed = HERE.parent.resolve()
    require(file.is_relative_to(allowed), "Evidence must remain within the position-spine area")
    if file not in cache:
        raw = file.read_bytes()
        cache[file] = (hashlib.sha256(raw).hexdigest(), json.loads(raw))
    digest, document = cache[file]
    require(digest == reference["sha256"], f"Evidence hash mismatch: {file.name}")
    return pointer_get(document, reference["pointer"])


def unique_ids(rows, description):
    ids = [row["id"] for row in rows]
    require(len(ids) == len(set(ids)), f"Duplicate {description} IDs")


def require_date_wording(value, wording):
    require(isinstance(wording, str) and bool(wording.strip()), "Known day lacks preserved wording")
    candidates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", wording)
    for match in re.findall(r"\b\d{1,2} [A-Za-z]+ \d{4}\b", wording):
        try:
            candidates.append(datetime.strptime(match, "%d %B %Y").date().isoformat())
        except ValueError:
            pass
    require(value in candidates, "Day precision does not match preserved date wording")


def validate_clarifications(data, base, cache, check_files):
    rows = data["clarifications"]
    unique_ids(rows, "clarification")
    require(len(rows) == 9, "Exactly nine frozen unavailable rows must be clarified")
    found = {}
    for row in rows:
        ref = row["legacy_temporal_ref"]
        require(ref["file"] == PARENT_TEMPORAL and ref["sha256"] == PARENT_HASH,
                "Clarification must preserve the exact frozen temporal file reference")
        match = re.fullmatch(r"/rows/(\d+)", ref["pointer"])
        require(match is not None, "Clarification row pointer is malformed")
        index = int(match.group(1))
        require(index not in found, "Duplicate frozen-row clarification")
        found[index] = row["source_id"]
        source_ref = row["legacy_source_ref"]
        require(source_ref["file"] == CATALOG_PATH and source_ref["sha256"] == CATALOG_HASH,
                "Clarification must preserve the frozen source-catalogue hash")
        dates = [row[k] for k in ("original_observed_on", "original_accessed_on", "attempted_on")]
        require(dates == ["2026-10-07"] * 3, "Do not rewrite the legacy attempt date")
        if check_files:
            old, source = resolve(ref, base, cache), resolve(source_ref, base, cache)
            require(old["source_id"] == source["id"] == row["source_id"], "Source/temporal row mismatch")
            require(old["observed_on"] == row["original_observed_on"], "Original observation date altered")
            require(source["accessed_on"] == row["original_accessed_on"], "Original access date altered")
            require(source["access_state"] == "unavailable", "Clarified source was not unavailable")
            require(not old["adopted_as_position_validity"], "Original row unexpectedly adopted as validity")
    require(found == EXPECTED_ATTEMPTS, "Clarification set must match the exact nine affected source IDs")


def validate_temporal(data, base, cache, check_files):
    observations, claims = data["observations"], data["claims"]
    unique_ids(observations, "observation")
    unique_ids(claims, "temporal claim")
    obs = {r["id"]: r for r in observations}
    by_id = {r["id"]: r for r in claims}
    if check_files:
        require(set(by_id) == set(PILOT_BINDINGS), "The bounded release must retain all six recorded pilot claims")
        require(set(obs) == {"ito-001", "ito-002", "ito-003"}, "The bounded release must retain its three read observations")
    for row in observations:
        if row["observation_kind"] == "access_attempt":
            require(row["access_state"] == "unavailable" and row["read_on"] is None,
                    "Unavailable access attempts cannot have substantive read dates")
        else:
            require(row["access_state"] == "html_read" and row["read_on"] is not None,
                    "Substantive observations need read evidence and a read date")
            require(row["attempted_on"] <= row["read_on"] <= row["recorded_on"], "Observation date order invalid")
        require(row["attempted_on"] <= row["recorded_on"], "Attempt cannot follow recording")
        if check_files:
            source = resolve(row["source_record_ref"], base, cache)
            require(source["id"] == row["source_id"] and source["access_state"] == row["access_state"],
                    "Observation does not match its frozen source")
            require(source["accessed_on"] == row["attempted_on"], "Reused observation date differs from source")
            if row["read_on"] is not None:
                require(source["accessed_on"] == row["read_on"], "Read date differs from frozen source observation")
    for row in claims:
        if row["id"] in PILOT_BINDINGS:
            for key, expected in PILOT_BINDINGS[row["id"]].items():
                require(row[key] == expected, f"Pilot claim {key} changed without a reviewed adapter")
        elif check_files:
            raise ValueError("New release claims require an explicit reviewed subject/scope adapter")
        require(row["observation_id"] in obs, "Missing observation")
        observation = obs[row["observation_id"]]
        require(observation["observation_kind"] == "substantive_read", "Failed retrieval cannot support source facts")
        require(observation["read_on"] <= row["recorded_on"], "Claim predates its reading")
        ev = row["evidence"]
        require(ev["source_id"] == observation["source_id"], "Evidence source mismatch")
        require(ev["source_record_ref"] == observation["source_record_ref"], "Evidence source reference mismatch")
        require(len(ev["claim_locator"].strip()) >= 15, "Claim-specific locator is required")
        require(ev["claim_locator"] != "/" and not ev["claim_locator"].startswith("https://"),
                "A home-page URL is not a claim-specific locator")
        field = ev["fact_ref"]["pointer"].rsplit("/", 1)[-1]
        require(field in FIELD_MEANINGS, "Temporal field meaning requires an explicitly reviewed adapter")
        kind, purpose, basis = FIELD_MEANINGS[field]
        if basis is None:
            basis = "assessment" if row["value"] is None else "occurrence"
        require((row["temporal_kind"], row["purpose"], row["claim_basis"]) == (kind, purpose, basis),
                "Source date meaning or purpose was substituted")
        if row["value_state"] == "known":
            require(row["value"] is not None and row["value_reason"] is None, "Known value must be explicit")
            require(row["precision"] in ("day", "event_only"), "Known value precision unsupported")
            if row["precision"] == "day":
                date.fromisoformat(row["value"])
                require_date_wording(row["value"], ev["raw_wording"])
            else:
                require(not re.search(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2} [A-Za-z]+ \d{4}\b", row["value"]),
                        "Event-only text must not smuggle in an exact calendar date")
                require(row["value"] == ev["raw_wording"], "Event wording must be preserved exactly")
        else:
            require(row["value"] is None and row["precision"] == "unknown", "Unknown value must remain null")
            require(isinstance(row["value_reason"], str) and bool(row["value_reason"].strip()), "Unknown value needs a reason")
            require(ev["raw_wording"] is None and ev["wording_basis"] == "not_applicable", "Do not fabricate unknown source wording")
        if row["value_state"] == "known":
            require(ev["wording_basis"] != "not_applicable", "A known value needs an explicit wording provenance")
        expected_status = {"source_metadata": None, "effective_rule": None, "schedule": "planned",
                           "occurrence": "reported_completed", "assessment": "not_assessed"}[basis]
        require(row["event_status"] == expected_status, "Event status is not implied by approval or date passage")
        if basis == "occurrence":
            require(row["precision"] == "day" and row["value_state"] == "known", "Completion needs a known occurrence date")
            require(row["value"] <= observation["read_on"], "Completed event is later than its evidence reading")
        if check_files:
            subject = resolve(row["subject_ref"], base, cache)
            require(isinstance(subject, dict) and subject.get("source_id") == ev["source_id"], "Claim subject/evidence mismatch")
            require(ev["fact_ref"]["file"] == row["subject_ref"]["file"] and
                    ev["fact_ref"]["sha256"] == row["subject_ref"]["sha256"] and
                    ev["fact_ref"]["pointer"].rsplit("/", 1)[0] == row["subject_ref"]["pointer"],
                    "Fact must describe the identified claim subject")
            require(resolve(ev["fact_ref"], base, cache) == row["value"], "Claim value differs from frozen fact")
            source = resolve(ev["source_record_ref"], base, cache)
            if ev["wording_basis"] == "recorded_source_locator_excerpt":
                require(ev["raw_wording"] in source["locator"], "Date wording is not in the recorded source locator")
            elif ev["wording_basis"] == "recorded_observation_value":
                require(ev["raw_wording"] == row["value"], "Observation wording altered")
    groups = data["conflict_groups"]
    unique_ids(groups, "conflict")
    conflict_pairs = set()
    for group in groups:
        require(all(i in by_id for i in group["claim_ids"]), "Conflict references a missing claim")
        members = [by_id[i] for i in group["claim_ids"]]
        scopes = {(r["subject_id"], r["temporal_kind"], r["purpose"], r["claim_basis"]) for r in members}
        require(len(scopes) == 1, "Conflict group mixes unrelated claim scopes")
        require(len({r["value"] for r in members if r["value_state"] == "known"}) > 1, "Conflict needs competing known values")
        for a in group["claim_ids"]:
            for b in group["claim_ids"]:
                conflict_pairs.add(frozenset((a, b)))
    scoped = defaultdict(list)
    for claim in claims:
        scoped[(claim["subject_id"], claim["temporal_kind"], claim["purpose"], claim["claim_basis"])].append(claim)
    for members in scoped.values():
        for a in members:
            for b in members:
                if a["value_state"] == b["value_state"] == "known" and a["value"] != b["value"]:
                    require(frozenset((a["id"], b["id"])) in conflict_pairs, "Conflicting facts require an unresolved conflict group")
    for start in claims:
        for end in claims:
            comparable = (start["temporal_kind"] == "effective_from" and end["temporal_kind"] == "effective_to" and
                          start["subject_id"] == end["subject_id"] and start["purpose"] == end["purpose"] and
                          start["claim_basis"] == end["claim_basis"] and start["precision"] == end["precision"] == "day" and
                          start["value_state"] == end["value_state"] == "known")
            if comparable:
                require(start["value"] <= end["value"], "Comparable purpose-scoped end precedes start")
    return by_id


def validate_continuity(data, claims, base, cache, check_files):
    unique_ids(data["proposals"], "continuity proposal")
    unique_ids(data["concurrent_capacity_hypotheses"], "capacity hypothesis")
    for row in data["proposals"]:
        before, after = row["before"], row["after"]
        require(bool(before) or row["change_kind"] == "creation", "Only creation may omit before records")
        require(bool(after) or row["change_kind"] == "abolition", "Only abolition may omit after records")
        require(bool(before or after), "Proposal cannot have no records")
        refs = []
        for endpoint in before + after:
            require(endpoint["layer"] == row["target_layer"], "Continuity target layer mismatch")
            refs.append(json.dumps(endpoint["record_ref"], sort_keys=True))
            if check_files:
                record = resolve(endpoint["record_ref"], base, cache)
                require(isinstance(record, dict) and record.get("id") == endpoint["local_record_id"], "Endpoint record ID mismatch")
                resolve(endpoint["source_edition_ref"], base, cache)
        require(len(refs) == len(set(refs)), "Before/after evidence cannot be the identical record reference")
        if row["target_layer"] == "boundary_edition":
            ids = [v["local_record_id"] for v in before + after]
            require(len(ids) == len(set(ids)), "Boundary editions must retain distinct IDs")
        alternatives = [a["outcome"] for a in row["alternatives"]]
        require(len(set(alternatives)) == len(alternatives), "Duplicate alternative outcomes")
        require(any(x != row["recommended_identity_outcome"] for x in alternatives), "Consider at least one alternative outcome")
        if row["legacy_input"]:
            require(row["legacy_input"]["proposed_relation"] != "concurrent_capacity", "Concurrent capacity is not succession or identity")
            if check_files:
                legacy = resolve(row["legacy_input"]["source_ref"], base, cache)
                if isinstance(legacy, dict):
                    legacy = legacy.get("proposed_relation")
                require(legacy == row["legacy_input"]["proposed_relation"], "Legacy relation must be preserved verbatim")
        effective = row["effective_claim_ids"]
        require(len(effective) == len(set(effective)), "Duplicate effective claim links")
        if effective:
            require(row["effective_time_unknown_reason"] is None, "Known effective claims cannot be labelled wholly unknown")
            for id_ in effective:
                require(id_ in claims and claims[id_]["temporal_kind"] in ("effective_from", "effective_to"), "Purpose-specific effective claim missing")
                validate_proposal_claim_scope(row, claims[id_])
        else:
            require(bool(row["effective_time_unknown_reason"]), "Missing effective evidence needs an explicit unknown reason")
        if row["event_stage"] in ("determined", "operative"):
            stage_id = row["event_stage_claim_id"]
            require(stage_id in claims and claims[stage_id]["claim_basis"] == "occurrence" and
                    claims[stage_id]["event_status"] == "reported_completed", "Completed stage requires occurrence evidence")
            validate_proposal_claim_scope(row, claims[stage_id])
            require(claims[stage_id]["evidence"]["fact_ref"] in row["event_stage_evidence"],
                    "Stage evidence must include the occurrence fact, not any source")
        elif row["event_stage_claim_id"] is not None:
            require(row["event_stage_claim_id"] in claims, "Missing event-stage claim")
            validate_proposal_claim_scope(row, claims[row["event_stage_claim_id"]])
        if check_files:
            for reference in row["event_stage_evidence"]:
                resolve(reference, base, cache)
    for row in data["concurrent_capacity_hypotheses"]:
        if check_files:
            for reference in row["record_refs"]:
                resolve(reference, base, cache)
            legacy = resolve(row["source_ref"], base, cache)
            if isinstance(legacy, dict):
                legacy = legacy.get("proposed_relation")
            require(legacy == "concurrent_capacity", "Capacity legacy evidence mismatch")


def validate_proposal_claim_scope(proposal, claim):
    scope = claim["applicability_scope"]
    require(scope["jurisdiction_scope"] == proposal["jurisdiction_scope"] and
            scope["chamber_scope"] == proposal["chamber_scope"], "Proposal/temporal jurisdiction or chamber mismatch")
    targets = proposal["after"] or proposal["before"]
    require(claim["subject_ref"] in [p["source_edition_ref"] for p in targets],
            "Temporal claim does not address a proposed target source edition")


def validate_package(path=HERE, documents=None, check_files=True):
    path = Path(path)
    docs = load_documents(path) if documents is None else documents
    for name in SCHEMA_NAMES:
        digest = hashlib.sha256(json.dumps(docs[name], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        require(digest == SCHEMA_SEALS[name], "Loaded schema differs from the sealed implementation contract")
        Draft202012Validator.check_schema(docs[name])
    temporal_schema = docs["temporal-schema.json"]
    clarification_schema = {**temporal_schema["$defs"]["clarification_document"], "$defs": temporal_schema["$defs"]}
    for name, schema in ((DATA_NAMES[0], clarification_schema), (DATA_NAMES[1], temporal_schema),
                         (DATA_NAMES[2], docs["continuity-schema.json"])):
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(docs[name])
    cache = {}
    validate_clarifications(docs[DATA_NAMES[0]], path, cache, check_files)
    claims = validate_temporal(docs[DATA_NAMES[1]], path, cache, check_files)
    validate_continuity(docs[DATA_NAMES[2]], claims, path, cache, check_files)
    return {"status": "passed", "evidence_files_checked": len(cache), "retrieval_clarifications": len(docs[DATA_NAMES[0]]["clarifications"]),
            "substantive_observations": len(docs[DATA_NAMES[1]]["observations"]), "temporal_claims": len(claims),
            "continuity_proposals": len(docs[DATA_NAMES[2]]["proposals"]),
            "concurrent_capacity_hypotheses": len(docs[DATA_NAMES[2]]["concurrent_capacity_hypotheses"]),
            "individual_identity_decisions": 0, "canonical_writes": 0, "position_validity_changes": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, default=HERE)
    args = parser.parse_args()
    print(json.dumps(validate_package(args.path), indent=2))
