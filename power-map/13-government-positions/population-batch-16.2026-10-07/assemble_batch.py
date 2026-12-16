"""Reproducible office-first batch projection; stdout only, no network or DB writes."""
import argparse
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
ROOT = HERE.parents[2]
PARENT = AREA / "population-batch-15.2026-10-07"
FOUNDATIONS = AREA / "coverage-foundations.2026-10-07"
DATE = "2026-10-07"
SOURCE_FIELDS = ("id", "url", "title", "publisher", "accessed_on", "access_state", "locator", "scope", "limits")
HISTORICAL_FILES = ("schema.json", "body-universe.json", "jurisdiction-sample.json", "integrity-sample.json", "court-sample.json", "specialist-sample.json", "service-sample.json", "local-sample.json", "rural-sample.json", "frontline-sample.json", "school-leadership-sample.json", "clinical-operational-sample.json")
OUTPUT_FILES = ("catalog.json", "source-temporality.json", "ministry-universe.json", "committee-sample.json", "context-scope.json", "applicability-observations.json", "identity-review.json", "batch-manifest.json")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reference(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def unique(values):
    return list(dict.fromkeys(values))


def slug(title):
    return re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")


def common():
    return {"version": "0.1.0", "observed_on": DATE, "status": "local_research_unreviewed",
            "holders_included": False, "canonical_import_authorized": False,
            "national_completeness_claim": False, "outreach": "prohibited"}


def position(seed, body_id, position_id):
    return {"id": position_id, "key": seed["key"], "title": seed["title"],
            "record_kind": "identifiable_position", "position_form": seed["position_form"],
            "body_id": body_id, "jurisdiction_id": "AU", "government_level": "commonwealth",
            "role_type_ids": seed["role_type_ids"], "function_facets": seed["function_facets"],
            "classification_status": "analyst_proposed", "identity_status": "provisional",
            "canonical_entity_id": None, "existence_basis": "public_source_description",
            "current_status": "not_assessed", "vacancy_status": "not_assessed", "observed_on": DATE,
            "valid_from": None, "valid_to": None, "capacity": None, "pool_boundary": None,
            "evidence": [{"source_id": s, "locator": seed["locators"][s], "claim_scope": "existence_and_label_only"} for s in seed["source_ids"]],
            "limitations": seed["limit"], "review_status": "unreviewed"}


def ministry_locator(o):
    extra = ("; separately parenthesised title attached to " + o["parent_main_observation_id"]) if o["observation_kind"] == "parenthetical_title" else ""
    return o["portfolio_heading"] + "; Title column; main table row " + str(o["table_row"]) + " (header excluded)" + extra


def build():
    parent = read(PARENT / "catalog.json")
    data = copy.deepcopy(parent)
    m, k, identity = (read(HERE / name) for name in ("research-ministry.json", "research-committees.json", "research-identity.json"))
    research_sources = m["sources"] + k["sources"] + identity["sources"]
    sources = [{field: s[field] for field in SOURCE_FIELDS} for s in research_sources]
    data["sources"] += sources
    primary = m["primary_title_source_id"]
    added, ministry_rows = [], []
    for o in m["observations"]:
        pid = None
        key = None
        if o["disposition"] == "include":
            pid = f"gpo-{len(parent['positions']) + len(added) + 1:04d}"
            key = "au_ministry_2025_" + slug(o["title"])
            locator = ministry_locator(o)
            # The primary list supports every new title. The guide is retained
            # in research as classification evidence, not invented corroboration.
            seed = {"key": key, "title": o["title"], "position_form": "office",
                    "role_type_ids": [o["role_type_recommendation"]], "function_facets": ["political_executive"],
                    "source_ids": [primary], "locators": {primary: locator},
                    "limit": "Exact separately published role label in the Ministry list as at 1 July 2025, read 7 October 2026. A bounded description, not a count of people, independent permanent seats or current establishment. Portfolio is source context, not employer or authority. Compound title remains whole; adjacent or parenthetical roles are not absorbed. Source as-at date does not establish role validity, occupancy or legal continuity. All identity and classification remain provisional and unreviewed."}
            added.append(position(seed, "gpb-0002", pid))
        elif o["disposition"] == "reuse":
            pid = o["existing_position_id"]
        ministry_rows.append({"observation_id": o["id"], "source_id": primary, "title": o["title"],
            "portfolio_heading": o["portfolio_heading"], "table_row": o["table_row"], "observation_kind": o["observation_kind"],
            "parent_main_observation_id": o.get("parent_main_observation_id"), "locator": ministry_locator(o),
            "disposition": o["disposition"], "position_id": pid, "new_position_key": key,
            "role_type_recommendation": o["role_type_recommendation"],
            "deferral_reason": o.get("deferral_reason"), "review_status": "unreviewed"})
    new_bodies = []
    context_rows = [{"body_id": "gpb-0002", "action": "reuse_unchanged", "label": "Australian Government",
                     "scope": "Commonwealth executive role descriptions; not 15 portfolio employers",
                     "source_ids": [primary], "chamber_context": None, "parent_body_id": None,
                     "limits": "A new source observation does not rewrite the inherited provisional body, PM or conditional Cabinet Secretary. Reuse is a local navigation link, not canonical identity approval."}]
    body_map = {}
    for i, ctx in enumerate(k["institution_contexts"], len(parent["bodies"]) + 1):
        bid = f"gpb-{i:04d}"
        body_map[ctx["key"]] = bid
        new_bodies.append({"id": bid, "label": ctx["label"], "jurisdiction_id": "AU", "context_kind": "institutional_context",
                           "canonical_entity_id": None, "source_ids": ctx["source_ids"], "identity_status": "provisional"})
        context_rows.append({"body_id": bid, "action": "add", "label": ctx["label"], "scope": "Selected committee institutional context",
                             "source_ids": ctx["source_ids"], "chamber_context": ctx["chamber_context"],
                             "parent_body_id": None, "limits": ctx["identity_limit"]})
    committee_map = {}
    for s in k["position_seeds"]:
        pid = f"gpo-{len(parent['positions']) + len(added) + 1:04d}"
        seed = {**s, "function_facets": ["parliamentary"], "locators": {sid: s["locator"] for sid in s["source_ids"]}}
        added.append(position(seed, body_map[s["body_key"]], pid))
        committee_map[s["key"]] = pid
    data["positions"] += added
    data["bodies"] += new_bodies
    family_domains = {f["id"]: f["domain"] for f in data["families"]}
    type_domains = {t["id"]: family_domains[t["family_id"]] for t in data["role_types"]}
    for cell in data["coverage"]:
        pp = [p for p in added if p["jurisdiction_id"] == cell["jurisdiction_id"] and cell["domain"] in {type_domains[t] for t in p["role_type_ids"]}]
        if pp:
            cell["record_ids"] += [p["id"] for p in pp]
            cell["source_ids"] = unique(cell["source_ids"] + [e["source_id"] for p in pp for e in p["evidence"]])
    universe = {**common(), "universe_id": "univ-cw-ministry-title-labels-as-at-2025-07-01",
                "universe_kind": "office_or_membership_classes", "source_id": primary, "source_document_as_at": "2025-07-01",
                "publication_date": None, "role_effective_from": None, "role_effective_to": None,
                "scope": m["scope"]["title_universe"], "count_unit": "Explicit Title-column label occurrence, main or separately parenthesised",
                "extraction_state": "complete_for_inspected_title_labels_only", "national_position_denominator": None,
                "reconciliation": m["reconciliation"], "rows": ministry_rows,
                "limits": "76 main table rows plus seven explicitly parenthesised labels are dispositioned. 75 new descriptions, two existing-label links and six deferrals do not certify 83 offices, people or current establishment. Other Chamber names, representatives and all occupants excluded. Guide repetitions are not a second universe."}
    committee_rows = [{**r, "id": f"pcs-{i:04d}", "body_id": body_map[r["selection_key"]],
                       "position_ids": [committee_map[key] for key in r["position_keys"]], "review_status": "unreviewed"}
                      for i,r in enumerate(k["selections"],1)]
    sample = {**common(), "selection_kind": "analyst_bounded_sample_not_authoritative_universe",
              "selected_institutions": 3, "selected_role_slots": 9, "evidenced_descriptions": 8, "deferred_role_slots": 1,
              "denominator_limit": "Nine chosen role categories, not all parliamentary committees, all roles, staff posts or people",
              "rows": committee_rows}
    times = []
    identity_times = {r["source_id"]: r for r in identity["source_time_observations"]}
    for source in research_sources:
        sid = source["id"]
        it = identity_times.get(sid,{})
        events = [r for r in k["source_date_observations"] if r["source_id"] == sid]
        times.append({"source_id": sid, "observed_on": DATE, "document_as_at": source.get("document_as_at"),
                      "publication_date": source.get("publication_date",it.get("publication_date")),
                      "source_last_updated": it.get("page_updated_on"), "effective_from": None, "effective_to": None,
                      "electoral_use_from": None, "context_date_observations": events,
                      "planned_determination_on": it.get("planned_determination_on"), "determination_completed_on": None,
                      "reported_announcement_on": it.get("reported_announcement_on"), "reported_effective_event": it.get("reported_effective_event"),
                      "adopted_as_position_validity": False,
                      "source_pointer": "research-ministry.json / sources" if sid.startswith("b16-ministry-") else "research-committees.json / source_date_observations" if sid.startswith("b16-committee-") else "research-identity.json / source_time_observations",
                      "limits": "Dates retain their named source meaning. Null does not mean perpetuity; no scheduled event is treated as completed. No date copied into a position validity or occupancy field."})
    temporality = {**common(), "rows": times, "position_validity_assessed": False,
                   "limits": "Sidecar source dates only; canonical and catalogue schemas unchanged. Publication dates are unknown unless explicitly supported. Committee appointment narrative is not role commencement."}
    applicability = {**common(), "baseline": reference(FOUNDATIONS / "applicability-ledger.json"),
                     "baseline_modified": False, "verdicts_are_substantive_approvals": False,
                     "rows": [{"id": "apo-au-"+domain, "jurisdiction_id": "AU", "domain": domain,
                               "proposed_applicability_status": "applicable", "review_status": "pending_review",
                               "scope_boundary": boundary, "role_type_ids": role_types,
                               "source_ids": src, "rationale": "Read official role labels support these selected role categories in Commonwealth scope, not every role category or complete coverage of the domain.",
                               "denominator": None, "completion_percentage": None}
                              for domain,boundary,role_types,src in (
                                  ("political_executive", "Executive title categories within the dated 1 July 2025 source universe", ["minister","assistant_minister","deputy_head_government"], [primary]),
                                  ("legislature", "Chair/deputy/explicit secretary descriptions in the three selected parliamentary committee contexts", ["parliament_committee_chair","parliament_committee_deputy","parliament_committee_secretary"], unique(sid for s in k["position_seeds"] for sid in s["source_ids"])))]}
    review = {**common(), "research_input": reference(HERE / "research-identity.json"),
              "proposals": identity["proposed_decisions"], "source_findings": identity["source_findings"],
              "new_templates_added": [], "seat_records_added": [], "continuity_decisions_applied": [],
              "limits": "Five design proposals remain pending. No shadow title, division, seat, person or authority relationship is populated from this review. Existing House and Senate pools unchanged."}
    parent_names = HISTORICAL_FILES + ("catalog.json", "verification.json", "validate_batch.py", "test_batch.py")
    counts = {"positions": len(data["positions"]), "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
              "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
              "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
              "jurisdictions": len(data["jurisdictions"]), "coverage_cells": len(data["coverage"]),
              "sources": len(data["sources"]), "sources_by_access": dict(Counter(s["access_state"] for s in data["sources"])),
              "added_positions": len(added), "added_bodies": len(new_bodies), "added_sources": len(sources),
              "added_templates": 0, "ministry_added": 75, "committee_added": 8,
              "updated_coverage_cells": sum(a != b for a,b in zip(data["coverage"],parent["coverage"]))}
    manifest = {"batch_id": "government-positions-batch-16", **common(),
                "parent_files": [reference(PARENT / name) for name in parent_names],
                "foundation_files": [reference(FOUNDATIONS / name) for name in ("protocol.json","applicability-ledger.json","universe-ledgers.json","deferred-triage.json","build_foundations.py")],
                "research_files": [reference(HERE / name) for name in ("research-ministry.json","research-committees.json","research-identity.json")],
                "added_position_ids": [p["id"] for p in added], "added_body_ids": [b["id"] for b in new_bodies],
                "reused_body_ids": ["gpb-0002"], "added_source_ids": [s["id"] for s in sources],
                "added_role_type_ids": [], "added_jurisdiction_ids": [],
                "inherited_pdf_source_ids": [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"],
                "expected_counts": counts, "scope": "Dated Commonwealth executive labels and three parliamentary committee role samples; foundation sidecars and pending identity proposals. No holders, current-establishment certification, canonical changes or MCP deployment."}
    return dict(zip(OUTPUT_FILES, (data,temporality,universe,sample,{**common(),"rows": context_rows},applicability,review,manifest)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", choices=OUTPUT_FILES, required=True)
    parser.add_argument("--slice", help="Optional start:end character range for tool-safe stdout transfer")
    parser.add_argument("--length", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build()[args.file],ensure_ascii=False,indent=2)+"\n"
    if args.length:
        print(len(text))
    elif args.slice:
        start,end=map(int,args.slice.split(":"));print(text[start:end],end="")
    else:
        print(text,end="")


if __name__ == "__main__":
    main()
