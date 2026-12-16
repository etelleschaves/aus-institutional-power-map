"""Read-only acceptance integrity checks; not legal-truth verification."""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = HERE.parent / "assembly-exercise-followup.2026-10-15"
spec = importlib.util.spec_from_file_location("assembly_followup_checks", STUDIES / "validate_followup.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
read, digest, pointer, checked_ref = checks.read, checks.digest, checks.pointer, checks.checked_ref
PREFIX = "power-map/13-government-positions/"
IDS = ["PE1", "PE2", "PO1"]
INDEX_REF = {"path": PREFIX + "assembly-exercise-followup.2026-10-15/recommendations.json",
             "sha256": "432c5587bcd4018316e0a01d4ca427e353dfe8a2b73be9564958b551172f09a9"}
SHEET_REF = {"path": PREFIX + "assembly-exercise-followup.2026-10-15/README.md",
             "sha256": "ea7ba5a816ffe133563bc0744d2abfcc4ddc0caadb9adccdc88501d8de7d0f67"}
BASELINE_REF = {"path": PREFIX + "assembly-exercise-followup.2026-10-15/preservation-baseline.json",
                "sha256": "4f00d17e606c93808e4afe70866e463a2d7ba2942f000ffee9ec8a58730345bd"}
RECEIPT_REF = {"path": PREFIX + "assembly-exercise-followup.2026-10-15/verification.json",
               "sha256": "c29f3c4c0ed3ed42941e4d18f59824dbc332399f6cacc31874a8f264bf8bdfaf"}
PRIOR_PATH = PREFIX + "authority-identity-acceptance.2026-10-14/acceptance-ledger.json"
PRIOR_HASH = "9ae8f360bd415ec18c38f0613404bace336cbee21557e9a8bbd17bd2fe72afc4"
CATALOGUE_REF = {"path": PREFIX + "population-batch-23.2026-10-12/catalog.json",
                 "sha256": "6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8"}
RESEARCH_STATUS = {
    "PE1": "accepted_proof_house_record_other_stages_unresolved",
    "PE2": "accepted_historical_publication_account_direct_chain_unresolved",
    "PO1": "accepted_edition_bound_rule_descriptions_actual_exercise_unresolved"
}
GAP_STATUSES = {
    "PE1-G1": "not_established",
    "PE1-G2": "retained_from_PA4_except_tabling_narrowed",
    "PEP-G1": "retained_unresolved",
    "PEP-G2": "retained_unresolved",
    "PEP-G3": "retained_unresolved",
    "PO-G1": "retained_unresolved",
    "PO-G2": "retained_unresolved",
    "PO-G3": "retained_unresolved",
    "PO-G4": "retained_unresolved"
}
PRIOR_UPDATES = {
    "PA1": [
        16,
        [
            "PO1"
        ],
        "edition_bound_rule_map_supplemented_applicability_unresolved",
        "Retain PA1's edition-bound rule map and formal-condition versus explanatory-wording discrepancy. PO1 adds selected Clerk duties and seniority, committee-capacity and output-route distinctions as text-only descriptions. It does not establish the complete rule state on 6 August 2026, exhaust later amendments or resolve the visual gap."
    ],
    "PA2": [
        17,
        [
            "PO1"
        ],
        "officer_candidates_retained_selected_functions_described_no_admission",
        "Retain PA2's four officer-label candidates, including the plural Clerk-Assistants pool. PO1 supplies selected Clerk functions and conditional substitution by the next officer in seniority, not automatic inheritance by every Deputy or assistant label. Establishment, distinct posts, actual seniority, appointments and broader administrative coverage remain unresolved; no admission or staffing count follows."
    ],
    "PA3": [
        18,
        [
            "PE1",
            "PO1"
        ],
        "capacity_distinctions_retained_no_continuous_chair_or_holder_inference",
        "Retain PA3's separate Speaker office, committee body, membership and dated 22 June 2023 chair-capacity observation, including its source-number discrepancy. PE1 records a committee Chair's tabling capacity without assigning a named holder or proving a continuous chair interval. PO1 preserves that committee membership does not alone establish chair capacity. No later appointment or uninterrupted interval is inferred."
    ],
    "PA4": [
        19,
        [
            "PE1",
            "PE2"
        ],
        "proof_tabling_gap_narrowed_publication_account_added_full_chain_unresolved",
        "Narrow only PA4's unread House-tabling-item gap: PE1 accepts the matched No. 173 proof-edition tabling and report-printing observation. The underlying submission, referral and deliberation stages remain unexamined. PE2 adds a digest-reported historical reply-publication account and a Newcastle report-printing counterexample, not a reply publication for Ku-ring-gai or a directly matched 58th Parliament publication/Hansard chain. Do not infer merits, reasons for no further action or the truth of disputed statements."
    ]
}
PRIOR_GAPS = {
    "PA-RG1": [
        {
            "path": "power-map/13-government-positions/authority-identity-review.2026-10-14/nsw-assembly/review.json",
            "sha256": "6edeea0342ae178b1980480d304c111ae723c4449b4a3d91fe274d5ec32fffc3",
            "pointer": "/gaps/0"
        },
        [
            "PO1"
        ],
        "selected_rules_supplemented_complete_applicability_and_history_unresolved"
    ],
    "PA-RG2": [
        {
            "path": "power-map/13-government-positions/authority-identity-review.2026-10-14/nsw-assembly/review.json",
            "sha256": "6edeea0342ae178b1980480d304c111ae723c4449b4a3d91fe274d5ec32fffc3",
            "pointer": "/gaps/1"
        },
        [
            "PE1",
            "PE2"
        ],
        "proof_tabling_and_historical_account_accepted_direct_publication_chain_unresolved"
    ],
    "PA-RG3": [
        {
            "path": "power-map/13-government-positions/authority-identity-review.2026-10-14/nsw-assembly/review.json",
            "sha256": "6edeea0342ae178b1980480d304c111ae723c4449b4a3d91fe274d5ec32fffc3",
            "pointer": "/gaps/2"
        },
        [
            "PO1"
        ],
        "officer_labels_remain_candidates_separate_admission_review_required"
    ],
    "PA-G1": [
        {
            "path": "power-map/13-government-positions/authority-identity-wave1.2026-10-14/nsw-assembly/findings.json",
            "sha256": "1cb7dc2ad4be7a7af6fa66956f00c4c9e7c321fba33a7b872897e3f49c20e628",
            "pointer": "/gaps/0"
        },
        [
            "PE1",
            "PE2"
        ],
        "bounded_case_and_proof_tabling_accepted_remaining_stages_and_publication_unresolved"
    ],
    "PA-G2": [
        {
            "path": "power-map/13-government-positions/authority-identity-wave1.2026-10-14/nsw-assembly/findings.json",
            "sha256": "1cb7dc2ad4be7a7af6fa66956f00c4c9e7c321fba33a7b872897e3f49c20e628",
            "pointer": "/gaps/1"
        },
        [
            "PO1"
        ],
        "conditional_substitution_described_actual_establishment_and_seniority_unresolved"
    ],
    "PA-G3": [
        {
            "path": "power-map/13-government-positions/authority-identity-wave1.2026-10-14/nsw-assembly/findings.json",
            "sha256": "1cb7dc2ad4be7a7af6fa66956f00c4c9e7c321fba33a7b872897e3f49c20e628",
            "pointer": "/gaps/2"
        },
        [
            "PO1"
        ],
        "selected_edition_comparison_accepted_complete_date_specific_rule_state_unresolved"
    ],
    "PA-G4": [
        {
            "path": "power-map/13-government-positions/authority-identity-wave1.2026-10-14/nsw-assembly/findings.json",
            "sha256": "1cb7dc2ad4be7a7af6fa66956f00c4c9e7c321fba33a7b872897e3f49c20e628",
            "pointer": "/gaps/3"
        },
        [
            "PO1"
        ],
        "rule_pdf_visual_check_unresolved_text_only_acceptance"
    ]
}
FALSE_BOUNDARIES = ("catalogue_changed", "canonical_identity_changed", "continuity_queue_changed",
                    "database_writes", "source_archive_added", "outreach", "mcp_deployed")
APPLICATION_FIELDS = ("catalogue_applied", "canonical_applied", "continuity_queue_applied")
MALFORMED = (OSError, KeyError, IndexError, TypeError, ValueError, AttributeError)


def load_ref(ref, errors):
    path = checked_ref(ref, errors)
    return read(path) if path is not None else None


def resolve_ref(ref, errors):
    doc = load_ref(ref, errors)
    if doc is None:
        return None
    try:
        return pointer(doc, ref["pointer"])
    except (KeyError, IndexError, TypeError, ValueError):
        errors.append("Unresolved reference pointer")
        return None


def validate_prior_updates(ledger, errors):
    updates = ledger.get("prior_research_updates", [])
    if [row.get("prior_decision_id") for row in updates] != list(PRIOR_UPDATES):
        errors.append("Prior research update coverage mismatch")
    for row in updates:
        decision = row.get("prior_decision_id")
        if decision not in PRIOR_UPDATES:
            continue
        ordinal, follows, status, treatment = PRIOR_UPDATES[decision]
        ref = row.get("prior_acceptance_ref", {})
        if ref != {"path": PRIOR_PATH, "sha256": PRIOR_HASH, "pointer": f"/rows/{ordinal}"}:
            errors.append("Prior acceptance binding mismatch")
        prior = resolve_ref(ref, errors)
        if prior is not None and (prior.get("decision_id") != decision
                                 or row.get("prior_scope_snapshot") != prior.get("accepted_scope")):
            errors.append("Prior accepted scope changed")
        if row.get("accepted_followup_ids") != follows or row.get("current_research_status") != status:
            errors.append("Prior research status mismatch")
        if row.get("current_treatment") != treatment:
            errors.append("Prior treatment scope changed")
        if row.get("canonical_applied") is not False:
            errors.append("Application boundary crossed")
    gaps = ledger.get("prior_gap_updates", [])
    if [row.get("prior_gap_id") for row in gaps] != list(PRIOR_GAPS):
        errors.append("Prior gap update coverage mismatch")
    for gap_id in PRIOR_GAPS:
        rows = [row for row in gaps if row.get("prior_gap_id") == gap_id]
        if len(rows) != 1:
            continue
        row = rows[0]
        ref = row.get("prior_gap_ref", {})
        expected_ref, follows, status = PRIOR_GAPS[gap_id]
        if ref != expected_ref:
            errors.append("Prior gap binding mismatch")
        prior = resolve_ref(ref, errors)
        if prior is not None:
            if prior.get("id") != gap_id:
                errors.append("Prior gap binding mismatch")
            if row.get("prior_gap_snapshot") != prior:
                errors.append("Prior gap snapshot changed")
        if (row.get("accepted_followup_ids") != follows or row.get("current_status") != status
                or row.get("substantive_gap_closed") is not False):
            errors.append("Prior gap disposition mismatch")


def validate_ledger(ledger, approval):
    errors = []
    try:
        if approval.get("approved_review_index") != INDEX_REF:
            errors.append("Approved index binding mismatch")
        if approval.get("approved_decision_sheet") != SHEET_REF:
            errors.append("Approved decision sheet binding mismatch")
        index = load_ref(approval.get("approved_review_index", {}), errors)
        if index is None:
            return errors
        expected = {row["decision_id"]: row for row in index["rows"]}
        if ([row.get("decision_id") for row in ledger.get("rows", [])] != IDS
                or approval.get("approved_decision_ids") != IDS
                or [row.get("decision_id") for row in index["rows"]] != IDS):
            errors.append("Decision coverage mismatch")
        if any(doc.get("approval_actor") != "user" for doc in (approval, ledger)):
            errors.append("Wrong approval actor")
        if any(doc.get("user_instruction") != "approved" for doc in (approval, ledger)):
            errors.append("User instruction mismatch")
        if approval.get("recommendation_actor") != {"kind": "assistant", "role": "P", "human_review_claimed": False}:
            errors.append("Reviewer attribution changed")
        if (ledger.get("status") != "accepted_research_only_not_applied_to_catalogue_or_canonical_data"
                or ledger.get("approval_path") != "approval.json"
                or any(doc.get("recorded_on") != "2026-10-15" for doc in (ledger, approval))):
            errors.append("Package acceptance status mismatch")
        if any(doc.get("retained_global_holds") != checks.HOLD_IDS for doc in (ledger, approval, index)):
            errors.append("Global holds changed")
        if ledger.get("remaining_pending_decisions_in_this_package") != []:
            errors.append("Unrecorded acceptance decision")
        if (ledger.get("operational_authority_chain_complete") is not False
                or ledger.get("current_authority_certified") is not False):
            errors.append("Operational or currentness boundary crossed")
        if type(ledger.get("catalogue_description_count")) is not int or ledger["catalogue_description_count"] != 675:
            errors.append("Catalogue count changed")
        if index.get("status") != "pending_user_decisions":
            errors.append("Frozen review status changed")
        for row in ledger.get("rows", []):
            decision = row.get("decision_id")
            if decision not in expected:
                continue
            source_index = expected[decision]
            expected_ref = {"path": source_index["study_path"], "sha256": source_index["study_sha256"],
                            "pointer": source_index["study_pointer"]}
            ref = row.get("study_ref", {})
            if ref != expected_ref:
                errors.append("Study binding mismatch")
            doc = load_ref(ref, errors)
            if doc is None:
                continue
            try:
                target = pointer(doc, ref["pointer"])
            except (KeyError, IndexError, TypeError, ValueError):
                errors.append("Unresolved study binding")
                continue
            if target.get("decision_id") != decision:
                errors.append("Study binding mismatch")
                continue
            if (row.get("accepted_scope") != target["proposed_scope"]
                    or row.get("accepted_scope") != source_index["proposed_scope"]):
                errors.append("Accepted scope drift")
            if (row.get("source_unresolved_snapshot") != target["unresolved"]
                    or row.get("source_gaps_snapshot") != doc["gaps"]):
                errors.append("Source question snapshot changed")
            if row.get("retained_unresolved") != target["unresolved"]:
                errors.append("Substantive questions changed")
            dispositions = [{"gap_id": gap["id"],
                             "current_status": GAP_STATUSES[gap["id"]],
                             "substantive_gap_closed": False} for gap in doc["gaps"]]
            if row.get("gap_dispositions") != dispositions or any(
                    gap.get("substantive_gap_closed") is not False for gap in row.get("gap_dispositions", [])):
                errors.append("Gap disposition mismatch")
            if row.get("reconsideration_trigger") != target["reconsideration_trigger"]:
                errors.append("Reconsideration trigger changed")
            limits = [{"source_id": source["id"], **{key: source[key] for key in
                       ("edition", "access_status", "visual_status", "limits")}} for source in doc["sources"]]
            if row.get("retained_source_limits") != limits:
                errors.append("Source limits changed")
            if (row.get("status") != "accepted_bounded_research" or row.get("user_decision") != "accepted"
                    or row.get("approval_actor") != "user" or row.get("recorded_on") != "2026-10-15"
                    or row.get("research_status") != RESEARCH_STATUS[decision]):
                errors.append("Incorrect current acceptance status")
            if any(row.get(key) is not False for key in APPLICATION_FIELDS) or row.get("global_holds_released") != []:
                errors.append("Application boundary crossed")
            if (target.get("user_decision", "missing") is not None or target.get("applied") is not False
                    or source_index.get("user_decision", "missing") is not None
                    or source_index.get("applied") is not False or "pending" not in doc.get("status", "")):
                errors.append("Frozen review status changed")
        gap_ids = [gap.get("gap_id") for row in ledger.get("rows", []) for gap in row.get("gap_dispositions", [])]
        if gap_ids != list(GAP_STATUSES):
            errors.append("Study gap coverage mismatch")
        validate_prior_updates(ledger, errors)
        for doc in (approval, ledger):
            bounds = doc.get("boundaries", {})
            if (any(bounds.get(key) is not False for key in FALSE_BOUNDARIES)
                    or type(bounds.get("holder_records_added")) is not int or bounds.get("holder_records_added") != 0
                    or bounds.get("global_holds_released") != []):
                errors.append("Application boundary crossed")
    except MALFORMED as exc:
        errors.append(f"Incomplete or malformed acceptance: {exc}")
    return errors


def validate_preservation(approval, errors):
    preserved = approval["preservation"]
    if preserved["baseline_ref"] != BASELINE_REF or preserved["review_receipt_ref"] != RECEIPT_REF:
        errors.append("Preservation anchor mismatch")
    baseline = load_ref(preserved["baseline_ref"], errors)
    receipt = load_ref(preserved["review_receipt_ref"], errors)
    if baseline is None or receipt is None:
        return 0, 0
    prior, canonical = baseline["prior_package_files"], baseline["canonical_release_components"]
    if len(prior) != 628 or len({ref["path"] for ref in prior}) != 628:
        errors.append("Original prior-file coverage mismatch")
    if len(receipt["artifacts"]) != 11 or len({ref["path"] for ref in receipt["artifacts"]}) != 11:
        errors.append("Original study artifact coverage mismatch")
    refs = prior + receipt["artifacts"] + [preserved["review_receipt_ref"]]
    protected = {ref["path"]: ref for ref in refs}
    if len(refs) != 640 or len(protected) != 640:
        errors.append("Protected prior-file coverage mismatch")
    if len(canonical) != 14 or len({ref["path"] for ref in canonical}) != 14:
        errors.append("Canonical component coverage mismatch")
    for ref in list(protected.values()) + canonical:
        checked_ref(ref, errors)
    catalogue = load_ref(CATALOGUE_REF, errors)
    if catalogue is not None and len(catalogue["positions"]) != 675:
        errors.append("Catalogue count changed")
    index = load_ref(approval["approved_review_index"], errors)
    if index is not None:
        nav = preserved["navigation_before"]
        if nav != {"path": index["preservation"]["navigation_before"]["path"],
                   "sha256": index["preservation"]["navigation_after_sha256"]}:
            errors.append("Navigation before-state mismatch")
        checked_ref({"path": nav["path"], "sha256": preserved["navigation_after_sha256"]}, errors)
    return len(protected), len(canonical)


def validate():
    errors = []
    try:
        approval, ledger = read(HERE / "approval.json"), read(HERE / "acceptance-ledger.json")
        errors.extend(validate_ledger(ledger, approval))
        checked_ref(approval["approved_decision_sheet"], errors)
        protected_count, canonical_count = validate_preservation(approval, errors)
        for md in HERE.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if "://" not in link and not link.startswith("#") and not (md.parent / link.split("#")[0]).exists():
                    errors.append(f"Missing local link: {link}")
        return {"status": "pass" if not errors else "fail", "errors": errors,
                "accepted_research_dispositions": len(ledger["rows"]),
                "retained_study_gaps": sum(len(row["gap_dispositions"]) for row in ledger["rows"]),
                "prior_research_updates_verified": len(ledger["prior_research_updates"]),
                "prior_gap_updates_verified": len(ledger["prior_gap_updates"]),
                "retained_global_holds": len(ledger["retained_global_holds"]),
                "protected_prior_files_verified": protected_count,
                "canonical_components_verified": canonical_count,
                "catalogue_description_count": ledger["catalogue_description_count"],
                "operational_authority_chain_complete": ledger["operational_authority_chain_complete"],
                "current_authority_certified": ledger["current_authority_certified"],
                "navigation_update": "separately hash-bound", "catalogue_or_canonical_applications": 0,
                "scope": "Exact research acceptance, source qualifications, narrowly updated prior dispositions, retained gaps and preservation; not new evidence or legal-truth verification."}
    except MALFORMED as exc:
        errors.append(f"Incomplete or malformed package: {exc}")
        return {"status": "fail", "errors": errors}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "pass" else 1)
