"""Bounded local projection refresh; canonical connection is read-only.

Uses existing contracts without changing canonical application implementation.
Writes versioned artifacts here, then refreshes only 07-obsidian/generated.
"""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import tempfile

from jsonschema import Draft202012Validator, FormatChecker
from power_map.appointments_apply import digest, verify_receipt
from power_map.appointments_ingest import TABLES, normalized, table_state
from power_map.appointments_pilot import encoded, verify_selection_lock, write_once
from power_map.db import connect
from power_map.export import canonical_snapshot, ingest_audit
from power_map.obsidian_export import ObsidianSnapshot, _files, build_obsidian_export
from power_map.read_models import (
    build_reform_position_explorer_model,
    build_historical_product_outcomes_model,
    build_procurement_landscape_model,
)

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PM = ROOT / "power-map"
VAULT = PM / "07-obsidian"
DOMAIN = PM / "09-appointments-interlocks"
CONTRACTS = PM / "06-phase3/contracts"
DATE = "2026-10-01"


def read(path):
    return json.loads(path.read_text())


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hashes(path):
    return {str(p.relative_to(path)): file_hash(p) for p in sorted(path.rglob("*")) if p.is_file()}


def data_without_metadata(model):
    return {k: v for k, v in model.items() if k not in {"snapshotDate", "snapshotSha256", "generatedAt"}}


def auxiliary_state(connection):
    return {t: digest([normalized(r) for r in connection.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall()])
            for t in ("schema_migrations", "canonical_manifest_receipts", "export_runs")}


