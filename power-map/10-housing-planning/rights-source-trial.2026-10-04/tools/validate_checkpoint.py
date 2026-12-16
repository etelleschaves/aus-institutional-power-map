"""Offline successor check; no network, database or receipt overwrites."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

RUN = Path(__file__).resolve().parents[1]
ROOT = RUN.parent
PARENT = ROOT / "contract-activation.2026-10-04"
PARENT_HASH = "b78a7ed233a3539e899554b13cdd9bf3720bda4ae1c0a77e2aa1022783e095ab"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_supplement(document, seed, inventory):
    require(document["parent_packet_sha256"] == PARENT_HASH, "Wrong parent")
    require(document["controls"] == {"canonical_writes": 0, "import_ready": False, "full_extraction_authorized": False, "ontology_changes": False, "independent_human_signoff": False, "new_source_snapshots": 0}, "Expanded authority")
    require(len(document["deltas"]) == 1, "Unexpected delta population")
    delta = document["deltas"][0]
    require(delta["research_id"] == seed["research_id"] and delta["seed_record_key"] == "T02" and delta["seed_record_sha256"] == seed["seed_record_sha256"], "Seed mismatch")
    require(delta["kind"] == "authority_instrument_gap" and delta["evidence_state"] == "source_backed_partial", "Improper promotion")
    require(delta["grant_instrument_verified"] is False and set(delta["remaining_holds"]) == {"H1", "original_appointment_instrument", "original_delegation_instrument", "identity_review"}, "Authority or identity gap silently closed")
    listed = delta["listed_attachment"]
    require(listed["letter"] == "H" and listed["title"] == "Planning Proposal Authority Delegation" and listed["source_is_listed_instrument"] is False, "Listed attachment misrepresented")
    for key in ("instrument_url", "instrument_id", "instrument_date", "operative_scope"):
        require(listed[key] is None, "Unverified instrument field populated")
    anchor = delta["anchor"]
    reference = next(a for a in seed["anchors"] if a["source_ref"] == "local:source:w12")
    for key in ("source_ref", "content_sha256", "snapshot_reference"):
        require(anchor[key] == reference[key], "Anchor drift")
    require(anchor["pdf_page"] == 56 and anchor["printed_page"] == "53", "Wrong attachment-index page")
    count = sum(any(word in r["title"].casefold() for word in ("delegat", "appoint")) for r in inventory["records"])
    require(count == 0 and delta["inventory_reconciliation"]["approved_inventory_titles_explicitly_containing_appointment_or_delegation"] == count, "Inventory title reconciliation failed")
    require(delta["inventory_reconciliation"]["all_unretained_document_contents_searched"] is False, "Unperformed content search claimed")
    require(delta["inventory_reconciliation"]["retained_grant_instrument_identified"] is False, "Unseen retained grant claimed")


def validate():
    require(sha((PARENT / "packet-lock.json").read_bytes()) == PARENT_HASH, "Parent lock changed")
    parent_lock = read(PARENT / "packet-lock.json")
    for item in parent_lock["files"]:
        require(sha((PARENT / item["path"]).read_bytes()) == item["sha256"], "Parent file changed")
    spec = importlib.util.spec_from_file_location("sealed_activation_capture", PARENT / "tools/capture_baselines.py")
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    entries, old, parser = base.approved_inputs()
    verified = len(parent_lock["files"]) + sum(base.verify_lock(ROOT / folder, expected) for folder, expected in base.LOCKS.items())
    example = read(ROOT / "research-contract.2026-10-04/examples/research-packet.example.json")
    seed = next(r for r in example["records"] if r["seed_record_key"] == "T02")
    supplement = read(RUN / "model-supplement.json")
    check_supplement(supplement, seed, read(ROOT / "scope-review.2026-10-03/source-inventory.proposed.json"))
    require(supplement["prior_T10_supplement_sha256"] == sha((PARENT / "model-supplement.json").read_bytes()), "Prior T10 changed")
    overlay = read(PARENT / "source-dispositions.json")
    expected_hashes = {r["current_sha256"] for r in overlay["records"] if r["current_status"] == "archived_restricted"}
    originals = list((old.PRIVATE / "raw").rglob("*"))
    originals = [p for p in originals if p.is_file()]
    require(len(originals) == len(expected_hashes) == 6, "Unexpected original population")
    require({sha(p.read_bytes()) for p in originals} == expected_hashes, "Original drift")
    for path in originals:
        require(not path.is_symlink() and stat.S_IMODE(path.stat().st_mode) == 0o600, "Unsafe original mode")
        for directory in (path.parent, *path.parent.parents):
            if directory == old.PRIVATE.parent:
                break
            require(not directory.is_symlink() and stat.S_IMODE(directory.stat().st_mode) == 0o700, "Unsafe evidence directory")
    rights = read(RUN / "rights-review.json")
    require(len(rights["records"]) == 2 and {r["inventory_id"] for r in rights["records"]} == {"W75", "X01"}, "Unexpected rights population")
    for record in rights["records"]:
        require(record["disposition"] == "pending_rights_review" and record["source_bytes_retained"] is False, "Unapproved source retention")
    require(rights["new_snapshots"] == rights["canonical_writes"] == rights["external_contacts"] == 0 and rights["H1_H6_closed"] == [], "Rights boundary changed")
    authority = read(RUN / "work-authority.json")
    require(authority["parent_packet_sha256"] == PARENT_HASH, "Work authority mismatch")
    lock = RUN / "packet-lock.json"
    if lock.exists():
        for item in read(lock)["files"]:
            require(sha((RUN / item["path"]).read_bytes()) == item["sha256"], "Successor file drift")
    return {"status": "passed", "network_requests": 0, "prior_locked_files_verified": verified, "selected_source_references": len(entries), "unchanged_retained_references": 7, "unchanged_unique_originals": 6, "new_snapshots": 0, "new_authority_gap_observations": 1, "substantive_new_provision_assertions": 0, "source_dispositions": overlay["counts"], "H1_H6_closed": [], "canonical_writes": 0, "validation_is_not_rights_or_factual_clearance": True}, old


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    if args.write_receipt and ((RUN / "packet-lock.json").exists() or (RUN / "packet-lock.json").is_symlink()):
        raise ValueError("Sealed run cannot write receipts")
    result, old = validate()
    if args.write_receipt:
        old.write_new(RUN / "validation-results.json", old.encoded(result))
    print(json.dumps(result, indent=2))
