"""Offline proposal prototype. No network, database or canonical-runtime imports.

The schema is sector-neutral. Waterloo-specific seed preservation is deliberately
separate in validate_example(), and is not a production ingestion API.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

RUN = Path(__file__).resolve().parents[1]
DOMAIN = RUN.parent
PARENT = DOMAIN / "capture-model-trial.2026-10-03"
SCOPE = DOMAIN / "scope-review.2026-10-03"
SCHEMA = RUN / "schemas/research-packet.schema.DRAFT.v0.1.0.json"
EXAMPLE = RUN / "examples/research-packet.example.json"
PARENT_LOCK_HASH = "a1350b3c6bbaed750cf3f1e69fa6e7ef25a3ab7d3910f7f8cf1b68048e514d52"
SCOPE_LOCK_HASH = "a11a3dde3670d1aefea54309a3ee9bd3b461bbbf06c3cfb7e5071529a34d35f1"


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def object_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bounded_file(base, relative, boundary):
    target = Path(base) / relative
    require(not Path(relative).is_absolute(), "Absolute input path forbidden")
    require(not target.is_symlink(), "Symlink input forbidden")
    resolved = target.resolve()
    require(resolved.is_relative_to(Path(boundary).resolve()), "Input path escapes boundary")
    require(resolved.is_file(), "Input file missing")
    return resolved


def verify_lock(directory, expected_hash, boundary):
    lock_path = Path(directory) / "packet-lock.json"
    require(not lock_path.is_symlink(), "Lock symlink forbidden")
    require(sha(lock_path) == expected_hash, "Pinned parent lock drift")
    lock = read(lock_path)
    names = [entry["path"] for entry in lock["files"]]
    require(len(names) == len(set(names)), "Duplicate locked paths")
    for entry in lock["files"]:
        path = bounded_file(directory, entry["path"], boundary)
        require(sha(path) == entry["sha256"], f"Locked file drift: {entry['path']}")
    return lock


def load_parent():
    parent_lock = verify_lock(PARENT, PARENT_LOCK_HASH, DOMAIN)
    scope_lock = verify_lock(SCOPE, SCOPE_LOCK_HASH, DOMAIN)
    require(parent_lock["scope_review_packet_sha256"] == SCOPE_LOCK_HASH, "Parent scope binding drift")
    frozen_inputs = read(PARENT / "model-compatibility-results.json")["input_files"]
    for item in frozen_inputs.values():
        path = bounded_file(DOMAIN.parent, item["path_relative_to_power_map"], DOMAIN.parent)
        require(sha(path) == item["sha256"] == item["frozen_release_sha256"], "Frozen ontology input drift")
    trial = read(PARENT / "model-trial.json")
    capture = read(PARENT / "capture-receipt.json")
    sources = {item["inventory_id"]: item for item in capture["records"]}
    require(len(sources) == len(capture["records"]), "Duplicate capture inventory key")
    selected = read(SCOPE / "waterloo-scope.proposed.json")
    require(set(sources) == set(selected["primary_source_ids"] + selected["context_reference_ids"]), "Source scope changed")
    private = DOMAIN / ".restricted-evidence"
    snapshots = set()
    for source in sources.values():
        if source["status"] != "archived_restricted":
            require(source["snapshot_id"] is None, "Held source acquired snapshot")
            continue
        original = bounded_file(private, source["storage_path"], private)
        require(sha(original) == source["sha256"], "Restricted source hash drift")
        require(original.stat().st_size == source["byte_length"], "Restricted source size drift")
        manifest = read(bounded_file(private, source["source_manifest"], private))
        require(manifest["sha256"] == source["sha256"] and manifest["storage_path"] == source["storage_path"], "Source manifest mismatch")
        require(manifest["metadata"]["canonical_database_registered"] is False, "Unexpected canonical registration")
        snapshots.add(source["sha256"])
    return {"trial": trial, "capture": capture, "sources": sources,
            "parent_files": len(parent_lock["files"]), "scope_files": len(scope_lock["files"]),
            "snapshots_checked": len(snapshots), "frozen_inputs_checked": len(frozen_inputs)}


def source_ref(inventory_key):
    return "local:source:" + inventory_key.lower()


def transform_payload(row):
    """Deterministic mapping of existing observations; no new evidence extraction."""
    o = row["observation"] or {}
    key = row["trial_id"]
    if key == "T01":
        return dict(kind="decision_observation", summary=o["summary"], reported_actor_label=o["reported_actor"], decision_reported_date=o["reported_date"], condition=o["condition"])
    if key == "T02":
        return dict(kind="authority_observation", summary=o["summary"], appointment_reported_date=o["appointment_reported_date"], delegation_reported_date=o["delegation_reported_date"], grant_instrument_verified=o["grant_instrument_verified"], grantor=None, delegate=None, instrument=None, function_scope=None, validity_start=None, validity_end=None, territorial_scope=None)
    if key == "T03":
        return dict(kind="legal_timing_observation", summary=o["summary"], recommended_commencement_date=o["recommended_commencement_date"], register_reported_execution_date=o["register_reported_execution_date"], legal_commencement_date=None, legal_commencement_verified=o["legal_commencement_verified_in_trial"])
    if key == "T04":
        return dict(kind="provision_comparison", summary=o["summary"], comparison_level=o["comparison_level"], source_defined_provision_key=None, earlier_version_anchor=None, later_version_anchor=None, independent_version_diff_completed=False)
    if key in {"T05", "T08"}:
        return dict(kind="request_response", summary=o.get("summary"), reported_actor_label=o["reported_actor"], request=o.get("request"), reported_disposition=o["reported_disposition"], submission_date=o.get("submission_date"), response_author=None, actual_provision_anchor=None, causation_established=False)
    if key == "T06":
        return dict(kind="participation_item", document_local_key=None, necessary_request=None, source_stated_role=None, person_identity_created=False, population_complete=False)
    if key == "T07":
        return dict(kind="participation_counts", reported_counts=[dict(source_ref=source_ref(c["source"]), value=c["value"], reported_unit=c["unit"], unit_class="reported_submission_or_form_count", inclusion_rule=None) for c in o["reported_counts"]], aggregation_performed=o["aggregation_performed"], unique_people=o["unique_people"], population_complete=False)
    if key == "T09":
        return dict(kind="obligation_observation", summary=o["summary"], agreement_reference=o["agreement_reference"], execution_reported_date=o["execution_date"], individual_obligation=o["individual_obligation"], operative_clause=None, obligor=None, beneficiary=None, trigger=None, due_date=None, extent_reference=None, dependencies=None, performance_verified=o["performance_verified"], fulfilment_state="not_assessed")
    if key == "T10":
        return dict(kind="date_conflict", date_assertions=[dict(source_ref=source_ref(d["source"]), event_start_reported=d["start"], event_end_reported=d["end"]) for d in o["date_assertions"]], conflict_resolved=o["conflict_resolved"], selected_assertion=None, held_comparators=[source_ref(k) for k in o["held_comparators"]])
    if key == "T11":
        return dict(kind="ocr_provenance", actual_source_ocr_completed=row["ocr_completed"], original_sha256=None, derivative_sha256=None, page=None, region=None, engine=None, engine_version=None, performed_at=None, correction_note=None, visual_reviewer=None, visual_reviewed_at=None, visually_verified=False, synthetic_helper_test_is_source_evidence=False)
    if key == "T12":
        return dict(kind="spatial_extent", summary=o["summary"], extent_local_key=None, defining_source_version=None, extent_effective_date=None, geographic_equivalence_asserted=o["geographic_equivalence_asserted"], geometry_created=o["geometry_created"])
    raise ValueError("Unknown demonstration seed row")


def make_example(parent, recorded_at):
    records = []
    actor_key = parent["trial"]["rows"][0]["observation"]["reported_actor"]
    identity_ref = "local:identity:seed-reported-actor"
    for row in parent["trial"]["rows"]:
        o = row["observation"] or {}
        records.append({
            "research_id": "local:research:" + row["trial_id"].lower(),
            "seed_record_key": row["trial_id"], "seed_record_sha256": object_sha(row),
            "label": row["label"], "evidence_state": row["trial_state"],
            "attribution_basis": o.get("assertion_type", "no_observation"),
            "anchors": [{"source_ref": source_ref(a["inventory_id"]), "content_sha256": a["sha256"],
                         "snapshot_reference": a["snapshot_id"], "pdf_page": a["pdf_page"],
                         "locator": a["locator"], "visual_check": a["visual_check"], "text_check": a["text_check"]}
                        for a in row["source_anchors"]],
            "reference_only_sources": [source_ref(k) for k in row.get("reference_only_source_ids", [])],
            "identity_refs": [identity_ref] if o.get("reported_actor") == actor_key else [],
            "recorded_at": recorded_at, "historical_knowledge_verified": False,
            "holds": row["holds"], "interpretation_limits": row["interpretation_limits"],
            "model_fit": row["proposed_representation"]["model_fit"], "payload": transform_payload(row),
        })
    return {
        "schema_version": "DRAFT.0.1.0", "status": "draft_noncanonical_proposal",
        "packet_id": "local:packet:waterloo-seed-demonstration", "case_label": "Waterloo South historical case demonstration only",
        "recorded_at": recorded_at,
        "controls": dict(canonical_writes=0, import_ready=False, production_extraction_authorized=False, ontology_change_authorized=False, independent_human_signoff=False, new_source_extraction=False),
        "parent_basis": {"lock_relative_path": "../capture-model-trial.2026-10-03/packet-lock.json",
                         "lock_sha256": PARENT_LOCK_HASH, "trial_sha256": sha(PARENT / "model-trial.json"),
                         "capture_sha256": sha(PARENT / "capture-receipt.json"), "scope_lock_sha256": SCOPE_LOCK_HASH},
        "source_refs": [{"source_ref": source_ref(k), "inventory_key": k, "archive_status": s["status"],
                         "content_sha256": s.get("sha256"), "snapshot_reference": s["snapshot_id"],
                         "captured_at": s.get("retrieved_at"), "publication_date": None,
                         "publication_date_basis": "unverified_in_seed", "page_count": s.get("pages"),
                         "author_label": None, "publisher_label": None, "source_context_note": None,
                         "source_context_basis": "unverified_in_seed"}
                        for k, s in parent["sources"].items()],
        "identity_candidates": [{"identity_ref": identity_ref, "reported_label": actor_key,
                                 "source_refs": sorted({a["source_ref"] for r in records if identity_ref in r["identity_refs"] for a in r["anchors"]}),
                                 "supporting_research_ids": [r["research_id"] for r in records if identity_ref in r["identity_refs"]],
                                 "candidate_role": None, "proposed_category": None,
                                 "resolution_state": "unresolved_candidate", "canonical_mapping": None}],
        "records": records,
    }


def validate_packet(packet):
    """Schema and local invariants only; never certifies factual completeness."""
    schema = read(SCHEMA)
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(packet))
    require(not errors, "Schema validation failed: " + "; ".join(e.message for e in errors[:3]))
    sources = {s["source_ref"]: s for s in packet["source_refs"]}
    identities = {i["identity_ref"]: i for i in packet["identity_candidates"]}
    records = {r["research_id"]: r for r in packet["records"]}
    require(len(sources) == len(packet["source_refs"]), "Duplicate local source ID")
    require(len({s["inventory_key"] for s in sources.values()}) == len(sources), "Duplicate source inventory key")
    require(len(identities) == len(packet["identity_candidates"]), "Duplicate local identity ID")
    require(len(records) == len(packet["records"]), "Duplicate local research ID")
    require(not (set(sources) & set(identities) or set(sources) & set(records) or set(identities) & set(records)), "Local ID namespaces collide")
    for source in sources.values():
        retained = source["archive_status"] == "archived_restricted"
        if retained:
            require(source["content_sha256"] and source["snapshot_reference"] and source["captured_at"], "Archived source lacks capture provenance")
        else:
            require(source["content_sha256"] is None and source["snapshot_reference"] is None and source["captured_at"] is None, "Held source claims capture")
        if source["publication_date_basis"] == "unverified_in_seed":
            require(source["publication_date"] is None, "Unverified publication date invented")
        if source["source_context_basis"] == "unverified_in_seed":
            require(all(source[k] is None for k in ["author_label", "publisher_label", "source_context_note"]), "Unverified source context invented")
    for identity in identities.values():
        require(identity["source_refs"] and set(identity["source_refs"]) <= set(sources), "Identity source unresolved")
        supporting = identity["supporting_research_ids"]
        require(supporting and set(supporting) <= set(records), "Identity support row unresolved")
        for key in supporting:
            row = records[key]
            require(identity["identity_ref"] in row["identity_refs"], "Identity row binding missing")
            require(row["payload"].get("reported_actor_label") == identity["reported_label"], "Identity label unsupported by seed observation")
        support_sources = {a["source_ref"] for key in supporting for a in records[key]["anchors"]}
        require(set(identity["source_refs"]) <= support_sources, "Identity source not anchored by support rows")
    for row in records.values():
        require(set(row["identity_refs"]) <= set(identities), "Unresolved local identity reference")
        for identity_ref in row["identity_refs"]:
            require(row["research_id"] in identities[identity_ref]["supporting_research_ids"], "Identity reverse binding missing")
        require(set(row["reference_only_sources"]) <= set(sources), "Reference outside source population")
        read_anchors = 0
        for anchor in row["anchors"]:
            require(anchor["source_ref"] in sources, "Anchor source unresolved")
            source = sources[anchor["source_ref"]]
            require(anchor["content_sha256"] == source["content_sha256"] and anchor["snapshot_reference"] == source["snapshot_reference"], "Anchor provenance mismatch")
            if source["archive_status"] == "archived_restricted":
                require(anchor["text_check"] == "read_from_retained_source", "Unread anchor used as retained observation")
                if source["page_count"] is not None:
                    require(anchor["pdf_page"] is not None and anchor["pdf_page"] <= source["page_count"], "Anchor page outside source")
                read_anchors += 1
            else:
                require(anchor["text_check"] == "not_read_in_trial" and anchor["visual_check"] == "not_visually_checked", "Held anchor claims review")
        if row["evidence_state"] == "blocked_evidence":
            require(read_anchors == 0 and row["attribution_basis"] == "no_observation", "Blocked row claims observation")
            require(not row["identity_refs"], "Blocked row fabricates identity")
            payload = row["payload"]
            if payload["kind"] == "participation_item":
                require(all(payload[k] is None for k in ["document_local_key", "necessary_request", "source_stated_role"]), "Blocked participation invents item")
            elif payload["kind"] == "ocr_provenance":
                require(all(payload[k] is None for k in ["original_sha256", "derivative_sha256", "page", "region", "engine", "engine_version", "performed_at", "correction_note", "visual_reviewer", "visual_reviewed_at"]), "Blocked scan invents OCR provenance")
            else:
                raise ValueError("Blocked prototype payload must not encode factual observations")
        else:
            require(read_anchors > 0 and row["attribution_basis"] != "no_observation", "Partial observation lacks reviewed anchor")
        payload = row["payload"]
        anchor_sources = {a["source_ref"] for a in row["anchors"]}
        for item in payload.get("reported_counts", []) + payload.get("date_assertions", []):
            require(item["source_ref"] in anchor_sources, "Payload assertion has no matching row source")
        for item in payload.get("date_assertions", []):
            start, end = item["event_start_reported"], item["event_end_reported"]
            require(not (start and end) or start <= end, "Reversed reported interval")
        require(set(payload.get("held_comparators", [])) <= set(row["reference_only_sources"]), "Conflict comparator not preserved")
        require(set(payload.get("dependencies") or []) <= set(records), "Obligation dependency unresolved")
        if payload.get("extent_reference") is not None:
            target = records.get(payload["extent_reference"])
            require(target and target["payload"]["kind"] == "spatial_extent", "Obligation extent is not spatial record")
        if payload["kind"] == "authority_observation":
            start, end = payload["validity_start"], payload["validity_end"]
            require(not (start and end) or start <= end, "Reversed authority validity")
    return {"schema_valid": True, "local_guardrails_passed": True, "records": len(records),
            "evidence_states": dict(Counter(r["evidence_state"] for r in records.values())),
            "canonical_import_validated": False}


def validate_example(packet, parent):
    result = validate_packet(packet)
    expected = make_example(parent, packet["recorded_at"])
    # Exact transformation comparison intentionally prevents selective hold release,
    # source reclassification or new factual claims in this bounded demonstration.
    require(packet == expected, "Example differs from immutable seed transformation")
    return {**result, "parent_files_verified": parent["parent_files"],
            "scope_files_verified": parent["scope_files"], "source_snapshots_verified": parent["snapshots_checked"],
            "frozen_ontology_inputs_verified": parent["frozen_inputs_checked"],
            "parent_bound_example": True, "production_readiness": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-example", action="store_true", help="Create only the fixed draft demonstration file from sealed parent observations")
    args = parser.parse_args()
    parent = load_parent()
    if args.write_example:
        require(not EXAMPLE.exists(), "Example already exists; refusing overwrite")
        packet = make_example(parent, datetime.now(timezone.utc).isoformat())
        result = validate_example(packet, parent)
        EXAMPLE.parent.mkdir(parents=True, exist_ok=True)
        EXAMPLE.write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n")
    else:
        result = validate_example(read(EXAMPLE), parent)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
