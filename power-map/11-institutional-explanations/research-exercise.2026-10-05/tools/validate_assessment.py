"""Check local assessment boundaries against the unchanged evidence projection."""
import json
from pathlib import Path
from hashlib import sha256
import build_case_evidence as evidence

RUN = Path(__file__).resolve().parents[1]
LOCKED_FILES = (
    "README.md", "Performance_test_case.md", "case-assessment.json",
    "NDIS_pricing_case.md", "ndis-pricing-follow-on.json", "evidence-bindings.json",
    "review-results.json", "tools/build_case_evidence.py", "tools/test_case_evidence.py",
    "tools/validate_assessment.py", "tools/test_assessment.py",
    "../../Project_checkpoint.2026-10-05.md",
)


def require(value, message):
    if not value:
        raise ValueError(message)


def read(name):
    return json.loads((RUN / name).read_text())


def check_lock_entries(entries):
    names = [entry["path"] for entry in entries]
    require(len(names) == len(LOCKED_FILES) and set(names) == set(LOCKED_FILES), "Lock artifact population changed")
    for entry in entries:
        digest = entry["sha256"]
        require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "Invalid lock digest")


def check_assessment(case, follow_on, projection):
    require(case["snapshot_sha256"] == evidence.SNAPSHOT_SHA, "Assessment snapshot drift")
    require(case["canonical_reform_id"] == evidence.REFORM, "Wrong reform")
    require(case["status"] == "completed_bounded_assessment_with_substantive_gaps", "Completion overstated")
    expected = {"canonical_writes": 0, "staging_writes": 0, "new_source_archives": 0, "external_contacts": 0, "ontology_changes": False, "mcp_deployment": False, "production_application_release": False, "independent_human_signoff": False, "phase4_exit_passed": False, "causal_influence_established": False}
    require(case["controls"] == expected, "Research boundary expanded")
    require([q["id"] for q in case["questions"]] == [f"Q{i}" for i in range(1, 7)], "Six questions required")
    records = projection["canonical_records"]
    allowed = {r["event_id"] for r in records["milestone_events"]} | {r["relationship_id"] for r in records["relationships"]} | {a["anchor_id"] for a in records["evidence_anchors"]}
    observations = {o["id"]: o for o in case["local_observations"]}
    allowed |= set(observations) | {"evidence-bindings.json"}
    require(set(observations) == {"OBS-CONSULTATION", "OBS-PC-RESEARCH", "OBS-ACT-CONSEQUENCES"}, "Local observation scope changed")
    for question in case["questions"]:
        require(question["answer"] and question["gaps"] and question["evidence"], "Unsupported or gap-free answer")
        require(set(question["evidence"]) <= allowed, "Unresolved evidence reference")
    q4 = case["questions"][3]
    require(q4["canonical_2021_position_count"] == 0 and q4["separate_2026_position_count"] == 51 and q4["2026_positions_reused_as_2021"] is False, "Position periods conflated")
    for item in observations.values():
        require(item["canonical"] is False, "Local observation promoted")
    consult = observations["OBS-CONSULTATION"]
    require((consult["reported_submissions"], consult["reported_confidential_submissions"]) == (44, 5), "Consultation count drift")
    require(consult["population_scope"] == "YFYS regulations and associated measures package, not performance-test-only", "Consultation population conflated")
    require(consult["canonical_actor_assignments"] == [] and consult["submission_contents_read"] is False and consult["position_or_influence_inferred"] is False, "Access promoted to position or identity")
    pc = observations["OBS-PC-RESEARCH"]
    for key in ("canonical_candidate_accepted_for_this_role", "canonical_relationship_created", "report_itself_read_in_this_exercise", "specific_design_causation_established"):
        require(pc[key] is False, "Research-use link overpromoted")
    act = observations["OBS-ACT-CONSEQUENCES"]
    require(act["consecutive_fail_assessments_for_restriction"] == 2 and act["first_2021_failure_proves_restriction_triggered"] is False and act["actual_notice_delivery_verified"] is False, "Duty/condition promoted to actual outcome")
    limits = case["outcome_limits"]
    require([limits[k] for k in ("products", "pass", "fail", "short_history_pass_subset", "separate_aggregate_publication_events", "products_present_in_comparison", "products_absent_in_comparison")] == [80, 67, 13, 4, 1, 41, 39], "Outcome population drift")
    require(all(limits[k] is False for k in ("absence_interpreted_as_exit", "caused_savings_established", "hypothesis_confirmed")), "Outcome inference overpromoted")
    require(case["identity_merges_required_for_current_explanation"] == [] and case["treasury_cross_domain_identity_gap_closed"] is False, "Identity gap silently closed")
    require(len(case["connective_review_candidates"]) == 3 and all(r["applied"] is False for r in case["connective_review_candidates"]), "Review candidate applied")
    for lead in case["discovery_only"]:
        require(lead["search_excerpts_promoted_to_findings"] is False and lead["source_retained"] is False and lead["bypass_attempted"] is False, "Blocked lead promoted")
    for key in ("production_ready", "canonical_import_allowed", "staging_import_allowed", "source_archives_created", "source_material_reuse_clearance", "contacts_made", "mcp_changes_made"):
        require(follow_on[key] is False, "Follow-on boundary expanded")
    require(follow_on["source_storage_mode"] == "reference_only", "Follow-on archive allowed")
    selected = follow_on["selected_case"]
    require(len(selected["questions"]) == 6, "Contrasting case lacks six questions")
    require("could each actor affect" in selected["questions"][4]["question"], "Potential mechanism conflated with effect")
    require(selected["october_instrument_substitution_allowed"] is False, "Wrong instrument version permitted")
    dates = selected["consultation_dates"]
    require(dates["actual_provider_closing_date"] is None and dates["actual_participant_closing_date"] is None, "Unverified final deadlines asserted")
    sources = follow_on["sources"]
    require(len(sources) == 8 and sum(s["access_state"] == "read_html" for s in sources) == 6, "Follow-on source population drift")
    for source in sources:
        require(source["source_storage_mode"] == "reference_only" and source["source_material_reuse_clearance"] is False, "Source reuse clearance invented")
        if source["access_state"] == "discovery_only_unopened_attachment":
            require(source["verified_paraphrase"] is None and source["accessed_on"] is None, "Unopened PDF promoted")


