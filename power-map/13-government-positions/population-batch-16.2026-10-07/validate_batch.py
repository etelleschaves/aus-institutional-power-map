"""Read-only validation of a dated ministry-title universe and committee pilot.

Source reconciliation is not a current-establishment census or human approval.
The real parent bundle (including inherited PDF receipts) is validated before a
private compatibility projection is passed to the original semantic checker.
"""
import copy
import hashlib
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-15.2026-10-07"
FOUNDATIONS = HERE.parent / "coverage-foundations.2026-10-07"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-07"
SOURCE_FIELDS = ("id", "url", "title", "publisher", "accessed_on", "access_state",
                 "locator", "scope", "limits")
HISTORICAL_FILES = (
    "schema.json", "body-universe.json", "jurisdiction-sample.json",
    "integrity-sample.json", "court-sample.json", "specialist-sample.json",
    "service-sample.json", "local-sample.json", "rural-sample.json",
    "frontline-sample.json", "school-leadership-sample.json",
    "clinical-operational-sample.json",
)
GENERATED_FILES = (
    "catalog.json", "source-temporality.json", "ministry-universe.json",
    "committee-sample.json", "context-scope.json", "applicability-observations.json",
    "identity-review.json", "batch-manifest.json",
)
RESEARCH_DIGESTS = {
    "research-ministry.json": "b64c795a4b00de17781996dc3be89c088016795b5bacf16e5b84727fdafc2df0",
    "research-committees.json": "646e5c6efaeae6889cb6109bd4243465a43b998fc0197c0f1cc258f587e7d379",
    "research-identity.json": "0113866deb3b84b59fd7806f01b833df68f1edcf7f8c461fe5e69cc3cb2fd111",
}
FOUNDATION_DIGESTS = {
    "protocol.json": "f58adca728d2372bd38af35d0ec5781b04e810166197a1bc47d00ae22fb3a9d2",
    "applicability-ledger.json": "d136590fa65d8413224357765b9da93918aea3a0d7fb96731270b7f62c132f06",
    "universe-ledgers.json": "3e4afa048935bc568fb5a3e5f7f2b8dcd8bcc0c2318057e02d3b8d8ddfd1bc89",
    "deferred-triage.json": "4a15341b04ae33836f14d6c6e44fe3903e2ded768a3006740784bcee2904a36d",
    "build_foundations.py": "aef1f3d3399a22ab4820a3f2e6073e4c5fb66be91fb14412e84df6d3609c475d",
}
NEW_POSITION_IDS = [f"gpo-{n:04d}" for n in range(505, 588)]
NEW_BODY_IDS = ["gpb-0266", "gpb-0267", "gpb-0268"]
BODY_KEYS = ["au_house_economics_committee", "au_senate_economics_references_committee",
             "au_joint_public_accounts_audit_committee"]
COMMITTEE_ROLES = ["parliament_committee_chair", "parliament_committee_deputy",
                   "parliament_committee_secretary"]
