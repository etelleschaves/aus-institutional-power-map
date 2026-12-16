#!/usr/bin/env python3
"""Deterministic, local-only adapters for two frozen research ledgers.

Default is a read-only byte-for-byte check. --write creates/refreshes only the
two generated case files here, after validating them. No DB or network access.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]
SPRINT = "power-map/11-institutional-explanations/evidence-sprint.2026-10-05/"
PRIOR = "power-map/11-institutional-explanations/research-exercise.2026-10-05/"
INPUTS = {
    "yfys_ledger": (SPRINT + "yfys-findings.json", "e6ef27619085e98ade8e97bd832f3d34719deccb809f198fbe71a06da636a0b2"),
    "ndis_ledger": (SPRINT + "ndis-findings.json", "acc106c8943935d84ca001552cdf511b758b1b5a659a68d87a82b21d0de14fbf"),
    "yfys_brief": (SPRINT + "YFYS_research_brief.md", "005f2a53ede17e2c98fdc7c7ffb6e8585d703cfcb0fc28abaeedd64f0a83c862"),
    "ndis_brief": (SPRINT + "NDIS_research_brief.md", "d0094473f0aee581be9e650f314cce9e175fbdfae8d950b60ab93bc85cb11118"),
    "bindings": (PRIOR + "evidence-bindings.json", "84e8acfb488b0f09245227b3633d1ebf84297f791dfde72afd97d9b8217163c2"),
}
QUESTIONS = [
    "Who possesses formal authority to decide?",
    "Who controls money, appointments, standards, information or delivery capacity?",
    "Who has documented access to the decision process?",
    "Who supported, opposed, modified or implemented the decision?",
    "Through which institutional mechanism could actors affect the outcome?",
    "What evidence supports this and how current is it?",
]


def read_input(key):
    path, expected = INPUTS[key]
    raw = (ROOT / path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Frozen input changed: {path}; review a successor, do not silently repin")
    return json.loads(raw) if path.endswith(".json") else raw.decode("utf-8")


def origin(input_id, pointer):
    return {"input_id": input_id, "pointer": pointer}


def anchor(source_id, *locators, role="support"):
    return {"source_id": source_id, "locators": list(locators), "role": role}


def date(source_id, value, role, basis):
    precision = {4: "year", 7: "month", 10: "day"}.get(len(value or ""), "unknown")
    return dict(value=value, precision=precision, role=role, source_id=source_id, basis=basis)


def record(id, kind, statement, actors, mechanisms, evidence, orig, limits,
           dates=(), gaps=(), metrics=None):
    return dict(id=id, kind=kind, statement=statement, actor_ids=actors,
                mechanism_ids=mechanisms, dates=list(dates), evidence=evidence,
                gap_ids=list(gaps), limits=limits, origin=orig, metrics=metrics)


def actor(id, label, kind, role, evidence, limit, canonical_ref=None):
    return dict(id=id, label=label, kind=kind, role=role, canonical_ref=canonical_ref,
                evidence=evidence, limit=limit)


def source(row, index, ledger, title, temporal="decision_period", role="primary_evidence", dates=()):
    asset = None
    if "path" in row:
        asset = (ROOT / INPUTS[ledger][0]).parent.joinpath(row["path"]).resolve().relative_to(ROOT).as_posix()
    # Document dates and release dates alone do not prove first publication.
    cutoff = "2021-08-31" if ledger == "yfys_ledger" else "2024-07-01"
    publication = row.get("publication_date")
    available = "not_established"
    if publication:
        available = "published_after_cutoff" if publication > cutoff else "published_by_cutoff"
    return dict(id=row["id"], title=title, role=role, temporal_use=temporal,
                origin=origin(ledger, f"/sources/{index}"), metadata=deepcopy(row),
                asset_path=asset, dates=list(dates), availability_at_decision_end=available)


def base(case_id, title, window, subject, included, excluded, input_keys):
    for key in input_keys:
        read_input(key)
    return {
        "schema_version": "0.1.0", "kind": "local_decision_case", "canonical_record": False,
        "case_id": "local:case:" + case_id, "title": title, "recorded_on": "2026-10-05",
        "scope": {"jurisdiction": "AU-COMMONWEALTH", "subject": subject,
                  "decision_window": window, "included": included, "excluded": excluded},
        "controls": {"canonical_promotion_allowed": False, "staging_import_allowed": False,
                     "mcp_deployment": False, "independent_human_signoff": False, "phase4_exit_passed": False},
        "inputs": [dict(id=k, path=INPUTS[k][0], sha256=INPUTS[k][1],
                        purpose="Frozen research input; not source-byte retention or new canonical approval") for k in input_keys],
        "canonical_references": [], "sources": [], "actors": [], "mechanisms": [],
        "records": [], "questions": [], "comparisons": [], "gaps": [],
        "counter_evidence": {"status": "not_systematically_assessed",
                             "note": "Selected contrasting requests and outcomes are not a systematic counter-evidence search. No contradiction or causation finding is implied."},
    }


def question(i, answer, scope, old, records, sources, gaps, ledger, status="partial"):
    return dict(id=f"Q{i + 1}", question=QUESTIONS[i], scope=scope, answer=answer, status=status,
                original_status=old["status"], record_ids=records, source_ids=sources,
                gap_ids=gaps, origin=origin(ledger, f"/questions/{i}"))


def finish_mechanisms(case, definitions):
    case["mechanisms"] = [dict(id=k, label=label,
                              record_ids=[r["id"] for r in case["records"] if k in r["mechanism_ids"]],
                              limit=limit) for k, label, limit in definitions]
    return case


def build_yfys():
    data = read_input("yfys_ledger")
    c = base("yfys-2021", "2021 superannuation performance test", data["decision_window"],
             "Selected requests, enacted design and regulator-reported implementation",
             ["Four submissions and five component requests", "2021 enacted instruments",
              "September 2021 notice follow-up reported in June 2022"],
             ["2026 reform positions", "Complete consultation coverage", "Private access and causal influence",
              "Current law, recipient census and welfare effects"], ["yfys_ledger", "yfys_brief", "bindings"])
    entities = read_input("bindings")["canonical_records"]["entities"]
    c["canonical_references"] = [dict(id=e["entity_id"], kind="entity", input_id="bindings",
                                         pointer=f"/canonical_records/entities/{i}", usage="reference_only")
                                 for i, e in enumerate(entities)]
    titles = {"SCA": "Super Consumers Australia submission", "ASFA": "ASFA submission",
              "ACTU": "ACTU submission", "CONEXUS": "Conexus Institute submission",
              "ACT": "2021 YFYS Act", "REG": "2021 made underperformance regulations",
              "ASIC729": "ASIC Report 729"}
    for i, s in enumerate(data["sources"]):
        dates = []
        for key in ("document_date", "publication_date"):
            if s.get(key):
                dates.append(date(s["id"], s[key], key, f"Source ledger {key}; not a submission receipt date"))
        c["sources"].append(source(s, i, "yfys_ledger", titles[s["id"]],
                                   "retrospective" if s["id"] == "ASIC729" else "decision_period", dates=dates))
    for sid, label in (("SCA", "Super Consumers Australia"), ("ASFA", "ASFA"),
                       ("ACTU", "ACTU"), ("CONEXUS", "Conexus Institute")):
        c["actors"].append(actor(sid.lower(), label, "organisation", "Selected submission author",
                                  [anchor(sid, "Author attribution and request passages listed in the records")],
                                  "Source label only; no new canonical identity or whole-organisation policy label."))
    c["actors"] += [
        actor("apra", "Australian Prudential Regulation Authority", "organisation", "Statutory performance assessment",
              [anchor("ACT", "s60C, PDF p21")], "Duties do not establish internal delegations or influence.", entities[1]["entity_id"]),
        actor("asic", "ASIC", "organisation", "Notice-timing role and retrospective communications review",
              [anchor("ACT", "s60E, PDF pp24–25"), anchor("ASIC729", "PDF pp6, 13–15 and 20")],
              "Source-labelled role; no new canonical assignment."),
        actor("statutory_trustees", "Trustees subject to statutory failure consequences", "collective",
              "Conditional notice and consecutive-failure duties under Part 6A",
              [anchor("ACT", "s60E, PDF pp24–25", "s60F, PDF p26")],
              "Legal obligor category, not ASIC's later review sample or evidence that any specific trustee breached a duty."),
        actor("trustees", "Trustees in ASIC's review", "collective", "Aggregated reported notice and website actions",
              [anchor("ASIC729", "PDF pp6, 13–15 and 20")],
              "Aggregate sample, not a list of identified organisations or individual trustees."),
    ]
    gap_ids = ["official_response", "private_access", "underlying_actions", "canonical_review", "blind_coding", "knowledge_replay"]
    for i, (gid, text) in enumerate(zip(gap_ids, data["remaining_gaps"])):
        c["gaps"].append(dict(id=gid, status="unassessed", description=text, lead_source_ids=[], next_evidence=None,
                              boundary="Not closed by conversion into the shared format.",
                              origin=origin("yfys_ledger", f"/remaining_gaps/{i}")))
    for gid, desc, ptr in [
        ("delegations", "Internal administrative delegations remain unexamined.", "/questions/0"),
        ("resources", "Case-specific spending and appointment control remain unassessed.", "/questions/1"),
        ("causation", "Advocacy causation and measured member benefits are not established.", "/comparison_semantics"),
        ("visual_checks", "New remote PDFs were text-read but visual checks failed.", "/access_limits"),
        ("alternative_test", "Whether another like test covered the requested categories is unassessed.", "/requests/4"),
    ]:
        c["gaps"].append(dict(id=gid, status="unassessed", description=desc, lead_source_ids=[], next_evidence=None,
                              boundary="Absence of evidence here is not evidence of absence.", origin=origin("yfys_ledger", ptr)))
    c["records"].append(record("authority", "authority_framework",
        "The Act supplies APRA assessment duties and a notice-timing role for ASIC; regulations supply operational rules.",
        ["apra", "asic"], ["assessment", "disclosure"],
        [anchor("ACT", "s60C, PDF p21", "s60E, PDF pp24–25"), anchor("REG", "9AB.10, PDF pp15–16")],
        origin("yfys_ledger", "/questions/0"), ["Formal duties do not prove internal delegation, private bargaining or actual delivery."], gaps=["delegations"]))
    # Explicit mapping: do not zip unequal final_source_ids/final_locators arrays.
    finals = [
        ("Act Schedule 2 item 10 applies the relevant amendments to MySuper from 1 July 2021, subject to its item-specific qualification.",
         [anchor("ACT", "Schedule 2 item 10, PDF p32")], ["apra"], ["assessment"]),
        ("Section 60E requires notice after failure; section 60F restricts new beneficiaries after two consecutive failures.",
         [anchor("ACT", "s60E, PDF pp24–25", "s60F, PDF p26", "Schedule 2 item 10, PDF p32")], ["statutory_trustees", "asic"], ["disclosure", "restriction"]),
        ("Initial application is MySuper; other Part 6A products depend on regulation-defined classes, and s60C excludes funds with fewer than five members.",
         [anchor("ACT", "s60B–s60C, PDF p21", "Schedule 2 item 10, PDF p32"), anchor("REG", "9AB.2, PDF pp9–10")], ["apra"], ["assessment"]),
        ("Regulation 9AB.10 combines actual-minus-benchmark returns with a benchmark-minus-actual administration-fee adjustment.",
         [anchor("REG", "9AB.10, PDF pp15–16")], ["apra"], ["assessment"]),
        ("Regulation 9AB.2 excludes retirement-phase interests and requires allocation to more than one covered asset class, with further conditions.",
         [anchor("REG", "9AB.2(2)(a)–(b), PDF p9")], ["apra"], ["assessment"]),
    ]
    for i, r in enumerate(data["requests"]):
        rid, fid, cid = r["id"], r["id"] + "-rule", r["id"] + "-comparison"
        orig = origin("yfys_ledger", f"/requests/{i}")
        s = next(s for s in data["sources"] if s["id"] == r["source_id"])
        request_evidence = [anchor(r["source_id"], r["locator"])]
        reqdates = [date(s["id"], s["document_date"], "document_date", "Document date only; receipt and first publication not established")]
        c["records"].append(record(rid, "request", r["request"], [s["id"].lower()], ["consultation"],
                                   request_evidence, orig, [r["limit"], "Selected component request, not a whole-reform stance."], reqdates))
        statement, ev, actors, mechanisms = finals[i]
        finaldates = [date("ACT", "2021-07-01", "legal_application_date", "Schedule 2 item 10, as recorded in the pinned brief")] if i in (0, 2) else []
        c["records"].append(record(fid, "enacted_rule", statement, actors, mechanisms, ev, orig,
                                   [r["limit"], "Historical enacted text, not a finding about today's law or compliance."], finaldates))
        c["records"].append(record(cid, "analyst_comparison", r["comparison"].replace("_", " "), [], [],
                                   request_evidence + ev, orig,
                                   [r["limit"], "Analyst comparison, not an individual government response or proof of influence."],
                                   gaps=["official_response", "causation"] + (["alternative_test"] if i == 4 else [])))
        c["comparisons"].append(dict(id="compare-" + rid, comparison_record_id=cid, request_record_ids=[rid],
                                      recommendation_record_ids=[], documented_response={"state": "not_established", "record_ids": [], "gap_ids": ["official_response"]},
                                      outcome_record_ids=[fid], causal_influence_established=False))
    statements = [
        "ASIC reports notices sent by 11 trustees for 12 products after one trustee received relief; 11 notices were received by 27 September 2021 and one was sent by that date.",
        "ASIC reports obtaining corrective website disclosure from six trustees; exact action dates are not recorded here.",
    ]
    for i, r in enumerate(data["implementation_observations"]):
        dates = [date("ASIC729", None, "action_date", "Exact individual action dates are not established in this ledger"),
                 date("ASIC729", "2022-06-24", "publication_date", "Publication of the retrospective report, not date of trustee action")]
        if i == 0:
            dates.append(date("ASIC729", "2021-09-27", "deadline", "Notice deadline; not a census of actual receipt dates"))
        metrics = {k: v for k, v in r.items() if k not in ("id", "source_id", "locators", "evidence_type", "limit")}
        c["records"].append(record(r["id"], "reported_action", statements[i], ["asic", "trustees"], ["disclosure", "followup"],
                                   [anchor("ASIC729", *r["locators"])], origin("yfys_ledger", f"/implementation_observations/{i}"),
                                   [r.get("limit", "Underlying websites were not inspected; no identities or welfare effects inferred."),
                                    "Regulator-reported action, not direct inspection or evidence available at the decision cutoff."],
                                   dates, ["underlying_actions", "causation"], metrics))
    summaries = [
        ("APRA's assessment duties and ASIC's notice-timing role are supported; internal delegations remain unexamined.", ["authority"], ["ACT", "REG"], ["delegations"]),
        ("Rules and information duties are supported, with later reports of notice delivery and corrective action. Case-specific money and appointment control are unassessed.", ["authority", "Y6", "Y7"], [], ["resources", "underlying_actions"]),
        ("Four original submissions document use of a public consultation channel. Private and comparative access remain unknown.", ["Y1", "Y2", "Y3", "Y4", "Y5"], [], ["private_access"]),
        ("Five component requests are compared with enacted provisions; two regulator-reported implementation observations remain separate from those comparisons.", [r["id"] for r in c["records"] if r["id"] != "authority"], [], ["official_response", "underlying_actions"]),
        ("Consultation, assessment, notification, consecutive-failure restrictions and regulatory follow-up are distinct mechanisms. Advocacy causation and welfare effects are unestablished.", ["authority", "Y2-rule", "Y6", "Y7"], [], ["causation", "alternative_test"]),
        ("Source locators, original inspection limits and precision are retained. The 2022 report is retrospective, and remote PDF visual checks and full knowledge-time replay remain incomplete.", [], list(titles), ["visual_checks", "knowledge_replay", "blind_coding", "canonical_review"]),
    ]
    for i, (answer, recs, srcs, gaps) in enumerate(summaries):
        c["questions"].append(question(i, answer, "Bounded evidence described in the answer; not national coverage", data["questions"][i], recs, srcs, gaps,
                                       "yfys_ledger", "supported" if i == 2 else "partial"))
    return finish_mechanisms(c, [
        ("consultation", "Public submission", "Documented participation is not privileged access or influence."),
        ("assessment", "Statutory assessment and defined scope", "Rules and outputs are not welfare effects."),
        ("disclosure", "Failure notification and disclosure", "Duties and regulator-reported actions remain distinct."),
        ("restriction", "Consecutive-failure restriction", "A first failure alone does not establish the restriction was triggered."),
        ("followup", "Regulatory communications follow-up", "Reported action does not prove universal receipt or benefit."),
    ])


def build_ndis():
    d = read_input("ndis_ledger")
    c = base("ndis-therapy-2024", "2024 NDIS non-psychology therapy pricing", d["historical_window"],
             "Selected consultation request, review reasoning and announced price-limit retention",
             ["One AHPA request example", "Agency, Board and CEO roles kept distinct", "Earlier and later documents explicitly labelled"],
             ["Psychology price changes", "Original July instrument until authenticated", "Final Board resolution until obtained",
              "Observed claiming, provider compliance and participant outcomes", "Current service-access advice"], ["ndis_ledger", "ndis_brief"])
    for i, s in enumerate(d["sources"]):
        sid = s["id"]
        role = "discovery_lead" if sid == "foi_log" else "context_only" if sid in ("papl_february_2024", "papl_october_2024", "independent_pricing_report", "ahpa_article") else "primary_evidence"
        temporal = {"papl_february_2024": "earlier_framework", "papl_october_2024": "metadata_only",
                    "independent_pricing_report": "retrospective", "foi_log": "metadata_only"}.get(sid, "decision_period")
        dates = []
        for key in ("publication_date", "release_date", "entry_date"):
            if s.get(key):
                dates.append(date(sid, s[key], key, "Explicit source-ledger field; not an inferred action or receipt date"))
        labels = {"review_tor": "2024-01", "ahpa_submission": "2024-03", "apr_report": "2024-06", "independent_pricing_report": "2025"}
        if sid in labels:
            dates.append(date(sid, labels[sid], "document_date", "Source document date label; publication day unknown"))
        if sid == "historical_act":
            dates += [date(sid, s["version_period"][k], "version_" + k, "Historical compilation period in input ledger") for k in ("start", "end")]
        if sid == "papl_october_2024":
            dates.append(date(sid, s["effective_date"], "announced_effective_date", "October version's effect date, not original July content"))
        c["sources"].append(source(s, i, "ndis_ledger", s["title"], temporal, role, dates))
    c["actors"] = [
        actor("ndia", "National Disability Insurance Agency", "organisation", "Agency functions, review and pricing announcement",
              [anchor("historical_act", "ss118–119"), anchor("decision_announcement", "therapy bullet")], "General powers and announcement do not establish final approval."),
        actor("board", "NDIA Board", "body", "Policy and strategy; intended review recommendation route",
              [anchor("historical_act", "s124"), anchor("review_tor", "p3 paragraph 13")], "Separate from the Agency and CEO; final resolution unread."),
        actor("ceo", "NDIA CEO office", "office", "Daily administration",
              [anchor("historical_act", "s159")], "An office, not an identified person or final pricing approver."),
        actor("ahpa", "Allied Health Professions Australia", "organisation", "Selected consultation participant and request author",
              [anchor("ahpa_submission", "p4 recommendations 1–3"), anchor("apr_report", "p134")], "Participation does not imply privileged access or representative coverage."),
        actor("providers", "Providers in the pricing framework", "collective", "Agree transaction prices within applicable rules",
              [anchor("papl_february_2024", "pp9–10", role="context")], "Earlier framework only; not a roster or measured provider behaviour."),
        actor("participants", "NDIS participants", "collective", "Different management arrangements and price agreements",
              [anchor("papl_february_2024", "pp9–10", role="context"),
               anchor("independent_pricing_report", "p15, section 1.4 and footnote 15", role="context")],
              "The later 2025 report notes mixed management across supports; it does not verify original July rules."),
        actor("plan_managers", "Plan managers", "collective", "Limit compliance in plan-managed supports under earlier rules",
              [anchor("papl_february_2024", "pp9–10", role="context")], "Earlier framework, not observed July implementation."),
    ]
    for i, g in enumerate(d["gaps"]):
        c["gaps"].append(dict(id=g["id"], status=g["status"], description=g["description"],
                              lead_source_ids=g.get("lead_refs", []), next_evidence=g.get("next_evidence"),
                              boundary=g.get("boundary", "This gap remains open; no contacts or new source acquisition authorised here."),
                              origin=origin("ndis_ledger", f"/gaps/{i}")))
    # The request-comparison gap is not identical to a missing Board resolution.
    c["gaps"].append(dict(id="individual_response", status="not_established",
        description="No documented individual official response to AHPA is established.", lead_source_ids=[], next_evidence=None,
        boundary="Announced retention is not an attributed reply or rejection of every AHPA request.",
        origin=origin("ndis_ledger", "/findings/7")))
    # All 11 findings retained separately, including later context and metadata.
    specs = {
        "authority_framework": ("authority_framework", ["ndia", "board", "ceo"], ["authority"], ["final_approval"]),
        "board_route": ("procedural_notice", ["board", "ndia"], ["authority"], ["final_approval"]),
        "deadline_extension": ("procedural_notice", ["ndia"], ["consultation"], ["coverage_and_causation"]),
        "ahpa_request": ("request", ["ahpa"], ["consultation"], ["coverage_and_causation"]),
        "review_recommendation": ("recommendation", ["ndia"], ["pricing_review"], ["final_approval"]),
        "review_reasoning": ("stated_reasoning", ["ndia"], ["pricing_review"], ["coverage_and_causation", "observed_implementation"]),
        "announced_decision": ("announced_decision", ["ndia"], ["pricing_review"], ["final_approval", "original_july_instrument", "observed_implementation"]),
        "request_decision_comparison": ("analyst_comparison", [], [], ["individual_response", "coverage_and_causation"]),
        "earlier_applicability": ("context", ["ndia", "providers", "participants", "plan_managers"], ["charging_arrangements"], ["original_july_instrument"]),
        "retrospective_applicability": ("context", [], ["charging_arrangements"], ["original_july_instrument"]),
        "version_history": ("version_metadata", [], [], ["original_july_instrument"]),
    }
    for i, f in enumerate(d["findings"]):
        fid = f["id"]
        kind, actors, mechanisms, gaps = specs[fid]
        if fid == "ahpa_request":
            ev = [anchor("ahpa_submission", f["locators"][0]), anchor("apr_report", f["locators"][1], role="context")]
        elif fid == "request_decision_comparison":
            ev = [anchor("ahpa_submission", f["locators"][0]), anchor("decision_announcement", f["locators"][1])]
        else:
            evidence_role = "context" if kind == "context" else "metadata" if kind == "version_metadata" else "support"
            ev = [anchor(f["source_refs"][0], *f["locators"], role=evidence_role)]
        dates = []
        if fid in ("board_route", "ahpa_request", "review_recommendation", "review_reasoning"):
            sid = f["source_refs"][0]
            dates = [deepcopy(x) for s in c["sources"] if s["id"] == sid for x in s["dates"] if x["role"] == "document_date"]
        if fid == "board_route":
            dates.append(date("review_tor", "2024-07-01", "announced_effective_date", "Intended implementation in Terms of Reference; not approval or observed action"))
        if fid == "deadline_extension":
            dates = [date("extension_notice", "2024-03-01", "publication_date", "Dated extension announcement"),
                     date("extension_notice", "2024-03-10", "deadline", "Announced provider and stakeholder deadline"),
                     date("extension_notice", "2024-03-17", "deadline", "Announced participant deadline")]
        if fid == "announced_decision":
            dates = [date("decision_announcement", "2024-06-28", "publication_date", "Announcement publication"),
                     date("decision_announcement", "2024-07-01", "announced_effective_date", "Announced commencement; not observed implementation")]
        if fid == "earlier_applicability":
            dates = [date("papl_february_2024", "2024-02-07", "release_date", "Release date; conflicting effect-date labels remain in source metadata")]
        if fid == "retrospective_applicability":
            dates = [date("independent_pricing_report", "2025", "document_date", "Later contextual report; exact publication date unknown")]
        if fid == "version_history":
            dates = [date("papl_october_2024", "2024-10-01", "release_date", "Later version 1.3, not the original July instrument")]
        c["records"].append(record(fid, kind, f["statement"], actors, mechanisms, ev,
                                   origin("ndis_ledger", f"/findings/{i}"), [f["limit"]], dates, gaps))
    c["comparisons"] = [dict(id="compare-ahpa", comparison_record_id="request_decision_comparison",
                             request_record_ids=["ahpa_request"], recommendation_record_ids=["review_recommendation"],
                             documented_response={"state": "not_established", "record_ids": [], "gap_ids": ["individual_response"]},
                             outcome_record_ids=["announced_decision"], causal_influence_established=False)]
    answers = [
        "General Agency, Board and CEO roles and an intended Board route are documented; precise therapy-pricing authority and final approval remain unresolved.",
        "Earlier pricing rules describe different management arrangements; later analysis corroborates them. The original July rules and actual transactions remain unverified.",
        "An announced extension and AHPA's source-backed submission show a bounded participation example, not privileged access or comprehensive coverage.",
        "AHPA sought increases; the review recommended no further non-psychology indexation and the NDIA announced retention. Recommendation, announcement and final approval are separate.",
        "Consultation conveyed an alternative request; the review stated comparative-price reasoning. Original July rules and observed delivery are still needed to assess operation and effects.",
        "Historical, earlier, later and metadata-only sources remain distinct. October version history does not substitute for original July content; PDF visual verification remains incomplete.",
    ]
    for i, q in enumerate(d["questions"]):
        gaps = list(q["gap_refs"])
        if i == 3:
            gaps += ["individual_response", "original_july_instrument"]
        c["questions"].append(question(i, answers[i], "Selected non-psychology therapy case and bounded participation example",
                                       q, q["finding_refs"], [], gaps, "ndis_ledger", "supported" if i == 2 else "partial"))
    return finish_mechanisms(c, [
        ("authority", "Agency functions and intended Board route", "General authority and route are not a final approving resolution."),
        ("consultation", "Pricing review consultation", "Participation does not establish influence."),
        ("pricing_review", "Comparative analysis and announced pricing choice", "Review reasoning and announcement do not establish observed effects."),
        ("charging_arrangements", "Management-specific pricing arrangements", "Earlier and later context; original July instrument remains unread."),
    ])


def build_all():
    return {"yfys-2021.case.json": build_yfys(), "ndis-therapy-2024.case.json": build_ndis()}


def encoded(case):
    return (json.dumps(case, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="write only the two generated case files")
    group.add_argument("--check", action="store_true", help="read-only check (default)")
    args = parser.parse_args()
    from validate_cases import validate_case
    cases = build_all()
    for name, case in cases.items():
        errors = validate_case(case)
        if errors:
            raise ValueError(name + ":\n" + "\n".join(errors))
    # Validate all inputs/cases before writing either output; refuse symlink targets.
    destination = HERE / "cases"
    if destination.is_symlink():
        raise ValueError("Case directory must not be a symlink")
    for name in cases:
        if (destination / name).is_symlink():
            raise ValueError("Case file must not be a symlink")
    failures = []
    for name, case in cases.items():
        path = destination / name
        content = encoded(case)
        if args.write:
            destination.mkdir(exist_ok=True)
            if not path.exists() or path.read_bytes() != content:
                path.write_bytes(content)
        elif not path.exists() or path.read_bytes() != content:
            failures.append(name)
    if failures:
        raise ValueError("Generated case drift: " + ", ".join(failures))
    print(f"PASS: {len(cases)} local cases {'written' if args.write else 'match frozen inputs and adapters'}; no canonical or staging writes")


if __name__ == "__main__":
    main()
