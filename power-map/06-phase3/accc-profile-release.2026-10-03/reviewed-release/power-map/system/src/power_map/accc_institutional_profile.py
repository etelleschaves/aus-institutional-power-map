"""Approved ACCC-only offline composition; no database, fetch, identity or path query."""
import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from .institutional_profile import load_basis as load_apra_basis
from .db import POWER_MAP_ROOT
from .source_links import source_link

ROOT = POWER_MAP_ROOT.parent
APP = POWER_MAP_ROOT / "apps/accc-institutional-profile"
SHARED = POWER_MAP_ROOT / "apps/institutional-profile"
AUDIT = POWER_MAP_ROOT / "06-phase3/cross-domain-audit.2026-10-03"
APPROVAL = POWER_MAP_ROOT / "06-phase3/accc-profile-approval.2026-10-03.json"
SCHEMA = POWER_MAP_ROOT / "06-phase3/contracts/accc-institutional-profile.v0.1.0.schema.json"
ACCC = "ent-6c4ca66180de59919755e0b34b3c695b"
BODY = "ent-a18cc45239c55f06863bd18f441af86c"
SNAPSHOT = "764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483"
EMPTY_REFORM = "No matching verified reform-context record for this canonical ID under the audited rules in the frozen corpus."
ROLE_SEMANTICS = "Associate member is a distinct reviewed role, not full commissioner status. No member inherits the organisation\'s contracts, functions or positions."
EMPTY_POSITIONS = "No verified position claim for this canonical ID in the selected 2026 corpus."


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load_basis():
    values, audit, _ = load_apra_basis()  # Read-only verification of the preserved audit/input chain.
    approval = json.loads(APPROVAL.read_bytes())
    require(approval["status"] == "approved_bounded_local_implementation" and approval["approval_origin"] == "explicit_user_authorization", "Missing ACCC authority")
    scope = approval["scope"]
    require(scope["organisation_id"] == ACCC and scope["body_id"] == BODY and scope["snapshot_sha256"] == SNAPSHOT, "Unexpected ACCC scope")
    for entry in approval["preserved_predecessors"]:
        path = (ROOT / entry["path"]).resolve()
        require(path.is_relative_to(ROOT) and digest(path) == entry["sha256"], "Predecessor lock drift")
        if path.name.endswith("-lock.json"):
            for item in json.loads(path.read_bytes())["files"]:
                require(digest(ROOT / item["path"]) == item["sha256"], "Preserved packet drift")
    release = json.loads((POWER_MAP_ROOT / "06-phase3/apra-profile-release.2026-10-03/release-verification.json").read_bytes())
    # Navigation documents may receive successor updates; APRA implementation must not.
    for item in release["working_file_fingerprints"]:
        if item["path"] not in {"power-map/Phase_3_index.md", "Australian_institutional_power_map_implementation_plan.md"}:
            require(digest(ROOT / item["path"]) == item["sha256"], "APRA working implementation drift")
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

    context = next(b for b in audit["body_context_audit"] if b["body"]["entity_id"] == BODY)
    scope = approval["scope"]
    require(context["contextual_parent"]["entity_id"] == ACCC, "Audited organisation drift")
    require(context["parent_procurement_notice_ids"] == scope["procurement_notice_ids"] and
            context["reviewed_appointment_row_ids"] == scope["reviewed_appointment_row_ids"] and
            context["held_appointment_row_ids"] == scope["excluded_held_row_ids"], "Approved cohort drift")
    reform_ids = sorted(c["reform"]["entity_id"] for c in audit["reform_contexts"])
    require(len(reform_ids) == 2 and all(ACCC not in c["entity_ids"] for c in audit["reform_contexts"]), "Audited reform context changed")
    active = lambda r: r["review_status"] == "verified" and r.get("superseded_at") is None
    matching_roles = [r for r in t["relationships"] if active(r) and r["reform_id"] in reform_ids and ACCC in (r["subject_id"], r["object_id"])]
    event_ids = {r["event_id"] for r in t["event_reforms"] if r["reform_id"] in reform_ids and active(tables["event"][r["event_id"]])}
    matching_events = [r for r in t["event_participants"] if r["entity_id"] == ACCC and r["event_id"] in event_ids]
    require(not matching_roles and not matching_events, "Reform context no longer empty; successor required")
    held = [r for r in values["appointments"]["held_rows"] if r["body_id"] == BODY]
    require(sorted(r["row_id"] for r in held) == scope["excluded_held_row_ids"] and len(held) == 2, "Held cohort changed")
    require(all(r["held"] and r["canonical"] is None and r["interval"] is None for r in held), "Held row promoted")
    notices = []
    for r in values["procurement"]["contracts"]:
        if r["agencyId"] != ACCC:
            continue
        relationship = tables["relationship"][r["relationshipId"]]
        event = tables["event"][r["eventId"]]
        require(relationship["subject_id"] == ACCC and relationship["object_id"] == r["supplierId"] and relationship["predicate"] == "PROCURES_FROM", "Contract endpoint drift")
        require(event["attributes"]["CN_ID"] == r["contractNoticeId"] and event["attributes"]["reported_value_aud"] == r["reportedValueAud"], "Notice/value drift")
        require([event["event_date"], event["event_end_date"]] == [r["startDate"], r["endDate"]], "Contract date drift")
        require(any(x["event_id"] == r["eventId"] and x["relationship_id"] == r["relationshipId"] for x in t["relationship_events"]), "Missing contract basis event")
        notices.append({"notice_id": r["contractNoticeId"], "agency_id": ACCC, "supplier": entity(r["supplierId"]),
            "description": r["description"], "category": r["category"], "start_date": r["startDate"], "end_date": r["endDate"],
            "publish_date": r["publishDate"], "reported_value_aud": r["reportedValueAud"], "standing_offer_id": r["standingOfferId"],
            "event_record": record("event", r["eventId"]), "relationship_record": record("relationship", r["relationshipId"]), "source_row": r["sourceRow"]})
    require(sorted(n["notice_id"] for n in notices) == scope["procurement_notice_ids"], "Audited notice population drift")

    body_review = next(b for b in values["body_review"]["bodies"] if b["proposed_id"] == BODY)
    context = next(b for b in audit["body_context_audit"] if b["body"]["entity_id"] == BODY)
    require(body_review["parent_canonical_id"] == ACCC and not context["existing_parent_relationship_ids"], "Review-context drift")
    require(not any({r["subject_id"], r["object_id"]} == {ACCC, BODY} for r in t["relationships"]), "New parent edge outside approved snapshot")
    rows = []
    for row in values["appointments"]["reviewed_rows"]:
        if row["body_id"] != BODY:
            continue
        c = row["canonical"]; relationship = tables["relationship"][c["relationship_id"]]
        require(not row["held"] and c["predicate"] == "MEMBER_OF" and relationship["object_id"] == BODY and relationship["subject_id"] == c["person_id"], "Commission membership drift")
        require(row["interval"] == {"from": relationship["valid_from"], "to": relationship["valid_to"]}, "Commission term drift")
        event = tables["event"][c["event_id"]]
        require(row["row_id"] not in scope["excluded_held_row_ids"], "Held row in reviewed selection")
        require(row["role"] == relationship["qualifiers"]["recommended_role"] == event["attributes"]["recommended_role"], "Appointment role drift")
        require(event["event_type"] == "appointment" and [event["event_date"], event["event_end_date"]] == [row["interval"]["from"], row["interval"]["to"]], "Appointment event date/type drift")
        require(event["attributes"]["source_cells"] == row["source"]["cells"] and relationship["qualifiers"]["evidence_anchor"]["row_id"] == row["row_id"], "Appointment source row drift")
        require(any(x["event_id"] == c["event_id"] and x["relationship_id"] == c["relationship_id"] for x in t["relationship_events"]), "Missing appointment basis event")
        rows.append({"row_id": row["row_id"], "person": entity(c["person_id"]), "body_id": BODY, "role": row["role"],
            "term": deepcopy(row["interval"]), "source_cells": row["source"]["cells"], "source_url": row["source"]["url"], "source_locator": row["source"]["locator"],
            "source_row_sha256": row["source"]["row_sha256"], "review_assessment": row["review_assessment"], "research_rationale": row["research_rationale"],
            "identity_rationale": row["identity_rationale"], "event_record": record("event", c["event_id"]), "membership_record": record("relationship", c["relationship_id"])})
    require(sorted(r["row_id"] for r in rows) == context["reviewed_appointment_row_ids"], "Commission cohort drift")
    positions = [c for c in t["claims"] if c["claimant_id"] == ACCC and c["reform_id"] == values["positions"]["reform"]["reformId"] and c["review_status"] == "verified"]
    require(not positions, "ACCC positions changed; successor required")
    require(len(notices) == 18 and len(rows) == 13 and len({n["relationship_record"]["id"] for n in notices}) == 18, "Bounded counts changed")
    model = {"schema_version": "0.1.0", "result_kind": "bounded_institutional_profile", "canonical_record": False,
        "provenance": {"snapshot_date": values["snapshot"]["snapshot_date"], "snapshot_sha256": SNAPSHOT, "approval_sha256": digest(APPROVAL),
            "audit_sha256": digest(AUDIT / "cross-domain-audit.json"),
            "source_fingerprints": audit["source_fingerprints"]},
        "organisation": entity(ACCC), "historical_reform": {"reform_ids_searched": reform_ids, "relationships": [], "events": [], "message": EMPTY_REFORM},
        "procurement": {"notices": sorted(notices, key=lambda x: x["notice_id"]), "relationship_count": len({n["relationship_record"]["id"] for n in notices}),
            "value_semantics": "Reported AusTender notice value; not actual expenditure, payment, revenue, profit or influence."},
        "positions_2026": {"reform_id": values["positions"]["reform"]["reformId"], "claims": [], "message": EMPTY_POSITIONS},
        "body_review_context": {"kind": "review_metadata_only_not_canonical_relationship", "canonical_relationship": False,
            "excluded_held_row_ids": deepcopy(scope["excluded_held_row_ids"]), "role_semantics": ROLE_SEMANTICS,
            "body": entity(BODY), "rationale": body_review["rationale"], "review_assessment": body_review["p_review"]["assessment"],
            "review_path": "../../09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json", "rows": sorted(rows, key=lambda x: x["person"]["name"])},
        "exclusions": audit["exclusions"],
        "limits": ["Frozen 1 October 2026 research corpus; not a live register or complete institutional profile.",
            "Sections share an organisation identifier, not a causal connection or common purpose. Contracts are not asserted to implement the reform.",
            "Empty reform and position sections describe only this selected corpus, not an absence of statutory powers, activity or views elsewhere.",
            "The Commission is a separate decision-making arrangement, not a corporate board or a new legal person. Its contextual review reference is not a canonical parent edge.",
            ROLE_SEMANTICS,
            "Dates retain their record-specific meaning. Declared appointment terms do not guarantee actual tenure; no global as-of filter or cross-domain overlap is calculated.",
            "P is the agent-assisted reviewer role; actual user approval is recorded separately. No independent human review is claimed.",
            "No canonical writes, identity decisions, hold releases, source acquisition or deployment."]}
    validate(model)
    return model


def render(model):
    # All UI data is inserted with textContent; escape HTML-significant JSON too.
    data = encode(model).decode().replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = (APP / "template.html").read_text()
    for key, text in [("STYLE", (SHARED / "style.css").read_text()), ("DATA", data), ("CORE", (SHARED / "core.js").read_text()), ("UI", (APP / "browser.js").read_text())]:
        html = html.replace("{{" + key + "}}", text)
    return html.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    model = build_model(*load_basis())
    artifacts = {"data/accc-profile.v0.1.0.json": encode(model), "index.html": render(model)}
    sources = [Path(__file__), Path(__file__).with_name("institutional_profile.py"), Path(__file__).with_name("source_links.py"), SCHEMA, APPROVAL, *[APP / n for n in ("template.html", "browser.js")], *[SHARED / n for n in ("style.css", "core.js")]]
    report = {"version": "0.1.0", "counts": {"historical_relationships": 0, "historical_events": 0, "procurement_notices": 18, "procurement_relationships": 18, "positions_2026": 0, "separate_commission_rows": 13, "excluded_commission_holds": 2},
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
