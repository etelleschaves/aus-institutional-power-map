"""Offline checks for the bounded brief; no factual clearance or receipt overwrites."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = RUN.parent
PARENT = ROOT / "rights-source-trial.2026-10-04"
PARENT_HASH = "6e5bdbf3fd8a2170875536d56cb7fa857a91efb0d0f72bfc3c648776e8b79000"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_evidence(document, example):
    require(document["parent_packet_sha256"] == PARENT_HASH, "Wrong evidence parent")
    require(document["status"] == "draft_noncanonical_report_attributed_comparison", "Evidence promotion")
    require(document["controls"] == {"canonical_writes": 0, "import_ready": False, "full_extraction_authorized": False, "independent_human_signoff": False, "causal_influence_score": None, "acceptance_rate": None, "new_source_snapshots": 0}, "Expanded evidence authority")
    require(document["H1_H6_closed"] == [], "Case holds closed")
    reference = next(s for s in example["source_refs"] if s["inventory_key"] == "W01")
    source = document["source"]
    require(source["inventory_id"] == "W01" and source["original_modified"] is False, "Source identity or original changed")
    for key in ("source_ref", "content_sha256", "snapshot_reference"):
        require(source[key] == reference[key], "W01 reference drift")
    records = document["records"]
    require(len(records) == 2 and {r["seed_record_key"] for r in records} == {"T05", "T08"}, "Wrong request population")
    for row in records:
        key = row["seed_record_key"]
        seed = next(r for r in example["records"] if r["seed_record_key"] == key)
        require(row["record_id"] == "local:brief:waterloo:" + key.lower(), "Record identity drift")
        require(row["research_id"] == seed["research_id"] and row["seed_record_sha256"] == seed["seed_record_sha256"], "Seed identity or hash mismatch")
        require(row["remaining_holds"] == seed["holds"], "Seed holds changed")
        require(row["held_source_dependencies"] == [s.rsplit(":", 1)[1].upper() for s in seed["reference_only_sources"]], "Held source dependencies changed")
        require(row["evidence_state"] == "source_backed_partial" and row["attribution_basis"] == "report_attributed", "Partial evidence promoted")
        require(row["requester_label_as_reported"] == "City of Sydney Council" and row["canonical_requester_id"] is None, "Actor identity promoted")
        require(row["submission_date"] is None and row["actual_provision_anchor"] is None, "Unverified date or provision populated")
        for field in ("original_submission_verified", "adopted_provision_verified", "implementation_verified", "causation_established"):
            require(row[field] is False, "Unverified fact asserted: " + field)
        anchor = row["anchor"]
        require(anchor["pdf_page"] == seed["anchors"][0]["pdf_page"] and anchor["printed_page"] == {"T05": "23", "T08": "24"}[key], "Anchor location changed")
        require(anchor["cells"] == ["Recommendation", "PPA Response", "LPMA Response"], "Response roles conflated")
        require(row["reported_disposition"] == {"T05": "no_change_proposed", "T08": "supported_with_reported_design_guide_change"}[key], "Disposition changed")
        if key == "T08":
            require(row["technical_analysis_independently_verified"] is False, "Technical analysis promoted")
            wording = row["source_wording_distinction"]
            expected = {"request_area_percent": 50, "ppa_first_row_area_percent_explicit": None, "lpma_reported_analysis_area_percent": 50, "adopted_guide_area_percent_verified": None, "omission_proves_weaker_rule": False}
            for field, value in expected.items():
                require(wording[field] == value, "Sunlight wording distinction changed: " + field)


def check_authority(document):
    require(document["parent_packet_sha256"] == PARENT_HASH and document["parent_packet"] == "../rights-source-trial.2026-10-04/packet-lock.json", "Work authority parent mismatch")
    require(document["boundaries"] == {"canonical_writes": 0, "staging_writes": 0, "full_extraction": False, "ontology_changes": False, "source_hold_exceptions": False, "external_messages": False, "mcp_deployment": False, "application_release": False, "independent_human_signoff": False}, "Work authority expanded")


def check_drafts(text, inventory):
    require("Unsent drafts" in text and "No message, mail draft or form submission has been created in an external service." in text, "Draft sending state changed")
    for key in ("W75", "X01"):
        url = next(r["url"] for r in inventory["records"] if r["id"] == key)
        require(url in text, "Missing exact inventory URL: " + key)
    require("Neither draft changes the existing rights holds." in text, "Draft rights holds not preserved")


def check_discovery(document, example, inventory):
    require(document["status"] == "draft_noncanonical_metadata_and_discovery_only" and document["outcome"] == "original_instruments_not_located_in_bounded_search", "Discovery promoted to authority evidence")
    require(document["controls"] == {"canonical_writes": 0, "inventory_mutations": 0, "source_snapshots_created": 0, "permanent_source_pdf_copies_created": 0, "contacts_made": 0, "direct_city_of_sydney_requests": 0, "access_bypass_attempts": 0, "import_ready": False, "authority_chain_verified": False, "scope_additions_approved": False}, "Discovery boundary expanded")
    sources = document["verified_sources"]
    require(len(sources) == 3, "Discovery source population changed")
    for source, key in zip(sources[:2], ("X14", "X12")):
        require(source["existing_inventory_ids"] == [key], "Existing discovery identity changed")
        require(source["url"] == next(r["url"] for r in inventory["records"] if r["id"] == key), "Existing discovery URL changed")
        require(source["scope_status"] == "existing_approved_context_reference; discovery_read_not_new_archived_baseline", "Existing source promoted")
    candidate = sources[2]
    require(candidate["existing_inventory_ids"] == [] and candidate["scope_status"] == "new_alternate_endpoint_candidate_only_not_added_to_inventory", "New endpoint silently added to scope")
    require(candidate["url"] not in {r["url"] for r in inventory["records"]}, "Candidate already in inventory")
    reference = next(s for s in example["source_refs"] if s["inventory_key"] == "W12")
    require(candidate["access"]["sha256_inspection_only"] == reference["content_sha256"], "Alternate endpoint is not retained W12")
    require(candidate["access"]["pages"] == reference["page_count"], "Alternate endpoint page count drift")


def check_lock(path):
    require(not path.is_symlink(), "Symlink successor lock")
    lock = read(path)
    require(lock["parent_packet_sha256"] == PARENT_HASH, "Successor lock parent drift")
    require(lock["canonical_writes"] == 0 and lock["independent_human_signoff"] is False, "Successor lock authority expanded")
    entries = lock["files"]
    paths = [entry["path"] for entry in entries]
    require(len(paths) == len(set(paths)), "Duplicate successor lock entry")
    required = {"request-response-evidence.json", "work-authority.json", "Permission_enquiries.DRAFT.md", "delegation-discovery.json", "Waterloo_request_response_brief.md", "tools/validate_brief.py", "tools/test_brief.py", "README.md", "review-results.json", "validation-results.json", "../STATUS.response-brief.2026-10-04.md"}
    require(required == set(paths), "Successor lock file population changed")
    for entry in entries:
        target = RUN / entry["path"]
        require(target.is_file() and not target.is_symlink(), "Nonregular successor file")
        require(sha(target.read_bytes()) == entry["sha256"], "Successor file drift: " + entry["path"])


def validate():
    require(sha((PARENT / "packet-lock.json").read_bytes()) == PARENT_HASH, "Parent lock changed")
    parent_lock = read(PARENT / "packet-lock.json")
    require(len(parent_lock["files"]) == 10, "Wrong parent file population")
    for item in parent_lock["files"]:
        require(sha((PARENT / item["path"]).read_bytes()) == item["sha256"], "Parent file changed: " + item["path"])
    # Only execute prior validation code after verifying its entire sealed packet.
    spec = importlib.util.spec_from_file_location("sealed_rights_checkpoint", PARENT / "tools/validate_checkpoint.py")
    parent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parent)
    previous, old = parent.validate()
    require(previous["status"] == "passed" and previous["prior_locked_files_verified"] == 58, "Previous checkpoint validation failed")
    require(previous["unchanged_unique_originals"] == 6 and previous["unchanged_retained_references"] == 7, "Retained original population changed")
    example = read(ROOT / "research-contract.2026-10-04/examples/research-packet.example.json")
    inventory = read(ROOT / "scope-review.2026-10-03/source-inventory.proposed.json")
    check_evidence(read(RUN / "request-response-evidence.json"), example)
    check_authority(read(RUN / "work-authority.json"))
    check_drafts((RUN / "Permission_enquiries.DRAFT.md").read_text(), inventory)
    check_discovery(read(RUN / "delegation-discovery.json"), example, inventory)
    if (RUN / "packet-lock.json").exists() or (RUN / "packet-lock.json").is_symlink():
        check_lock(RUN / "packet-lock.json")
    return {"status": "passed", "network_requests": 0, "prior_locked_files_verified": previous["prior_locked_files_verified"] + len(parent_lock["files"]), "unchanged_retained_references": 7, "unchanged_unique_originals": 6, "brief_request_records": 2, "unsent_permission_drafts": 2, "new_endpoint_candidates": 1, "new_snapshots": 0, "inventory_mutations": 0, "external_contacts": 0, "canonical_writes": 0, "independent_human_signoff": False, "H1_H6_closed": [], "validation_is_not_rights_or_factual_clearance": True}, old


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    if args.write_receipt and ((RUN / "packet-lock.json").exists() or (RUN / "packet-lock.json").is_symlink()):
        raise ValueError("Sealed run cannot write receipts")
    result, old = validate()
    if args.write_receipt:
        old.write_new(RUN / "validation-results.json", old.encoded(result))
    print(json.dumps(result, indent=2))
