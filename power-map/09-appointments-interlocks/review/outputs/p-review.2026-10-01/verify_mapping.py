"""Read-only, reviewer-side cross-check of the frozen appointments artifacts.

Run from any directory with the project Python. Emits JSON to stdout only.
No application/approval function or database connection is imported or called.
This checks structural agreement, not the truth of source evidence; the separate
P report records the agent's source-by-source assessment.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
REVIEW = ROOT / "power-map/09-appointments-interlocks/review"
OUT = REVIEW / "outputs"


def read(path):
    return json.loads(path.read_text())


def digest(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    return hashlib.sha256(data.encode()).hexdigest()


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(value, message):
    if not value:
        raise ValueError(message)


def audit():
    locks = []
    for name, filename in (
        ("appointments-pilot.2026-10-01.v0.1.1", "appointments-package-lock.json"),
        ("appointments-research.2026-10-01", "appointments-research-lock.json"),
        ("appointments-ingest.2026-10-01", "appointments-ingest-lock.json"),
        ("appointments-application.2026-10-01", "appointments-application-lock.json"),
    ):
        path = OUT / name / filename
        lock = read(path)
        for item in lock["files"]:
            target = (ROOT / item["path"]).resolve()
            check(target.is_relative_to(ROOT), "Out-of-workspace lock path")
            check(file_digest(target) == item["sha256"], "Lock changed: " + item["path"])
        locks.append({"path": str(path.relative_to(ROOT)), "sha256": file_digest(path),
                      "files_checked": len(lock["files"]), "status": "pass"})
    capture = read(OUT / "appointments-pilot.2026-10-01.v0.1.1/appointments-review-package.json")
    research = read(REVIEW / "appointments-research.2026-10-01.json")
    plan = read(OUT / "appointments-research.2026-10-01/appointments-research-plan.json")
    bundle = read(OUT / "appointments-ingest.2026-10-01/appointments-staging-bundle.json")
    path = OUT / "appointments-application.2026-10-01/appointments-application-manifest.review-ready.json"
    manifest = read(path)
    check(digest(manifest) == file_digest(path) == "86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e", "Wrong exact manifest")
    check(manifest["approval"] is None and manifest["status"] == "review_ready", "Review is not approval")
    draft = manifest["draft"]
    check(digest(draft) == manifest["draft_sha256"] and digest(bundle) == draft["bundle_sha256"], "Broken basis")
    original = {r["row_id"]: r for r in capture["rows"]}
    plans = {r["row_id"]: r for r in plan["candidate_rows"]}
    records = {r["source_record_id"]: r for r in bundle["records"]}
    actions = {a["target_id"]: a for a in draft["actions"]}
    check(len(actions) == len(draft["actions"]) == 110, "Duplicate or missing action")
    anchors = {(e["source_id"], a["anchor_id"]): {"url": e["canonical_url"], "locator": a["locator"]}
               for e in bundle["evidence"] for a in e["anchors"]}
    bound = {}
    evidence = set()
    resolutions = Counter()
    for action in actions.values():
        check(action["action"] == "create" and digest(action["record"]) == action["expected_record_sha256"], "Bad action")
        check(set(action["depends_on"]) <= set(actions), "Missing dependency")
        for binding in action["bindings"]:
            sid = binding["source_record_id"]
            check(sid not in bound, "Source bound twice")
            bound[sid] = action
            record = records[sid]
            payload = record["payload"]
            check(not payload["hold"] and binding["candidate_sha256"] == digest(payload), "Held or mismatched binding")
            for key in ("queue_item_id", "ingest_run_id"):
                check(binding[key] == record[key], "Binding ID mismatch")
            check(binding["row_id"] == payload["row_id"] and binding["evidence_links"] == payload["evidence_links"], "Binding provenance mismatch")
            expected = deepcopy(payload["candidate"])
            expected["review_status"] = "verified"
            if expected["record_type"] == "entity":
                expected["status"] = "current"
                check(not expected["aliases"] and not expected["external_ids"], "Unapproved identifiers/aliases")
                resolutions[binding["resolution_action"]] += 1
            check(expected == action["record"], "Manifest changes more than accepted review status")
            for link in binding["evidence_links"]:
                pair = link["evidence_source_id"], link["anchor_id"]
                check(pair in anchors, "Unresolved evidence anchor")
                evidence.add((action["record_type"], action["target_id"], *pair))
    excluded = {e["source_record_id"]: e for e in draft["excluded"]}
    check(len(bound) == 113 and len(excluded) == len(draft["excluded"]) == 18, "Incorrect coverage")
    check(set(bound).isdisjoint(excluded) and set(bound) | set(excluded) == set(records), "Incomplete staging partition")
    for sid, exclusion in excluded.items():
        r = records[sid]
        check(r["payload"]["hold"] and exclusion["action"] == "remain_open", "Hold released")
        check(exclusion["queue_item_id"] == r["queue_item_id"], "Wrong held queue")
        if r["proposed_record_type"] != "entity":
            check(r["payload"]["candidate"] is None, "Held interval emitted")
    rows = []
    for decision in research["rows"]:
        rid = decision["row_id"]
        raw, planned = original[rid], plans[rid]
        check(digest(raw["source_row"]) == raw["row_sha256"] == decision["source_row_sha256"] == planned["source_row_sha256"], "Row hash mismatch")
        selected = [r for r in records.values() if r["payload"]["row_id"] == rid]
        check(len(selected) == 3 and {r["proposed_record_type"] for r in selected} == {"entity", "event", "relationship"}, "Row does not have three proposals")
        held = decision["disposition"] == "hold"
        check(all(r["payload"]["hold"] == held and r["payload"]["original_row"] == raw for r in selected), "Original row/hold mismatch")
        targets = {r["proposed_record_type"]: bound[r["source_record_id"]]["target_id"] for r in selected if not held}
        if not held:
            person, event, edge = (actions[targets[k]]["record"] for k in ("entity", "event", "relationship"))
            check(person["entity_id"] == planned["proposed_person_id"] and person["canonical_name"] == decision["recommended_name"], "Wrong person")
            check(edge["subject_id"] == person["entity_id"] and edge["object_id"] == planned["proposed_body_id"], "Wrong endpoints")
            check(edge["predicate"] == "MEMBER_OF" and edge["assertion_type"] == "declared", "Unapproved inference")
            check(event["event_type"] == "appointment" and edge["basis_event_ids"] == [event["event_id"]], "Wrong event")
            check(event["participants"] == [{"entity_id": person["entity_id"], "role": "appointee"}, {"entity_id": edge["object_id"], "role": "appointed_body"}], "Wrong participants")
            term = decision["recommended_interval"]
            check([event["event_date"], event["event_end_date"]] == [edge["valid_from"], edge["valid_to"]] == [term["from"], term["to"]], "Wrong interval")
            for qualifiers in (event["attributes"], edge["qualifiers"]):
                check(qualifiers["recommended_role"] == decision["recommended_role"], "Wrong role")
                check(qualifiers["original_interval"] == planned["source_interval"], "Lost original interval")
                check(qualifiers["date_semantics"] == "reviewed_register_declaration_not_guaranteed_tenure", "Missing date limitation")
        row_links = {(e["evidence_source_id"], e["anchor_id"]) for r in selected for e in r["payload"]["evidence_links"]}
        rows.append({**decision, "source_url": raw["source_url"], "source_cells": raw["source_row"]["cells"],
                     "source_locator": raw["source_locator"], "source_person_profile": raw["source_row"]["person_link"],
                     "original_interval": planned["source_interval"], "targets": targets,
                     "staged_items": [{"source_record_id": r["source_record_id"], "queue_item_id": r["queue_item_id"], "kind": r["proposed_record_type"]} for r in selected],
                     "bound_evidence": [{"source_id": s, "anchor_id": a, **anchors[(s, a)]} for s, a in sorted(row_links)],
                     "mapping_check": "pass", "held": held})
    check(len(rows) == len(plans) == 42 and len({r["row_id"] for r in rows}) == 42, "Row coverage")
    check(len(evidence) == 298 and resolutions == {"created": 38, "matched_to_same_batch_create": 3}, "Wrong evidence/identity count")
    check(draft["vacancy_ledger"] == bundle["vacancy_ledger"] == [r for r in capture["rows"] if r["vacant"]], "Vacancy change")
    for body in research["bodies"]:
        record = actions[body["proposed_id"]]["record"]
        check(record["entity_type"] == "arrangement" and record["canonical_name"] == body["recommended_name"], "Wrong body")
        check(len(actions[body["proposed_id"]]["bindings"]) == 1, "Body conflation")
    for group in research["identity_groups"]:
        ids = {plans[rid]["proposed_person_id"] for rid in group["row_ids"]}
        check(len(ids) == 1, "Repeated identity split")
        check((next(iter(ids)) in actions) == (group["name"] != "Jenny Wilkinson"), "Held identity leakage")
    return {"status": "pass", "canonical_database_connected": False, "canonical_writes": 0,
            "manifest_id": manifest["manifest_id"], "manifest_sha256": file_digest(path), "locks": locks,
            "counts": {"occupied_rows": 42, "vacancies": 2, "bodies": 5, "identity_groups": 4,
                       "create_actions": 110, "eligible_source_queue_pairs": 113, "held_source_queue_pairs": 18,
                       "canonical_evidence_links": len(evidence), "identity_decisions": dict(resolutions)},
            "rows": rows, "bodies": research["bodies"], "identity_groups": research["identity_groups"], "sources": research["sources"]}


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
