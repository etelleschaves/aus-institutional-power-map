"""Approved APRA-only offline composition; no database, fetch, identity or path query."""
import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from .appointments_browser import load_inputs
from .appointments_overlap import verify_approval as verify_overlap_approval
from .db import POWER_MAP_ROOT
from .source_links import source_link

ROOT = POWER_MAP_ROOT.parent
APP = POWER_MAP_ROOT / "apps/institutional-profile"
AUDIT = POWER_MAP_ROOT / "06-phase3/cross-domain-audit.2026-10-03"
APPROVAL = POWER_MAP_ROOT / "06-phase3/apra-profile-approval.2026-10-03.json"
SCHEMA = POWER_MAP_ROOT / "06-phase3/contracts/apra-institutional-profile.v0.1.0.schema.json"
APRA = "ent-2fce6be6cb3557e0b5e94ebe91d9c61c"
BOARD = "ent-c8c185f2313b5cc5b6af6c3d5c7d3be1"
SNAPSHOT = "764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483"
EMPTY_POSITIONS = "No verified position claim for this canonical ID in the selected 2026 corpus."


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load_basis():
    load_inputs()  # Preserved 95-file appointment basis, including applied receipts.
    verify_overlap_approval()  # Preserved original approval/review history.
    approval = json.loads(APPROVAL.read_bytes())
    require(approval["status"] == "approved_bounded_local_implementation" and approval["approval_origin"] == "explicit_user_authorization", "Missing local authority")
    scope = approval["scope"]
    require(scope["organisation_id"] == APRA and scope["board_context_id"] == BOARD and scope["optional_ACCC_comparator"] == "deferred", "Unexpected scope")
    require(digest(ROOT / scope["path"]) == scope["sha256"] and digest(ROOT / scope["audit_lock_path"]) == scope["audit_lock_sha256"], "Approved scope/audit lock drift")
    lock = json.loads((ROOT / scope["audit_lock_path"]).read_bytes())
    for entry in lock["files"]:
        path = (ROOT / entry["path"]).resolve()
        require(path.is_relative_to(ROOT) and digest(path) == entry["sha256"], "Audit packet drift")
    audit = json.loads((AUDIT / "cross-domain-audit.json").read_bytes())
    values = {}
    for entry in audit["source_fingerprints"]:
        path = (ROOT / entry["path"]).resolve()
        require(path.is_relative_to(ROOT) and digest(path) == entry["sha256"], "Audited input drift")
        values[entry["key"]] = json.loads(path.read_bytes())
    require(audit["snapshot_sha256"] == SNAPSHOT, "Unexpected snapshot")
    return values, audit, approval


def validate(model):
    Draft202012Validator(json.loads(SCHEMA.read_bytes()), format_checker=FormatChecker()).validate(model)


