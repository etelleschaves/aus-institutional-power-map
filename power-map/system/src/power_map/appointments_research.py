"""Read-only appointments research planning. No ingest or apply command.

Research recommendations are distinct from human decisions and canonical facts.
The frozen capture is never edited; all mappings refer back to its row hashes.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path

from .appointments_pilot import encoded, sha256, verify_package, write_once
from .db import POWER_MAP_ROOT, normalize_json_value
from .ids import stable_id

DOMAIN = POWER_MAP_ROOT / "09-appointments-interlocks"
WORKSPACE = POWER_MAP_ROOT.parent
CAPTURE = DOMAIN / "review/outputs/appointments-pilot.2026-10-01.v0.1.1"
TABLES = ("entities", "entity_aliases", "external_identifiers", "events",
          "event_participants", "event_reforms", "relationships", "relationship_events",
          "claims", "claim_evidence", "claim_corrections", "reform_components",
          "record_evidence", "evidence_sources", "evidence_anchors", "source_snapshots",
          "source_catalog", "source_records", "review_queue", "identity_resolutions", "ingest_runs")
RELEASE = {"canonical_apply": False, "site_deploy": False, "mcp_deploy": False}


def capture_baseline(dsn: str) -> dict:
    """One repeatable, read-only transaction; no migration or initialization."""
    import psycopg
    from psycopg.rows import dict_row

    with psycopg.connect(dsn, row_factory=dict_row) as connection:
        connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        tables = {}
        for table in TABLES:  # Fixed allowlist, never interpolated user input.
            records = normalize_json_value(connection.execute(f"SELECT * FROM {table}").fetchall())
            tables[table] = sorted(records, key=lambda r: encoded(r))
        connection.rollback()
    return {"captured_at": datetime.now(timezone.utc).isoformat(), "read_only": True,
            "table_fingerprints": {t: {"count": len(rows), "sha256": sha256(encoded(rows))}
                                   for t, rows in tables.items()},
            "entity_type_counts": dict(Counter(e["entity_type"] for e in tables["entities"])),
            "entities": tables["entities"], "entity_aliases": tables["entity_aliases"],
            "external_identifiers": tables["external_identifiers"]}


def validate_research(capture: dict, research: dict, baseline: dict) -> dict:
    occupied = {r["row_id"]: r for r in capture["rows"] if not r["vacant"]}
    decisions = research["rows"]
    if len(decisions) != len(occupied) or {d["row_id"] for d in decisions} != set(occupied):
        raise ValueError("Research must account for every occupied row exactly once")
    sources = {s["source_id"]: s for s in research["sources"]}
    if len(sources) != len(research["sources"]) or any(not s["url"].startswith("https://") or not s["summary"] for s in sources.values()):
        raise ValueError("Sources need unique IDs, HTTPS URLs and factual summaries")
    bodies = {b["page_id"]: b for b in research["bodies"]}
    if len(bodies) != 5 or set(bodies) != {r["page_id"] for r in occupied.values()}:
        raise ValueError("Five explicit body decisions required")
    if research["approval"] is not None or research["release"] != RELEASE:
        raise ValueError("Research is not human approval or release authority")
    if not baseline["read_only"]:
        raise ValueError("Baseline must be read-only")
    entities = {e["entity_id"]: e for e in baseline["entities"]}
    # This pilot has no existing people. A changed baseline requires a fresh
    # identity review, not an automatic replacement of this research plan.
    if any(e["entity_type"] == "person" for e in entities.values()):
        raise ValueError("Canonical person population changed; reconcile before planning creates")
    for body in bodies.values():
        if body["recommendation"] != "create_distinct_body" or body["entity_type"] != "arrangement":
            raise ValueError("Unexpected body policy; needs explicit successor review")
        if body.get("parent_canonical_id") and body["parent_canonical_id"] not in entities:
            raise ValueError("Missing proposed parent context")
        if not body["rationale"] or not body["evidence"] or any(e["source_id"] not in sources or not e["locator"] for e in body["evidence"]):
            raise ValueError("Body evidence is incomplete")
        if body["proposed_id"] in entities:
            raise ValueError("Proposed body ID already exists")
    for decision in decisions:
        row = occupied[decision["row_id"]]
        if (decision["page_id"], decision["row_number"], decision["source_row_sha256"]) != (row["page_id"], row["row_number"], row["row_sha256"]):
            raise ValueError("Row binding changed")
        if decision["human_decision"] is not None:
            raise ValueError("Agent research must not fill a human decision")
        if not decision["evidence"] or any(e["source_id"] not in sources or not e["locator"] for e in decision["evidence"]):
            raise ValueError("Every row needs anchored corroborating evidence")
        if not decision["rationale"] or not decision["identity_rationale"] or not decision["recommended_role"]:
            raise ValueError("Missing substantive research recommendation")
        if decision["disposition"] not in {"recommend_retain", "recommend_correction", "hold"}:
            raise ValueError("Unknown research disposition")
        proposed = decision["recommended_interval"]
        if decision["disposition"] == "hold":
            if proposed is not None or not decision["release_condition"]:
                raise ValueError("Held rows cannot yield an application interval")
        else:
            if not proposed or not proposed["from"] or not proposed["to"] or proposed["to"] >= "2099-01-01" or proposed["to"] < proposed["from"]:
                raise ValueError("Unsafe proposed dates")
            if "end_date_2099_meaning_unresolved" in row["flags"]:
                raise ValueError("Unresolved 2099 date cannot escape hold")
            original = {"from": row["valid_from_as_reported"], "to": row["valid_to_as_reported"]}
            if decision["disposition"] == "recommend_retain" and proposed != original:
                raise ValueError("Retain decision changed source dates")
            if decision["disposition"] == "recommend_correction" and (proposed == original or len({e["source_id"] for e in decision["evidence"]}) < 2):
                raise ValueError("Correction needs changed dates and two corroborating sources")
    memberships = [r["row_ids"] for r in research["identity_groups"]]
    grouped = [row_id for group in memberships for row_id in group]
    if len(grouped) != len(set(grouped)):
        raise ValueError("Identity group rows overlap")
    expected_groups = {frozenset(g["row_ids"]) for g in capture["identity_candidates"]}
    if {frozenset(ids) for ids in memberships} != expected_groups:
        raise ValueError("Each repeated-name candidate needs one explicit identity recommendation")
    for group in research["identity_groups"]:
        rows = [occupied[i] for i in group["row_ids"]]
        if group.get("human_decision") is not None:
            raise ValueError("Identity recommendation is not human approval")
        if group["recommendation"] != "same_person" or not group["rationale"] or not group["evidence"]:
            raise ValueError("Names alone cannot justify identity consolidation")
        if len({r["source_row"]["person_link"] for r in rows}) != 1 or not rows[0]["source_row"]["person_link"]:
            raise ValueError("Shared source profile is missing")
        if any(e["source_id"] not in sources or not e["locator"] for e in group["evidence"]):
            raise ValueError("Identity corroboration missing")
        names = {d["recommended_name"] for d in decisions if d["row_id"] in group["row_ids"]}
        if names != {group["name"]}:
            raise ValueError("Grouped identities have inconsistent recommended names")
    counts = Counter(d["disposition"] for d in decisions)
    return {"status": "pass", "occupied_rows": len(decisions), "vacancies_preserved": sum(r["vacant"] for r in capture["rows"]),
            "body_recommendations": len(bodies), "identity_group_recommendations": len(memberships),
            "recommended_people": len(decisions) - sum(len(g) - 1 for g in memberships),
            "dispositions": dict(counts), "human_approvals": 0, "canonical_writes": 0}


def make_plan(capture: dict, research: dict, baseline: dict) -> dict:
    validation = validate_research(capture, research, baseline)
    rows = {r["row_id"]: r for r in capture["rows"]}
    # Reuse the captured proposed entity ID, not a name-based identity key.
    people = {r["row_id"]: r["person_proposal_id"] for r in capture["row_review"]}
    for group in research["identity_groups"]:
        target = people[min(group["row_ids"])]
        for row_id in group["row_ids"]:
            people[row_id] = target
    candidates = []
    for d in research["rows"]:
        candidates.append({"row_id": d["row_id"], "source_row_sha256": d["source_row_sha256"],
            "proposed_person_id": people[d["row_id"]],
            "proposed_body_id": next(b["proposed_id"] for b in research["bodies"] if b["page_id"] == d["page_id"]),
            "disposition": d["disposition"], "recommended_name": d["recommended_name"],
            "recommended_role": d["recommended_role"], "interval": deepcopy(d["recommended_interval"]),
            "predicate": "MEMBER_OF", "assertion_type": "declared", "review_status": "proposed",
            "eligible_after_human_approval": d["disposition"] != "hold",
            "source_interval": {"from": rows[d["row_id"]]["valid_from_as_reported"], "to": rows[d["row_id"]]["valid_to_as_reported"]},
            "basis": d["evidence"]})
    plan = {"version": "0.1.0", "kind": "pre_ingest_research_plan_not_application_manifest",
        "approval": None, "release": RELEASE, "validation": validation,
        "canonical_baseline_sha256": sha256(encoded(baseline)),
        "research_sha256": sha256(encoded(research)), "candidate_rows": candidates,
        "vacancies": [r["row_id"] for r in capture["rows"] if r["vacant"]],
        "proposed_entity_count": len(set(people.values())) + len(research["bodies"]),
        "boundaries": ["No canonical writes or queue dispositions.",
          "No permanent identifier status is assigned to Directory person URLs.",
          "No SHARES_DIRECTOR_WITH: membership does not establish a directorship.",
          "No identity confidence is inherited as date confidence.",
          "Before application: approve research, ingest immutable candidates, bind actual queue IDs and fingerprints, revalidate the live baseline, then separately approve and confirm an exact transactional manifest."]}
    plan["plan_id"] = stable_id("aplan", sha256(encoded(plan)))
    return plan


def render_report(capture: dict, research: dict, plan: dict) -> str:
    sources = {s["source_id"]: s for s in research["sources"]}
    def evidence(items):
        return "; ".join(f"[{e['source_id']}]({sources[e['source_id']]['url']}) ({e['locator']})" for e in items)
    lines = ["# Appointments pilot — researched decisions", "", "Date: 1 October 2026", "",
        "Status: researched recommendations, awaiting human approval. No canonical records changed. MCP deployment remains paused.", "",
        "## Outcome", "", f"All 42 occupied rows and two vacancies accounted for. Recommend 38 people and five distinct governing/advisory bodies. Dispositions: {plan['validation']['dispositions']}.", "",
        "Retain means retain the register-declared term, not that every day has a second source. The notes distinguish exact corroboration, first appointment versus renewed term, and remaining single-source dates. Corrections remain proposals. Held rows have no usable interval in the plan; their original cells remain in the capture.", "",
        "This is a bounded Directory cohort, not a complete board census: the RBA lists nine Monetary Policy Board members, while the captured Directory table has seven. The omitted Governor and Deputy Governor are not silently added. No person-to-person influence, coordination or shared-director claim is made.", "",
        "## Body identity recommendations", ""]
    for b in research["bodies"]:
        lines += [f"### {b['recommended_name']}", "", b["rationale"], "", f"Proposed type: `{b['entity_type']}`. Proposed ID: `{b['proposed_id']}`. Parent context only: `{b.get('parent_canonical_id')}`.", "", evidence(b["evidence"]), ""]
    lines += ["## Repeated identities", ""]
    for g in research["identity_groups"]:
        lines += [f"- {g['name']}: {g['rationale']} {evidence(g['evidence'])}"]
    lines += ["", "## Row-by-row decisions", ""]
    captured = {r["row_id"]: r for r in capture["rows"]}
    for b in research["bodies"]:
        lines += [f"### {b['recommended_name']}", ""]
        for d in research["rows"]:
            if d["page_id"] != b["page_id"]:
                continue
            r = captured[d["row_id"]]
            lines += [f"#### Row {d['row_number']}: {d['recommended_name']} — {d['disposition']}", "",
                f"Source: [{r['source_row']['cells'][1]}]({r['source_url']}) — {r['source_row']['cells'][0]}; {r['valid_from_as_reported']} to {r['valid_to_as_reported']}. Anchor: `{r['source_locator']}`; row ID `{r['row_id']}`.", "",
                f"Recommended role: {d['recommended_role']}. {d['identity_rationale']}", "", d["rationale"], "",
                f"Recommended interval: {d['recommended_interval'] if d['recommended_interval'] else 'HELD; no interval emitted'}.", "",
                evidence(d["evidence"]), ""]
            if d["release_condition"]:
                lines += [f"Release condition: {d['release_condition']}", ""]
    lines += ["## Vacancies", ""]
    lines += [f"- {r['page_id']}, row {r['row_number']}: retained in ledger; no person or membership." for r in capture["rows"] if r["vacant"]]
    lines += ["", "## Source register and limits", "",
        "Institutional HTML pages were inspected through the web research service; citations are references and analyst summaries, not archived original HTML. Two annual reports were downloaded and relevant pages visually checked; their hashes are in the research lock. Annual reports provide historical corroboration, not independent evidence of continued service after their reporting date. Current Directory rows supply the current register declaration.", ""]
    for source in sources.values():
        lines += [f"- [{source['source_id']}: {source['title']}]({source['url']}): {source['summary']}"]
    lines += ["", "Based on the Board of Taxation, 2024–25 Annual Report, and the ACCC and AER Annual Report 2024–25. The Commonwealth of Australia does not necessarily endorse this work. Report text is CC BY 4.0, subject to each publication's listed exclusions; logos, photographs and signatures are not reused in this decision report.", "",
        "## Next gate", "", "Approve or amend the five body modelling choices, four same-person recommendations and row dispositions. Held records stay excluded. This research plan deliberately has no apply command, reviewer signature, ingest-run ID or review-queue ID. After approval, implement the ingest and exact canonical-ID-bound manifest against the live queue; application requires separate explicit confirmation. Do not pass this plan to the existing batch applier.", ""]
    return "\n".join(lines)


def build(research_path: Path, baseline_path: Path, output: Path) -> dict:
    verify_package(CAPTURE / "appointments-package-lock.json", WORKSPACE)
    capture = json.loads((CAPTURE / "appointments-review-package.json").read_text())
    research = json.loads(research_path.read_text())
    baseline = json.loads(baseline_path.read_text())
    plan = make_plan(capture, research, baseline)
    write_once(output / "appointments-research-plan.json", encoded(plan))
    write_once(output / "Appointments_researched_decisions.md", render_report(capture, research, plan).encode())
    paths = [research_path, baseline_path, CAPTURE / "appointments-package-lock.json",
             output / "appointments-research-plan.json", output / "Appointments_researched_decisions.md",
             Path(__file__), POWER_MAP_ROOT / "system/tests/test_appointments_research.py"]
    for source in research["sources"]:
        if source.get("local_path"):
            path = WORKSPACE / source["local_path"]
            if sha256(path.read_bytes()) != source["sha256"]:
                raise ValueError("Downloaded source changed")
            paths.append(path)
    lock = {"version": "0.1.0", "status": "researched_not_human_approved",
            "research_path": str(research_path.resolve().relative_to(WORKSPACE)),
            "baseline_path": str(baseline_path.resolve().relative_to(WORKSPACE)),
            "files": [{"path": str(p.resolve().relative_to(WORKSPACE)), "sha256": sha256(p.read_bytes())} for p in paths]}
    write_once(output / "appointments-research-lock.json", encoded(lock))
    return {**plan["validation"], "plan_id": plan["plan_id"], "proposed_entities": plan["proposed_entity_count"],
            "lock_sha256": sha256(encoded(lock))}


def verify_research_package(output: Path) -> dict:
    lock = json.loads((output / "appointments-research-lock.json").read_text())
    for item in lock["files"]:
        path = (WORKSPACE / item["path"]).resolve()
        if not path.is_relative_to(WORKSPACE) or sha256(path.read_bytes()) != item["sha256"]:
            raise ValueError(f"Research package file changed: {item['path']}")
    locked_paths = {item["path"] for item in lock["files"]}
    if not {lock["research_path"], lock["baseline_path"]}.issubset(locked_paths):
        raise ValueError("Unlocked input in research package")
    verify_package(CAPTURE / "appointments-package-lock.json", WORKSPACE)
    capture = json.loads((CAPTURE / "appointments-review-package.json").read_text())
    research = json.loads((WORKSPACE / lock["research_path"]).read_text())
    baseline = json.loads((WORKSPACE / lock["baseline_path"]).read_text())
    expected = make_plan(capture, research, baseline)
    if encoded(expected) != (output / "appointments-research-plan.json").read_bytes():
        raise ValueError("Research plan does not reproduce from its locked basis")
    if render_report(capture, research, expected).encode() != (output / "Appointments_researched_decisions.md").read_bytes():
        raise ValueError("Research report does not reproduce from its locked basis")
    return {**expected["validation"], "locked_files_verified": len(lock["files"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    baseline = sub.add_parser("baseline")
    baseline.add_argument("--database", required=True)
    baseline.add_argument("--output", type=Path, required=True)
    build_parser = sub.add_parser("build")
    build_parser.add_argument("--research", type=Path, required=True)
    build_parser.add_argument("--baseline", type=Path, required=True)
    build_parser.add_argument("--output", type=Path, required=True)
    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "baseline":
        result = capture_baseline(args.database)
        write_once(args.output, encoded(result))
        print(json.dumps({"entity_type_counts": result["entity_type_counts"], "sha256": sha256(encoded(result))}, indent=2))
    elif args.command == "build":
        print(json.dumps(build(args.research, args.baseline, args.output), indent=2))
    else:
        print(json.dumps(verify_research_package(args.output), indent=2))


if __name__ == "__main__":
    main()
