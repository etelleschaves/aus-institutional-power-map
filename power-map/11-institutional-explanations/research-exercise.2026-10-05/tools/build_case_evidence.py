"""Deterministic, offline projection of the frozen 2021 case; no canonical writes."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parents[1]
REFRESH = "power-map/06-phase3/local-refresh.2026-10-01/"
SNAPSHOT = REFRESH + "canonical-snapshot.json"
OUTCOMES = REFRESH + "historical-product-outcomes.json"
LOCK = REFRESH + "local-refresh-lock.json"
SNAPSHOT_SHA = "764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483"
LOCK_SHA = "aacf46057ee42186956f6a0f928df47d5923729b46c000f4b408a6d8cce45686"
REFORM = "ent-dad0fdc1ef2857a283d2f39b671e6b75"
LATER_REFORM = "ent-20a594711c355c6fa0f906f7dc8d25d0"
CORE_ENTITIES = {REFORM, "ent-2fce6be6cb3557e0b5e94ebe91d9c61c", "ent-2e153f69643e5b7fb74d3003ae151f5b"}
AGGREGATE = "evt-apra-first-performance-test-results-2021-08-31"
MILESTONES = {
    AGGREGATE,
    "evt-yfys-royal-assent-2021-06-22",
    "evt-performance-test-mysuper-application-2021-07-01",
    "evt-yfys-underperformance-regulations-made-2021-08-05",
    "evt-yfys-underperformance-regulations-commenced-2021-08-06",
    "evt-performance-test-methodology-commenced-2021-08-06",
    "evt-performance-test-consequence-rules-commenced-2021-08-06",
}
RELATIONSHIPS = {"rel-0be96e3edebf571ba8ef0b25c68aa414", "rel-e5403d46b18b59f6a36226c629fd5b1e", "rel-e70548025ef556c981db13f764928a9a"}
EXPECTED_STATS = {"total": 80, "pass": 67, "fail": 13, "passDueToShortHistory": 4,
                  "presentInCurrentSnapshot": 41, "notPresentInCurrentSnapshot": 39,
                  "highConfidenceMappings": 74, "mediumConfidenceMappings": 6,
                  "exactNameMappings": 74, "reviewedLabelVariants": 6, "evidenceAnchors": 207}
SEALS = ("packet-lock.json", "case-lock.json", "research-exercise-lock.json", "seal.json", "SEALED")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def safe_path(base, relative):
    """Reject traversal and symlink components, including the base itself."""
    relative = Path(relative)
    require(not relative.is_absolute() and relative.parts and ".." not in relative.parts,
            "Unsafe relative path: " + str(relative))
    target = base / relative
    require(not any(p.is_symlink() for p in (target, *target.parents)), "Symlink path: " + str(target))
    require(target.resolve().is_relative_to(base.resolve()), "Path escapes allowed base")
    return target


def read_checked(path, expected, label):
    payload = path.read_bytes()
    require(sha256(payload).hexdigest() == expected, label + " hash drift")
    return payload


def load_inputs(root=ROOT):
    lock = json.loads(read_checked(safe_path(root, LOCK), LOCK_SHA, "Refresh lock"))
    locked = {item["path"]: item["sha256"] for item in lock["files"]}
    require(lock["snapshot_sha256"] == SNAPSHOT_SHA and locked[SNAPSHOT] == SNAPSHOT_SHA,
            "Frozen snapshot seed drift")
    snapshot = json.loads(read_checked(safe_path(root, SNAPSHOT), SNAPSHOT_SHA, "Canonical snapshot"))
    outcomes = json.loads(read_checked(safe_path(root, OUTCOMES), locked[OUTCOMES], "Outcome readmodel"))
    return snapshot, outcomes, {SNAPSHOT: SNAPSHOT_SHA, OUTCOMES: locked[OUTCOMES], LOCK: LOCK_SHA}


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), "Duplicate " + key)
    return result


def validate_structure(snapshot, model):
    """Semantic checks supplement, and never replace, the immutable byte hashes."""
    require(snapshot["snapshot_date"] == model["snapshotDate"] == "2026-10-01", "Snapshot date drift")
    require(model["snapshotSha256"] == SNAPSHOT_SHA, "Readmodel seed drift")
    t = snapshot["tables"]
    events = indexed(t["events"], "event_id")
    require(MILESTONES <= events.keys(), "Missing milestone")
    entities = indexed(t["entities"], "entity_id")
    require(CORE_ENTITIES <= entities.keys(), "Missing core entity")
    relationships = [r for r in t["relationships"] if r["reform_id"] == REFORM]
    require({r["relationship_id"] for r in relationships} == RELATIONSHIPS, "Relationship scope drift")
    require(Counter(r["predicate"] for r in relationships) == Counter({"ADMINISTERS": 1, "ESTABLISHES": 1, "IMPLEMENTS": 1}),
            "Relationship predicate drift; no causal promotion allowed")
    current = [c for c in t["claims"] if c["reform_id"] == REFORM]
    later = [c for c in t["claims"] if c["reform_id"] == LATER_REFORM]
    require(not current and len(later) == len(t["claims"]) == 51, "Claim period/scope drift")
    require(all(c["valid_from"] is None or c["valid_from"].startswith("2026-") for c in later),
            "Claim period/date drift")
    rows = model["outcomes"]
    require(len(rows) == 80 and len({r["productUniqueIdentifier"] for r in rows}) == 80, "Product count drift")
    product_ids = {r["eventId"] for r in rows}
    require(len(product_ids) == 80 and AGGREGATE not in product_ids, "Aggregate event is not an 81st product")
    require(model["stats"] == EXPECTED_STATS, "Outcome stats drift")
    require(Counter(r["result"] for r in rows) == Counter({"pass": 67, "fail": 13}), "Result count drift")
    require(sum(r["passDueToShortHistory"] for r in rows) == 4, "Short-history count drift")
    require(Counter(r["currentPresence"] for r in rows) == Counter({"present_in_current_snapshot": 41, "not_present_in_current_snapshot": 39}), "Presence count drift")
    require(Counter(r["identity"]["confidence"] for r in rows) == Counter({"high": 74, "medium": 6}), "Identity confidence drift")
    require(Counter(r["identity"]["matchMethod"] for r in rows) == Counter({"exact_fund_and_product_name": 74, "unique_product_type_within_exact_fund": 6}), "Identity method drift")
    reform_events = {r["event_id"] for r in t["event_reforms"] if r["reform_id"] == REFORM}
    require(reform_events == MILESTONES | product_ids, "2021 event scope drift")
    for row in rows:
        event = events[row["eventId"]]
        require(event["event_date"] == row["eventDate"] == "2021-08-31" and event["event_type"] == "test_result", "Product event/date drift")
        attrs = event["attributes"]
        require(attrs["aggregate_event_id"] == AGGREGATE and attrs["result"] == row["result"] and
                attrs["product_unique_identifier"] == row["productUniqueIdentifier"] and
                attrs["published_result_indicator"] == row["publishedResultIndicator"] and
                attrs["pass_due_to_short_history"] == row["passDueToShortHistory"], "Product binding drift")
        participants = [p for p in t["event_participants"] if p["event_id"] == row["eventId"]]
        require(participants == [{"entity_id": row["productId"], "event_id": row["eventId"], "role": "tested_product"}], "Product participant drift")
    require(model["controls"]["continuity"].startswith("Current presence is a snapshot comparison only."), "Lifecycle boundary drift")
    require(model["controls"]["non_inference"].endswith("coordination, causation, or influence."), "Causal boundary drift")
    return product_ids


def verify_sources(sources, root=ROOT):
    results = []
    for source in sources:
        location = source["archived_location"]
        require(Path(location).parts[0] == "raw", "Archived source must be under raw/")
        path = safe_path(root / "power-map/system/data", location)
        expected = source["content_hash"]
        require(expected.startswith("sha256:"), "Unsupported source hash")
        read_checked(path, expected[7:], "Archived source " + source["evidence_source_id"])
        results.append({"evidence_source_id": source["evidence_source_id"], "archived_location": location,
                        "sha256": expected[7:], "verification": "byte_hash_only_no_spreadsheet_or_pdf_parsing"})
    return results


def project(snapshot, model, input_hashes, root=ROOT):
    product_ids = validate_structure(snapshot, model)
    t = snapshot["tables"]
    record_ids = CORE_ENTITIES | MILESTONES | RELATIONSHIPS | product_ids
    evidence = [r for r in t["record_evidence"] if r["record_id"] in record_ids]
    require(record_ids <= {r["record_id"] for r in evidence}, "Selected record lacks evidence")
    anchor_ids = {r["anchor_id"] for r in evidence} | {e["anchorId"] for r in model["outcomes"] for e in r["evidence"]}
    anchors = [a for a in t["evidence_anchors"] if a["anchor_id"] in anchor_ids]
    require({a["anchor_id"] for a in anchors} == anchor_ids, "Missing original anchor")
    anchor_index = indexed(anchors, "anchor_id")
    for binding in evidence:
        require(anchor_index[binding["anchor_id"]]["evidence_source_id"] == binding["evidence_source_id"], "Record anchor/source mismatch")
    source_ids = {a["evidence_source_id"] for a in anchors}
    sources = [s for s in t["evidence_sources"] if s["evidence_source_id"] in source_ids]
    require({s["evidence_source_id"] for s in sources} == source_ids, "Missing original source")
    source_index = indexed(sources, "evidence_source_id")
    for row in model["outcomes"]:
        for entry in row["evidence"]:
            source = source_index[entry["evidenceSourceId"]]
            anchor = anchor_index[entry["anchorId"]]
            require(anchor["evidence_source_id"] == source["evidence_source_id"] and
                    anchor["locator"] == entry["locator"] and source["content_hash"] == entry["contentHash"] and
                    source["archived_location"] == entry["archivedLocation"], "Readmodel evidence binding drift")
    event_ids = MILESTONES | product_ids
    return {
        "projection_version": "0.1.0", "status": "local_research_evidence_projection_not_canonical_ingestion",
        "snapshot_date": snapshot["snapshot_date"], "input_sha256": input_hashes,
        "scope": {"reform_id": REFORM, "milestone_events": 7, "relationships": 3, "core_entities": 3,
                  "product_results": 80, "aggregate_result_event_id": AGGREGATE,
                  "aggregate_event_is_additional_product": False},
        "interpretation": {"causal_conclusions": [], "lifecycle_conclusions": [],
                           "record_fields_copied_without_reclassification": True,
                           "readmodel_controls": model["controls"],
                           "source_review_status_is_preserved_not_promoted": True},
        "position_coverage": {"2021_reform_id": REFORM, "2021_position_claims": 0,
                              "2026_reform_id": LATER_REFORM, "2026_position_claims": 51,
                              "2026_claim_ids": sorted(c["claim_id"] for c in t["claims"]),
                              "note": "The 51 claims concern the separate 2026 process, not 2021 positions; null original claim dates remain unknown."},
        "canonical_records": {
            "entities": [r for r in t["entities"] if r["entity_id"] in CORE_ENTITIES],
            "milestone_events": [r for r in t["events"] if r["event_id"] in MILESTONES],
            "relationships": [r for r in t["relationships"] if r["relationship_id"] in RELATIONSHIPS],
            "product_result_events": [r for r in t["events"] if r["event_id"] in product_ids],
            "event_participants": [r for r in t["event_participants"] if r["event_id"] in event_ids],
            "event_reforms": [r for r in t["event_reforms"] if r["event_id"] in event_ids],
            "relationship_events": [r for r in t["relationship_events"] if r["relationship_id"] in RELATIONSHIPS],
            "record_evidence": evidence, "evidence_anchors": anchors, "evidence_sources": sources},
        "historical_product_outcomes": model,
        "archived_source_byte_checks": verify_sources(sources, root),
    }


def build(root=ROOT):
    snapshot, model, hashes = load_inputs(root)
    return project(snapshot, model, hashes, root)


def write_once(packet, payload):
    require(not any((packet / marker).exists() or (packet / marker).is_symlink() for marker in SEALS), "Packet is sealed; --write refused")
    output = safe_path(packet, "evidence-bindings.json")
    if output.exists():
        require(output.read_bytes() == payload, "Existing evidence-bindings.json differs; no overwrite")
        return "existing_byte_identical"
    # Exclusive creation prevents replacement if another writer races this check.
    with output.open("xb") as handle:
        handle.write(payload)
    return "created"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    projection = build()
    payload = encoded(projection)
    status = "validated_no_output_written"
    if args.write:
        status = write_once(PACKET, payload)
    elif args.check:
        require(safe_path(PACKET, "evidence-bindings.json").read_bytes() == payload, "Existing projection differs")
        status = "verified_byte_identical"
    print(json.dumps({"status": status, "scope": projection["scope"], "product_stats": projection["historical_product_outcomes"]["stats"],
                      "source_bytes_verified": len(projection["archived_source_byte_checks"]), "output_sha256": sha256(payload).hexdigest()}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        print("Evidence projection refused: " + str(exc), file=sys.stderr)
        sys.exit(1)
