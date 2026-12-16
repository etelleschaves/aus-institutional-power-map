"""Read-only consistency checker for the pending identity-review packet.

This is not a production temporal schema, a source-fact verifier or approval.
No network, database, subprocess or file-write operations are performed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = "power-map/13-government-positions/"
B16 = AREA + "population-batch-16.2026-10-07/"
REVIEW = AREA + "identity-review.2026-10-07/"
BASELINE_SEAL = "220244532ac600c337bff53d0841376dc0ff7f203e5ce80fa8e090a3bf69e736"
INPUT_SEALS = {
    B16 + "catalog.json": "5a4b9e996cff9f5833af049c5c96df26604d870b4c4add55b46ec41fb3bd37cd",
    B16 + "schema.json": "64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced",
    B16 + "identity-review.json": "085ae55638c02fe283405d0099ad13f06e64f7641da3a7a424c9e67081762427",
    B16 + "source-temporality.json": "ffc319450ed1296b18692b0ef2648b7d1d7a7c00f75bcfbb17fcb606bc1ca42d",
    B16 + "research-identity.json": "00b5fd854142685aa0ba34e29927fb080736f17fbf063a3c03acaef7e9c63e46",
    B16 + "verification.json": "5a0ba27e087f1f1f25becb97313becf3c0d0ec45e12700c61652aa4e2db6dd4b",
    AREA + "coverage-foundations.2026-10-07/protocol.json": "f58adca728d2372bd38af35d0ec5781b04e810166197a1bc47d00ae22fb3a9d2",
    AREA + "spine.v0.1.0/README.md": "a32125ec2310d673bd0792d96dd18077a562dc52d2bd1452e1227ecbaf05edc8",
    "power-map/00-governance/Identity_and_review_workflow.md": "cc34bc05519db50539749b8bd95a7528025b5ba7b3ad9c2f93011e18194780a6",
    "power-map/00-governance/Assertion_and_evidence_policy.md": "99cd6e98bced98a8d7addb6c19fbbcef7781483727ca49456a695e8058d69311",
    REVIEW + "research-shadow.json": "ae45c13216dee6f16951c3cc192fdc98980127f48ad8c68e38be662c87bb8577",
    REVIEW + "research-electoral.json": "45aae231d7d55f4e0b8fa73f62b5f4e1ad84cf265e59864e28f66658e8d7e9fa",
    REVIEW + "research-model.json": "377b24880ce434635f8012f955c21324eec56fc51f535c7daee5c46a511a4f24",
}
SCOPE = dict(review_only=True, holders_included=False, new_positions=0,
             new_templates=0, division_inventory_populated=False,
             continuity_decisions_applied=0, position_validity_changes=0,
             canonical_import_authorized=False, outreach="prohibited", mcp_deployed=False)
COUNTS = dict(positions=587, identifiable_positions=530, position_pools=57,
              role_templates=214, institutional_contexts=268, source_observations=648)
PENDING = dict(user_decision="pending", reviewer=None, decided_on=None,
               decision_rationale=None, implementation_status="not_applied")
EXPECTED_RECS = ["recommend_adopt", "recommend_adopt_with_refinements",
                 "recommend_adopt_with_refinements", "recommend_adopt_with_refinements",
                 "recommend_adopt_with_corrections"]
EXPECTED_EVIDENCE = [
    [("research-shadow.json", "/decision_recommendations/0")],
    [("research-shadow.json", "/decision_recommendations/1")],
    [("research-electoral.json", "/recommendations/0"), ("research-electoral.json", "/candidate_universe")],
    [("research-electoral.json", "/recommendations/1"), ("research-model.json", "/continuity_compatibility")],
    [("research-model.json", "/findings/1"), ("research-model.json", "/findings/2"),
     ("research-model.json", "/findings/3"), ("research-model.json", "/proposed_minimum_claim_time_contract")],
]
UNAVAILABLE = {
    11: "b16-committee-attempt-house-alias", 12: "b16-committee-attempt-senate-membership",
    13: "b16-committee-attempt-jcpaa-home", 14: "b16-committee-attempt-house-home",
    15: "b16-committee-attempt-house-membership", 16: "b16-committee-attempt-jcpaa-membership",
    17: "b16-committee-attempt-senate-alias", 19: "b16-identity-aph-infosheet-attempt",
    20: "b16-identity-aph-practice-attempt",
}
SEALED_DOCUMENTS = {
    "research-shadow.json": REVIEW + "research-shadow.json",
    "research-electoral.json": REVIEW + "research-electoral.json",
    "research-model.json": REVIEW + "research-model.json",
    "preservation-baseline.json": REVIEW + "preservation-baseline.json",
    "catalog.json": B16 + "catalog.json",
    "original-proposals.json": B16 + "identity-review.json",
    "source-temporality.json": B16 + "source-temporality.json",
}


def exact(a, b):
    """Do not let Python equate false and zero or true and one."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_path(path):
    resolved = (ROOT / path).resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError("path outside repository")
    return resolved


