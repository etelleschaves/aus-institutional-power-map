"""Appointments evidence/queue staging and exact draft manifests; no apply API.

Staging writes audit/evidence tables only. All canonical writes, endpoint-policy
changes and deployment remain outside this module's authority.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

from .appointments_pilot import encoded, sha256, validate_proposals, write_once
from .appointments_research import CAPTURE, DOMAIN, TABLES, WORKSPACE, verify_research_package
from .db import Database, POWER_MAP_ROOT, connect, decode_json, normalize_json_value, transactional
from .fixture_loader import _insert_evidence
from .ids import ingest_run_id, relationship_id, review_item_id, source_record_id, stable_id

NAME = "commonwealth_appointments_reviewed"
VERSION = "0.1.0"
RESEARCH = DOMAIN / "review/outputs/appointments-research.2026-10-01"
ACCEPTANCE = DOMAIN / "review/research-acceptance.2026-10-01.json"
RESEARCH_HASH = "c8980dfc1b951e4cf0745a450ed93c7175b1cfa52b8218d38815bba31d5a92dc"
STAGING_TABLES = {"evidence_sources", "evidence_anchors", "source_snapshots", "ingest_runs", "source_records", "review_queue"}
PROTECTED_TABLES = tuple(t for t in TABLES if t not in STAGING_TABLES)
JSON_FIELDS = {"entity_subtypes", "jurisdictions", "tags", "qualifiers", "resistance_channels", "decision_stages",
               "input_record_ids", "alternative_explanations", "attributes", "payload", "counts", "metadata", "external_identifiers"}
POLICY = POWER_MAP_ROOT / "00-governance/Identity_and_review_workflow.md"
ENDPOINT_DRAFT = DOMAIN / "review/Reviewed_endpoint_contract.DRAFT.2026-10-01.md"
CONTROLS = {"canonical_apply": False, "endpoint_policy_approved": False, "site_deploy": False, "mcp_deploy": False}


def load_json(path: Path):
    return json.loads(path.read_text())


def normalized(row):
    raw = dict(row)
    result = normalize_json_value({k: decode_json(v) if k in JSON_FIELDS else v for k, v in raw.items()})
    # Keep capture precision. The older generic normalizer intentionally floors
    # datetime objects to seconds, but Directory captures include milliseconds.
    if raw.get("retrieved_at") is not None:
        value = raw["retrieved_at"]
        instant = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
        if instant.tzinfo is None:
            raise ValueError("Evidence retrieval time has no timezone")
        result["retrieved_at"] = instant.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return result


def fingerprint(records):
    return sha256(encoded(sorted([normalized(r) for r in records], key=encoded)))


def table_state(connection: Database, names=PROTECTED_TABLES):
    if not set(names).issubset(set(TABLES) | {"predicate_vocabulary"}):
        raise ValueError("Unapproved table name")
    return {t: {"count": len(rows), "sha256": fingerprint(rows)}
            for t in names for rows in [connection.execute(f"SELECT * FROM {t}").fetchall()]}


def load_basis():
    if sha256((RESEARCH / "appointments-research-lock.json").read_bytes()) != RESEARCH_HASH:
        raise ValueError("Research lock differs from the accepted package")
    verify_research_package(RESEARCH)
    acceptance = load_json(ACCEPTANCE)
    plan = load_json(RESEARCH / "appointments-research-plan.json")
    if acceptance["status"] != "accepted_for_ingestion_staging_and_manifest_preparation" or acceptance["research_lock_sha256"] != RESEARCH_HASH or acceptance["plan_id"] != plan["plan_id"]:
        raise ValueError("Acceptance does not bind this research plan")
    allowed = {"record_research_acceptance", "implement_and_test_ingestion", "stage_unresolved_source_records_and_evidence", "prepare_exact_change_manifest"}
    if {k for k, v in acceptance["permissions"].items() if v} != allowed:
        raise ValueError("Staging authority changed")
    if acceptance["accepted_counts"] != {"retain_intervals": 35, "correct_intervals": 1, "held_intervals": 6, "same_person_groups": 4, "body_choices": 5}:
        raise ValueError("Acceptance scope changed")
    return (load_json(CAPTURE / "appointments-review-package.json"),
            load_json(DOMAIN / "review/appointments-research.2026-10-01.json"), plan, acceptance)


def prepare_bundle(timestamp: str) -> dict:
    if datetime.fromisoformat(timestamp.replace("Z", "+00:00")).tzinfo is None:
        raise ValueError("Preparation timestamp requires a timezone")
    capture, research, plan, acceptance = load_basis()
    evidence = {}
    snapshots = {}
    # Register existing original page snapshots, never a synthetic document
    # falsely attributed to the Directory publisher.
    for page in capture["pages"]:
        original = capture["snapshots"][page["page_id"]]
        snap = deepcopy(original)
        archive = DOMAIN / "source/archive.v0.1.1" / original["storage_path"]
        snap["storage_path"] = str(archive.relative_to(WORKSPACE))
        snap["metadata"] = {**snap["metadata"], "storage_path_base": "workspace_root"}
        snapshots[page["page_id"]] = snap
        evidence[snap["evidence_source_id"]] = {
            "schema_version": "0.1.0", "record_type": "evidence", "source_id": snap["evidence_source_id"],
            "source_catalog_id": snap["catalog_source_id"], "source_type": "official_register", "authority_tier": 1,
            "publisher": "Australian Government Directory", "title": page["title"] + " — rendered table extract",
            "canonical_url": page["url"], "published_at": None, "retrieved_at": snap["retrieved_at"],
            "snapshot_status": "archived", "content_hash": "sha256:" + snap["sha256"],
            "archived_location": snap["storage_path"], "jurisdictions": ["AU-COMMONWEALTH"],
            "anchors": [], "review_status": "proposed", "created_at": timestamp, "updated_at": timestamp,
            "notes": "Original targeted rendered-DOM extraction; not raw HTML. Stage only: no claim-level canonical verification."}
    source_lookup = {}
    for s in research["sources"]:
        source_id = stable_id("src", NAME, s["url"], s.get("sha256") or RESEARCH_HASH)
        source_lookup[s["source_id"]] = source_id
        evidence[source_id] = {
            "schema_version": "0.1.0", "record_type": "evidence", "source_id": source_id,
            "source_catalog_id": None, "source_type": "annual_report" if s.get("local_path") else "organisation_governance_page",
            "authority_tier": s["evidence_tier"], "publisher": urlparse(s["url"]).hostname,
            "title": s["title"], "canonical_url": s["url"], "published_at": None,
            "retrieved_at": acceptance["recorded_at"], "snapshot_status": "archived" if s.get("local_path") else "reference_only",
            "content_hash": "sha256:" + s["sha256"] if s.get("sha256") else None,
            "archived_location": s.get("local_path"), "jurisdictions": ["AU-COMMONWEALTH"], "anchors": [],
            "review_status": "proposed", "created_at": timestamp, "updated_at": timestamp,
            "notes": "Inspected on " + s["inspected_on"] + "; exact fetch time not recorded. retrieved_at is local research-acceptance registration time, not an asserted original fetch timestamp. " + s["summary"]}
    def anchor(source_id, locator, kind, paraphrase):
        key = stable_id("anc", source_id, kind, locator)
        target = evidence[source_id]["anchors"]
        if not any(a["anchor_id"] == key for a in target):
            target.append({"anchor_id": key, "anchor_type": kind, "locator": locator,
                           "paraphrase": paraphrase, "verbatim_quote": None, "supports_record_ids": []})
        return {"evidence_source_id": source_id, "anchor_id": key}
    summaries = {s["source_id"]: s["summary"] for s in research["sources"]}
    def extra_links(items):
        return [anchor(source_lookup[e["source_id"]], e["locator"], "section", summaries[e["source_id"]]) for e in items]
    body_links = {}
    originals = {r["row_id"]: r for r in capture["rows"]}
    row_links = {}
    for row in capture["rows"]:
        source_id = snapshots[row["page_id"]]["evidence_source_id"]
        row_links[row["row_id"]] = [anchor(source_id, row["source_locator"], "row",
            "Directory cells: " + " | ".join(row["source_row"]["cells"]) + "; row SHA-256 " + row["row_sha256"])]
    for d in research["rows"]:
        row_links[d["row_id"]] += extra_links(d["evidence"])
    for b in research["bodies"]:
        source_id = snapshots[b["page_id"]]["evidence_source_id"]
        body_links[b["page_id"]] = [anchor(source_id, "Current board appointments", "table", "Directory body and its captured appointment rows.")] + extra_links(b["evidence"])
    for g in research["identity_groups"]:
        links = extra_links(g["evidence"])
        for row_id in g["row_ids"]:
            row_links[row_id] += links
    def unique_links(links):
        return sorted({(e["evidence_source_id"], e["anchor_id"]): e for e in links}.values(), key=lambda e: (e["evidence_source_id"], e["anchor_id"]))
    body_by_page = {b["page_id"]: b for b in research["bodies"]}
    row_plan = {r["row_id"]: r for r in plan["candidate_rows"]}
    row_decisions = {r["row_id"]: r for r in research["rows"]}
    review_rows = {r["row_id"]: r for r in capture["row_review"]}
    original_records = {r.get("entity_id") or r.get("event_id") or r.get("relationship_id"): r
                        for collection in capture["proposals"].values() for r in collection}
    entity_links = defaultdict(list)
    for row_id, item in row_plan.items():
        entity_links[item["proposed_person_id"]] += row_links[row_id]
    records = []
    runs = []
    def add(page_id, key, kind, candidate, row_id, links, held=False):
        snap = snapshots[page_id]
        sid = source_record_id(NAME, VERSION, snap["snapshot_id"], key, kind)
        reason = "appointments_date_hold" if held else "appointments_explicit_review_required"
        target = None if candidate is None else candidate[{"entity": "entity_id", "event": "event_id", "relationship": "relationship_id"}[kind]]
        payload = {"candidate": candidate, "row_id": row_id, "page_id": page_id,
            "original_row": deepcopy(originals[row_id]) if row_id else None,
            "research_recommendation": deepcopy(row_decisions[row_id]) if row_id else deepcopy(body_by_page[page_id]),
            "research_lock_sha256": RESEARCH_HASH, "acceptance_sha256": sha256(ACCEPTANCE.read_bytes()),
            "hold": held, "evidence_links": unique_links(links), "automatic_resolution": False}
        queue_payload = {"candidate": candidate, "candidate_sha256": sha256(encoded(payload)),
            "planned_canonical_id": target, "proposed_canonical_id": None,
            "held": held, "evidence_links": payload["evidence_links"],
            "canonical_apply_authorized": False, "reason": reason}
        records.append({"source_record_id": sid, "ingest_run_id": ingest_run_id(NAME, VERSION, snap["snapshot_id"]),
            "source_external_key": key, "proposed_record_type": kind, "payload": payload,
            "queue_item_id": review_item_id(sid, reason), "queue_type": "identity" if kind == "entity" else "assertion",
            "reason_code": reason, "queue_payload": queue_payload})
    for page in capture["pages"]:
        page_id = page["page_id"]
        body = body_by_page[page_id]
        record = deepcopy(original_records[body["proposed_id"]])
        record.update(canonical_name=body["recommended_name"], notes=body["rationale"], created_at=timestamp, updated_at=timestamp,
                      source_ids=sorted({e["evidence_source_id"] for e in body_links[page_id]}))
        add(page_id, "body:" + page_id, "entity", record, None, body_links[page_id])
        for row in capture["rows"]:
            if row["page_id"] != page_id or row["vacant"]:
                continue
            row_id = row["row_id"]
            p = row_plan[row_id]
            held = not p["eligible_after_human_approval"]
            person = deepcopy(original_records[review_rows[row_id]["person_proposal_id"]])
            links = unique_links(entity_links[p["proposed_person_id"]])
            person.update(entity_id=p["proposed_person_id"], canonical_name=p["recommended_name"],
                          source_ids=sorted({e["evidence_source_id"] for e in links}), created_at=timestamp, updated_at=timestamp,
                          notes="Identity mapping is supported by reviewed source anchors. Source profiles are evidence only; no permanent external identifier assigned.")
            # Even identity-only creates for held-only people are deferred, keeping
            # all three proposals for each held row out of the application batch.
            add(page_id, "person:" + row_id, "entity", person, row_id, links, held)
            event, relationship = None, None
            if not held:
                event = deepcopy(original_records[review_rows[row_id]["event_proposal_id"]])
                event_id = stable_id("evt", NAME, row_id)
                event.update(event_id=event_id, name=f"{p['recommended_name']}: {p['recommended_role']} — {body['recommended_name']}",
                    event_date=p["interval"]["from"], event_end_date=p["interval"]["to"],
                    participants=[{"entity_id": p["proposed_person_id"], "role": "appointee"}, {"entity_id": p["proposed_body_id"], "role": "appointed_body"}],
                    source_ids=sorted({e["evidence_source_id"] for e in row_links[row_id]}), created_at=timestamp, updated_at=timestamp)
                event["attributes"].update(recommended_role=p["recommended_role"], original_interval=p["source_interval"],
                    date_semantics="reviewed_register_declaration_not_guaranteed_tenure", research_disposition=p["disposition"])
                event["attributes"]["source_review_flags"] = event["attributes"]["review_flags"]
                event["attributes"]["review_flags"] = []
                relationship = deepcopy(original_records[review_rows[row_id]["relationship_proposal_id"]])
                relationship.update(relationship_id=relationship_id(p["proposed_person_id"], "MEMBER_OF", p["proposed_body_id"], p["interval"]["from"], p["interval"]["to"]),
                    subject_id=p["proposed_person_id"], object_id=p["proposed_body_id"], valid_from=p["interval"]["from"], valid_to=p["interval"]["to"],
                    basis_event_ids=[event_id], source_ids=event["source_ids"], recorded_at=timestamp, created_at=timestamp, updated_at=timestamp)
                relationship["qualifiers"].update(recommended_role=p["recommended_role"], original_interval=p["source_interval"],
                    date_semantics="reviewed_register_declaration_not_guaranteed_tenure", research_disposition=p["disposition"])
                relationship["qualifiers"]["source_review_flags"] = relationship["qualifiers"]["review_flags"]
                relationship["qualifiers"]["review_flags"] = []
                relationship["notes"] = "Register-declared membership with reviewed role and term interpretation. No exercise of authority, directorship or coordination inferred."
            add(page_id, "event:" + row_id, "event", event, row_id, row_links[row_id], held)
            add(page_id, "membership:" + row_id, "relationship", relationship, row_id, row_links[row_id], held)
        count = sum(r["payload"]["page_id"] == page_id for r in records)
        runs.append({"ingest_run_id": ingest_run_id(NAME, VERSION, snapshots[page_id]["snapshot_id"]),
            "snapshot_id": snapshots[page_id]["snapshot_id"], "page_id": page_id,
            "counts": {"parsed": count, "matched": 0, "unmatched": count, "created": 0, "rejected": 0, "error": 0}})
    # Drop unused reference entries (e.g. overview pages without a bound claim).
    evidence = [e for e in evidence.values() if e["anchors"]]
    bundle = {"version": VERSION, "prepared_at": timestamp, "research_lock_sha256": RESEARCH_HASH,
        "acceptance_sha256": sha256(ACCEPTANCE.read_bytes()), "controls": CONTROLS,
        "snapshots": list(snapshots.values()), "evidence": evidence, "runs": runs, "records": records,
        "vacancy_ledger": [r for r in capture["rows"] if r["vacant"]],
        "identity_baseline": {k: v for k, v in load_json(DOMAIN / "review/canonical-baseline.2026-10-01.json")["table_fingerprints"].items()
                              if k in ("entities", "entity_aliases", "external_identifiers")}}
    validate_bundle(bundle)
    return bundle


def validate_bundle(bundle):
    if bundle["controls"] != CONTROLS:
        raise ValueError("Staging must not authorize canonical writes")
    records = bundle["records"]
    if len(records) != 131 or len({r["source_record_id"] for r in records}) != 131 or len({r["queue_item_id"] for r in records}) != 131:
        raise ValueError("Incomplete source/queue population")
    if len(bundle["vacancy_ledger"]) != 2 or len(bundle["runs"]) != 5:
        raise ValueError("Missing vacancy or page accounting")
    anchors = {(e["source_id"], a["anchor_id"]) for e in bundle["evidence"] for a in e["anchors"]}
    validator = Draft202012Validator(load_json(POWER_MAP_ROOT / "01-ontology/schemas/evidence.schema.v0.1.0.json"), format_checker=FormatChecker())
    for e in bundle["evidence"]:
        validator.validate(e)
        if e["snapshot_status"] == "archived":
            path = (WORKSPACE / e["archived_location"]).resolve()
            if not path.is_relative_to(WORKSPACE) or "sha256:" + sha256(path.read_bytes()) != e["content_hash"]:
                raise ValueError("Archived evidence changed or escaped workspace")
    unique = {}
    for r in records:
        p = r["payload"]
        if not p["evidence_links"] or any((e["evidence_source_id"], e["anchor_id"]) not in anchors for e in p["evidence_links"]):
            raise ValueError("Missing precise evidence")
        if sha256(encoded(p)) != r["queue_payload"]["candidate_sha256"]:
            raise ValueError("Candidate fingerprint changed")
        c = p["candidate"]
        if p["hold"]:
            if r["proposed_record_type"] != "entity" and c is not None:
                raise ValueError("Held appointment produced a usable canonical candidate")
            continue
        if c is None or c["review_status"] != "proposed":
            raise ValueError("Unheld candidate missing or prematurely verified")
        if c["record_type"] == "entity" and c["external_ids"]:
            raise ValueError("No permanent person/body identifier contract has been approved")
        key = c.get("entity_id") or c.get("event_id") or c.get("relationship_id")
        if key in unique and unique[key] != c:
            raise ValueError("One target ID has incompatible candidate payloads")
        unique[key] = c
    proposed = {plural: [r for r in unique.values() if r["record_type"] == kind]
                for kind, plural in (("entity", "entities"), ("event", "events"), ("relationship", "relationships"))}
    result = validate_proposals(proposed, POWER_MAP_ROOT / "01-ontology/schemas")
    if [len(proposed[k]) for k in ("entities", "events", "relationships")] != [38, 36, 36]:
        raise ValueError("Canonical proposal population changed")
    return {**result, "source_records": 131, "held_source_records": 18, "canonical_creates_planned": 110,
            "people_planned": 33, "bodies_planned": 5, "appointment_rows_held": 6}


def assert_bundle_basis(bundle):
    if bundle != prepare_bundle(bundle["prepared_at"]):
        raise ValueError("Bundle does not reproduce from accepted research")


def assert_identity_baseline(connection, bundle):
    if table_state(connection, tuple(bundle["identity_baseline"])) != bundle["identity_baseline"]:
        raise ValueError("Canonical identity baseline drifted; reconcile before proceeding")


def stage_state(connection, bundle):
    state = {}
    for table, field, ids in (
        ("source_records", "ingest_run_id", [r["ingest_run_id"] for r in bundle["runs"]]),
        ("review_queue", "source_record_id", [r["source_record_id"] for r in bundle["records"]]),
        ("ingest_runs", "ingest_run_id", [r["ingest_run_id"] for r in bundle["runs"]]),
        ("evidence_sources", "evidence_source_id", [r["source_id"] for r in bundle["evidence"]]),
        ("evidence_anchors", "evidence_source_id", [r["source_id"] for r in bundle["evidence"]]),
        ("source_snapshots", "snapshot_id", [r["snapshot_id"] for r in bundle["snapshots"]]),
    ):
        marks = ",".join("?" for _ in ids)
        state[table] = sorted([normalized(r) for r in connection.execute(f"SELECT * FROM {table} WHERE {field} IN ({marks})", ids).fetchall()], key=encoded)
    return state


def verify_stage(connection, bundle):
    state = stage_state(connection, bundle)
    sources = {r["source_record_id"]: r for r in state["source_records"]}
    queues = {r["queue_item_id"]: r for r in state["review_queue"]}
    if len(sources) != 131 or len(queues) != 131:
        raise ValueError("Staged source/queue population drifted")
    for r in bundle["records"]:
        s, q = sources.get(r["source_record_id"]), queues.get(r["queue_item_id"])
        if not s or s["payload"] != r["payload"] or s["resolution_status"] != "unmatched" or s["canonical_record_id"] is not None or s["ingest_run_id"] != r["ingest_run_id"] or s["proposed_record_type"] != r["proposed_record_type"] or s["source_external_key"] != r["source_external_key"]:
            raise ValueError("Staged source record changed or resolved")
        if not q or q["payload"] != r["queue_payload"] or q["status"] != "open" or q["source_record_id"] != r["source_record_id"] or q["reason_code"] != r["reason_code"] or q["resolved_at"] or q["resolved_by"] or q["resolution_notes"]:
            raise ValueError("Queue changed or resolved")
    runs = {r["ingest_run_id"]: r for r in state["ingest_runs"]}
    for r in bundle["runs"]:
        live = runs.get(r["ingest_run_id"])
        if not live or live["counts"] != r["counts"] or live["status"] != "completed" or live["snapshot_id"] != r["snapshot_id"] or live["adapter_name"] != NAME or live["adapter_version"] != VERSION:
            raise ValueError("Ingestion run changed")
    expected_anchor_ids = {a["anchor_id"] for e in bundle["evidence"] for a in e["anchors"]}
    if {a["anchor_id"] for a in state["evidence_anchors"]} != expected_anchor_ids:
        raise ValueError("Evidence anchor population changed")
    for e in bundle["evidence"]:
        live = next((s for s in state["evidence_sources"] if s["evidence_source_id"] == e["source_id"]), None)
        expected_e = normalized(e)
        if not live or any(live[k] != expected_e[k] for k in ("canonical_url", "content_hash", "archived_location", "snapshot_status", "review_status", "title", "authority_tier", "retrieved_at", "publisher", "notes")):
            raise ValueError("Evidence source changed")
        for a in e["anchors"]:
            live_a = next(v for v in state["evidence_anchors"] if v["anchor_id"] == a["anchor_id"])
            if any(live_a[k] != a[k] for k in ("locator", "anchor_type", "paraphrase", "verbatim_quote")) or live_a["evidence_source_id"] != e["source_id"]:
                raise ValueError("Evidence anchor changed")
    for s in bundle["snapshots"]:
        s = normalized(s)
        live = next((v for v in state["source_snapshots"] if v["snapshot_id"] == s["snapshot_id"]), None)
        if not live or any(live[k] != s[k] for k in s):
            changed = [k for k in s if not live or live[k] != s[k]]
            raise ValueError("Source snapshot registration changed: " + ", ".join(changed))
    return state


@transactional
def stage_bundle(connection: Database, bundle: dict) -> dict:
    assert_bundle_basis(bundle)
    assert_identity_baseline(connection, bundle)
    before = table_state(connection)
    state = stage_state(connection, bundle)
    if any(state.values()):
        verify_stage(connection, bundle)  # No partial repair, overwrite or silent upsert.
        return {"status": "already_staged", "source_records": 131, "canonical_graph_unchanged": True,
                "protected_tables": before, "staged_state_sha256": sha256(encoded(state)),
                "bundle_sha256": sha256(encoded(bundle))}
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    for e in bundle["evidence"]:
        _insert_evidence(connection, {**e, "created_at": timestamp, "updated_at": timestamp})
    for s in bundle["snapshots"]:
        columns = tuple(s)
        connection.execute(f"INSERT INTO source_snapshots ({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})",
            [connection.json(s[k]) if k == "metadata" else s[k] for k in columns])
    for run in bundle["runs"]:
        connection.execute("INSERT INTO ingest_runs(ingest_run_id,adapter_name,adapter_version,snapshot_id,started_at,completed_at,status,counts,error) VALUES (?,?,?,?,?,?,?,?,?)",
            (run["ingest_run_id"], NAME, VERSION, run["snapshot_id"], timestamp, timestamp, "completed", connection.json(run["counts"]), None))
    for r in bundle["records"]:
        connection.execute("INSERT INTO source_records(source_record_id,ingest_run_id,source_external_key,proposed_record_type,payload,resolution_status,canonical_record_id,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (r["source_record_id"], r["ingest_run_id"], r["source_external_key"], r["proposed_record_type"], connection.json(r["payload"]), "unmatched", None, timestamp, timestamp))
        connection.execute("INSERT INTO review_queue(queue_item_id,queue_type,source_record_id,proposed_action,reason_code,priority,payload,status,created_at,resolved_at,resolved_by,resolution_notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (r["queue_item_id"], r["queue_type"], r["source_record_id"], "hold" if r["payload"]["hold"] else "await_exact_manifest_approval", r["reason_code"],
             "high" if r["payload"]["hold"] else "normal", connection.json(r["queue_payload"]), "open", timestamp, None, None, None))
    after = table_state(connection)
    if before != after:
        raise ValueError("Staging attempted to modify protected canonical tables")
    state = verify_stage(connection, bundle)
    return {"status": "staged", "source_records": 131, "review_items": 131, "held_source_records": 18,
            "staged_at": timestamp,
            "canonical_graph_unchanged": True, "protected_tables": after,
            "staged_state_sha256": sha256(encoded(state)), "bundle_sha256": sha256(encoded(bundle))}


def build_manifest(connection, bundle):
    assert_bundle_basis(bundle)
    assert_identity_baseline(connection, bundle)
    state = verify_stage(connection, bundle)
    sources = {r["source_record_id"]: r for r in state["source_records"]}
    queues = {r["queue_item_id"]: r for r in state["review_queue"]}
    eligible = [r for r in bundle["records"] if not r["payload"]["hold"]]
    by_target = defaultdict(list)
    excluded = []
    for r in bundle["records"]:
        if r["payload"]["hold"]:
            excluded.append({"source_record_id": r["source_record_id"], "queue_item_id": r["queue_item_id"],
                "row_id": r["payload"]["row_id"], "record_type": r["proposed_record_type"],
                "action": "remain_open", "reason": r["payload"]["research_recommendation"]["release_condition"]})
            continue
        c = r["payload"]["candidate"]
        key = c.get("entity_id") or c.get("event_id") or c.get("relationship_id")
        by_target[key].append(r)
    actions = []
    for target, candidates in sorted(by_target.items()):
        c = deepcopy(candidates[0]["payload"]["candidate"])
        table, id_field = {"entity": ("entities", "entity_id"), "event": ("events", "event_id"), "relationship": ("relationships", "relationship_id")}[c["record_type"]]
        if connection.execute(f"SELECT 1 FROM {table} WHERE {id_field} = ?", (target,)).fetchone():
            raise ValueError("Intended create target already exists")
        bindings = []
        for i, r in enumerate(sorted(candidates, key=lambda r: r["source_record_id"])):
            bindings.append({"ingest_run_id": r["ingest_run_id"], "source_record_id": r["source_record_id"], "queue_item_id": r["queue_item_id"],
                "candidate_sha256": sha256(encoded(r["payload"])), "source_state_sha256": sha256(encoded(sources[r["source_record_id"]])),
                "queue_state_sha256": sha256(encoded(queues[r["queue_item_id"]])),
                "resolution_action": "created" if i == 0 else "matched_to_same_batch_create",
                "row_id": r["payload"]["row_id"], "evidence_links": r["payload"]["evidence_links"],
                "rationale": r["payload"]["research_recommendation"]["rationale"]})
        c["review_status"] = "verified"  # Intended future payload, never applied here.
        if c["record_type"] == "entity":
            c["status"] = "current"
        actions.append({"target_id": target, "record_type": c["record_type"], "action": "create", "record": c,
            "expected_record_sha256": sha256(encoded(c)), "bindings": bindings,
            "depends_on": ([p["entity_id"] for p in c["participants"]] if c["record_type"] == "event" else
                           [c["subject_id"], c["object_id"], *c["basis_event_ids"]] if c["record_type"] == "relationship" else [])})
    vocabulary = connection.execute("SELECT * FROM predicate_vocabulary WHERE predicate = ?", ("MEMBER_OF",)).fetchone()
    if not vocabulary or "person" not in decode_json(vocabulary["subject_types"]) or "arrangement" not in decode_json(vocabulary["object_types"]):
        raise ValueError("MEMBER_OF type contract changed")
    manifest = {"version": VERSION, "kind": "commonwealth_appointments_exact_change_manifest", "status": "draft_requires_named_review_and_endpoint_policy",
        "approval": None, "controls": CONTROLS, "research_acceptance": load_json(ACCEPTANCE),
        "bundle_sha256": sha256(encoded(bundle)), "staged_state_sha256": sha256(encoded(state)),
        "protected_baseline": table_state(connection), "predicate_sha256": sha256(encoded(normalized(vocabulary))),
        "identity_policy_sha256": sha256(POLICY.read_bytes()), "actions": actions, "excluded": excluded,
        "endpoint_contract_draft_sha256": sha256(ENDPOINT_DRAFT.read_bytes()),
        "vacancy_ledger": bundle["vacancy_ledger"],
        "counts": {"entity_create": 38, "person_create": 33, "body_create": 5, "event_create": 36, "relationship_create": 36,
                   "source_records_resolved": len(eligible), "source_records_remaining_open": len(excluded), "same_batch_identity_matches": 3},
        "application_gates": ["Named reviewer approval of this exact manifest", "Explicit approval of the scoped human-reviewed endpoint contract (external-ID-only batch rule is not satisfied)",
                              "Implementation and tests of transactional apply/receipt path", "Separate exact-hash application confirmation", "Fresh live-state validation"]}
    manifest["manifest_id"] = stable_id("man", NAME, sha256(encoded(manifest)))
    return manifest


def preflight_manifest(connection, bundle, manifest):
    expected = build_manifest(connection, bundle)
    if expected != manifest:
        raise ValueError("Manifest changed or live state drifted; do not apply")
    schemas = {k: Draft202012Validator(load_json(POWER_MAP_ROOT / "01-ontology/schemas" / v), format_checker=FormatChecker())
               for k, v in {"entity": "entity.schema.v0.2.0.json", "event": "event.schema.v0.1.0.json", "relationship": "relationship.schema.v0.2.0.json"}.items()}
    all_ids = {a["target_id"] for a in manifest["actions"]}
    for a in manifest["actions"]:
        schemas[a["record_type"]].validate(a["record"])
        if not set(a["depends_on"]).issubset(all_ids):
            raise ValueError("Missing endpoint or event dependency")
    return {"status": "technical_checks_pass_application_gated", "technical_validation": "pass", "application_ready": False,
            "record_payloads_validated": len(manifest["actions"]), "staged_sources_bound": 131,
            "eligible_review_items": 113, "held_review_items": 18, "canonical_writes": 0,
            "manifest_id": manifest["manifest_id"], "manifest_sha256": sha256(encoded(manifest)),
            "gates": manifest["application_gates"], "mcp_deployment": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "stage", "manifest", "verify"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--database", default="postgresql:///maw_aus_power_map")
    parser.add_argument("--prepared-at")
    args = parser.parse_args()
    bundle_path = args.output / "appointments-staging-bundle.json"
    if args.command == "prepare":
        timestamp = args.prepared_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        bundle = prepare_bundle(timestamp)
        write_once(bundle_path, encoded(bundle))
        print(json.dumps(validate_bundle(bundle), indent=2))
        return
    bundle = load_json(bundle_path)
    connection = connect(args.database)  # Never initialize/migrate a live database.
    try:
        if connection.backend != "postgresql":
            raise ValueError("Operational commands require PostgreSQL; tests use the in-process SQLite API")
        if args.command == "stage":
            result = stage_bundle(connection, bundle)
            # An idempotent retry verifies the existing receipt rather than
            # pretending the retry inserted the rows again.
            receipt_path = args.output / "appointments-staging-receipt.json"
            if receipt_path.exists():
                receipt = load_json(receipt_path)
                if receipt["staged_state_sha256"] != result["staged_state_sha256"]:
                    raise ValueError("Staging receipt differs from live state")
            else:
                write_once(receipt_path, encoded(result))
        else:
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            path = args.output / "appointments-change-manifest.draft.json"
            if args.command == "manifest":
                manifest = build_manifest(connection, bundle)
                write_once(path, encoded(manifest))
            else:
                manifest = load_json(path)
            result = preflight_manifest(connection, bundle, manifest)
            connection.rollback()
            write_once(args.output / "appointments-preflight.json", encoded(result))
        print(json.dumps(result, indent=2))
    finally:
        connection.rollback()
        connection.close()


if __name__ == "__main__":
    main()