def main():
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    old_snapshot = PM / "05-phase2/reform/canonical-export.2026-09-26/canonical-snapshot.json"
    old_manifest = read(VAULT / "generated/.manifest.json")
    assert old_manifest["snapshot_sha256"] == file_hash(old_snapshot), "Unexpected prior projection"
    old_files = _files(ObsidianSnapshot(read(old_snapshot), file_hash(old_snapshot)))
    for name, content in old_files.items():
        assert (VAULT / "generated" / name).read_text() == content.rstrip() + "\n", "Researcher edit or projection drift: " + name
    existing_files = tree_hashes(VAULT / "generated")
    assert set(existing_files) == set(old_files) | {".manifest.json"}, "Unmanaged generated files require reconciliation"
    protected_before = tree_hashes(VAULT / "research-notes")
    applied = DOMAIN / "review/outputs/appointments-applied.2026-10-01"
    verify_selection_lock(applied / "appointments-applied-lock.json", ROOT)
    manifest = read(DOMAIN / "review/outputs/appointments-approval.2026-10-01/appointments-application-manifest.approved.json")
    bundle = read(DOMAIN / "review/outputs/appointments-ingest.2026-10-01/appointments-staging-bundle.json")
    connection = connect("postgresql:///maw_aus_power_map")
    try:
        connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        receipt = verify_receipt(connection, bundle, manifest)
        before = table_state(connection, TABLES)
        auxiliary_before = auxiliary_state(connection)
        snapshot = canonical_snapshot(connection, snapshot_date=DATE)
        snapshot_bytes = encoded(snapshot)
        snapshot_hash = hashlib.sha256(snapshot_bytes).hexdigest()
        audit = ingest_audit(connection, generated_at=generated_at)
        specs = [
            ("reform-position-explorer", "0.2.0", "2026-09-17", lambda: build_reform_position_explorer_model(connection, "ent-20a594711c355c6fa0f906f7dc8d25d0", snapshot_date=DATE, snapshot_sha256=snapshot_hash)),
            ("historical-product-outcomes", "0.1.0", "2026-09-20", lambda: build_historical_product_outcomes_model(connection, snapshot_date=DATE, snapshot_sha256=snapshot_hash)),
            ("procurement-landscape", "0.1.0", "2026-09-26", lambda: build_procurement_landscape_model(connection, snapshot_date=DATE, snapshot_sha256=snapshot_hash, generated_at=generated_at)),
        ]
        models = {}
        for name, version, previous_date, build in specs:
            model = build()
            schema = read(CONTRACTS / f"{name}.v{version}.schema.json")
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(model)
            old = read(CONTRACTS / f"examples/{name}.{previous_date}.json")
            assert data_without_metadata(model) == data_without_metadata(old), "Unexpected domain-content change: " + name
            models[name] = model
        assert table_state(connection, TABLES) == before
        assert auxiliary_state(connection) == auxiliary_before
        assert verify_receipt(connection, bundle, manifest) == receipt
    finally:
        connection.rollback()
        connection.close()

    tables = snapshot["tables"]
    lookup = {kind: {r[field]: r for r in tables[table]} for kind, table, field in (
        ("entity", "entities", "entity_id"), ("event", "events", "event_id"), ("relationship", "relationships", "relationship_id"))}
    held_rows = {e["row_id"] for e in manifest["draft"]["excluded"]}
    held_people = {r["payload"]["candidate"]["entity_id"] for r in bundle["records"] if r["payload"]["hold"] and r["proposed_record_type"] == "entity"}
    assert held_people.isdisjoint(lookup["entity"])
    for row in tables["events"]:
        assert (row.get("attributes") or {}).get("evidence_anchor", {}).get("row_id") not in held_rows
    for row in tables["relationships"]:
        assert (row.get("qualifiers") or {}).get("evidence_anchor", {}).get("row_id") not in held_rows
    held_queue_ids = {e["queue_item_id"] for e in manifest["draft"]["excluded"]}
    assert held_queue_ids <= {r["queue_item_id"] for r in audit["open_review_items"]}
    source_by_id = {s["evidence_source_id"]: s for s in tables["evidence_sources"]}
    source_anchors = {a["anchor_id"] for a in tables["evidence_anchors"]}

    with tempfile.TemporaryDirectory(prefix="maw-local-refresh-") as temporary:
        temp = Path(temporary)
        write_once(temp / "canonical-snapshot.json", snapshot_bytes)
        candidate = temp / "obsidian"
        result = build_obsidian_export(temp / "canonical-snapshot.json", candidate)
        first_hashes = tree_hashes(candidate / "generated")
        assert build_obsidian_export(temp / "canonical-snapshot.json", candidate) == result
        assert tree_hashes(candidate / "generated") == first_hashes, "Nondeterministic note generation"
        names = {Path(name).stem for name in first_hashes if name.endswith(".md")}
        assert len(names) == result["generated_markdown_files"], "Duplicate note names"
        for name in first_hashes:
            if not name.endswith(".md"):
                continue
            text = (candidate / "generated" / name).read_text()
            assert snapshot_hash in text
            for target in re.findall(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", text):
                target = target.rstrip("\\")
                if target.startswith("power-map/07-obsidian/research-notes/"):
                    continue
                assert target.rsplit("/", 1)[-1] in names, (name, target)
        evidence_links_checked = set()
        for action in manifest["draft"]["actions"]:
            kind, target = action["record_type"], action["target_id"]
            note = candidate / "generated" / {"entity": "entities", "event": "events", "relationship": "relationships"}[kind] / (target + ".md")
            text = note.read_text()
            actual = lookup[kind][target]
            assert actual["review_status"] == "verified" and actual["confidence"] == action["record"]["confidence"]
            if kind in {"event", "relationship"}:
                field = "attributes" if kind == "event" else "qualifiers"
                assert actual[field] == action["record"][field]
                assert json.dumps(actual[field], ensure_ascii=False, sort_keys=True, indent=2) in text
                assert actual[field]["date_semantics"] == "reviewed_register_declaration_not_guaranteed_tenure"
            for binding in action["bindings"]:
                for link in binding["evidence_links"]:
                    assert link["evidence_source_id"] in source_by_id and link["anchor_id"] in source_anchors
                    assert link["anchor_id"] in text
                    evidence_links_checked.add((target, link["evidence_source_id"], link["anchor_id"]))
        assert len(evidence_links_checked) == 298
        assert {"entities/" + person + ".md" for person in held_people}.isdisjoint(first_hashes)
        stale = set(old_manifest["files"]) - set(first_hashes)
        assert not stale, "Unexpected deletion; inspect before publishing"
        write_once(OUT / "canonical-snapshot.json", snapshot_bytes)
        write_once(OUT / "ingest-audit.json", encoded(audit))
        for name, model in models.items():
            write_once(OUT / (name + ".json"), (json.dumps(model, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
        assert tree_hashes(VAULT / "generated") == existing_files, "Projection changed during preparation"
        assert tree_hashes(VAULT / "research-notes") == protected_before
        published = build_obsidian_export(OUT / "canonical-snapshot.json", VAULT)
        assert tree_hashes(VAULT / "generated") == first_hashes
        assert tree_hashes(VAULT / "research-notes") == protected_before

    verification = {
        "version": "0.1.0", "status": "local_refresh_verified", "generated_at": generated_at,
        "snapshot_sha256": snapshot_hash, "database_access": "single_repeatable_read_read_only_transaction",
        "canonical_writes": 0, "export_run_writes": 0, "applied_manifest_id": manifest["manifest_id"],
        "receipt_sha256": digest(receipt), "receipt_verified_before_and_after": True,
        "canonical_table_fingerprints": before, "auxiliary_table_fingerprints": auxiliary_before,
        "prior_projection": {"snapshot_sha256": old_manifest["snapshot_sha256"], "counts": old_manifest["counts"], "generated_drift": 0},
        "obsidian": published, "generated_file_hashes": first_hashes,
        "protected_research_files": protected_before, "research_notes_unchanged": True,
        "generated_files_removed": 0, "generated_files_added": len(set(first_hashes) - set(existing_files)),
        "internal_note_links_valid": True, "deterministic_generation": True,
        "appointment_targets_checked": 110, "appointment_evidence_links_checked": 298,
        "roles_original_dates_and_caveats_preserved": True, "held_appointments_excluded": 6,
        "held_only_people_excluded": len(held_people), "held_queue_items_retained_in_audit": len(held_queue_ids),
        "models": {name: {"schema_version": model["schemaVersion"], "stats": model["stats"], "schema_valid": True, "domain_content_unchanged": True} for name, model in models.items()},
        "read_model_boundary": "Existing reform, historical-outcome and procurement contracts only; appointments are in the canonical snapshot and stable-ID notes. No new appointments application contract or domain registry change.",
        "mcp_deploy": False, "http_deploy": False, "site_deploy": False,
    }
    write_once(OUT / "refresh-verification.json", (json.dumps(verification, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({k: verification[k] for k in ("status", "snapshot_sha256", "obsidian", "generated_files_added", "held_appointments_excluded", "models")}))


def verify_current():
    """Republish the same snapshot after a presentation-only link correction."""
    baseline = read(OUT / "refresh-verification.json")
    snapshot_path = OUT / "canonical-snapshot.json"
    assert file_hash(snapshot_path) == baseline["snapshot_sha256"]
    snapshot = read(snapshot_path)
    current_hashes = tree_hashes(VAULT / "generated")
    final_path = OUT / "refresh-verification.final.json"
    expected_hashes = read(final_path)["generated_file_hashes"] if final_path.exists() else baseline["generated_file_hashes"]
    assert current_hashes == expected_hashes, "Unexpected generated-view edit"
    assert tree_hashes(VAULT / "research-notes") == baseline["protected_research_files"]
    manifest = read(DOMAIN / "review/outputs/appointments-approval.2026-10-01/appointments-application-manifest.approved.json")
    bundle = read(DOMAIN / "review/outputs/appointments-ingest.2026-10-01/appointments-staging-bundle.json")
    c = connect("postgresql:///maw_aus_power_map")
    try:
        c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        assert table_state(c, TABLES) == baseline["canonical_table_fingerprints"]
        assert auxiliary_state(c) == baseline["auxiliary_table_fingerprints"]
        assert digest(verify_receipt(c, bundle, manifest)) == baseline["receipt_sha256"]
        assert encoded(canonical_snapshot(c, snapshot_date=DATE)) == snapshot_path.read_bytes()
        metadata = {"snapshot_date": DATE, "snapshot_sha256": baseline["snapshot_sha256"]}
        models = {
            "reform-position-explorer": build_reform_position_explorer_model(c, "ent-20a594711c355c6fa0f906f7dc8d25d0", **metadata),
            "historical-product-outcomes": build_historical_product_outcomes_model(c, **metadata),
            "procurement-landscape": build_procurement_landscape_model(c, generated_at=baseline["generated_at"], **metadata),
        }
        for name, model in models.items():
            assert model == read(OUT / (name + ".json")), "Read-model content changed: " + name
            schema = read(CONTRACTS / f"{name}.v{model['schemaVersion']}.schema.json")
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(model)
    finally:
        c.rollback()
        c.close()
    from power_map.source_links import source_link
    with tempfile.TemporaryDirectory(prefix="maw-link-verification-") as temporary:
        candidate = Path(temporary) / "obsidian"
        result = build_obsidian_export(snapshot_path, candidate)
        hashes = tree_hashes(candidate / "generated")
        assert set(hashes) == set(current_hashes), "Unexpected new or removed files"
        assert result["generated_markdown_files"] == 3193
        data = ObsidianSnapshot(snapshot, baseline["snapshot_sha256"])
        pdf_checks = []
        for anchor in snapshot["tables"]["evidence_anchors"]:
            if "printed" not in anchor["locator"].lower():
                continue
            source = data.sources[anchor["evidence_source_id"]]
            url = source_link(source["canonical_url"], anchor["locator"])
            explicit = re.search(r"\bPDF\s*(?:pages?|p\.?)\s*(\d+)", anchor["locator"], re.IGNORECASE)
            if explicit:
                assert url.endswith("#page=" + str(int(explicit.group(1))))
            else:
                assert url == source["canonical_url"]
            note = (candidate / "generated/evidence" / (source["evidence_source_id"] + ".md")).read_text()
            assert "](" + url + ")" in note
            pdf_checks.append({"anchor_id": anchor["anchor_id"], "locator": anchor["locator"], "source_link": url})
        assert pdf_checks
        build_obsidian_export(snapshot_path, candidate)
        assert tree_hashes(candidate / "generated") == hashes
        build_obsidian_export(snapshot_path, VAULT)
        assert tree_hashes(VAULT / "generated") == hashes
    assert tree_hashes(VAULT / "research-notes") == baseline["protected_research_files"]
    final = {"status": "final_local_refresh_verified", "snapshot_sha256": baseline["snapshot_sha256"],
             "canonical_database_unchanged": True, "export_runs_and_migrations_unchanged": True,
             "receipt_verified": True, "all_three_read_models_revalidated": True,
             "read_model_content_unchanged_by_link_fix": True, "protected_research_files_unchanged": True,
             "generated_file_hashes": hashes, "pdf_page_links_checked": pdf_checks,
             "presentation_fix": "Explicit PDF pages take precedence; printed-only locators keep the original document URL rather than guessing a PDF page.",
             "canonical_source_locators_unchanged": True, "deterministic_generation": True,
             "deployment_performed": False}
    write_once(final_path, (json.dumps(final, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({k: v for k, v in final.items() if k != "generated_file_hashes"}))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--verify-current"]:
        verify_current()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("Use no arguments for initial refresh, or --verify-current for the existing snapshot")
