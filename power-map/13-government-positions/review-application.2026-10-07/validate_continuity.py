#!/usr/bin/env python3
"""P9 purpose-sensitive continuity contract; read-only, no apply operation.

The recorded release is empty. validate_semantics exercises bounded candidate
cases without admitting them. check_files=False is for synthetic tests only.
The inherited implementation is imported only after its bytes are verified.
"""
from __future__ import annotations

import argparse
import copy
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
from types import FunctionType

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "identity-implementation.2026-10-07"
SCHEMA_NAME = "continuity-schema.v0.2.0.json"
DATA_NAME = "continuity-proposals.v0.2.0.json"
SEALED_SCHEMA = "d6856efbeddcff7b81629b5e4fb065755b2b5d062338bb3cbde843ee37434958"
SEALED_DATA = "aa53817ca9b730a6ad1e0a2dc196c4b1faee7713933ff43d0804e496e68e62bd"
INHERITED_HASHES = {
    "validate_models.py": "963fea1653c190203c860770a83145b7b2dba76cbea9cf045dba3a06990587a9",
    "temporal-schema.json": "1780c78c11f03ef0e05ac9961e5f0229585c789dd819f83642305a9255976823",
    "temporal-claims.json": "5f37470e81c7c6cca17403c5d1d98c4e39a553555b2644482e1789b9560e6801",
    "continuity-schema.json": "ffda3924d6dfaed1cacd6961e21ddf76b88292e0d15b8e8a38493d8cf66c3b1c",
    "continuity-proposals.json": "097db8e91436652f8fbe211972f99439c47a571f8b0b7370cf9b1ad540dd68a4",
    "retrieval-clarifications.json": "6c77d89eec7d26a6ea305c547b379ba6446964fe2e58b4e58c5d966f6cf0cb3b",
}
NEW_FIELDS = ("operative_purpose", "operative_as_of", "operative_support")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(document):
    return hashlib.sha256(json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def inherited():
    for name, expected in INHERITED_HASHES.items():
        require(hashlib.sha256((PARENT / name).read_bytes()).hexdigest() == expected,
                f"Frozen inherited input changed: {name}")
    spec = importlib.util.spec_from_file_location("sealed_p9_inherited", PARENT / "validate_models.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_documents(path=HERE):
    return {name: json.loads((Path(path) / name).read_text()) for name in (SCHEMA_NAME, DATA_NAME)}


def legacy_projection(data):
    """Only remove the three additive fields; retain every old constraint."""
    projected = copy.deepcopy(data)
    projected["schema_version"] = "0.1.0"
    projected["status"] = "local_sidecar_pilot_unreviewed"
    for row in projected["proposals"]:
        for key in NEW_FIELDS:
            row.pop(key)
    return projected


def validate_schema(schema, data):
    require(digest(schema) == SEALED_SCHEMA, "Loaded v0.2 schema differs from its sealed contract")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)


def validate_candidate_temporal(module, temporal, base, cache, check_files):
    """Keep the v0.1 temporal shape and safeguards with two explicit meanings.

    This private function-global copy cannot mutate or weaken the old module.
    Full release validation still runs the old bounded-pilot validator unchanged.
    """
    schema = json.loads((PARENT / "temporal-schema.json").read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(temporal)
    meanings = dict(module.FIELD_MEANINGS)
    meanings["enrolment_effective_event"] = ("effective_from", "enrolment", "effective_rule")
    meanings["ordinary_federal_election_completed_on"] = ("effective_from", "ordinary_federal_election_use", "occurrence")
    namespace = dict(module.validate_temporal.__globals__, FIELD_MEANINGS=meanings)
    bounded = FunctionType(module.validate_temporal.__code__, namespace, "validate_candidate_temporal")
    claims = bounded(temporal, base, cache, False)
    if check_files:
        for observation in temporal["observations"]:
            source = module.resolve(observation["source_record_ref"], base, cache)
            require(source["id"] == observation["source_id"] and source["access_state"] == observation["access_state"], "Candidate observation source mismatch")
            require(source["accessed_on"] == observation["attempted_on"], "Candidate attempt date mismatch")
            if observation["read_on"] is not None:
                require(source["accessed_on"] == observation["read_on"], "Candidate read date mismatch")
        for claim in claims.values():
            ev = claim["evidence"]
            subject = module.resolve(claim["subject_ref"], base, cache)
            require(isinstance(subject, dict) and subject.get("source_id") == ev["source_id"], "Candidate subject/source mismatch")
            fact_ref, subject_ref = ev["fact_ref"], claim["subject_ref"]
            require(fact_ref["file"] == subject_ref["file"] and fact_ref["sha256"] == subject_ref["sha256"] and
                    fact_ref["pointer"].rsplit("/", 1)[0] == subject_ref["pointer"], "Candidate fact does not describe the target edition")
            require(module.resolve(fact_ref, base, cache) == claim["value"], "Candidate value differs from frozen fact")
            source = module.resolve(ev["source_record_ref"], base, cache)
            if ev["wording_basis"] == "recorded_source_locator_excerpt":
                require(ev["raw_wording"] in source["locator"], "Candidate wording not in frozen source locator")
            elif ev["wording_basis"] == "recorded_observation_value":
                require(ev["raw_wording"] == claim["value"], "Candidate observation wording changed")
    return claims


def validate_semantics(data, temporal, check_files=False, base=HERE, schema=None):
    """Validate candidates, never record/admit/approve them.

    check_files=True resolves all source/edition/fact hashes; False is explicitly
    an isolated synthetic-test mode and must not be reported as release success.
    """
    module = inherited()
    schema = schema if schema is not None else load_documents()[SCHEMA_NAME]
    validate_schema(schema, data)
    projected = legacy_projection(data)
    old_schema = json.loads((PARENT / "continuity-schema.json").read_text())
    Draft202012Validator(old_schema, format_checker=FormatChecker()).validate(projected)
    cache = {}
    claims = validate_candidate_temporal(module, temporal, base, cache, check_files)
    module.validate_continuity(projected, claims, base, cache, check_files)
    observations = {o["id"]: o for o in temporal["observations"]}
    conflicts = {i for group in temporal["conflict_groups"] for i in group["claim_ids"]}
    for row in data["proposals"]:
        stage_id = row["event_stage_claim_id"]
        if row["event_stage"] == "determined":
            stage = claims[stage_id]
            require((stage["purpose"], stage["temporal_kind"]) == ("formal_determination", "determination"),
                    "Determined stage needs formal-determination occurrence, not another completed event")
            require(stage_id not in conflicts, "Conflicted occurrence cannot establish determination")
            require(stage["value"] <= data["recorded_on"] and observations[stage["observation_id"]]["read_on"] <= data["recorded_on"],
                    "Determined stage cannot postdate its recorded assessment")
        if row["event_stage"] != "operative":
            require(all(row[field] is None for field in NEW_FIELDS), "Non-operative stage must not carry operative assertions")
            continue
        purpose, support, as_of = row["operative_purpose"], row["operative_support"], row["operative_as_of"]
        require(purpose in ("enrolment", "ordinary_federal_election_use") and support is not None and as_of is not None,
                "Operative stage needs explicit purpose, as-of date and rule/trigger support")
        date.fromisoformat(as_of)
        require(as_of <= data["recorded_on"], "Operative assessment cannot postdate recording")
        effect_id, occurrence_id = support["effective_rule_claim_id"], support["trigger_occurrence_claim_id"]
        require(effect_id in claims and occurrence_id in claims, "Missing operative rule or occurrence claim")
        require(effect_id in row["effective_claim_ids"], "Operative rule must be linked as effective evidence")
        require(stage_id == occurrence_id, "Stage occurrence must be the explicitly bound trigger")
        require(effect_id not in conflicts and occurrence_id not in conflicts, "Unresolved conflict cannot support an operative assertion")
        effect, occurrence = claims[effect_id], claims[occurrence_id]
        for claim in (effect, occurrence):
            module.validate_proposal_claim_scope(row, claim)
            require(observations[claim["observation_id"]]["read_on"] <= as_of, "Operative assessment predates its evidence reading")
        require(effect["subject_ref"] == occurrence["subject_ref"], "Rule and trigger must address the same target source edition")
        require(all(endpoint["source_edition_ref"] == effect["subject_ref"] for endpoint in (row["after"] or row["before"])),
                "Operative evidence must cover every target edition; separate differently scoped assertions")
        require(effect["purpose"] == purpose and effect["temporal_kind"] == "effective_from" and
                effect["claim_basis"] == "effective_rule" and effect["value_state"] == "known" and effect["event_status"] is None,
                "Operative assertion requires a known, purpose-matched effective-start rule")
        require(occurrence["claim_basis"] == "occurrence" and occurrence["event_status"] == "reported_completed" and
                occurrence["precision"] == "day" and occurrence["value_state"] == "known" and occurrence["value"] <= as_of,
                "Operative trigger requires completed, non-future occurrence evidence")
        expected_trigger = "formal_determination" if purpose == "enrolment" else "ordinary_federal_election"
        expected_semantics = ("formal_determination", "determination") if purpose == "enrolment" else (purpose, "effective_from")
        require(support["trigger_kind"] == expected_trigger and (occurrence["purpose"], occurrence["temporal_kind"]) == expected_semantics,
                "Trigger does not match operative purpose; determination alone cannot establish election use")
        if effect["precision"] == "day":
            require(effect["value"] <= as_of, "Future effective date cannot establish present operation")
        for id_ in row["effective_claim_ids"]:
            end = claims[id_]
            if end["purpose"] == purpose and end["temporal_kind"] == "effective_to" and end["value_state"] == "known":
                require(end["precision"] == "day" and as_of < end["value"], "Ended or unresolved-end applicability cannot be claimed operative")
        binding = support["rule_trigger_evidence"]
        require(binding["qualifying_trigger_event_id"] == support["trigger_event_id"] and binding["designated_rule_value"] == effect["value"],
                "Rule must explicitly designate this particular qualifying event, not merely the same event kind")
        observation = observations.get(binding["observation_id"])
        require(observation is not None and observation["observation_kind"] == "substantive_read", "Rule/trigger linkage needs substantive reading")
        require(binding["observation_id"] == effect["observation_id"] and binding["source_record_ref"] == effect["evidence"]["source_record_ref"],
                "Rule/trigger linkage must be supported by the effective-rule source observation")
        require(binding["claim_locator"].strip() and not binding["claim_locator"].startswith(("http://", "https://")), "Rule/trigger linkage needs a claim-specific locator")
        require(binding["raw_wording"].strip(), "Rule/trigger linkage needs preserved source wording")
        ref, subject_ref = binding["fact_ref"], effect["subject_ref"]
        require(ref["file"] == subject_ref["file"] and ref["sha256"] == subject_ref["sha256"] and
                ref["pointer"] == subject_ref["pointer"] + "/operative_rule_binding", "Rule binding must describe the matching target source edition")
        require(ref in row["event_stage_evidence"], "Stage evidence must include the purpose/trigger rule binding")
        event_ref = support["trigger_event_context_ref"]
        event_pointer_id = support["trigger_event_id"].replace("~", "~0").replace("/", "~1")
        require(event_ref["file"] == occurrence["subject_ref"]["file"] and event_ref["sha256"] == occurrence["subject_ref"]["sha256"] and
                event_ref["pointer"] == occurrence["subject_ref"]["pointer"] + "/operative_trigger_events/" + event_pointer_id,
                "Occurrence event context must identify the particular event under its target source edition")
        require(event_ref in row["event_stage_evidence"], "Stage evidence must include the particular occurrence event context")
        if check_files:
            expected = {"purpose": purpose, "trigger_kind": expected_trigger, "raw_wording": binding["raw_wording"],
                        "qualifying_trigger_event_id": support["trigger_event_id"], "designated_rule_value": effect["value"]}
            require(module.resolve(ref, base, cache) == expected, "Frozen rule binding does not match asserted purpose and trigger")
            expected_event = {"event_id": support["trigger_event_id"], "trigger_kind": expected_trigger,
                              "completed_on": occurrence["value"], "source_id": occurrence["evidence"]["source_id"]}
            require(module.resolve(event_ref, base, cache) == expected_event, "Frozen occurrence context does not match qualifying event identity and completion date")
    return {"status": "passed", "mode": "candidate_hashed_evidence" if check_files else "synthetic_semantics_only",
            "continuity_proposals": len(data["proposals"]), "evidence_files_checked": len(cache),
            "individual_identity_decisions": 0, "canonical_writes": 0}


def validate(path=HERE, documents=None, check_files=True):
    docs = load_documents(path) if documents is None else documents
    module = inherited()
    validate_schema(docs[SCHEMA_NAME], docs[DATA_NAME])
    if check_files:
        require(digest(docs[DATA_NAME]) == SEALED_DATA, "Loaded continuity release differs from the sealed empty queue")
        pilot = module.validate_package(PARENT, check_files=True)
    else:
        pilot = None
    temporal = json.loads((PARENT / "temporal-claims.json").read_text())
    result = validate_semantics(docs[DATA_NAME], temporal, check_files=check_files, base=path, schema=docs[SCHEMA_NAME])
    result.update(mode="recorded_release" if check_files else "synthetic_semantics_only", schema_version="0.2.0",
                  inherited_files_checked=len(INHERITED_HASHES), inherited_temporal_pilot=pilot,
                  actual_proposal_queue_empty=not docs[DATA_NAME]["proposals"], authority_changes=0)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, default=HERE)
    args = parser.parse_args()
    print(json.dumps(validate(args.path), indent=2))
