"""Build the bounded offline appointments browser. No database or network access.

Canonical facts come only from the locked snapshot. Research/review annotations
and unresolved rows are explicitly separate; this cannot approve or apply rows.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from .appointments_apply import canonical_rows, ownership
from .appointments_ingest import normalized
from .db import POWER_MAP_ROOT
from .source_links import source_link

ROOT = POWER_MAP_ROOT.parent
APP = POWER_MAP_ROOT / "apps/appointments-browser"
CONTRACT = POWER_MAP_ROOT / "06-phase3/contracts/appointments-browser.v0.1.0.schema.json"
OUTPUTS = "power-map/09-appointments-interlocks/review/outputs/"
REFRESH = "power-map/06-phase3/local-refresh.2026-10-01/"
INPUTS = {
    "snapshot": REFRESH + "canonical-snapshot.json",
    "audit": REFRESH + "ingest-audit.json",
    "manifest": OUTPUTS + "appointments-approval.2026-10-01/appointments-application-manifest.approved.json",
    "receipt": OUTPUTS + "appointments-applied.2026-10-01/appointments-application-receipt.json",
    "review": OUTPUTS + "p-review.2026-10-01/p-review.json",
    "bundle": OUTPUTS + "appointments-ingest.2026-10-01/appointments-staging-bundle.json",
}
LOCKS = [
    REFRESH + "local-refresh-lock.json",
    OUTPUTS + "appointments-applied.2026-10-01/appointments-applied-lock.json",
    OUTPUTS + "appointments-approval.2026-10-01/appointments-approval-lock.json",
    OUTPUTS + "p-review.2026-10-01/p-review-lock.json",
]
SNAPSHOT_SHA = "764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483"
MANIFEST_SHA = "c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281"
MANIFEST_ID = "man-8df9e805ba6759c88eba0bf05fdf35a4"
EXPECTED_COUNTS = {"occupied_source_rows": 42, "reviewed_rows": 36, "reviewed_people": 33,
                   "bodies": 5, "held_rows": 6, "held_queue_items": 18,
                   "vacancies": 2, "canonical_evidence_links": 298}
LIMITS = [
    "A frozen five-page Directory/OAR pilot, not a complete current or historical census.",
    "Terms are reviewed register declarations, not proof of uninterrupted or future tenure. Date matching includes both endpoints.",
    "The Monetary Policy Board capture has seven occupied Directory rows; official evidence reviewed for this capture lists nine members. Omitted members are not silently added.",
    "Held source dates, including 2099 endpoints, are unresolved values and are excluded from date calculations.",
    "MEMBER_OF is declared membership only: no directorship, appointment authority, coordination, causation or influence is inferred.",
    "P's review was agent-assisted. Actual user approval and exact-hash application confirmation are separate; no independent human signature is asserted.",
    "Source registration review status is preserved independently of canonical record review status. Reference-only sources have no archived content hash.",
    "Offline, read-only projection: no database connection, remote service, hosted route or MCP deployment.",
]


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_locks(root=ROOT):
    """Verify the transitive frozen basis, without touching mutable navigation."""
    visited, files = set(), {}

    def visit(relative):
        if relative in visited:
            return
        visited.add(relative)
        path = (root / relative).resolve()
        require(path.is_relative_to(root.resolve()), "Lock escapes workspace")
        lock = json.loads(path.read_bytes())
        files[relative] = sha256(path.read_bytes()).hexdigest()
        for item in lock["files"]:
            target = (root / item["path"]).resolve()
            require(target.is_relative_to(root.resolve()), "Locked file escapes workspace")
            digest = sha256(target.read_bytes()).hexdigest()
            require(digest == item["sha256"], f"Frozen input changed: {item['path']}")
            files[item["path"]] = digest
            if target.name.endswith("-lock.json"):
                visit(item["path"])

    for relative in LOCKS:
        visit(relative)
    return [{"path": p, "sha256": h} for p, h in sorted(files.items())]


def load_inputs():
    locks = verify_locks()
    values, hashes = {}, {}
    for name, relative in INPUTS.items():
        raw = (ROOT / relative).read_bytes()
        values[name], hashes[name] = json.loads(raw), sha256(raw).hexdigest()
    require(hashes["snapshot"] == SNAPSHOT_SHA, "Unexpected snapshot")
    require(hashes["manifest"] == MANIFEST_SHA, "Unexpected approved manifest")
    return values, hashes, locks


def build_model(values, hashes):
    snapshot, manifest, receipt, review, bundle, audit = (values[k] for k in
        ("snapshot", "manifest", "receipt", "review", "bundle", "audit"))
    tables = snapshot["tables"]
    require(receipt["status"] == "applied" and receipt["manifest_id"] == manifest["manifest_id"] == MANIFEST_ID
            and receipt["manifest_sha256"] == hashes["manifest"] == MANIFEST_SHA, "Receipt/manifest mismatch")
    require(hashes["snapshot"] == SNAPSHOT_SHA, "Snapshot hash mismatch")
    require(receipt["approval"] == manifest["approval"], "Approval mismatch")
    require(manifest["approval"]["approval_origin"] == "explicit_user_authorization"
            and not manifest["approval"]["independent_human_review_asserted"], "Approval provenance changed")
    # Compare every applied canonical row, including participant/relationship links,
    # against the frozen snapshot; never reconstruct canonical facts from review text.
    expected, owned = canonical_rows(manifest, receipt["applied_at"]), ownership(manifest)
    for table, rows in expected.items():
        if table == "identity_resolutions":  # Receipt, not part of the canonical snapshot export.
            continue
        field, ids = owned[table]
        actual = [r for r in tables[table] if r[field] in ids]
        require(sorted(encode(normalized(r)) for r in rows) == sorted(encode(normalized(r)) for r in actual),
                f"Canonical projection mismatch: {table}")
    require(set(receipt["target_ids"]) == {a["target_id"] for a in manifest["draft"]["actions"]}, "Receipt targets changed")
    entities = {r["entity_id"]: r for r in tables["entities"]}
    events = {r["event_id"]: r for r in tables["events"]}
    relationships = {r["relationship_id"]: r for r in tables["relationships"]}
    sources = {r["evidence_source_id"]: r for r in tables["evidence_sources"]}
    anchors = {r["anchor_id"]: r for r in tables["evidence_anchors"]}
    canonical_links = sorted(expected["record_evidence"], key=lambda r: (r["record_id"], r["anchor_id"]))
    per_record, used_anchors = defaultdict(set), set()
    for link in canonical_links:
        require(anchors[link["anchor_id"]]["evidence_source_id"] == link["evidence_source_id"], "Evidence source/anchor mismatch")
        per_record[link["record_id"]].add(link["anchor_id"])
        used_anchors.add(link["anchor_id"])

    bodies = []
    for b in review["bodies"]:
        entity = entities[b["proposed_id"]]
        require(entity["entity_type"] == "arrangement" and entity["canonical_name"] == b["recommended_name"], "Body mapping mismatch")
        bodies.append({"page_id": b["page_id"], "entity_id": entity["entity_id"], "name": entity["canonical_name"],
            "entity_type": entity["entity_type"], "rationale": b["rationale"], "review_assessment": b["p_review"]["assessment"],
            "evidence_anchor_ids": sorted(per_record[entity["entity_id"]])})
    by_page = {b["page_id"]: b for b in bodies}
    staged = {r["source_record_id"]: r for r in bundle["records"]}
    queue = {r["queue_item_id"]: r for r in audit["open_review_items"]}
    held_ids = {e["queue_item_id"] for e in manifest["draft"]["excluded"]}
    review_held_ids, reviewed_rows, held_rows = set(), [], []
    for r in review["rows"]:
        p = r["p_review"]
        require(p["actual_actor"] == "assistant" and p["reviewer_role"] == "P" and not p["independent_human_signoff"], "Review attribution changed")
        payloads = [staged[s["source_record_id"]]["payload"] for s in r["staged_items"]]
        research = payloads[0]["research_recommendation"]
        require(all(v["row_id"] == r["row_id"] and v["hold"] == r["held"] for v in payloads), "Staged row mapping mismatch")
        require(research["recommended_interval"] == r["recommended_interval"]
                and research["recommended_name"] == r["recommended_name"], "Review/research drift")
        identity = [g for g in review["identity_groups"] if r["row_id"] in g["row_ids"]]
        row = {"row_id": r["row_id"], "page_id": r["page_id"], "row_number": r["row_number"],
            "body_id": by_page[r["page_id"]]["entity_id"], "name": r["recommended_name"], "role": r["recommended_role"],
            "held": r["held"], "interval": None, "canonical": None,
            "source": {"url": r["source_url"], "profile_url": r["source_person_profile"], "locator": r["source_locator"],
                "cells": r["source_cells"], "row_sha256": r["source_row_sha256"], "original_interval": r["original_interval"]},
            "research_rationale": research["rationale"], "identity_rationale": research["identity_rationale"],
            "identity_group_assessment": "\n".join(g["p_review"]["assessment"] for g in identity),
            "review_verdict": p["verdict"], "review_assessment": p["assessment"],
            "release_condition": r["release_condition"], "staged_items": deepcopy(r["staged_items"])}
        if r["held"]:
            require(not r["targets"] and r["recommended_interval"] is None, "Held row has canonical targets or usable dates")
            row_anchors = set()
            for item, payload in zip(r["staged_items"], payloads):
                q = queue.get(item["queue_item_id"])
                require(q is not None and q["status"] == "open" and q["source_record_id"] == item["source_record_id"], "Held queue item no longer open")
                review_held_ids.add(item["queue_item_id"])
                for e in payload["evidence_links"]:
                    require(anchors[e["anchor_id"]]["evidence_source_id"] == e["evidence_source_id"], "Held evidence mismatch")
                    row_anchors.add(e["anchor_id"])
            row["evidence_anchor_ids"] = sorted(row_anchors)
            held_rows.append(row)
        else:
            target = r["targets"]
            person, event, rel = entities[target["entity"]], events[target["event"]], relationships[target["relationship"]]
            require(rel["subject_id"] == person["entity_id"] and rel["object_id"] == row["body_id"], "Appointment endpoints changed")
            require(person["canonical_name"] == row["name"] and event["attributes"]["recommended_role"] == row["role"], "Canonical name/role mismatch")
            require(event["attributes"]["evidence_anchor"]["row_id"] == row["row_id"] and event["attributes"]["source_cells"] == row["source"]["cells"], "Original source mismatch")
            row["interval"] = {"from": rel["valid_from"], "to": rel["valid_to"]}
            require(row["interval"] == r["recommended_interval"] == {"from": event["event_date"], "to": event["event_end_date"]}, "Term mismatch")
            row["canonical"] = {"person_id": person["entity_id"], "event_id": event["event_id"], "relationship_id": rel["relationship_id"],
                "predicate": rel["predicate"], "assertion_type": rel["assertion_type"], "review_status": rel["review_status"],
                "confidence": rel["confidence"], "date_semantics": rel["qualifiers"]["date_semantics"]}
            row["evidence_anchor_ids"] = sorted(set().union(*(per_record[t] for t in target.values())))
            reviewed_rows.append(row)
        used_anchors.update(row["evidence_anchor_ids"])
    require(review_held_ids == held_ids and len(held_ids) == 18, "Held population mismatch")
    evidence = []
    for aid in sorted(used_anchors):
        a = anchors[aid]
        s = sources[a["evidence_source_id"]]
        evidence.append({"anchor_id": aid, "source_id": s["evidence_source_id"], "title": s["title"], "publisher": s["publisher"],
            "url": source_link(s["canonical_url"], a["locator"]), "locator": a["locator"], "paraphrase": a["paraphrase"],
            "retrieved_at": s["retrieved_at"], "published_at": s["published_at"], "source_review_status": s["review_status"],
            "snapshot_status": s["snapshot_status"], "content_hash": s["content_hash"]})
    vacancies = [{"row_id": v["row_id"], "page_id": v["page_id"], "role_as_reported": v["source_row"]["cells"][0],
        "url": v["source_url"], "locator": v["source_locator"], "row_sha256": v["row_sha256"]} for v in manifest["draft"]["vacancy_ledger"]]
    counts = {"occupied_source_rows": len(review["rows"]), "reviewed_rows": len(reviewed_rows),
        "reviewed_people": len({r["canonical"]["person_id"] for r in reviewed_rows}), "bodies": len(bodies),
        "held_rows": len(held_rows), "held_queue_items": len(held_ids), "vacancies": len(vacancies), "canonical_evidence_links": len(canonical_links)}
    require(counts == EXPECTED_COUNTS, "Pilot population changed")
    require(len({r["row_id"] for r in reviewed_rows + held_rows}) == 42, "Duplicate source row")
    model = {"schema_version": "0.1.0", "kind": "appointments_browser", "counts": counts,
        "provenance": {"snapshot_date": snapshot["snapshot_date"], "snapshot_sha256": hashes["snapshot"],
            "manifest_id": manifest["manifest_id"], "manifest_sha256": hashes["manifest"], "receipt_sha256": hashes["receipt"],
            "review_sha256": hashes["review"], "applied_at": receipt["applied_at"], "review_actor": "assistant_for_P",
            "approval_origin": "explicit_user_authorization", "independent_human_signoff": False},
        "limits": LIMITS, "bodies": bodies, "reviewed_rows": reviewed_rows, "held_rows": held_rows,
        "vacancies": vacancies, "evidence": evidence, "record_evidence": canonical_links}
    validate_model(model)
    return model


def validate_model(model):
    Draft202012Validator(json.loads(CONTRACT.read_bytes()), format_checker=FormatChecker()).validate(model)


def render(model, source=APP, overlap=None):
    """Single file, safely embedded JSON; all record text is rendered with textContent."""
    from .appointments_overlap import build_inventory
    # Tests can supply a separately validated inventory when probing HTML escaping.
    overlap = overlap if overlap is not None else build_inventory(model)
    template = (source / "template.html").read_text()
    values = {"STYLE": (source / "style.css").read_text(), "CORE": (source / "core.js").read_text(),
              "UI": (source / "browser.js").read_text(),
              "OVERLAP_CORE": (source / "overlap-core.js").read_text(),
              "OVERLAP_UI": (source / "overlap-browser.js").read_text(),
              "OVERLAP_DATA": json.dumps(overlap, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c"),
              "DATA": json.dumps(model, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c")}
    for token, value in values.items():
        require(template.count("{{" + token + "}}") == 1, f"Template marker mismatch: {token}")
        template = template.replace("{{" + token + "}}", value)
    return template.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify deterministic artifacts without writing")
    args = parser.parse_args()
    values, hashes, locks = load_inputs()
    model = build_model(values, hashes)
    from . import appointments_overlap as overlap_module
    overlap = overlap_module.build_inventory(model)
    response = overlap_module.query_inventory(overlap, {"mode": "on_date", "from": model["provenance"]["snapshot_date"], "to": model["provenance"]["snapshot_date"], "body_ids": [], "search": ""})
    outputs = {"data/appointments.v0.1.0.json": encode(model), "data/appointments-declared-overlap.v0.1.0.json": encode(overlap),
        "data/appointments-declared-overlap.snapshot-response.v0.1.0.json": encode(response), "index.html": render(model, overlap=overlap)}
    report = {"version": "0.2.0", "counts": model["counts"], "overlap_snapshot_counts": response["result_counts"], "canonical_writes": 0, "database_connected": False,
        "deployment_performed": False, "input_hashes": hashes, "verified_frozen_files": locks,
        "artifacts": [{"path": p, "sha256": sha256(raw).hexdigest()} for p, raw in outputs.items()],
        "implementation": [{"path": str(p.relative_to(ROOT)), "sha256": sha256(p.read_bytes()).hexdigest()}
            for p in [Path(__file__), CONTRACT, Path(overlap_module.__file__), overlap_module.CONTRACT, overlap_module.APPROVAL,
                *[APP / f for f in ("template.html", "style.css", "core.js", "browser.js", "overlap-core.js", "overlap-browser.js")]]]}
    outputs["build-verification.json"] = encode(report)
    for relative, raw in outputs.items():
        destination = APP / relative
        if args.check:
            require(destination.read_bytes() == raw, f"Stale browser artifact: {relative}")
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
    print(json.dumps({"status": "verified" if args.check else "built", "counts": model["counts"], "frozen_files_checked": len(locks)}))


if __name__ == "__main__":
    main()
