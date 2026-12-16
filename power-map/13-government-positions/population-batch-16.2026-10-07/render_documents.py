"""Read-only rendering of this dated batch's registers to stdout."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def esc(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"] +
                     ["| " + " | ".join(esc(v) for v in row) + " |" for row in rows])


def render():
    c, m, sample = read("catalog.json"), read("ministry-universe.json"), read("committee-sample.json")
    manifest = read("batch-manifest.json")
    bodies = {b["id"]: b for b in c["bodies"]}
    sources = {s["id"]: s for s in c["sources"]}
    newids = set(manifest["added_position_ids"])
    positions = [p for p in c["positions"] if p["id"] in newids]
    def source_link(sid):
        s=sources[sid]
        return "["+sid+"]("+s["url"]+")"
    pos = ["# Commonwealth executive and committee position register", "7 October 2026 · Provisional local descriptions · No holders",
           "This register contains all 83 new descriptions in [batch sixteen](README.md): 75 executive labels from one source as at 1 July 2025 and eight committee-linked role descriptions. It does not count people, independent permanent seats or the current establishment. Exact source titles are preserved; portfolio and chamber context remain separate.",
           "All records retain analyst-proposed classification, provisional identity, unreviewed status, unknown validity/capacity and unassessed currentness/vacancy. No new pool is created. The [machine catalogue](catalog.json) retains each claim-specific evidence locator and limitation.",
           "## Ministry descriptions", "The official [dated ministry list]("+sources[m["source_id"]]["url"]+") is the title evidence for every row below. It was linked as latest when read, but remains dated 1 July 2025. Multiple titles are not people; each compound title stays intact. All use the inherited Australian Government context gpb-0002, not inferred portfolio employers.",
           table(["ID", "Exact title", "Analytical type", "Portfolio and source row"], [(r["position_id"], r["title"], r["role_type_recommendation"], r["portfolio_heading"]+" / row "+str(r["table_row"])+( " / parenthetical" if r["observation_kind"]=="parenthetical_title" else "")) for r in m["rows"] if r["disposition"]=="include"]),
           "## Committee descriptions", "All eight descriptions use freshly read official Parliament HTML. Chair and deputy are office-form descriptions; the two explicit Committee Secretary labels are organisational-job descriptions. Shared staffing, statutory capacity and cross-term continuity are not established.",
           table(["ID", "Exact title", "Committee context", "Type", "Evidence and locator"], [(p["id"],p["title"],bodies[p["body_id"]]["label"]+" ("+p["body_id"]+")",p["role_type_ids"][0],"; ".join(source_link(e["source_id"])+" — "+e["locator"] for e in p["evidence"])) for p in positions if p["role_type_ids"][0].startswith("parliament_committee_")]),
           "The House committee is distinct from the Senate References committee and the paired Senate Legislation committee. Joint Public Accounts and Audit is a separate joint context. The Senate secretary slot remains deferred; generic shared Secretariat wording was not promoted to a role title. [Committee sample](committee-sample.json)."]
    title_rows = ["# Dated ministry title universe", "7 October 2026 · Source as at 1 July 2025",
                  "The [PM&C ministry list]("+sources[m["source_id"]]["url"]+") contains 76 main Title-column rows plus seven separately parenthesised role labels in 15 portfolio sections. All 83 label occurrences are dispositioned below: 75 new descriptions, two unchanged inherited-label links and six deferrals. No duplicate exact titles were found. This is complete reconciliation of this inspected source's title labels, not a current establishment or national census.",
                  "The responsibilities guide is supporting classification evidence only; its repeated offices across department tables are not another enumeration universe. Names and Other Chamber representatives are excluded. Labels in parentheses are kept separately associated with their main row without assuming separate people or legal offices. [Machine universe](ministry-universe.json).",
                  "## All source labels",
                  table(["Observation", "Portfolio", "Source row", "Exact label", "Disposition", "Position or reason"], [(r["observation_id"],r["portfolio_heading"],str(r["table_row"])+(" parenthetical" if r["observation_kind"]=="parenthetical_title" else ""),r["title"],r["disposition"],r["position_id"] or r["deferral_reason"]) for r in m["rows"]]),
                  "## Identity safeguards", "The Prime Minister and conditional Cabinet Secretary remain unchanged inherited descriptions; the source links do not replace their evidence, reclassify them or certify continuity. Assistant Treasurer uses minister, supported by the guide's explicit Role column, not an automatic match to the word Assistant. No parliamentary-secretary duplicate descriptions are created from assistant-minister labels. The source's legal-designation explanation is not a newly decomposed appointment layer.",
                  "Deputy Prime Minister is an explicitly separate parenthetical role, not part of the Minister for Defence title. Five other parenthetical chamber-business/leadership labels and the Executive Council vice-presidency remain deferred for dedicated context and taxonomy review. No shadow title or electoral place is included."]
    sources_doc = ["# Sources and remaining gaps", "7 October 2026",
                   "Twenty-six source observations were added: 17 HTML reads and nine unavailable retrieval attempts. Seven Parliament pages were accessible in the ordinary in-app browser after web-fetch failures; successful and failed observations are retained separately. Six identity/design pages were read, and two additional APH reference routes remained unavailable. No new PDF was inspected. The three inherited PDF observations and their receipts remain unchanged.",
                   "All 83 new position descriptions cite readable HTML. Classification and identity-design sources do not automatically become role-existence evidence. Repeated URLs and correlated pages are not independent corroboration. [Source-time sidecar](source-temporality.json) preserves document as-at, page-update, contextual and planned-event dates separately from position validity.",
                   table(["Source", "Access", "Scope and limitation"], [("["+s["id"]+" — "+s["title"]+"]("+s["url"]+")",s["access_state"],s["scope"]+" "+s["limits"]) for s in c["sources"] if s["id"] in manifest["added_source_ids"]]),
                   "## Ministry deferrals", table(["Label", "Reason"],[(r["title"],r["deferral_reason"]) for r in m["rows"] if r["disposition"]=="deferred"]),
                   "## Committee scope and deferrals", table(["Committee and chamber", "Descriptions added", "Open selected slot"],[(r["selected_context"]+" — "+r["chamber_context"],len(r["position_ids"]),"; ".join(x["reason"] for x in r["deferred_roles"]) or "None within the chosen three-category budget; institution-wide coverage unknown") for r in sample["rows"]]),
                   "The six ministry labels and one committee category are different research units, not seven proven missing offices. Ordinary committee membership, substitution, membership bases, complete staffing, cross-term continuity and powers were outside this sample.",
                   "## Earlier gaps remain open", "The [foundations triage](../coverage-foundations.2026-10-07/deferred-triage.json) routes the checkpoint's 19 heterogeneous selection records, six nested SA title questions and 20 other named issue groups. This batch resolves none of them. New pending taxonomy and electoral-identity proposals are in [the identity review](Identity_and_time_review.md). No unread route was promoted to evidence, no historical source was overwritten and no current-establishment certification was added."]
    identity = read("identity-review.json")
    identity_doc = ["# Identity and source time review", "7 October 2026 · Five proposals pending substantive review",
                    "This batch implements safe local observation fields and preserves unresolved identity boundaries. It does not add a shadow-minister template, electoral division, individual parliamentary place or continuity edge. All five proposals below remain pending; factual source observations are separate from analyst modelling choices.",
                    "## Source findings", table(["Finding", "Official sources"],[(r["finding"],", ".join(source_link(s) for s in r["source_ids"])) for r in identity["source_findings"]]),
                    "## Pending modelling decisions", table(["Decision", "Proposal and limits", "Review needed"], [(r["id"]+" — "+r["topic"],r["proposal"]+" "+r["limits"],r["approval_needed"]) for r in identity["proposals"]]),
                    "## Dates retained without invented validity", "The ministry list and supporting guide describe 1 July 2025. They were inspected on 7 October 2026. Neither date becomes an office commencement date. The House committee's appointment narrative concerns the committee, not the start of each chair/deputy/secretary role. A historical Senate order mentioned on a committee page is not a newly inspected legal instrument.",
                    "The AEC ACT announcement describes a planned determination on 8 October 2026. That is after this observation date, so completion and electoral-effective dates stay null. Announced retention of names with boundary change demonstrates why a name match cannot decide institutional continuity. These examples establish modelling requirements, not approval of a specific redistribution or office lifecycle.",
                    "The [time sidecar](source-temporality.json) records named date meanings, source IDs and context observations. The [research record](research-identity.json) supplies precise source locators and additional limits. All 83 new positions still have null valid_from, valid_to and capacity, with current and vacancy status not_assessed.",
                    "## Applicability and release gates", "Two [applicability observations](applicability-observations.json) propose applicable for the selected executive-title categories and committee-role categories in Commonwealth scope. Both remain pending. They do not approve all roles in those domains, change any of the 480 baseline applicability verdicts, or supply a completeness denominator.",
                    "The source facts may support a later reviewed extension, but this batch does not apply any of the five pending decisions to canonical data. Holder research, canonical import and MCP deployment remain separate gates. There is no outreach."]
    return {"Position_register.md":"\n\n".join(pos)+"\n", "Ministry_title_universe.md":"\n\n".join(title_rows)+"\n",
            "Sources_and_gaps.md":"\n\n".join(sources_doc)+"\n", "Identity_and_time_review.md":"\n\n".join(identity_doc)+"\n"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file",choices=render().keys())
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    docs=render()
    if args.check:
        bad=[name for name,text in docs.items() if not (HERE/name).exists() or (HERE/name).read_text()!=text]
        print(json.dumps({"ok":not bad,"documents_checked":len(docs),"mismatches":bad}))
        raise SystemExit(bool(bad))
    if not args.file:parser.error("choose --file or --check")
    print(docs[args.file],end="")


if __name__ == "__main__":
    main()
