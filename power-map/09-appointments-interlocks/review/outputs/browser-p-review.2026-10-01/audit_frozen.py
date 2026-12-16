"""Read-only frozen evidence audit and proposed-specification example calculation.

This is review tooling, not an overlap application or canonical write path.
Outputs are write-once; pass a new --output directory for later review runs.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from power_map.appointments_browser import load_inputs, build_model, APP, ROOT, encode


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data-run")
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("Use a new output directory; prior review artifacts are preserved")
    values, hashes, locks = load_inputs()
    model = build_model(values, hashes)
    assert (APP / "data/appointments.v0.1.0.json").read_bytes() == encode(model)
    snapshot = values["snapshot"]["tables"]
    sources = {row["evidence_source_id"]: row for row in snapshot["evidence_sources"]}
    anchors = {row["anchor_id"]: row for row in snapshot["evidence_anchors"]}
    source_audit = []
    for source_id in sorted({row["source_id"] for row in model["evidence"]}):
        source = sources[source_id]
        record = {"source_id": source_id, "title": source["title"], "snapshot_status": source["snapshot_status"],
                  "source_review_status": source["review_status"], "content_hash": source["content_hash"]}
        if source["snapshot_status"] == "archived":
            archive = (ROOT / source["archived_location"]).resolve()
            assert archive.is_relative_to(ROOT.resolve()) and archive.is_file()
            assert "sha256:" + digest(archive) == source["content_hash"]
            record.update(archive_hash_check="pass", archived_location=source["archived_location"])
        else:
            assert source["snapshot_status"] == "reference_only" and source["content_hash"] is None
            record.update(archive_hash_check="not_available_reference_only", archived_location=None)
        source_audit.append(record)
    for item in model["evidence"]:
        source, anchor = sources[item["source_id"]], anchors[item["anchor_id"]]
        assert anchor["evidence_source_id"] == item["source_id"]
        for key in ("title", "publisher", "retrieved_at", "published_at", "snapshot_status", "content_hash"):
            assert item[key] == source[key]
        assert item["source_review_status"] == source["review_status"]
        assert item["locator"] == anchor["locator"] and item["paraphrase"] == anchor["paraphrase"]
    generated = json.loads((ROOT / "power-map/06-phase3/local-refresh.2026-10-01/refresh-verification.final.json").read_bytes())["generated_file_hashes"]
    for filename, expected in generated.items():
        assert digest(ROOT / "power-map/07-obsidian/generated" / filename) == expected
    research_sha = digest(ROOT / "power-map/07-obsidian/research-notes/README.md")
    assert research_sha == "e33009656499cff834839aa251183fd4798e29121ee4dceda9bb347e4940bc1d"
    # A specification fixture calculation only: same reviewed person, distinct
    # body IDs, max(starts) <= min(ends). No new canonical relationship is made.
    witnesses, same_body = [], []
    body_names = {body["entity_id"]: body["name"] for body in model["bodies"]}
    for left, right in combinations(model["reviewed_rows"], 2):
        if left["canonical"]["person_id"] != right["canonical"]["person_id"]:
            continue
        if left["body_id"] == right["body_id"]:
            same_body.append({"person_id": left["canonical"]["person_id"], "name": left["name"],
                "row_ids": sorted([left["row_id"], right["row_id"]]), "body_id": left["body_id"], "reason": "same_body_not_cross_body"})
            continue
        start, end = max(left["interval"]["from"], right["interval"]["from"]), min(left["interval"]["to"], right["interval"]["to"])
        if start > end:
            continue
        sides = sorted([left, right], key=lambda row: row["body_id"])
        witnesses.append({"person_id": left["canonical"]["person_id"], "name": left["name"],
            "body_ids": [row["body_id"] for row in sides], "body_names": [body_names[row["body_id"]] for row in sides],
            "row_ids": [row["row_id"] for row in sides], "event_ids": [row["canonical"]["event_id"] for row in sides],
            "membership_ids": [row["canonical"]["relationship_id"] for row in sides], "roles": [row["role"] for row in sides],
            "proposed_full_overlap": {"from": start, "to": end}, "basis": "reviewed_declared_terms_not_proven_tenure"})
    witnesses.sort(key=lambda row: row["name"])
    assert len(witnesses) == 2 and len(same_body) == 1
    assert [row["name"] for row in witnesses] == ["Gina Cass-Gottlieb", "John Lonsdale"]
    assert [row["proposed_full_overlap"] for row in witnesses] == [
        {"from": "2023-08-01", "to": "2027-03-20"}, {"from": "2022-11-01", "to": "2027-10-30"}]
    assert same_body[0]["name"] == "Andrea Laing"
    examples = {"status": "proposed_specification_examples_not_application_results", "implementation_approved": False,
        "snapshot_sha256": hashes["snapshot"], "input_model_sha256": digest(APP / "data/appointments.v0.1.0.json"),
        "witnesses": witnesses, "same_body_exclusions": same_body,
        "held_row_ids_excluded": [row["row_id"] for row in model["held_rows"]],
        "on_2026_10_01_expected": {"distinct_people": 2, "distinct_body_pairs": 2, "person_body_pair_results": 2,
            "witness_row_pairs": 2, "distinct_bodies_in_results": 3},
        "interpretation": "Examples of the proposed rule applied to a frozen bounded cohort; not proof of actual concurrent service, coordination or influence."}
    audit = {"version": "0.1.0", "status": "pass", "completed_at": datetime.now(timezone.utc).isoformat(),
        "reviewer_codename": "P", "actual_actor": "assistant", "independent_human_signoff": False,
        "source_content_substantively_rereviewed": False, "live_source_availability_rechecked": False,
        "input_hashes": hashes, "frozen_files_checked": len(locks), "counts": model["counts"],
        "unique_evidence_anchors": len(model["evidence"]), "source_status_counts": dict(Counter(row["snapshot_status"] for row in source_audit)),
        "sources": source_audit, "generated_notes_and_manifest_unchanged": len(generated),
        "protected_research_note_sha256": research_sha, "canonical_database_connected": False,
        "canonical_writes": 0, "application_changed": False, "deployment_performed": False}
    args.output.mkdir(parents=True)
    for filename, value in [("data-acceptance.json", audit), ("overlap-examples.proposed.json", examples)]:
        with (args.output / filename).open("xb") as handle:
            handle.write(encode(value))
    print(json.dumps({"status": "pass", "sources": audit["source_status_counts"], "anchors": audit["unique_evidence_anchors"],
        "generated_files_unchanged": len(generated), "proposed_cross_body_examples": len(witnesses)}))


if __name__ == "__main__":
    main()