MINISTRY_DEFERRALS = {
    "Vice-President of the Executive Council", "Manager of Government Business in the Senate",
    "Leader of the Government in the Senate", "Deputy Leader of the Government in the Senate",
    "Leader of the House", "Deputy Leader of the House",
}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch16_actual_parent15", PARENT / "validate_batch.py")
core = import_file("spine_batch16_generic_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False).encode()).hexdigest()


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_bundle():
    return {name: read_json(HERE / name)
            for name in (*HISTORICAL_FILES, *GENERATED_FILES, *RESEARCH_DIGESTS)}


def expected_catalog_schema():
    return parent_validator.expected_catalog_schema()


def first_seen(values):
    return list(dict.fromkeys(values))


def legacy_projection(data):
    projected = copy.deepcopy(data)
    projected["schema_version"] = "0.1.0"
    for source in projected["sources"]:
        if source["access_state"] == "pdf_read":
            source["access_state"] = "html_read"
    return projected


def check_reproduction(bundle, errors):
    """Additional deterministic build check, not the only semantic defence."""
    assembler = import_file("spine_batch16_reproduction", HERE / "assemble_batch.py")
    expected = assembler.build()
    if set(expected) != set(GENERATED_FILES):
        errors.append("reproduction:unexpected-output-file-set")
    for name in GENERATED_FILES:
        if bundle[name] != expected.get(name):
            errors.append(f"reproduction:generated-document-mismatch:{name}")


def check_research(bundle, errors):
    ministry = bundle["research-ministry.json"]
    committee = bundle["research-committees.json"]
    identity = bundle["research-identity.json"]
    observations = ministry["observations"]
    if len(observations) != 83 or len({o["id"] for o in observations}) != 83:
        errors.append("ministry:83-unique-observation-ids-required")
    if len({o["title"] for o in observations}) != 83:
        errors.append("ministry:published-title-uniqueness")
    if Counter(o["observation_kind"] for o in observations) != {
            "main_title": 76, "parenthetical_title": 7}:
        errors.append("ministry:76-main-7-parenthetical")
    if Counter(o["disposition"] for o in observations) != {"include": 75, "reuse": 2, "deferred": 6}:
        errors.append("ministry:75-add-2-reuse-6-defer")
    included = [o for o in observations if o["disposition"] == "include"]
    if Counter(o["role_type_recommendation"] for o in included) != {
            "minister": 49, "assistant_minister": 25, "deputy_head_government": 1}:
        errors.append("ministry:classification-accounting")
    if {o["title"] for o in observations if o["disposition"] == "deferred"} != MINISTRY_DEFERRALS:
        errors.append("ministry:explicit-deferral-set")
    if {o["title"]: o.get("existing_position_id") for o in observations if o["disposition"] == "reuse"} != {
            "Prime Minister": "gpo-0002", "Cabinet Secretary": "gpo-0003"}:
        errors.append("ministry:inherited-reuse-identity")
    mains = {o["id"]: o for o in observations if o["observation_kind"] == "main_title"}
    for o in observations:
        if o["observation_kind"] == "parenthetical_title":
            main = mains[o["parent_main_observation_id"]]
            if o["title"] not in main["published_parenthetical_labels"] or (
                    o["portfolio_heading"], o["table_row"]) != (main["portfolio_heading"], main["table_row"]):
                errors.append(f"ministry:parenthetical-row-association:{o['id']}")
        if o["title"] == "Assistant Treasurer" and o["role_type_recommendation"] != "minister":
            errors.append("ministry:assistant-treasurer-is-minister")
        if o["title"] == "Deputy Prime Minister" and (
                o["disposition"] != "include" or o["role_type_recommendation"] != "deputy_head_government"):
            errors.append("ministry:deputy-prime-minister-separate-label")
    seeds = committee["position_seeds"]
    contexts = committee["institution_contexts"]
    selections = committee["selections"]
    if [c["key"] for c in contexts] != BODY_KEYS or len(seeds) != 8 or len(selections) != 3:
        errors.append("committee:bounded-context-and-seed-accounting")
    if Counter(s["role_type_ids"][0] for s in seeds) != {
            "parliament_committee_chair": 3, "parliament_committee_deputy": 3,
            "parliament_committee_secretary": 2}:
        errors.append("committee:three-chair-three-deputy-two-secretary")
    seed_map = {s["key"]: s for s in seeds}
    if len(seed_map) != 8:
        errors.append("committee:duplicate-seed-key")
    for selection in selections:
        if selection["target_role_types"] != COMMITTEE_ROLES:
            errors.append("committee:role-budget-changed")
        chosen = [seed_map[k] for k in selection["position_keys"]]
        if any(s["body_key"] != selection["selection_key"] for s in chosen):
            errors.append("committee:selection-context-mismatch")
        if len(chosen) + len(selection["deferred_roles"]) != 3:
            errors.append("committee:selected-slot-accounting")
        deferred = selection["deferred_roles"]
        if selection["selection_key"] == BODY_KEYS[1]:
            if len(deferred) != 1 or deferred[0]["role_type_id"] != "parliament_committee_secretary" or (
                    deferred[0]["status"] != "deferred" or deferred[0]["absence_inferred"] is not False):
                errors.append("committee:references-secretary-must-remain-deferred")
        elif deferred:
            errors.append("committee:unexpected-deferral")
    if len(identity["proposed_decisions"]) != 5 or any(
            r["status"] != "pending_review" for r in identity["proposed_decisions"]):
        errors.append("identity:five-proposals-must-remain-pending")
    future = next(r for r in identity["source_time_observations"]
                  if r["source_id"] == "b16-identity-aec-act-announcement")
    if future.get("planned_determination_on") != "2026-10-08" or (
            future.get("determination_completed_on") is not None or future.get("electoral_effective_on") is not None):
        errors.append("temporality:future-planned-event-is-not-completed")


def check_catalogue(bundle, parent, errors):
    data = bundle["catalog.json"]
    for table in ("positions", "sources", "bodies"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "sources", "bodies", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-taxonomy-jurisdictions:{key}")
    counts = {name: len(data[name]) for name in (
        "positions", "sources", "bodies", "role_types", "families", "jurisdictions", "coverage")}
    if counts != {"positions": 587, "sources": 648, "bodies": 268, "role_types": 214,
                  "families": 20, "jurisdictions": 41, "coverage": 480}:
        errors.append("catalogue:exact-aggregate-counts")
    if Counter(p["record_kind"] for p in data["positions"]) != {
            "identifiable_position": 530, "position_pool": 57}:
        errors.append("catalogue:530-identifiable-57-pools")
    for table in ("positions", "sources", "bodies", "role_types", "families", "jurisdictions"):
        ids = [r["id"] for r in data[table]]
        if len(set(ids)) != len(ids):
            errors.append(f"duplicate:{table}")
    if len({p["key"] for p in data["positions"]}) != len(data["positions"]):
        errors.append("identity:duplicate-position-key")
    new_positions = data["positions"][len(parent["positions"]):]
    new_sources = data["sources"][len(parent["sources"]):]
    new_bodies = data["bodies"][len(parent["bodies"]):]
    if [p["id"] for p in new_positions] != NEW_POSITION_IDS:
        errors.append("identity:exact-position-id-order")
    if [b["id"] for b in new_bodies] != NEW_BODY_IDS:
        errors.append("identity:exact-context-id-order")
    research_sources = [s for name in RESEARCH_DIGESTS for s in bundle[name]["sources"]]
    expected_sources = [{k: s[k] for k in SOURCE_FIELDS} for s in research_sources]
    if new_sources != expected_sources:
        errors.append("evidence:exact-nine-field-source-projection-and-order")
    if Counter(s["access_state"] for s in new_sources) != {"html_read": 17, "unavailable": 9}:
        errors.append("evidence:17-read-and-9-failed-observations")
    sources = {s["id"]: s for s in new_sources}
    if any(s["accessed_on"] != OBSERVED_ON for s in new_sources):
        errors.append("evidence:source-observation-date")
    pdf_ids = [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"]
    if [s["id"] for s in data["sources"] if s["access_state"] == "pdf_read"] != pdf_ids:
        errors.append("evidence:inherited-pdf-receipts-preserved")
    for p in new_positions:
        fixed = {
            "record_kind": "identifiable_position", "jurisdiction_id": "AU",
            "government_level": "commonwealth", "classification_status": "analyst_proposed",
            "identity_status": "provisional", "canonical_entity_id": None,
            "existence_basis": "public_source_description", "current_status": "not_assessed",
            "vacancy_status": "not_assessed", "observed_on": OBSERVED_ON,
            "valid_from": None, "valid_to": None, "capacity": None, "pool_boundary": None,
            "review_status": "unreviewed",
        }
        if any(p[k] != v for k, v in fixed.items()):
            errors.append(f"position:bounded-office-first-guardrail:{p['id']}")
        for e in p["evidence"]:
            if sources.get(e["source_id"], {}).get("access_state") != "html_read" or (
                    e["claim_scope"] != "existence_and_label_only"):
                errors.append(f"position:read-label-evidence-only:{p['id']}")
    observations = [o for o in bundle["research-ministry.json"]["observations"] if o["disposition"] == "include"]
    for p, o in zip(new_positions[:75], observations):
        expected_locator = (o["portfolio_heading"] + "; Title column; main table row " + str(o["table_row"]) +
                            " (header excluded)" + (("; separately parenthesised title attached to " +
                            o["parent_main_observation_id"]) if o["observation_kind"] == "parenthetical_title" else ""))
        if p["title"] != o["title"] or p["role_type_ids"] != [o["role_type_recommendation"]] or (
                p["body_id"] != "gpb-0002" or p["function_facets"] != ["political_executive"] or
                p["position_form"] != "office"):
            errors.append(f"ministry:exact-title-classification-context:{o['id']}")
        if p["key"] != "au_ministry_2025_" + re.sub(r"[^a-z0-9]+", "_", o["title"].lower()).strip("_"):
            errors.append(f"ministry:exact-dated-position-key:{o['id']}")
        if p["evidence"] != [{"source_id": "b16-ministry-s02", "locator": expected_locator,
                              "claim_scope": "existence_and_label_only"}]:
            errors.append(f"ministry:exact-primary-title-evidence:{o['id']}")
        for e in p["evidence"]:
            if e["source_id"] == "b16-ministry-s02" and o["portfolio_heading"] not in e["locator"]:
                errors.append(f"ministry:portfolio-locator-required:{o['id']}")
    contexts = bundle["research-committees.json"]["institution_contexts"]
    body_map = dict(zip(BODY_KEYS, NEW_BODY_IDS))
    for body, context in zip(new_bodies, contexts):
        expected = {"id": body_map[context["key"]], "label": context["label"], "jurisdiction_id": "AU",
                    "context_kind": "institutional_context", "canonical_entity_id": None,
                    "source_ids": context["source_ids"], "identity_status": "provisional"}
        if body != expected:
            errors.append(f"committee:exact-context-projection:{context['key']}")
    for p, seed in zip(new_positions[75:], bundle["research-committees.json"]["position_seeds"]):
        expected = {"key": seed["key"], "title": seed["title"], "body_id": body_map[seed["body_key"]],
                    "position_form": seed["position_form"], "role_type_ids": seed["role_type_ids"],
                    "function_facets": ["parliamentary"], "limitations": seed["limit"],
                    "evidence": [{"source_id": sid, "locator": seed["locator"],
                                  "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]]}
        if any(p[k] != v for k, v in expected.items()):
            errors.append(f"committee:exact-seed-projection:{seed['key']}")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        if cell["jurisdiction_id"] == "AU" and cell["domain"] in {"political_executive", "legislature"}:
            additions = new_positions[:75] if cell["domain"] == "political_executive" else new_positions[75:]
            cell["record_ids"] = first_seen(cell["record_ids"] + [p["id"] for p in additions])
            cell["source_ids"] = first_seen(cell["source_ids"] + [
                e["source_id"] for p in additions for e in p["evidence"]])
    if data["coverage"] != expected_coverage:
        errors.append("coverage:only-two-AU-reference-lists-may-extend")
    if any("shadow" in r["id"] for r in data["role_types"] if r not in parent["role_types"]):
        errors.append("identity:no-shadow-taxonomy-added")


def check_sidecars(bundle, parent, errors):
    data = bundle["catalog.json"]
    ministry = bundle["research-ministry.json"]
    committees = bundle["research-committees.json"]
    research_identity = bundle["research-identity.json"]
    manifest = bundle["batch-manifest.json"]
    common = {"version": "0.1.0", "observed_on": OBSERVED_ON, "status": "local_research_unreviewed",
              "holders_included": False, "canonical_import_authorized": False,
              "national_completeness_claim": False, "outreach": "prohibited"}
    for name in GENERATED_FILES:
        if name != "catalog.json" and any(bundle[name].get(k) != v for k, v in common.items()):
            errors.append(f"sidecar:unreviewed-local-research-guardrail:{name}")
    new_positions = data["positions"][504:]
    source_ids = [s["id"] for s in data["sources"][622:]]
    expected_lists = {
        "added_position_ids": NEW_POSITION_IDS, "added_body_ids": NEW_BODY_IDS,
        "reused_body_ids": ["gpb-0002"], "added_source_ids": source_ids,
        "added_role_type_ids": [], "added_jurisdiction_ids": [],
        "inherited_pdf_source_ids": [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"],
    }
    for field, value in expected_lists.items():
        if manifest[field] != value:
            errors.append(f"manifest:exact-accounting:{field}")
    counts = {"positions": len(data["positions"]),
              "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
              "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
              "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
              "jurisdictions": len(data["jurisdictions"]), "coverage_cells": len(data["coverage"]),
              "sources": len(data["sources"]),
              "sources_by_access": dict(Counter(s["access_state"] for s in data["sources"])),
              "added_positions": 83, "added_bodies": 3, "added_sources": 26,
              "added_templates": 0, "ministry_added": 75, "committee_added": 8,
              "updated_coverage_cells": 2}
    if manifest["expected_counts"] != counts:
        errors.append("manifest:computed-counts")
    dependencies = {
        "parent_files": [PARENT / name for name in (*HISTORICAL_FILES, "catalog.json", "verification.json",
                                                  "validate_batch.py", "test_batch.py")],
        "foundation_files": [FOUNDATIONS / name for name in FOUNDATION_DIGESTS],
        "research_files": [HERE / name for name in RESEARCH_DIGESTS],
    }
    for field, paths in dependencies.items():
        records = manifest[field]
        if [r["path"] for r in records] != [str(p.relative_to(REPO)) for p in paths]:
            errors.append(f"dependencies:exact-path-order:{field}")
            continue
        if any(set(r) != {"path", "sha256"} or r["sha256"] != file_digest(p) for r, p in zip(records, paths)):
            errors.append(f"dependencies:file-hash-mismatch:{field}")
    for name, digest in FOUNDATION_DIGESTS.items():
        if file_digest(FOUNDATIONS / name) != digest:
            errors.append(f"seal:foundation-file-changed:{name}")
    base = read_json(FOUNDATIONS / "applicability-ledger.json")
    base_rows = base["rows"]
    if len(base_rows) != 480 or [(r["jurisdiction_id"], r["domain"]) for r in base_rows] != [
            (r["jurisdiction_id"], r["domain"]) for r in parent["coverage"]]:
        errors.append("foundation:one-row-per-inherited-coverage-cell")
    if any(r["applicability_status"] != "unassessed" or r["review_status"] != "unreviewed" or
           r["evidence"] != [] or r["denominator"] is not None or
           r["national_completion_percentage"] is not None for r in base_rows):
        errors.append("foundation:480-baseline-rows-remain-unassessed")
    for row, old in zip(base_rows, parent["coverage"]):
        if row["legacy_research_status"] != old["status"]:
            errors.append("foundation:legacy-status-changed")
    applicability = bundle["applicability-observations.json"]
    baseline_ref = {"path": str((FOUNDATIONS / "applicability-ledger.json").relative_to(REPO)),
                    "sha256": file_digest(FOUNDATIONS / "applicability-ledger.json")}
    if applicability["baseline"] != baseline_ref or applicability["baseline_modified"] is not False or (
            applicability["verdicts_are_substantive_approvals"] is not False):
        errors.append("applicability:frozen-baseline-and-no-approval")
    proposed = applicability["rows"]
    if [(r["jurisdiction_id"], r["domain"]) for r in proposed] != [
            ("AU", "political_executive"), ("AU", "legislature")]:
        errors.append("applicability:two-bounded-AU-proposals-only")
    new_source_map = {s["id"]: s for s in data["sources"][622:]}
    for row in proposed:
        if row["proposed_applicability_status"] != "applicable" or row["review_status"] != "pending_review" or (
                row["denominator"] is not None or row["completion_percentage"] is not None):
            errors.append("applicability:proposal-remains-pending-without-completion-percentage")
        if not row["scope_boundary"] or not row["rationale"] or not row["source_ids"] or any(
                new_source_map.get(sid, {}).get("access_state") != "html_read" for sid in row["source_ids"]):
            errors.append("applicability:scoped-read-evidence-required")
    universe = bundle["ministry-universe.json"]
    if (universe["source_id"] != "b16-ministry-s02" or universe["source_document_as_at"] != "2025-07-01" or
            universe["publication_date"] is not None or universe["role_effective_from"] is not None or
            universe["role_effective_to"] is not None or universe["national_position_denominator"] is not None or
            universe["extraction_state"] != "complete_for_inspected_title_labels_only"):
        errors.append("ministry:dated-source-universe-not-current-establishment")
    if universe["reconciliation"] != ministry["reconciliation"] or len(universe["rows"]) != 83:
        errors.append("ministry:complete-source-reconciliation")
    by_title = {p["title"]: p for p in new_positions[:75]}
    for row, observed in zip(universe["rows"], ministry["observations"]):
        for field in ("title", "portfolio_heading", "table_row", "observation_kind", "disposition",
                      "role_type_recommendation"):
            if row[field] != observed[field]:
                errors.append(f"ministry:universe-observation-field:{field}")
        if row["observation_id"] != observed["id"] or row["source_id"] != "b16-ministry-s02" or (
                row["review_status"] != "unreviewed" or
                row["parent_main_observation_id"] != observed.get("parent_main_observation_id")):
            errors.append("ministry:universe-observation-identity")
        if observed["disposition"] == "include":
            p = by_title[observed["title"]]
            if row["position_id"] != p["id"] or row["new_position_key"] != p["key"]:
                errors.append("ministry:universe-position-bijection")
        elif observed["disposition"] == "reuse":
            if row["position_id"] != observed["existing_position_id"] or row["new_position_key"] is not None:
                errors.append("ministry:reuse-is-not-new-record")
        elif (row["position_id"] is not None or row["new_position_key"] is not None or
              row["deferral_reason"] != observed["deferral_reason"]):
            errors.append("ministry:deferred-title-cannot-acquire-position")
    sample = bundle["committee-sample.json"]
    if any(sample[k] != v for k, v in {"selected_institutions": 3, "selected_role_slots": 9,
                                     "evidenced_descriptions": 8, "deferred_role_slots": 1}.items()):
        errors.append("committee:sample-9-slots-8-add-1-defer")
    if sample["selection_kind"] != "analyst_bounded_sample_not_authoritative_universe" or len(sample["rows"]) != 3:
        errors.append("committee:sample-not-universe")
    committee_map = {p["key"]: p["id"] for p in new_positions[75:]}
    for i, (row, selection) in enumerate(zip(sample["rows"], committees["selections"])):
        expected = {**selection, "id": f"pcs-{i+1:04d}", "body_id": NEW_BODY_IDS[i],
                    "position_ids": [committee_map[k] for k in selection["position_keys"]], "review_status": "unreviewed"}
        if row != expected:
            errors.append("committee:exact-selection-row-projection")
    context_rows = bundle["context-scope.json"]["rows"]
    if [r["body_id"] for r in context_rows] != ["gpb-0002", *NEW_BODY_IDS]:
        errors.append("contexts:one-reuse-and-three-additions")
    if any(r["parent_body_id"] is not None for r in context_rows):
        errors.append("contexts:no-inferred-reporting-parent")
    if context_rows[0]["action"] != "reuse_unchanged" or context_rows[0]["chamber_context"] is not None:
        errors.append("contexts:government-reuse-not-department-or-chamber")
    for row, context in zip(context_rows[1:], committees["institution_contexts"]):
        if row["action"] != "add" or row["label"] != context["label"] or (
                row["chamber_context"] != context["chamber_context"] or row["source_ids"] != context["source_ids"]):
            errors.append("contexts:exact-committee-disambiguation")
    times = bundle["source-temporality.json"]
    if times["position_validity_assessed"] is not False or [r["source_id"] for r in times["rows"]] != source_ids:
        errors.append("temporality:one-observation-per-new-source-in-order")
    expected_time = {r["source_id"]: r for r in research_identity["source_time_observations"]}
    for row in times["rows"]:
        sid = row["source_id"]
        source = next(s for name in RESEARCH_DIGESTS for s in bundle[name]["sources"] if s["id"] == sid)
        it = expected_time.get(sid, {})
        events = [r for r in committees["source_date_observations"] if r["source_id"] == sid]
        fixed = {"observed_on": OBSERVED_ON, "document_as_at": source.get("document_as_at"),
                 "publication_date": source.get("publication_date", it.get("publication_date")),
                 "source_last_updated": it.get("page_updated_on"), "effective_from": None, "effective_to": None,
                 "electoral_use_from": None, "context_date_observations": events,
                 "planned_determination_on": it.get("planned_determination_on"),
                 "determination_completed_on": None, "reported_announcement_on": it.get("reported_announcement_on"),
                 "reported_effective_event": it.get("reported_effective_event"),
                 "adopted_as_position_validity": False}
        if any(row[k] != v for k, v in fixed.items()):
            errors.append(f"temporality:exact-claim-scoped-source-dates:{sid}")
    review = bundle["identity-review.json"]
    if review["proposals"] != research_identity["proposed_decisions"] or (
            review["source_findings"] != research_identity["source_findings"]):
        errors.append("identity:five-research-proposals-not-approvals")
    if any(review[k] != [] for k in ("new_templates_added", "seat_records_added", "continuity_decisions_applied")):
        errors.append("identity:no-taxonomy-seats-or-continuity-applied")
    if review["research_input"] != {
            "path": str((HERE / "research-identity.json").relative_to(REPO)),
            "sha256": file_digest(HERE / "research-identity.json")}:
        errors.append("identity:research-input-hash")


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, StopIteration) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    errors = []
    expected_names = set(HISTORICAL_FILES) | set(GENERATED_FILES) | set(RESEARCH_DIGESTS)
    if set(bundle) != expected_names:
        return ["bundle:unexpected-file-key-set"]
    for name, digest in RESEARCH_DIGESTS.items():
        if canonical_digest(bundle[name]) != digest:
            errors.append(f"seal:research-document-changed:{name}")
    for name in HISTORICAL_FILES:
        if (HERE / name).read_bytes() != (PARENT / name).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{name}")
        if bundle[name] != read_json(PARENT / name):
            errors.append(f"inheritance:historical-document-changed:{name}")
    schema = expected_catalog_schema()
    Draft202012Validator.check_schema(schema)
    errors.extend(f"schema:{'/'.join(map(str,e.absolute_path))}:{e.validator}"
                  for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle["catalog.json"]))
    if errors:
        return errors
    parent = read_json(PARENT / "catalog.json")
    check_research(bundle, errors)
    check_catalogue(bundle, parent, errors)
    check_sidecars(bundle, parent, errors)
    check_reproduction(bundle, errors)
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent15-validation:{e}" for e in parent_errors]
    return core.validate_catalog(legacy_projection(bundle["catalog.json"]), read_json(CORE / "schema.json"))


def summary(bundle):
    data = bundle["catalog.json"]
    result = core.summary(data)
    result.update({
        "added_descriptions": 83, "ministry_additions": 75, "committee_additions": 8,
        "added_templates": 0, "added_contexts": 3, "reused_ministry_context": "gpb-0002",
        "ministry_source_occurrences": 83, "ministry_reuses": 2, "ministry_deferrals": 6,
        "committee_selected_slots": 9, "committee_deferrals": 1,
        "identity_proposals_pending": 5, "applicability_proposals_pending": 2,
        "coverage_status_and_actions_unchanged": True,
        "all_eleven_inherited_indexes_and_schema_byte_preserved": True,
        "actual_parent15_and_inherited_pdf_receipts_validated": True,
        "approval": "unreviewed; internal validation is not human approval",
    })
    return result


def main():
    try:
        bundle = load_bundle()
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "errors": [f"input:{exc}"], "summary": None}))
        return 1
    errors = validate_bundle(bundle)
    print(json.dumps({"ok": not errors, "errors": errors,
                      "summary": summary(bundle) if not errors else None}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
