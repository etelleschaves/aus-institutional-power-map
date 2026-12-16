"""Deterministic filesystem-only connection audit; no profile app or canonical edits.

Use --check to reproduce the saved audit without writing. Names, aliases and
review-parent metadata never add an entity to another domain population.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
REFRESH = ROOT / "power-map/06-phase3/local-refresh.2026-10-01"
sys.path.insert(0, str(ROOT / "power-map/system/src"))
from power_map.appointments_browser import load_inputs
from power_map.appointments_overlap import verify_approval

PATHS = {
    "snapshot": REFRESH / "canonical-snapshot.json",
    "procurement": REFRESH / "procurement-landscape.json",
    "positions": REFRESH / "reform-position-explorer.json",
    "ingest_audit": REFRESH / "ingest-audit.json",
    "appointments": ROOT / "power-map/apps/appointments-browser/data/appointments.v0.1.0.json",
    "body_review": ROOT / "power-map/09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json",
}
SNAPSHOT_SHA = "764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483"
APPOINTMENTS_SHA = "2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38"
TREASURY_IDS = ["ent-04b6dca104c55fa6bf53b31b82115529", "ent-5c1cdff7c8bd5ebfa124c3d5a39914ad", "ent-b426c83962e551b2898f651c75de0eae"]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def require(value, message):
    if not value:
        raise ValueError(message)


def load_basis():
    _, _, frozen = load_inputs()
    verify_approval()
    locks = json.loads((REFRESH / "local-refresh-lock.json").read_bytes())
    for entry in locks["files"]:
        require(digest(ROOT / entry["path"]) == entry["sha256"], "Refresh basis changed")
    require(digest(PATHS["snapshot"]) == SNAPSHOT_SHA, "Unexpected snapshot")
    require(digest(PATHS["appointments"]) == APPOINTMENTS_SHA, "Unexpected appointments model")
    require(any(x["path"] == str(PATHS["body_review"].relative_to(ROOT)) for x in frozen), "Body review is not in verified frozen basis")
    return {key: json.loads(path.read_bytes()) for key, path in PATHS.items()}


def primary_populations(appointments, procurement, positions):
    return {
        "appointments": {r["canonical"]["person_id"] for r in appointments["reviewed_rows"]} | {r["body_id"] for r in appointments["reviewed_rows"]},
        "procurement": {r[k] for r in procurement["contracts"] for k in ("agencyId", "supplierId")},
        "positions_2026": {r["actorId"] for r in positions["actors"]},
    }


def intersections(populations):
    return [{"left": a, "right": b, "entity_ids": sorted(populations[a] & populations[b]),
             "count": len(populations[a] & populations[b])} for a, b in combinations(sorted(populations), 2)]


def typed_links(relationships, populations):
    result = []
    for a, b in combinations(sorted(populations), 2):
        ids = sorted(r["relationship_id"] for r in relationships if r["review_status"] == "verified" and r.get("superseded_at") is None
            and ((r["subject_id"] in populations[a] and r["object_id"] in populations[b])
                 or (r["object_id"] in populations[a] and r["subject_id"] in populations[b])))
        result.append({"left": a, "right": b, "relationship_ids": ids, "count": len(ids)})
    return result


def name_key(name):
    return " ".join("".join(c if c.isalnum() else " " for c in unicodedata.normalize("NFKC", name).casefold()).split())


def audit(basis):
    tables = basis["snapshot"]["tables"]
    app, procurement, positions, review = (basis[k] for k in ("appointments", "procurement", "positions", "body_review"))
    entities = {r["entity_id"]: r for r in tables["entities"]}
    events = {r["event_id"]: r for r in tables["events"]}
    rels = {r["relationship_id"]: r for r in tables["relationships"]}
    claims = {r["claim_id"]: r for r in tables["claims"]}
    anchors = {r["anchor_id"]: r for r in tables["evidence_anchors"]}
    sources = {r["evidence_source_id"]: r for r in tables["evidence_sources"]}
    evidence = defaultdict(list)
    for link in tables["record_evidence"]:
        evidence[(link["record_kind"], link["record_id"])].append(link)
    for link in tables["claim_evidence"]:
        evidence[("claim", link["claim_id"])].append(link)
    used_evidence = set()

    def record_ref(kind, record_id):
        records = {"entity": entities, "event": events, "relationship": rels, "claim": claims}
        record = records[kind][record_id]
        require(record["review_status"] == "verified", "Unverified record in audit scope")
        links = sorted(evidence[(kind, record_id)], key=lambda r: (r["anchor_id"], r["evidence_source_id"]))
        require(links, "Record lacks evidence: " + record_id)
        for link in links:
            anchor = anchors[link["anchor_id"]]
            require(anchor["evidence_source_id"] == link["evidence_source_id"] and link["evidence_source_id"] in sources, "Evidence source/anchor mismatch")
            used_evidence.add((link["anchor_id"], link["evidence_source_id"]))
        return {"record_kind": kind, "record_id": record_id, "review_status": record["review_status"],
                "confidence": record["confidence"], "evidence": [{k: r[k] for k in ("anchor_id", "evidence_source_id")} for r in links]}

    identifiers = defaultdict(list)
    for row in tables["external_identifiers"]:
        identifiers[row["entity_id"]].append({k: row[k] for k in ("system", "value", "normalized_value", "valid_from", "valid_to")})

    def entity_ref(entity_id):
        row = entities[entity_id]
        return {"entity_id": entity_id, "name": row["canonical_name"], "entity_type": row["entity_type"],
                "external_identifiers": sorted(identifiers[entity_id], key=lambda x: (x["system"], x["normalized_value"])),
                "identity_record": record_ref("entity", entity_id)}

    populations = primary_populations(app, procurement, positions)
    require({r["entityId"] for r in procurement["entities"]} == populations["procurement"], "Procurement population drift")
    require({r["actorId"] for r in positions["claims"]} == populations["positions_2026"], "Claimant population drift")
    for model in (procurement, positions):
        require(model["snapshotSha256"] == SNAPSHOT_SHA, "Mixed snapshots")
    require(app["provenance"]["snapshot_sha256"] == SNAPSHOT_SHA, "Mixed appointment snapshot")
    # Reconcile every primary row to canonical endpoints, dates and evidence.
    for row in app["reviewed_rows"]:
        c = row["canonical"]; relationship = rels[c["relationship_id"]]; event = events[c["event_id"]]
        require(relationship["predicate"] == "MEMBER_OF" and relationship["subject_id"] == c["person_id"] and relationship["object_id"] == row["body_id"], "Appointment endpoint mismatch")
        require([relationship["valid_from"], relationship["valid_to"]] == [row["interval"]["from"], row["interval"]["to"]], "Appointment term mismatch")
        require(event["event_type"] == "appointment", "Appointment event type mismatch")
        record_ref("relationship", c["relationship_id"]); record_ref("event", c["event_id"])
    for row in procurement["contracts"]:
        relationship = rels[row["relationshipId"]]; event = events[row["eventId"]]
        require(relationship["predicate"] == "PROCURES_FROM" and relationship["subject_id"] == row["agencyId"] and relationship["object_id"] == row["supplierId"], "Procurement endpoint mismatch")
        require(event["attributes"]["CN_ID"] == row["contractNoticeId"] and event["event_type"] == "contract_awarded", "Contract event mismatch")
        require([event["event_date"], event["event_end_date"]] == [row["startDate"], row["endDate"]], "Contract dates mismatch")
        record_ref("event", row["eventId"]); record_ref("relationship", row["relationshipId"])
    for row in positions["claims"]:
        claim = claims[row["claimId"]]
        require(claim["claimant_id"] == row["actorId"] and claim["submission_event_id"] == row["submissionEventId"] and claim["reform_id"] == positions["reform"]["reformId"], "Claim endpoint mismatch")
        record_ref("claim", row["claimId"])

    contexts, bridges = [], []
    for reform in sorted((r for r in entities.values() if r["entity_type"] == "reform"), key=lambda r: r["entity_id"]):
        rid = reform["entity_id"]
        event_ids = {r["event_id"] for r in tables["event_reforms"] if r["reform_id"] == rid and events[r["event_id"]]["review_status"] == "verified"}
        relationships = [r for r in rels.values() if r["reform_id"] == rid and r["review_status"] == "verified" and r["superseded_at"] is None]
        participants = [r for r in tables["event_participants"] if r["event_id"] in event_ids]
        ids = {r["entity_id"] for r in participants} | {r[k] for r in relationships for k in ("subject_id", "object_id")}
        contexts.append({"reform": entity_ref(rid), "event_ids": sorted(event_ids), "relationship_ids": sorted(r["relationship_id"] for r in relationships),
            "entity_ids": sorted(ids), "entity_count": len(ids), "definition": "Verified reform-tagged relationship endpoints and participants of explicitly reform-linked verified events; not a position-claimant population",
            "exact_primary_intersections": {key: sorted(ids & population) for key, population in populations.items()}})
        for entity_id in sorted(ids & populations["procurement"]):
            notices = [r for r in procurement["contracts"] if entity_id in (r["agencyId"], r["supplierId"])]
            linked_rels = [r for r in relationships if entity_id in (r["subject_id"], r["object_id"])]
            linked_events = sorted({r["event_id"] for r in participants if r["entity_id"] == entity_id})
            bridges.append({"entity": entity_ref(entity_id), "reform_id": rid, "bridge_kind": "same_canonical_entity_in_procurement_and_reform_context",
                "position_claim_ids": sorted(c["claim_id"] for c in claims.values() if c["claimant_id"] == entity_id),
                "reform_relationships": [{**record_ref("relationship", r["relationship_id"]), **{k: r[k] for k in ("predicate", "subject_id", "object_id", "reform_id", "valid_from", "valid_to", "assertion_type")}} for r in sorted(linked_rels, key=lambda r: r["relationship_id"])],
                "reform_events": [{**record_ref("event", eid), "name": events[eid]["name"], "event_type": events[eid]["event_type"], "event_date": events[eid]["event_date"], "roles": sorted(r["role"] for r in participants if r["entity_id"] == entity_id and r["event_id"] == eid)} for eid in linked_events],
                "procurement_notices": [{"contract_notice_id": r["contractNoticeId"], "start_date": r["startDate"], "end_date": r["endDate"],
                    "agency_id": r["agencyId"], "supplier_id": r["supplierId"], "event": record_ref("event", r["eventId"]), "relationship": record_ref("relationship", r["relationshipId"])} for r in notices],
                "limits": "Co-presence at one canonical entity is not evidence that these contracts implemented the reform, shared a purpose or involved the board. No time intersection or causal path is inferred."})

    body_context = []
    for body in review["bodies"]:
        bid, parent = body["proposed_id"], body["parent_canonical_id"]
        parent_edges = sorted(r["relationship_id"] for r in rels.values() if parent and {r["subject_id"], r["object_id"]} == {bid, parent})
        body_context.append({"body": entity_ref(bid), "contextual_parent": entity_ref(parent) if parent else None,
            "classification": "review_metadata_only_not_canonical_relationship" if parent else "unresolved_or_absent_parent",
            "existing_parent_relationship_ids": parent_edges, "review_reference": {"path": str(PATHS["body_review"].relative_to(ROOT)), "page_id": body["page_id"]},
            "rationale": body["rationale"], "P_assessment": body["p_review"]["assessment"],
            "reviewed_appointment_row_ids": sorted(r["row_id"] for r in app["reviewed_rows"] if r["body_id"] == bid),
            "held_appointment_row_ids": sorted(r["row_id"] for r in app["held_rows"] if r["body_id"] == bid),
            "parent_procurement_notice_ids": sorted(r["contractNoticeId"] for r in procurement["contracts"] if parent in (r["agencyId"], r["supplierId"])),
            "permitted_audit_use": "Explain existing review metadata only; do not merge IDs, roll up contracts or attribute an organisation's actions to members."})

    name_groups, identifier_groups = defaultdict(set), defaultdict(set)
    for entity_id, row in entities.items():
        name_groups[name_key(row["canonical_name"])].add(entity_id)
    for row in tables["external_identifiers"]:
        identifier_groups[(row["system"], row["normalized_value"])].add(row["entity_id"])
    treasury = [{**entity_ref(i), "review_notes": entities[i]["notes"],
        "primary_domains": sorted(k for k, ids in populations.items() if i in ids),
        "procurement_agency_notice_ids": sorted(r["contractNoticeId"] for r in procurement["contracts"] if r["agencyId"] == i),
        "procurement_supplier_notice_ids": sorted(r["contractNoticeId"] for r in procurement["contracts"] if r["supplierId"] == i),
        "reform_context_ids": sorted(c["reform"]["entity_id"] for c in contexts if i in c["entity_ids"])} for i in TREASURY_IDS]

    primary_ids = set().union(*populations.values())
    entity_coverage = [{**entity_ref(i), "primary_domains": sorted(k for k, ids in populations.items() if i in ids),
        "reform_context_ids": sorted(c["reform"]["entity_id"] for c in contexts if i in c["entity_ids"])} for i in sorted(primary_ids)]
    event_groups = defaultdict(set)
    for row in tables["event_participants"]:
        if events[row["event_id"]]["review_status"] == "verified":
            event_groups[row["event_id"]].add(row["entity_id"])
    coevents = [{"event_id": eid, "primary_domains": sorted(k for k, ids in populations.items() if ids & people)} for eid, people in sorted(event_groups.items()) if sum(bool(ids & people) for ids in populations.values()) > 1]
    catalogue = [{"anchor_id": aid, "evidence_source_id": sid, "locator": anchors[aid]["locator"], "paraphrase": anchors[aid]["paraphrase"],
        **{k: sources[sid][k] for k in ("title", "canonical_url", "publisher", "retrieved_at", "published_at", "review_status", "snapshot_status", "content_hash", "archived_location")}} for aid, sid in sorted(used_evidence)]
    return {"version": "0.1.0", "status": "audit_complete_profile_not_implemented", "canonical_record": False, "snapshot_date": basis["snapshot"]["snapshot_date"],
        "snapshot_sha256": SNAPSHOT_SHA, "source_fingerprints": [{"key": k, "path": str(p.relative_to(ROOT)), "sha256": digest(p)} for k, p in PATHS.items()],
        "primary_populations": {k: {"entity_ids": sorted(v), "count": len(v)} for k, v in populations.items()},
        "primary_exact_id_intersections": intersections(populations), "primary_direct_typed_links": typed_links(rels.values(), populations),
        "primary_shared_events": coevents, "entity_coverage": entity_coverage, "reform_contexts": contexts, "existing_cross_domain_bridges": bridges,
        "body_context_audit": body_context, "identity_review_gaps": {"treasury_separate_records": treasury,
            "normalised_canonical_name_collisions": [{"normalised_name": key, "entity_ids": sorted(ids), "disposition": "review_candidate_only_no_identity_resolution"} for key, ids in sorted(name_groups.items()) if len(ids) > 1],
            "structured_identifier_collisions": [{"system": key[0], "normalised_value": key[1], "entity_ids": sorted(ids)} for key, ids in sorted(identifier_groups.items()) if len(ids) > 1],
            "interpretation": "No structured-identifier collision does not prove identities complete. Treasury agency and supplier review notes mention the same ABN, while their structured identifiers differ. Notes and names do not authorize a merge."},
        "reconciliation": {"appointment_rows": len(app["reviewed_rows"]), "procurement_notices": len(procurement["contracts"]), "position_claims": len(positions["claims"]),
            "all_selected_records_have_verified_canonical_status_and_record_specific_evidence": True, "primary_entity_count": len(primary_ids)},
        "exclusions": {"held_appointment_rows": len(app["held_rows"]), "held_appointment_queue_items": app["counts"]["held_queue_items"], "vacancies": len(app["vacancies"]),
            "procurement_open_source_records": len(procurement["unresolved"]), "total_existing_open_review_items": len(basis["ingest_audit"]["open_review_items"]),
            "new_audit_gaps_written_to_canonical_queue": False},
        "evidence_catalogue": catalogue, "canonical_database_connected": False, "canonical_writes": 0, "deployment_performed": False,
        "limits": ["Frozen 1 October 2026 corpus only; no live database check or fresh source research.",
            "Primary position claimants are distinct from institutions with historical reform roles. A mandate is not a submission stance.",
            "Contextual body-parent metadata is not a canonical relationship or an identity equivalence.",
            "Co-presence in a profile implies neither common timing nor a causal connection. Preserve every record's original dates.",
            "No fuzzy or same-name identity resolution, path traversal, held-record release, app prototype or MCP activation."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    value = audit(load_basis())
    target = HERE / "cross-domain-audit.json"
    content = encoded(value)
    if args.check:
        require(target.read_bytes() == content, "Audit output differs from recomputation")
    elif target.exists():
        require(target.read_bytes() == content, "Existing audit differs; create a successor")
    else:
        target.write_bytes(content)
    print(json.dumps({"status": "verified" if args.check else "written", "primary_counts": {k: v["count"] for k, v in value["primary_populations"].items()},
        "primary_exact_matches": sum(r["count"] for r in value["primary_exact_id_intersections"]), "reform_context_bridges": len(value["existing_cross_domain_bridges"]),
        "contextual_parents": sum(bool(r["contextual_parent"]) for r in value["body_context_audit"]), "exclusions": value["exclusions"]}))


if __name__ == "__main__":
    main()
