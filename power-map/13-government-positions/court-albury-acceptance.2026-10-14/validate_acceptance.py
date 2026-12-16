"""Read-only acceptance and preservation checks; not legal-truth validation."""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = HERE.parent / "court-albury-instruments.2026-10-14"
spec = importlib.util.spec_from_file_location("followup_checks", STUDIES / "validate_followup.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
read, digest, pointer, checked_ref = checks.read, checks.digest, checks.pointer, checks.checked_ref
IDS = ["LCF1", "ALF1", "ALF2", "LGL1"]
PREFIX = "power-map/13-government-positions/"
INDEX_REF = {"path": PREFIX + "court-albury-instruments.2026-10-14/recommendations.json",
             "sha256": "7b30e53fe5e78806e7bbea6635150e97c7e472ce2dbc5cd94c0592eae37c8303"}
SHEET_REF = {"path": PREFIX + "court-albury-instruments.2026-10-14/README.md",
             "sha256": "e53753cc745ad94d61a90497203eab7179ff59a404a3eb7ad279a529323de451"}
BASELINE_REF = {"path": PREFIX + "court-albury-instruments.2026-10-14/preservation-baseline.json",
                "sha256": "ada7e8778415467a2377a407e4c40c74d08b1bc04f1255e350139781d5e85b49"}
RECEIPT_REF = {"path": PREFIX + "court-albury-instruments.2026-10-14/verification.json",
               "sha256": "84c3f684fd5b762faff5da228718b26aa60f296b2a29250b839967661598d883"}
PRIOR_PATH = PREFIX + "authority-identity-acceptance.2026-10-14/acceptance-ledger.json"
PRIOR_HASH = "9ae8f360bd415ec18c38f0613404bace336cbee21557e9a8bbd17bd2fe72afc4"
GAP_REF = {"path": PREFIX + "authority-identity-review.2026-10-14/nsw-local-court/review.json",
           "sha256": "6c43492b4ec8e4dd741da7f0dc6b648f4b4407cd4ac961c4c30183964b2bb587",
           "pointer": "/gaps/0"}
RESEARCH_STATUS = {
    "LCF1": "resolved_bounded_chief_office_comparison",
    "ALF1": "accepted_historical_adoption_and_selected_terms_with_residual_gaps",
    "ALF2": "accepted_narrowed_gap_retention",
    "LGL1": "accepted_statutory_distinctions_with_edition_checks_retained",
}
GAP_STATUS_OVERRIDES = {
    "alf-gap-1": "narrowed_by_accepted_research_final_copy_and_interval_unresolved",
    "alf-gap-3": "partly_narrowed_by_accepted_LGL1_editions_and_regulations_unresolved",
    "LGL-G1": "partly_narrowed_by_accepted_research_editions_and_regulations_unresolved",
}
PRIOR_UPDATES = {
    "LC2": (5, ["LCF1"], "chief_office_evidence_hold_resolved_within_accepted_scope"),
    "AL1": (0, ["ALF1", "ALF2", "LGL1"], "narrowed_or_strengthened_with_residual_gaps"),
    "AL2": (1, ["ALF1", "ALF2"], "narrowed_or_strengthened_with_residual_gaps"),
    "AL3": (2, ["ALF2", "LGL1"], "capacity_candidate_and_authority_questions_unchanged"),
    "AL4": (3, ["ALF1", "ALF2", "LGL1"], "narrowed_or_strengthened_with_residual_gaps"),
}
LC2_TREATMENT = (
    "LCF1 supersedes the unresolved research comparison for the Chief Magistrate and Chief Judge pair only: "
    "related succession across 28 March 2026. The three missing-instrument requirements in prior LC2 are satisfied "
    "for that comparison. No same_as, canonical successor edge, predecessor admission, operational validity field "
    "or other judicial-class decision is applied."
)
FALSE_BOUNDARIES = ("catalogue_changed", "canonical_identity_changed", "continuity_queue_changed",
                    "database_writes", "source_archive_added", "outreach", "mcp_deployed")
APPLICATION_FIELDS = ("catalogue_applied", "canonical_applied", "continuity_queue_applied")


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
        ordinal, follows, status = PRIOR_UPDATES[decision]
        expected_ref = {"path": PRIOR_PATH, "sha256": PRIOR_HASH, "pointer": f"/rows/{ordinal}"}
        ref = row.get("prior_acceptance_ref", {})
        if ref != expected_ref:
            errors.append("Prior acceptance binding mismatch")
        prior = resolve_ref(ref, errors)
        if prior is not None and (prior.get("decision_id") != decision
                                 or row.get("prior_scope_snapshot") != prior.get("accepted_scope")):
            errors.append("Prior accepted scope changed")
        if row.get("accepted_followup_ids") != follows or row.get("current_research_status") != status:
            errors.append("Prior research status mismatch")
        if row.get("canonical_applied") is not False:
            errors.append("Application boundary crossed")
        if decision == "LC2":
            gap_ref = row.get("prior_evidence_gap_ref", {})
            if gap_ref != GAP_REF:
                errors.append("Prior LC2 evidence binding mismatch")
            gap = resolve_ref(gap_ref, errors)
            if gap is not None and gap.get("id") != "LC-RG1":
                errors.append("Prior LC2 evidence binding mismatch")
            if (row.get("prior_gap_id") != "LC-RG1"
                    or row.get("current_evidence_gap_status") != "satisfied_for_chief_office_comparison"
                    or row.get("research_transition_date") != "2026-03-28"
                    or row.get("current_treatment") != LC2_TREATMENT):
                errors.append("Bounded Chief-office resolution changed")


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
                or approval.get("approved_decision_ids") != IDS or list(expected) != IDS):
            errors.append("Decision coverage mismatch")
        if approval.get("approval_actor") != "user" or ledger.get("approval_actor") != "user":
            errors.append("Wrong approval actor")
        if approval.get("user_instruction") != "all approved" or ledger.get("user_instruction") != "all approved":
            errors.append("User instruction mismatch")
        if approval.get("recommendation_actor") != {"kind": "assistant", "role": "P", "human_review_claimed": False}:
            errors.append("Reviewer attribution changed")
        if (ledger.get("status") != "accepted_research_only_not_applied_to_catalogue_or_canonical_data"
                or ledger.get("approval_path") != "approval.json"
                or any(doc.get("recorded_on") != "2026-10-14" for doc in (ledger, approval))):
            errors.append("Package acceptance status mismatch")
        if (ledger.get("retained_global_holds") != checks.HOLD_IDS
                or approval.get("retained_global_holds") != checks.HOLD_IDS
                or index.get("retained_global_holds") != checks.HOLD_IDS):
            errors.append("Global holds changed")
        if (ledger.get("resolved_research_comparisons") != ["nsw_chief_magistrate_to_chief_judge_across_2026_03_28"]
                or ledger.get("remaining_pending_decisions_in_this_package") != []):
            errors.append("Research comparisons not resolved exactly")
        for row in ledger.get("rows", []):
            decision = row.get("decision_id")
            if decision not in expected:
                continue
            ref = row.get("study_ref", {})
            if ref != expected[decision]["study_ref"]:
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
            if row.get("accepted_scope") != target["proposed_scope"] or row.get("accepted_scope") != expected[decision]["proposed_scope"]:
                errors.append("Accepted scope drift")
            if (row.get("source_unresolved_snapshot") != target["unresolved"]
                    or row.get("source_gaps_snapshot") != doc["gaps"]):
                errors.append("Source question snapshot changed")
            if row.get("retained_unresolved") != target["unresolved"]:
                errors.append("Substantive questions changed")
            dispositions = [{"gap_id": gap["id"],
                             "current_status": GAP_STATUS_OVERRIDES.get(gap["id"], gap.get("status", gap.get("disposition"))),
                             "substantive_gap_closed": False} for gap in doc["gaps"]]
            if row.get("gap_dispositions") != dispositions or any(gap.get("substantive_gap_closed") is not False for gap in row.get("gap_dispositions", [])):
                errors.append("Gap disposition mismatch")
            if row.get("reconsideration_trigger") != target["reconsideration_trigger"]:
                errors.append("Reconsideration trigger changed")
            limits = [{"source_id": source["id"], **{key: source[key] for key in
                       ("edition", "access_status", "visual_status", "limits")}} for source in doc["sources"]]
            if row.get("retained_source_limits") != limits:
                errors.append("Source limits changed")
            if (row.get("status") != "accepted_bounded_research" or row.get("user_decision") != "accepted"
                    or row.get("approval_actor") != "user" or row.get("recorded_on") != "2026-10-14"
                    or row.get("research_status") != RESEARCH_STATUS[decision]):
                errors.append("Incorrect current acceptance status")
            if any(row.get(key) is not False for key in APPLICATION_FIELDS) or row.get("global_holds_released") != []:
                errors.append("Application boundary crossed")
            if target.get("user_decision", "missing") is not None or target.get("applied") is not False:
                errors.append("Frozen review status changed")
        validate_prior_updates(ledger, errors)
        for doc in (approval, ledger):
            bounds = doc.get("boundaries", {})
            if (any(bounds.get(key) is not False for key in FALSE_BOUNDARIES)
                    or type(bounds.get("holder_records_added")) is not int or bounds.get("holder_records_added") != 0
                    or bounds.get("global_holds_released") != []):
                errors.append("Application boundary crossed")
    except (OSError, KeyError, IndexError, TypeError, ValueError) as exc:
        errors.append(f"Incomplete or malformed acceptance: {exc}")
    return errors


