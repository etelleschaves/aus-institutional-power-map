"""Read-only acceptance integrity checks; not legal-truth verification."""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = HERE.parent / "albury-operational-followup.2026-10-14"
spec = importlib.util.spec_from_file_location("albury_followup_checks", STUDIES / "validate_followup.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
read, digest, pointer, checked_ref = checks.read, checks.digest, checks.pointer, checks.checked_ref
PREFIX = "power-map/13-government-positions/"
IDS = ["AS1", "AT1", "AE1", "AR1"]
INDEX_REF = {"path": PREFIX + "albury-operational-followup.2026-10-14/recommendations.json",
             "sha256": "a97bc1918c598f514a7aab4fba867c04a1ed4db643a0799a4e674b7d22d55e20"}
SHEET_REF = {"path": PREFIX + "albury-operational-followup.2026-10-14/README.md",
             "sha256": "a236aa06c7dee736a75a751fbfea75fadc0ac93432719dbf552caabe9ad3e9aa"}
BASELINE_REF = {"path": PREFIX + "albury-operational-followup.2026-10-14/preservation-baseline.json",
                "sha256": "6ea3774b2aa9fa1f5e6e14487e35e685b8b548a750a7631606fa72d5c51ff841"}
RECEIPT_REF = {"path": PREFIX + "albury-operational-followup.2026-10-14/verification.json",
               "sha256": "6e0faa95a0db0860781a2d76124b18ae70dd1e3c60fd7c4052524edaac9a7766"}
PRIOR_PATH = PREFIX + "court-albury-acceptance.2026-10-14/acceptance-ledger.json"
PRIOR_HASH = "ffd3c71b35124fc138ea2a7375b60b620011bec286bc4f50026a221389c616db"
CATALOGUE_REF = {"path": PREFIX + "population-batch-23.2026-10-12/catalog.json",
                 "sha256": "6ea46a420ce50cc34bf6858051460bc457f8323d86189182b7dcdff3f60c1ba8"}
RESEARCH_STATUS = {
    "AS1": "accepted_process_descriptions_staff_authority_unresolved",
    "AT1": "accepted_historical_decisions_and_assessment_execution_unresolved",
    "AE1": "accepted_selected_historical_editions_residual_legal_checks_retained",
    "AR1": "accepted_dated_decisions_and_route_current_authority_unverified",
}
GAP_STATUS_OVERRIDES = {
    "AT-G1": "narrowed_by_accepted_decisions_and_reports_final_reconciliation_unresolved",
    "AE-G1": "partly_narrowed_by_accepted_2023_editions_residual_checks_unresolved",
}
PRIOR_UPDATES = {
    "ALF1": (1, ["AR1"], "historical_2024_scope_retained_later_decisions_accepted_currentness_unresolved",
             "Retain ALF1's accepted December 2024 adoption and selected AUD 1 million GST-inclusive terms as historical. AR1 supplements it with the September–October 2026 published decision sequence, including the carried AUD 750,000 motion and lost AUD 1 million alternative. It does not certify a consolidated current grant, the full operative interval or survival/revocation of every earlier condition."),
    "ALF2": (2, ["AS1", "AT1", "AE1", "AR1"], "earlier_gaps_narrowed_selected_decisions_verified_operational_chain_unresolved",
             "Supersede only the earlier research treatment of the 2023 delegation and Melrose decision as unread or project-reported: AT1 now accepts published Council decisions and report-level assessment. Retain Council decision versus CEO exercise, contract execution, staff grants, final instruments, policy body, source discrepancies, payment and compliance distinctions. AS1 accepts process descriptions only; AE1 narrows selected legal-edition checks; AR1 adds later decisions and corrects the policy route. Earlier source observations remain frozen."),
    "LGL1": (3, ["AE1"], "selected_2023_editions_and_conditional_amount_accepted_residual_checks_retained",
             "Retain LGL1's statutory, delegation, procedure and execution distinctions. AE1 narrows the selected 2023 Act/regulation alignment gap and accepts the conditional section 170A amount as read in the 2023 and date-covering 2024 texts. Retain 2024 Act, latest regulation and 2024 regulation start-label discrepancies, relevant amendment/commencement/repeal-postponement checks, exception completeness and transaction eligibility. No current-law or compliance certificate follows."),
}
PRIOR_GAPS = {
    "alf-gap-1": (["AR1"], "supplemented_by_accepted_later_decisions_final_copy_interval_unresolved"),
    "alf-gap-2": (["AS1", "AT1"], "process_evidence_accepted_staff_grants_and_designations_unresolved"),
    "alf-gap-3": (["AE1"], "narrowed_selected_2023_editions_residual_legal_checks_unresolved"),
    "alf-gap-4": (["AT1"], "published_decisions_and_assessment_accepted_execution_unresolved"),
    "alf-gap-5": (["AS1", "AR1"], "route_corrected_and_manual_referenced_policy_body_edition_unresolved"),
    "alf-gap-6": ([], "unchanged_title_identity_history_unresolved"),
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
    for ordinal, gap_id in enumerate(PRIOR_GAPS):
        rows = [row for row in gaps if row.get("prior_gap_id") == gap_id]
        if len(rows) != 1:
            continue
        row = rows[0]
        ref = row.get("prior_gap_ref", {})
        if ref != {"path": PRIOR_PATH, "sha256": PRIOR_HASH,
                   "pointer": f"/rows/2/source_gaps_snapshot/{ordinal}"}:
            errors.append("Prior gap binding mismatch")
        prior = resolve_ref(ref, errors)
        if prior is not None and prior.get("id") != gap_id:
            errors.append("Prior gap binding mismatch")
        follows, status = PRIOR_GAPS[gap_id]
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
        if any(doc.get("user_instruction") != "All four approved" for doc in (approval, ledger)):
            errors.append("User instruction mismatch")
        if approval.get("recommendation_actor") != {"kind": "assistant", "role": "P", "human_review_claimed": False}:
            errors.append("Reviewer attribution changed")
        if (ledger.get("status") != "accepted_research_only_not_applied_to_catalogue_or_canonical_data"
                or ledger.get("approval_path") != "approval.json"
                or any(doc.get("recorded_on") != "2026-10-14" for doc in (ledger, approval))):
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
                             "current_status": GAP_STATUS_OVERRIDES.get(gap["id"], gap.get("status", gap.get("disposition"))),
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
                    or row.get("approval_actor") != "user" or row.get("recorded_on") != "2026-10-14"
                    or row.get("research_status") != RESEARCH_STATUS[decision]):
                errors.append("Incorrect current acceptance status")
            if any(row.get(key) is not False for key in APPLICATION_FIELDS) or row.get("global_holds_released") != []:
                errors.append("Application boundary crossed")
            if (target.get("user_decision", "missing") is not None or target.get("applied") is not False
                    or source_index.get("user_decision", "missing") is not None
                    or source_index.get("applied") is not False or "pending" not in doc.get("status", "")):
                errors.append("Frozen review status changed")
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
    if len(prior) != 608 or len({ref["path"] for ref in prior}) != 608:
        errors.append("Original prior-file coverage mismatch")
    if len(receipt["artifacts"]) != 13 or len({ref["path"] for ref in receipt["artifacts"]}) != 13:
        errors.append("Original study artifact coverage mismatch")
    refs = prior + receipt["artifacts"] + [preserved["review_receipt_ref"]]
    protected = {ref["path"]: ref for ref in refs}
    if len(refs) != 622 or len(protected) != 622:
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