def pointer(value, locator):
    if not isinstance(locator, str) or not locator.startswith("/"):
        raise ValueError("nonempty JSON pointer required")
    for raw in locator[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not token.isdecimal() or str(int(token)) != token:
                raise ValueError("noncanonical array pointer")
            value = value[int(token)]
        else:
            value = value[token]
    return value


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def load_packet(directory=HERE):
    directory = Path(directory)
    packet = {name: read_json(directory / name) for name in (
        "decisions.json", "preservation-baseline.json", "research-shadow.json",
        "research-electoral.json", "research-model.json")}
    packet["catalog.json"] = read_json(ROOT / B16 / "catalog.json")
    packet["original-proposals.json"] = read_json(ROOT / B16 / "identity-review.json")
    packet["source-temporality.json"] = read_json(ROOT / B16 / "source-temporality.json")
    return packet


def validate(packet=None, *, check_files=True):
    errors = []
    metrics = {}

    def require(condition, label):
        if not condition:
            errors.append(label)

    try:
        p = load_packet() if packet is None else packet
        d, baseline = p["decisions.json"], p["preservation-baseline.json"]
        shadow, electoral, model = (p[n] for n in (
            "research-shadow.json", "research-electoral.json", "research-model.json"))
        cat, temporal = p["catalog.json"], p["source-temporality.json"]
        require(d["status"] == "assistant_review_complete_pending_user_decisions", "review:pending-status")
        require(exact(d["review_actor"], dict(kind="assistant", role="substantive_research_and_model_review",
                                             human_reviewer_impersonated=False)), "review:no-human-impersonation")
        require(exact(d["scope"], SCOPE), "scope:review-only-no-application")
        inputs = d["input_files"]
        require(len(inputs) == 13 and {r["path"]: r["sha256"] for r in inputs} == INPUT_SEALS,
                "inputs:13-exact-sealed-references")
        originals = p["original-proposals.json"]["proposals"]
        rows = d["decisions"]
        require([r["proposal_id"] for r in rows] == [f"b16-ip-{i:02d}" for i in range(1, 6)],
                "decisions:five-exact-original-ids")
        for i, row in enumerate(rows):
            require(exact({k: row[k] for k in PENDING}, PENDING), f"decision:{i}:pending-not-applied")
            require(exact(row["original_proposal"], {"path": B16 + "identity-review.json", "pointer": f"/proposals/{i}"}),
                    f"decision:{i}:original-reference")
            require(originals[i]["id"] == row["proposal_id"] and originals[i]["status"] == "pending_review",
                    f"decision:{i}:original-id-and-status")
            require(row["recommendation"] == EXPECTED_RECS[i], f"decision:{i}:recommendation-not-approval")
            require([(r["file"], r["pointer"]) for r in row["evidence"]] == EXPECTED_EVIDENCE[i],
                    f"decision:{i}:claim-specific-research-reference")
            require(bool(row["evidence"]) and bool(row["refinements"]) and bool(row["acceptance_criteria"]),
                    f"decision:{i}:reasoned-and-evidenced")
        for record in walk(d):
            if "file" in record and "pointer" in record:
                require(record["file"] in {"research-shadow.json", "research-electoral.json", "research-model.json"},
                        "evidence:research-file-only")
                require(bool(pointer(p[record["file"]], record["pointer"])), "evidence:resolvable-nonempty-pointer")
        for research, groups in ((shadow, ("source_findings", "decision_recommendations")),
                                 (electoral, ("findings", "recommendations"))):
            sources = {s["id"]: s for s in research["sources"]}
            require(len(sources) == len(research["sources"]), "sources:unique-observations")
            for group in groups:
                for record in walk(research[group]):
                    for sid in record.get("source_ids", []):
                        source = sources[sid]
                        require(source["access_state"] in {"html_read", "pdf_read"} and bool(source["locator"].strip()),
                                "evidence:read-source-and-locator")
        require(all(r["approval_status"] == "pending_user_decision" for r in shadow["decision_recommendations"]) and
                all(r["decision_status"] == "pending_user_decision" and r["reviewer_approval"] is None
                    for r in electoral["recommendations"]) and
                model["recommended_decision"]["status"] == "recommended_not_approved", "research:recommendations-not-approval")
        choices = d["candidate_choices"]
        require(exact(choices["shadow_template"], dict(id="shadow_minister", family_id="parliament_membership",
            domain="legislature", position_form="office", function_facets=["parliamentary"], status="candidate_not_added")),
            "shadow:parliamentary-candidate-not-executive")
        require(exact(choices["electoral_universe"], dict(source_file="research-electoral.json", pointer="/candidate_universe",
            source_unit="electoral_division_context", proposed_derived_universe_kind="office_or_membership_classes",
            direct_foundation_admission=False, election_scope="2025 federal election", inspection_rows=150,
            inventory_populated=False, persistent_membership_identity="unresolved")), "electoral:geography-not-populated-positions")
        require(exact(choices["continuity"], dict(change_kind_separate_from_identity_outcome=True,
            legacy_relations_preserved=True, identity_outcomes=["continue", "distinct", "related-successor", "unresolved"],
            reviewer_identity_outcome=None, automatic_merge=False)), "continuity:separate-pending-no-merge")
        require(exact(choices["time"], dict(retrievals_separate_from_claim_dates=True, unavailable_read_date=None,
            initial_precision=["day", "event_only", "unknown"], scope_of_correction="append_only_interpretation_not_frozen_file_rewrite",
            position_validity_propagation=False)), "time:attempt-not-read-no-propagation")
        universe = electoral["candidate_universe"]
        require(universe["source_unit"] == "electoral_division_context" and universe["inventory"] == [] and
                universe["direct_use_in_foundation_universe_ledgers"] is False and
                universe["coverage_denominator_promoted"] is False and
                universe["external_division_code_available_in_selected_table"] is False,
                "electoral:source-unit-empty-inventory-no-code-or-denominator")
        require(exact(universe["inspection_counts_by_state_territory"],
            dict(NSW=46, VIC=38, QLD=30, WA=16, SA=10, TAS=5, ACT=3, NT=2)) and
            universe["inspection_row_count"] == 150, "electoral:150-historical-source-rows")
        esources = {s["id"]: s for s in electoral["sources"]}
        for key in ("primary_source_id", "cross_check_source_id"):
            require(esources[universe[key]]["access_state"] == "html_read", "electoral:read-universe-reference")
        act = electoral["recommendations"][1]["act_example"]
        require(act["formal_determination_planned_for"] == "2026-10-08" and
                act["formal_determination_verified_on"] is None and act["next_general_election_date"] is None and
                act["membership_continuity_outcome"] == "unresolved", "time:ACT-planned-not-completed")
        require(all(r["resolution"] == "proposed_not_applied" for r in d["findings_requiring_followup"]),
                "findings:unapplied")
        require(model["status"] == "assistant_model_review_recommendations_not_approval" and
                all(model[k] == [] for k in ("applied_schema_changes", "applied_identity_decisions", "inherited_files_modified")),
                "model:research-not-application")
        finding = next(f for f in model["findings"] if f["id"] == "model-f03")
        expected = [{"source_id": sid, "temporal_locator": f"/rows/{index}"} for index, sid in UNAVAILABLE.items()]
        require(exact(finding["affected_rows"], expected), "time:nine-exact-affected-row-pointers")
        catalog_sources = {s["id"]: s for s in cat["sources"]}
        for item in finding["affected_rows"]:
            old = pointer(temporal, item["temporal_locator"])
            source = catalog_sources[item["source_id"]]
            require(old["source_id"] == source["id"] and source["access_state"] == "unavailable" and
                    old["observed_on"] == source["accessed_on"] == "2026-10-07", "time:attempt-provenance")
            require(all(old[k] is None for k in ("document_as_at", "publication_date", "source_last_updated",
                "effective_from", "effective_to", "electoral_use_from", "planned_determination_on",
                "determination_completed_on", "reported_announcement_on", "reported_effective_event")) and
                old["context_date_observations"] == [] and old["adopted_as_position_validity"] is False,
                "time:failed-source-no-substantive-dates")
        new = [r for r in cat["positions"] if 505 <= int(r["id"].split("-")[1]) <= 587]
        require([r["id"] for r in new] == [f"gpo-{i:04d}" for i in range(505, 588)], "catalogue:83-new-ids")
        require(all(r["valid_from"] is None and r["valid_to"] is None for r in new), "catalogue:83-null-validity-pairs")
        require(all(r["evidence"] and all(catalog_sources[e["source_id"]]["access_state"] == "html_read" and
                    e["locator"].strip() and e["claim_scope"] == "existence_and_label_only" for e in r["evidence"])
                    for r in new), "catalogue:83-read-label-evidence-only")
        require(temporal["position_validity_assessed"] is False and all(
                r["adopted_as_position_validity"] is False for r in temporal["rows"]), "time:no-validity-adoption")
        actual_counts = dict(positions=len(cat["positions"]),
            identifiable_positions=sum(r["record_kind"] == "identifiable_position" for r in cat["positions"]),
            position_pools=sum(r["record_kind"] == "position_pool" for r in cat["positions"]),
            role_templates=len(cat["role_types"]), institutional_contexts=len(cat["bodies"]), source_observations=len(cat["sources"]))
        require(exact(d["catalogue_baseline"], COUNTS) and exact(actual_counts, COUNTS), "catalogue:unchanged-baseline-counts")
        require(not any(r["id"] == "shadow_minister" for r in cat["role_types"]), "catalogue:no-shadow-template-added")
        require(len(baseline["receipts"]) == 18 and baseline["recorded_package_files"] == 291 and
                sum(r["files_checked"] for r in baseline["receipts"]) == 291 and
                baseline["ok"] is True and all(r["failures"] == [] for r in baseline["receipts"]), "preservation:18-receipts-291-files")
        require(len(baseline["canonical_files"]) == 5, "preservation:five-canonical-files")
        require(len({r["path"] for r in baseline["receipts"]}) == 18, "preservation:unique-receipts")
        require(baseline["canonical_files"] == cat["protected_files"], "preservation:canonical-reference-identity")
        if check_files:
            require(sha(HERE / "preservation-baseline.json") == BASELINE_SEAL, "preservation:sealed-baseline")
            for path, digest in INPUT_SEALS.items():
                require(sha(safe_path(path)) == digest, f"input-hash:{path}")
            # Bind the objects actually checked to the original bytes just sealed.
            # An alternate directory may contain an exact JSON-content copy, but
            # cannot substitute changed research while reusing the original seals.
            for name, path in SEALED_DOCUMENTS.items():
                require(exact(p[name], read_json(safe_path(path))), f"loaded-document-content:{name}")
            for ref in model["inputs"]:
                require(sha(safe_path(ref["path"])) == ref["sha256"], f"model-input-hash:{ref['id']}")
            total = 0
            for record in baseline["receipts"]:
                receipt_path = safe_path(record["path"])
                require(sha(receipt_path) == record["sha256"], f"receipt-hash:{record['path']}")
                receipt = read_json(receipt_path)
                # Mutable area navigation is deliberately outside each frozen package.
                files = [r for r in receipt["files"] if safe_path(r["path"]).parent == receipt_path.parent]
                require(len(files) == record["files_checked"], f"receipt-count:{record['path']}")
                total += len(files)
                for ref in files:
                    require(sha(safe_path(ref["path"])) == ref["sha256"], f"preserved-file:{ref['path']}")
            require(total == 291, "preservation:291-fresh-hashes")
            for ref in baseline["canonical_files"]:
                require(sha(safe_path(ref["path"])) == ref["sha256"], f"canonical-hash:{ref['path']}")
            metrics.update(frozen_receipts_checked=18, frozen_files_checked=total, canonical_files_checked=5,
                           input_files_checked=13, loaded_document_comparisons=len(SEALED_DOCUMENTS))
        metrics.update(decisions=5, decisions_pending=5, new_positions_checked=len(new), affected_attempt_rows=9)
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration, AttributeError) as exc:
        errors.append(f"malformed-or-unreadable:{type(exc).__name__}:{exc}")
    return {"ok": not errors, "errors": errors, "checks": metrics,
            "limits": "Mechanical packet consistency and file preservation only; not source truth, human approval, legal currency or production-schema validation. With check_files=True, loaded sealed documents must equal the sealed original JSON contents; decisions remain semantically checked, not whole-file sealed. check_files=False is a semantic-only test helper and makes no file-preservation claim."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=HERE, help="Packet directory to read; no files are written")
    args = parser.parse_args()
    try:
        result = validate(load_packet(args.directory))
    except (OSError, ValueError, TypeError) as exc:
        result = {"ok": False, "errors": [f"load:{type(exc).__name__}:{exc}"]}
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
