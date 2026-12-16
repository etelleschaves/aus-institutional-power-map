#!/usr/bin/env python3
"""One-time, bounded conversion of the three frozen reviewed Lens examples.

This is not a general article extractor. It copies the original case without
editing it and adds explicit, reviewable annotations from its existing evidence.
Existing derivatives are never overwritten. --check compares the content without
review metadata, allowing a subsequent bounded review to be recorded separately.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent.parent
BASE = HERE.parent
ROOT = BASE.parents[1]
DAY = "2026-10-20"
spec = importlib.util.spec_from_file_location("lens02_preparer_contract", HERE / "tools/lens_v02.py")
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


def confined(path):
    return contract.safe_path(ROOT, str(path.relative_to(ROOT)))


def read(path):
    return contract.read_json(confined(path))


def pin(path):
    path = confined(path)
    return {"path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def date(value=None, precision=None):
    return {"value": value, "precision": precision or ("day" if value else "unknown")}


def dated(kind, value, refs, note, precision=None):
    return {"kind": kind, "date": date(value, precision), "evidence_refs": refs, "note": note}


AUTHORITY = {
    "c-review-remit": (["Commonwealth; announced review only"], [
        "Confined to the published terms of reference; not a coercive or statutory investigative power.",
        "A remit is not evidence that any review task was completed."]),
    "c-gems": (["Commonwealth; selected GEMS Act provisions"], [
        "Secretary designates an SES position in writing; its occupying employee is distinct from the position.",
        "Ministerial product determinations under ss 23/33 are not the same function as administration under ss 70–71.",
        "No heat-pump-specific determination, application date or individual holder established."]),
    "c-safeguardlaw": (["Commonwealth; selected NGER Act s 22XS"], [
        "Ministerial rule-making is subject to the statutory constraints in the selected provision.",
        "CER administration is not unrestricted reform design or power to impose a tax.",
        "Subordinate rules and individual facility coverage remain outside this check."]),
    "c-hptilaw": (["Commonwealth; hydrogen production tax offset"], [
        "Eligible production timing starts in July 2027; other eligibility and offset-period conditions apply.",
        "Refundable offset: positive taxable profit is not a blanket prerequisite.",
        "No 2026 production payment or actual successful claim is established."]),
    "c-fmialaw": (["Commonwealth; selected Future Made in Australia Act provisions"], [
        "Ministerial direction to undertake an assessment, Secretary's assessment/findings and support under other laws are separate steps.",
        "No biomethane direction, completed assessment, strategic designation or funding award verified.",
        "Treasury canonical identity remains ambiguous."]),
    "c-aemopowers": (["East-coast gas system under the inspected historical National Gas Law; WA excluded"], [
        "Monitoring and threat identification are ongoing functions, not all conditional on an existing threat.",
        "Trading and written directions are threat-qualified and subject to the applicable rules and safeguards.",
        "Relevant-user directions exclude small customers; equipment and flow directions are separately described.",
        "No routine paid demand-response scheme or actual exercise is established."]),
    "c-solrlimit": (["East-coast gas system; later National Gas Amendment Rule 2026 No 5"], [
        "Tier 3 threat and inadequate market response conditions, with other safeguards, qualify the last-resort framework.",
        "Supply and demand-response services are included; that is not routine demand-first operation.",
        "Transitional and substantive schedules commence separately, with companion-rule sequencing.",
        "Cost thresholds are have-regard principles, not unconditional hard caps.",
        "No tender, procurement or exercise is established; companion rules and Procedures were not fully audited."]),
    "c-nzeafunction": (["Commonwealth; selected as-made NZEA Act provisions"], [
        "Broad coordination/advice functions differ from the specific power-station closure process.",
        "No commissioned LNG regional study or individual worker entitlement established."]),
}

QUALIFIERS = {
    "c-r2e": ["Small, gradually increasing obligation on the largest users; replacing NSW/Victorian targets, not just certificate creation."],
    "c-r3b": ["Regulated networks; exact rules and jurisdictional protections remain incompletely verified."],
    "c-r3e": ["New network expenditure; safe operation through phase-out is the proposed constraint."],
    "c-r3f": ["Recommendation says no bill increases; body-text tolerance of bounded increases remains an unresolved tension."],
    "c-r3g": ["Redundant parts of the regulated asset base; network/state sharing is not physical cleanup funding."],
    "c-r3h": ["Gas producers, not only LNG exporters; offshore-title law does not verify a distribution-network levy."],
    "c-r4b": ["Sufficient volumes of technology-neutral firmed capacity; not an executed gas-generation tender."],
    "c-r4d": ["Existing gas generators; forecasts are not investment approvals."],
    "c-r6c": ["Routine paid demand response AND preference for demand reduction over supply-side solutions; inclusion alone is not equivalent."],
    "c-r7f": ["Survey likely cleanup costs, not adjudicate legal liabilities; existing offshore duties remain distinct."],
    "c-esemstage": ["Queensland excluded from the March agreement/in-principle responses; design and legislation were still to develop."],
    "c-codesign": ["AER observer and LEK facilitator roles announced for the future; no attendance or performance verified."],
    "c-noptafuture": ["Additional functions attributed to the supporting branch, not automatically statutory Titles Administrator powers; no backdating to May."],
    "c-brigalow": ["Brigalow's 400 MW gas peaker and adjacent Kogan Creek Power Station remain separate assets."],
    "c-laterisp": ["Later 17 GW projection and earlier 15 GW discussion have different model editions; do not silently replace one with the other."],
    "c-numberaudit": ["85 TJ/PJ discrepancy concerns supply/availability, not demand; intended unit/period not resolved."],
    "c-biomethaneaudit": ["Capacity, actual production, period and coverage may differ; conversion does not reconcile the two quantities."],
}


def annotations(case):
    result = []
    for c in case["claims"]:
        cid = c["id"]
        proposal = case["packet_id"].startswith("grattan") and re.fullmatch(r"c-r[1-7][a-h]", cid)
        mode = "proposal" if proposal else c["kind"]
        jurisdiction, conditions = AUTHORITY.get(cid, ([], [])) if mode == "authority" else ([], [])
        dates = []
        if c["event_date"]["precision"] != "unknown":
            kind = "publication" if proposal else "announcement" if mode == "announcement" else "reported_event"
            dates.append({"kind": kind, "date": c["event_date"],
                          "evidence_refs": c["evidence_refs"],
                          "note": ("Publication of Grattan's recommendation; neither adoption nor implementation."
                                   if proposal else
                                   "Original case's bounded date retained. This label alone does not establish a legal decision, commencement or exercise.")})
        result.append({
            "claim_id": cid, "mode": mode, "jurisdictions": jurisdiction,
            "conditions": conditions, "qualifiers": [*c["limits"], *QUALIFIERS.get(cid, [])]
                if case["packet_id"].startswith("grattan") else list(c["limits"]),
            "dates": dates,
            "assessment_note": "Annotation of the preserved reviewed case, not new source research. Unspecified jurisdiction, conditions or dates have not been independently reconstructed."
        })
    byid = {c["claim_id"]: c for c in result}
    if case["packet_id"].startswith("grattan"):
        byid["c-malabar"]["dates"] = [
            dated("decision", "2020-11", ["e-malabar"], "ARENA's later account reports a support agreement; not an audit of disbursement.", "month"),
            dated("reported_event", "2023-06", ["e-malabar", "e-malabarproject"], "Reported Malabar opening; not continuous production.", "month"),
            dated("publication", "2023-06-20", ["e-malabar"], "Publication of ARENA's retrospective account.")
        ]
        byid["c-solrlimit"]["dates"] = [
            dated("decision", "2026-06-25", ["e-solrrule"], "Final amending rule, after the article cutoff."),
            dated("commencement", "2026-07-16", ["e-solrrule"], "Clause 2: scheduled transitional Schedule 1 commencement."),
            dated("commencement", "2027-04-01", ["e-solrrule"], "Clause 2: scheduled substantive Schedule 2 commencement, sequenced with companion rules; no actual exercise inferred."),
            dated("exercise", None, ["e-solrrule"], "Tender, procurement and operation not verified.")
        ]
        byid["c-rentalmade"]["dates"] = [
            dated("commencement", "2025-07-01", ["e-rental"], "Instrument commencement. This is NOT reused as the Governor in Council's making date."),
            dated("decision", None, ["e-rental"], "Exact making date not separately reconstructed in this derivative."),
            dated("application", None, ["e-rental"], "Appliance-specific application dates and exceptions are distinct; not exhaustively enumerated here.")
        ]
        byid["c-hptilaw"]["dates"] = [
            dated("application", "2027-07", ["e-hpti"], "Eligible production period begins; other statutory conditions apply.", "month"),
            dated("exercise", None, ["e-hpti"], "No actual production payment or successful claim verified.")
        ]
        byid["c-noptafuture"]["dates"] = [
            dated("application", "2026-07-13", ["e-nopta"], "Current page's effective-date account for the supporting branch; not a statutory-office commencement finding.")
        ]
    if case["packet_id"].startswith("regis"):
        c = next(c for c in case["claims"] if c["id"] == "c-company")
        byid["c-company"]["dates"] = [
            dated("announcement", "2024-05-06", c["evidence_refs"], "Corporate announcement; not an environmental or mining permission."),
            dated("decision", None, c["evidence_refs"], "Exact internal corporate decision day unverified.")
        ]
    return result


def quantitative(case):
    if not case["packet_id"].startswith("grattan"):
        return [], []
    def q(id, cid, value, unit, subject, period, scenario, edition, note):
        claim = next(c for c in case["claims"] if c["id"] == cid)
        return dict(id=id, claim_id=cid, evidence_refs=claim["evidence_refs"],
                    subject=subject, value=value, unit=unit, period=period,
                    scenario=scenario, edition=edition, note=note)
    common = ("Printed electricity-output endpoint series",
              "Printed average-daily label; intended time unit unresolved",
              "Report's endpoint comparison; model not replicated", "Grattan May 2026 p 50")
    qs = [
        q("q-output-start", "c-numberaudit", 2109, "GWh", *common, "First printed endpoint, not independently validated."),
        q("q-output-end", "c-numberaudit", 691, "GWh", *common, "Second printed endpoint; endpoint arithmetic only."),
        q("q-output-percent", "c-numberaudit", 61, "%", *common, "Printed percentage retained, never overwritten by the calculated result."),
        q("q-availability-text", "c-numberaudit", 85, "TJ/day", "Additional gas supply/availability", "Daily; text description", "Figure 6.1 supply comparison", "Grattan May 2026 pp 64–65", "Text label; not demand. Intended relationship to figure unit unresolved."),
        q("q-availability-figure", "c-numberaudit", 85, "PJ", "Additional gas supply/availability", "Figure annotation does not settle intended period", "Figure 6.1 supply comparison", "Grattan May 2026 pp 64–65", "Printed annotation conflicts with scale/text; no automatic replacement."),
        q("q-malabar-rate", "c-biomethaneaudit", 95, "TJ/year", "Malabar biomethane figure", "Per year", "Capacity versus realised production unresolved", "Grattan May 2026 p 29", "Conversion is valid; comparability with Figure 3.1 is not established."),
        q("q-biomethane-figure", "c-biomethaneaudit", 0.01, "PJ", "Figure 3.1 current biomethane quantity", "Unresolved", "Production versus capacity and coverage unresolved", "Grattan May 2026 p 28", "Not treated as the same quantity as Malabar's annual figure."),
        q("q-isp-earlier", "c-laterisp", 15, "GW", "Gas generation projection", "Forecast horizon as discussed; not reconstructed", "Earlier inputs", "Grattan May 2026 discussion", "Not silently replaced by later model."),
        q("q-isp-final", "c-laterisp", 17, "GW", "Gas generation projection", "Final ISP horizon; not reconstructed", "Final 2026 ISP inputs", "AEMO final ISP 25 June 2026", "Later model edition; not a correction of the earlier number.")
    ]
    calcs = [
        dict(id="calc-output-decline", kind="percent_decrease", input_ids=["q-output-start", "q-output-end"],
             reported_quantity_id="q-output-percent", result_unit="%", tolerance=0.01,
             note="Internal arithmetic discrepancy only. Does not resolve the original unit, time basis, endpoints or model."),
        dict(id="calc-malabar-conversion", kind="unit_conversion", input_ids=["q-malabar-rate"],
             reported_quantity_id=None, result_unit="PJ/year", tolerance=0.000001,
             note="95 TJ/year = 0.095 PJ/year. This conversion does NOT reconcile Figure 3.1's 0.01 PJ or decide capacity versus production.")
    ]
    return qs, calcs


def derivative(path):
    case = read(path)
    details = annotations(case)
    modes = {c["claim_id"]: c["mode"] for c in details}
    sources = []
    archive = {
        "s-grattan": "grattan-out-of-gas.pdf",
        "s-solrrule": "aemc-solr-final-rule-2026-no5.pdf",
    } if case["packet_id"].startswith("grattan") else {}
    for s in case["sources"]:
        sources.append({
            "source_id": s["id"], "edition": s["title"],
            "content_date": date(),
            "inspection_note": s["inspection_note"] + " Lens 0.2 adds no new online inspection. Publication date is not proof of a mutable page's historical contents.",
            "artifact": pin(BASE / "research/grattan-gas.2026-10-20/sources" / archive[s["id"]]) if s["id"] in archive else None
        })
    coverage = dict(status="not_applicable", basis="Short article case; no bounded chapter-end recommendation list identified. This is not a claim of exhaustive source extraction.",
                    source_id=case["article"]["source_id"], expected_sections=[], rows=[])
    local = []
    if case["packet_id"].startswith("grattan"):
        existing = read(BASE / "research/grattan-gas.2026-10-20/recommendation-coverage.json")
        coverage = dict(status="enumerated", basis=existing["basis"] + " Coverage measures representation only, not government adoption or whole-document factual completeness.",
                        source_id="s-grattan",
                        expected_sections=[dict(id=f"r{i}", expected_count=n) for i, n in enumerate([6, 7, 8, 5, 3, 4, 6], 1)],
                        rows=[])
        ev = {e["id"]: e for e in case["evidence"]}
        for r in existing["rows"]:
            cid = r["claim_id"]
            coverage["rows"].append(dict(
                id=r["id"].lower(), section_id=r["id"][:2].lower(),
                locator=ev["e-" + r["id"].lower()]["locator"],
                claim_id=cid, check_claim_ids=[r["check_claim"]] if r["check_claim"] else [],
                disposition="represented", reason=r["disposition"] + " " + r["implementation"],
                qualifiers=next(d["qualifiers"] for d in details if d["claim_id"] == cid)))
        seed = ROOT / "Australian_institutional_power_map to provide.md"
        local = [dict(
            id="local-seed-mentions", **pin(seed),
            locator="Lines 216, 237–238, 242, 1130 and 1437 in the pinned local seed",
            description="Seed mentions CEFC, AEMC, AEMO, NOPSEMA, Jemena and Grattan. Demonstrates wider project presence despite bounded inventory no-matches.",
            claim_ids=[], role="context",
            limits="Local descriptive presence only. Not canonical identity assignment, legal authority, participation or new remote support; no existing substantive claim is upgraded.")]
    qs, calcs = quantitative(case)
    return dict(
        schema_version="0.2.0", packet_id=case["packet_id"] + "-lens02", created_on=DAY,
        parent=pin(path), case=case, claim_details=details, source_details=sources,
        local_evidence=local,
        connection_details=[dict(connection_id=e["id"], mode=modes[e["claim_ids"][0]],
                                 note="Typed from the same cited claim. Original predicate and qualifications remain unchanged; an announcement or proposal is not performance.")
                            for e in case["connections"]],
        coverage=coverage, quantities=qs, calculations=calcs,
        review=dict(status="unreviewed", reviewer=None, reviewed_on=None, content_sha256=None,
                    scope=["Versioned annotation of the preserved 0.1 case; original review metadata is historical context only."],
                    limitations=["Not a fresh factual/legal source audit. No human approval of these derivatives is claimed."],
                    human_approved=False),
        controls=dict(canonical_record=False, canonical_writes=False, published=False, mcp_activated=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for item in read(HERE / "preservation.json")["files"]:
        target = contract.safe_path(ROOT, item["path"])
        if hashlib.sha256(target.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Preserved input changed: " + item["path"])
    paths = sorted(confined(BASE / "packets").glob("*.json"))
    outputs = [(confined(HERE / "packets" / (p.stem + "-lens02.json")), derivative(p)) for p in paths]
    if not outputs:
        raise ValueError("No preserved inputs selected.")
    for path, packet in outputs:
        errors = contract.validate_packet(packet, ROOT)
        if errors:
            raise ValueError(str(path) + ": " + "\n".join(errors))
    if args.write and any(p.exists() for p, _ in outputs):
        raise ValueError("A derivative already exists. Never overwrite a reviewed run; use --check or a separately versioned successor.")
    for path, packet in outputs:
        if args.check:
            actual = read(path)
            if {k: v for k, v in actual.items() if k != "review"} != {k: v for k, v in packet.items() if k != "review"}:
                raise ValueError("Derivative content drift: " + str(path))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            confined(path)
            with path.open("x", encoding="utf-8") as handle:
                json.dump(packet, handle, indent=2, ensure_ascii=False, allow_nan=False)
                handle.write("\n")
    print(json.dumps({"ok": True, "derivatives": len(outputs), "wrote": args.write}))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