def validate():
    projection = evidence.build()
    require((RUN / "evidence-bindings.json").read_bytes() == evidence.encoded(projection), "Projection drift")
    check_assessment(read("case-assessment.json"), read("ndis-pricing-follow-on.json"), projection)
    lock_path = RUN / "packet-lock.json"
    if lock_path.exists() or lock_path.is_symlink():
        require(not lock_path.is_symlink(), "Symlink packet lock")
        lock = read("packet-lock.json")
        require(lock["canonical_snapshot_sha256"] == evidence.SNAPSHOT_SHA, "Lock snapshot drift")
        check_lock_entries(lock["files"])
        for item in lock["files"]:
            path = RUN / item["path"]
            expected = RUN.parents[1] / "Project_checkpoint.2026-10-05.md" if item["path"].startswith("../../") else path
            require(path.resolve() == expected, "Locked artifact traverses a symlink")
            require(path.is_file() and not path.is_symlink(), "Unsafe locked artifact")
            require(sha256(path.read_bytes()).hexdigest() == item["sha256"], "Locked artifact changed")
    return {"status": "passed", "questions_addressed": 6, "fully_resolved_institutional_or_causal_explanation": False, "phase4_exit_passed": False, "retained_sources_byte_verified": len(projection["archived_source_byte_checks"]), "new_source_archives": 0, "canonical_writes": 0, "independent_human_signoff": False}


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