def build_model(values, audit, approval):
    t = values["snapshot"]["tables"]
    tables = {"entity": {r["entity_id"]: r for r in t["entities"]}, "event": {r["event_id"]: r for r in t["events"]},
              "relationship": {r["relationship_id"]: r for r in t["relationships"]}}
    anchors = {r["anchor_id"]: r for r in t["evidence_anchors"]}
    sources = {r["evidence_source_id"]: r for r in t["evidence_sources"]}
    links = defaultdict(list)
    for link in t["record_evidence"]:
        links[(link["record_kind"], link["record_id"])].append(link)

    def record(kind, rid):
        row = tables[kind][rid]
        require(row["review_status"] == "verified" and row.get("superseded_at") is None, "Ineligible canonical backing record")
        evidence = []
        for link in sorted(links[(kind, rid)], key=lambda x: x["anchor_id"]):
            a, s = anchors[link["anchor_id"]], sources[link["evidence_source_id"]]
            require(a["evidence_source_id"] == s["evidence_source_id"], "Misattributed source")
            evidence.append({"anchor_id": a["anchor_id"], "source_id": s["evidence_source_id"], "title": s["title"],
                "url": source_link(s["canonical_url"], a["locator"]), "publisher": s["publisher"], "locator": a["locator"], "paraphrase": a["paraphrase"],
                "retrieved_at": s["retrieved_at"], "published_at": s["published_at"], "source_review_status": s["review_status"],
                "snapshot_status": s["snapshot_status"], "content_hash": s["content_hash"]})
        require(evidence, "Backing record has no evidence")
        directory = {"entity": "entities", "event": "events", "relationship": "relationships"}[kind]
        note = f"../../07-obsidian/generated/{directory}/{rid}.md"
        require((APP / note).resolve().is_relative_to(POWER_MAP_ROOT / "07-obsidian/generated") and (APP / note).is_file(), "Missing canonical note")
        return {"kind": kind, "id": rid, "review_status": row["review_status"], "confidence": row["confidence"], "note_path": note, "evidence": evidence}

    def entity(eid):
        r = tables["entity"][eid]
        return {"id": eid, "name": r["canonical_name"], "type": r["entity_type"], "record": record("entity", eid),
            "identifiers": sorted([{k: i[k] for k in ("system", "value", "valid_from", "valid_to")} for i in t["external_identifiers"] if i["entity_id"] == eid], key=lambda x: (x["system"], x["value"]))}

    require(len(audit["existing_cross_domain_bridges"]) == 1, "Bridge population changed")
    bridge = audit["existing_cross_domain_bridges"][0]
    require(bridge["entity"]["entity_id"] == APRA, "Unexpected bridge organisation")
    roles = []
    for reference in bridge["reform_relationships"]:
        r = tables["relationship"][reference["record_id"]]
        require(r["subject_id"] == APRA and r["reform_id"] == bridge["reform_id"], "Reform endpoint drift")
        roles.append({"record": record("relationship", r["relationship_id"]), "predicate": r["predicate"], "subject_id": r["subject_id"],
            "object": entity(r["object_id"]), "valid_from": r["valid_from"], "valid_to": r["valid_to"], "assertion_type": r["assertion_type"],
            "functions": [r["qualifiers"]["function"]] if "function" in r["qualifiers"] else r["qualifiers"]["functions"]})
    events = []
    for reference in bridge["reform_events"]:
        r = tables["event"][reference["record_id"]]
        require(any(e["event_id"] == r["event_id"] and e["reform_id"] == bridge["reform_id"] for e in t["event_reforms"]), "Missing explicit reform link")
        roles_here = sorted(p["role"] for p in t["event_participants"] if p["event_id"] == r["event_id"] and p["entity_id"] == APRA)
        require(roles_here == reference["roles"], "Event participation drift")
        events.append({"record": record("event", r["event_id"]), "name": r["name"], "description": r["description"], "event_type": r["event_type"],
            "event_date": r["event_date"], "event_end_date": r["event_end_date"], "roles": roles_here})

    notices = []
    for r in values["procurement"]["contracts"]:
        if r["agencyId"] != APRA:
            continue
        relationship = tables["relationship"][r["relationshipId"]]
        event = tables["event"][r["eventId"]]
        require(relationship["subject_id"] == APRA and relationship["object_id"] == r["supplierId"] and relationship["predicate"] == "PROCURES_FROM", "Contract endpoint drift")
        require(event["attributes"]["CN_ID"] == r["contractNoticeId"] and event["attributes"]["reported_value_aud"] == r["reportedValueAud"], "Notice/value drift")
        require([event["event_date"], event["event_end_date"]] == [r["startDate"], r["endDate"]], "Contract date drift")
        require(any(x["event_id"] == r["eventId"] and x["relationship_id"] == r["relationshipId"] for x in t["relationship_events"]), "Missing contract basis event")
        notices.append({"notice_id": r["contractNoticeId"], "agency_id": APRA, "supplier": entity(r["supplierId"]),
            "description": r["description"], "category": r["category"], "start_date": r["startDate"], "end_date": r["endDate"],
            "publish_date": r["publishDate"], "reported_value_aud": r["reportedValueAud"], "standing_offer_id": r["standingOfferId"],
            "event_record": record("event", r["eventId"]), "relationship_record": record("relationship", r["relationshipId"]), "source_row": r["sourceRow"]})
    require(sorted(n["notice_id"] for n in notices) == sorted(n["contract_notice_id"] for n in bridge["procurement_notices"]), "Audited notice population drift")

    body_review = next(b for b in values["body_review"]["bodies"] if b["proposed_id"] == BOARD)
    context = next(b for b in audit["body_context_audit"] if b["body"]["entity_id"] == BOARD)
    require(body_review["parent_canonical_id"] == APRA and not context["existing_parent_relationship_ids"], "Review-context drift")
    require(not any({r["subject_id"], r["object_id"]} == {APRA, BOARD} for r in t["relationships"]), "New parent edge outside approved snapshot")
    rows = []
    for row in values["appointments"]["reviewed_rows"]:
        if row["body_id"] != BOARD:
            continue
        c = row["canonical"]; relationship = tables["relationship"][c["relationship_id"]]
        require(not row["held"] and c["predicate"] == "MEMBER_OF" and relationship["object_id"] == BOARD and relationship["subject_id"] == c["person_id"], "Board membership drift")
        require(row["interval"] == {"from": relationship["valid_from"], "to": relationship["valid_to"]}, "Board term drift")
        rows.append({"row_id": row["row_id"], "person": entity(c["person_id"]), "body_id": BOARD, "role": row["role"],
            "term": deepcopy(row["interval"]), "source_cells": row["source"]["cells"], "source_url": row["source"]["url"], "source_locator": row["source"]["locator"],
            "source_row_sha256": row["source"]["row_sha256"], "review_assessment": row["review_assessment"], "research_rationale": row["research_rationale"],
            "identity_rationale": row["identity_rationale"], "event_record": record("event", c["event_id"]), "membership_record": record("relationship", c["relationship_id"])})
    require(sorted(r["row_id"] for r in rows) == context["reviewed_appointment_row_ids"], "Board cohort drift")
    positions = [c for c in t["claims"] if c["claimant_id"] == APRA and c["reform_id"] == values["positions"]["reform"]["reformId"] and c["review_status"] == "verified"]
    require(not positions, "APRA positions changed; successor required")
    require(len(roles) == len(events) == 2 and len(notices) == 10 and len(rows) == 4, "Bounded counts changed")
    model = {"schema_version": "0.1.0", "result_kind": "bounded_institutional_profile", "canonical_record": False,
        "provenance": {"snapshot_date": values["snapshot"]["snapshot_date"], "snapshot_sha256": SNAPSHOT, "approval_sha256": digest(APPROVAL),
            "audit_sha256": digest(AUDIT / "cross-domain-audit.json"), "scope_sha256": approval["scope"]["sha256"],
            "source_fingerprints": audit["source_fingerprints"]},
        "organisation": entity(APRA), "historical_reform": {"reform": entity(bridge["reform_id"]), "relationships": sorted(roles, key=lambda x: x["record"]["id"]), "events": sorted(events, key=lambda x: x["event_date"])},
        "procurement": {"notices": sorted(notices, key=lambda x: x["notice_id"]), "relationship_count": len({n["relationship_record"]["id"] for n in notices}),
            "value_semantics": "Reported AusTender notice value; not actual expenditure, payment, revenue, profit or influence."},
        "positions_2026": {"reform_id": values["positions"]["reform"]["reformId"], "claims": [], "message": EMPTY_POSITIONS},
        "board_review_context": {"kind": "review_metadata_only_not_canonical_relationship", "canonical_relationship": False,
            "body": entity(BOARD), "rationale": body_review["rationale"], "review_assessment": body_review["p_review"]["assessment"],
            "review_path": "../../09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json", "rows": sorted(rows, key=lambda x: x["person"]["name"])},
        "exclusions": audit["exclusions"],
        "limits": ["Frozen 1 October 2026 research corpus; not a live register or complete institutional profile.",
            "Sections share an organisation identifier, not a causal connection or common purpose. Contracts are not asserted to implement the reform.",
            "Historical reform roles do not establish a 2026 submission stance.",
            "The Executive Board is a separate arrangement. Its contextual review reference is not a canonical parent edge or a transfer of powers, contracts or positions to members.",
            "Dates retain their record-specific meaning. Declared appointment terms do not guarantee actual tenure; no global as-of filter or cross-domain overlap is calculated.",
            "P is the agent-assisted reviewer role; actual user approval is recorded separately. No independent human review is claimed.",
            "No canonical writes, identity decisions, hold releases, source acquisition or deployment."]}
    validate(model)
    return model