def validate():
    errors = []
    try:
        approval, ledger = read(HERE / "approval.json"), read(HERE / "acceptance-ledger.json")
        errors.extend(validate_ledger(ledger, approval))
        checked_ref(approval["approved_decision_sheet"], errors)
        preserved = approval["preservation"]
        if preserved["baseline_ref"] != BASELINE_REF or preserved["review_receipt_ref"] != RECEIPT_REF:
            errors.append("Preservation anchor mismatch")
        baseline = load_ref(preserved["baseline_ref"], errors)
        receipt = load_ref(preserved["review_receipt_ref"], errors)
        if baseline is None or receipt is None:
            return {"status": "fail", "errors": errors}
        prior, canonical = baseline["prior_package_files"], baseline["canonical_release_components"]
        if len(prior) != 590 or len({ref["path"] for ref in prior}) != 590:
            errors.append("Original prior-file coverage mismatch")
        if len(receipt["artifacts"]) != 11 or len({ref["path"] for ref in receipt["artifacts"]}) != 11:
            errors.append("Original study artifact coverage mismatch")
        refs = prior + receipt["artifacts"] + [preserved["review_receipt_ref"]]
        protected = {ref["path"]: ref for ref in refs}
        if len(refs) != 602 or len(protected) != 602:
            errors.append("Protected prior-file coverage mismatch")
        if len(canonical) != 14 or len({ref["path"] for ref in canonical}) != 14:
            errors.append("Canonical component coverage mismatch")
        for ref in list(protected.values()) + canonical:
            checked_ref(ref, errors)
        index = load_ref(approval["approved_review_index"], errors)
        if index is not None:
            nav = preserved["navigation_before"]
            if nav != {"path": index["preservation"]["navigation_before"]["path"],
                       "sha256": index["preservation"]["navigation_after_sha256"]}:
                errors.append("Navigation before-state mismatch")
            checked_ref({"path": nav["path"], "sha256": preserved["navigation_after_sha256"]}, errors)
        for md in HERE.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if "://" not in link and not link.startswith("#") and not (md.parent / link.split("#")[0]).exists():
                    errors.append(f"Missing local link: {link}")
        return {"status": "pass" if not errors else "fail", "errors": errors,
                "accepted_research_dispositions": len(ledger["rows"]),
                "resolved_bounded_research_comparisons": len(ledger["resolved_research_comparisons"]),
                "prior_research_updates_verified": len(ledger["prior_research_updates"]),
                "retained_global_holds": len(ledger["retained_global_holds"]),
                "protected_prior_files_verified": len(protected), "canonical_components_verified": len(canonical),
                "navigation_update": "separately hash-bound", "catalogue_or_canonical_applications": 0,
                "scope": "Exact research acceptance, source qualifications, bounded LC2 resolution, retained gaps and preservation; not new evidence or legal-truth verification."}
    except (OSError, KeyError, IndexError, TypeError, ValueError) as exc:
        return {"status": "fail", "errors": errors + [f"Incomplete or malformed package: {exc}"]}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))
