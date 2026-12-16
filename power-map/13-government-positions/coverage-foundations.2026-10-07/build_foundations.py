"""Deterministic local research foundations. Read-only; outputs JSON to stdout."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PARENT = AREA / "population-batch-15.2026-10-07"
CHECKPOINT = AREA / "coverage-checkpoint.2026-10-07"
DATE = "2026-10-07"
FILES = ("protocol.json", "applicability-ledger.json", "universe-ledgers.json", "deferred-triage.json")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reference(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def build():
    c = read(PARENT / "catalog.json")
    gaps = read(CHECKPOINT / "deferred-audit.json")
    base = {"version": "0.1.0", "created_on": DATE,
            "status": "local_research_protocol_not_canonical_release",
            "holders_included": False, "canonical_import_authorized": False,
            "national_completeness_claim": False, "outreach": "prohibited"}
    protocol = {**base,
        "input_files": [reference(PARENT / "catalog.json"), reference(PARENT / "body-universe.json"),
                        reference(CHECKPOINT / "coverage-audit.json"), reference(CHECKPOINT / "deferred-audit.json")],
        "applicability_states": ["unassessed", "applicable", "functions_represented_elsewhere", "structurally_inapplicable", "unresolved"],
        "applicability_rule": "Applicability is separate from sampled/route_only/not_surveyed. No verdict follows automatically from a blank cell or source failure. Every non-unassessed observation needs a scoped rationale, read evidence and review status. Applicability does not certify complete coverage or all role types within a domain.",
        "universe_kinds": ["principal_institutions", "internal_units_or_sites", "office_or_membership_classes", "publicly_enumerated_positions"],
        "universe_rule": "A denominator belongs to one named source edition and extraction unit. Reconcile every selected source row to add, reuse, duplicate, defer or exclude. A fully transcribed source is not a complete establishment or national census.",
        "identity_rules": [
            {"id": "IR1", "rule": "Preserve immutable local IDs and inherited observations. A matching title is a candidate identity link, not canonical approval."},
            {"id": "IR2", "rule": "Keep an exact published role title separate from portfolio, chamber, committee, provider, site and unit scope. A portfolio is not necessarily an employer or legal body."},
            {"id": "IR3", "rule": "Separate office, organisational job, statutory capacity, membership class, appointment and person. Several labels attached to one source row do not establish several people."},
            {"id": "IR4", "rule": "Preserve a compound title as one description unless the source explicitly identifies separate roles. Separately printed title rows can be separate descriptions without importing their shared occupant."},
            {"id": "IR5", "rule": "Retain a bounded pool where individual persistent places are not evidenced. Do not create numbered seats or derive permanent capacity from a roster."},
            {"id": "IR6", "rule": "Retain acting, interim, honorary, ex officio and other qualifiers as observations. Do not strip them to assert an unqualified permanent office, tenure or vacancy."},
            {"id": "IR7", "rule": "Renaming, transfer, split, merger, abolition and recreation require a recorded continuity proposal with before/after evidence and a separate substantive decision. No continuity is inferred here."},
            {"id": "IR8", "rule": "Source observation date, document as-at date, publication/update date, legal effectiveness and electoral use date are distinct. Do not copy any of them into position validity without reviewed support."},
            {"id": "IR9", "rule": "Role templates and function facets are analytical. Similar wording does not establish legal equivalence, authority, rank, parliamentary status or universal jurisdictional applicability."},
            {"id": "IR10", "rule": "Government inclusion needs an explicit context basis; public funding, statutory origin or directory inclusion alone is insufficient for all posts."},
            {"id": "IR11", "rule": "A role source must be substantively read and have a claim-specific locator. A search snippet or unavailable source remains a lead. Shared pages and repeated URLs are not independent corroboration."},
            {"id": "IR12", "rule": "Do not infer reporting, appointment, control, delegation, employment or powers from a title, chart layout, website, portfolio or scope parent."}
        ],
        "source_time_fields": {"observed_on": "Date researcher read the evidence", "document_as_at": "Date the document says its description is as at; not role commencement",
            "publication_date": "Publication date only when explicitly established", "source_last_updated": "Page update date, not legal validity",
            "effective_from": "Claim-specific legal/administrative effect, if evidenced", "effective_to": "Claim-specific ending effect, if evidenced",
            "electoral_use_from": "Election or event at which geographic arrangements apply; separate from determination or enrolment",
            "position_validity": "Remains unknown until a reviewed role-specific continuity/effectiveness claim"},
        "source_time_rule": "Store dates with source ID, date meaning and locator; preserve unknowns as null. Do not use a future scheduled event as a completed event.",
        "continuity_decision_fields": ["local_decision_id", "before_description_ids", "after_candidate_keys", "proposed_relation", "evidence", "temporal_scope", "alternatives", "status", "reviewer_decision"],
        "continuity_relations": ["same_office_renamed", "scope_changed", "split", "merged", "abolished", "new_office", "concurrent_capacity", "unresolved"],
        "release_gates": ["Source observation and safe local description", "Substantive identity or boundary review", "Canonical reconciliation and release proposal", "Exact canonical apply authorisation if requested", "Holder layer and MCP deployment only as separately authorised work"],
        "admission_rule": "This protocol permits provisional local research using inherited templates; it grants no substantive approval and cannot override unresolved identity or taxonomy evidence. Source-backed label admission is not legal establishment certification.",
        "new_pilot_scope": "Commonwealth dated ministry title universe; three selected parliamentary committees; shadow-office taxonomy and House division identity reviewed as proposals only. No state/territory expansion, full electoral census, holders or authority edges in this pilot."
    }
    applicability = {**base, "base_catalogue": reference(PARENT / "catalog.json"),
        "meaning": "Frozen baseline. Later batches append separately evidenced applicability observations; they do not overwrite this baseline or the legacy coverage status. No automatic last-observation-wins approval.",
        "rows": [{"id": f"apl-{i:04d}", "jurisdiction_id": x["jurisdiction_id"], "domain": x["domain"],
                  "legacy_research_status": x["status"], "applicability_status": "unassessed", "evidence": [],
                  "scope_boundary": None, "review_status": "unreviewed", "denominator": None,
                  "national_completion_percentage": None} for i,x in enumerate(c["coverage"],1)]}
    universe = read(PARENT / "body-universe.json")
    universe_record = {"id": "univ-cw-directory-197-observed-2026-10-05", "jurisdiction_id": "AU",
        "source_snapshot": reference(PARENT / "body-universe.json"), "source_id": universe["source_id"],
        "description": universe["universe_definition"], "observed_on": universe["observed_on"],
        "document_as_at": None, "publication_date": None, "effective_from": None, "effective_to": None,
        "count_unit": "body label row in one inspected Directory index", "source_row_count": len(universe["rows"]),
        "extraction_state": universe["enumeration_state"],
        "row_dispositions": {"linked_to_sampled_descriptions": sum(r["position_coverage"] == "sampled" for r in universe["rows"]),
                             "position_research_not_started": sum(r["position_coverage"] == "not_started" for r in universe["rows"])},
        "position_completeness_denominator": None, "identity_review_status": "unreviewed"}
    ledgers = {**base, "ledger_rule": protocol["universe_rule"],
        "ledgers": [{"kind": k, "universes": [universe_record] if k == "principal_institutions" else [],
                     "limits": "Empty ledger means no eligible universe recorded here, not no institutions, sites, classes or positions. Bounded sample cohorts are not silently promoted into complete source universes."}
                    for k in protocol["universe_kinds"]]}
    triage_rows = []
    for r in gaps["explicit_open_deferrals"]:
        action = ("Obtain dated visually verified chart; reconcile exact boxes and inherited titles separately" if r["kind"] == "chart_investigation" else
                  "Revisit the exact source/title/scope boundary; permit evidenced shared-function or non-analogue outcome, never force a new office")
        triage_rows.append({"id": r["id"], "category": "explicit_open_selection", "source_audit_pointer": "/explicit_open_deferrals/"+str(len(triage_rows)),
                           "status": "queued_not_researched_in_foundations", "next_action": action, "resolution": None,
                           "substantive_review": "unreviewed"})
    for category, key in (("nested_sa_reconciliation", "nested_sa_row_reconciliations"),
                          ("other_named_identity_or_freshness", "additional_named_identity_taxonomy_and_freshness_issues")):
        for i,r in enumerate(gaps[key]):
            triage_rows.append({"id": category+":"+str(i+1), "category": category, "source_audit_pointer": f"/{key}/{i}",
                               "status": "queued_not_researched_in_foundations", "next_action": "Preserve the source-audit issue and overlap; require issue-specific evidence before proposing identity, taxonomy or currency resolution",
                               "resolution": None, "substantive_review": "unreviewed"})
    triage = {**base, "source_audit": reference(CHECKPOINT / "deferred-audit.json"),
              "unit_warning": "19 heterogeneous open selections, six nested SA questions and 20 other named issue groups. These overlap and are not an additive missing-office count. Historical gap text stays in the checkpoint appendix.",
              "rows": triage_rows}
    return dict(zip(FILES, (protocol, applicability, ledgers, triage)))


def validate_saved():
    errors = []
    for name, expected in build().items():
        try:
            if read(HERE / name) != expected:
                errors.append("saved-contract-mismatch:"+name)
        except (OSError, ValueError) as e:
            errors.append("unreadable:"+name+":"+str(e))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", choices=FILES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        errors = validate_saved()
        try:
            rows = read(HERE / "applicability-ledger.json")["rows"]
            row_count = len(rows)
            unassessed = bool(rows) and all(r["applicability_status"] == "unassessed" for r in rows)
        except (OSError, ValueError, KeyError, TypeError):
            row_count, unassessed = None, None
        print(json.dumps({"ok": not errors, "errors": errors, "applicability_rows": row_count, "all_applicability_unassessed": unassessed}))
        raise SystemExit(bool(errors))
    if not args.file:
        parser.error("choose --file or --check")
    print(json.dumps(build()[args.file], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