def render(model):
    # All UI data is inserted with textContent; escape HTML-significant JSON too.
    data = encode(model).decode().replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = (APP / "template.html").read_text()
    for key, text in [("STYLE", (APP / "style.css").read_text()), ("DATA", data), ("CORE", (APP / "core.js").read_text()), ("UI", (APP / "browser.js").read_text())]:
        html = html.replace("{{" + key + "}}", text)
    return html.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    model = build_model(*load_basis())
    artifacts = {"data/apra-profile.v0.1.0.json": encode(model), "index.html": render(model)}
    sources = [Path(__file__), Path(__file__).with_name("source_links.py"), SCHEMA, APPROVAL, *[APP / n for n in ("template.html", "style.css", "core.js", "browser.js")]]
    report = {"version": "0.1.0", "counts": {"historical_relationships": 2, "historical_events": 2, "procurement_notices": 10, "procurement_relationships": 10, "positions_2026": 0, "separate_board_rows": 4},
        "artifacts": [{"path": p, "sha256": sha256(data).hexdigest()} for p, data in artifacts.items()],
        "implementation": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in sources],
        "canonical_database_connected": False, "canonical_writes": 0, "deployment_performed": False}
    artifacts["build-verification.json"] = encode(report)
    for relative, content in artifacts.items():
        destination = APP / relative
        if args.check:
            require(destination.read_bytes() == content, "Non-deterministic artifact: " + relative)
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
    print(json.dumps({"status": "verified" if args.check else "built", "counts": report["counts"]}))


if __name__ == "__main__":
    main()
