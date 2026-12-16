"""Read-only validation of batch two, its inherited catalogue and source accounting."""

import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("spine_core_validation", PARENT / "validate.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
PARENT_PATHS = {
    "power-map/13-government-positions/spine.v0.1.0/catalog.json",
    "power-map/13-government-positions/spine.v0.1.0/schema.json",
    "power-map/13-government-positions/spine.v0.1.0/validate.py",
}


def read_json(path):
    return json.loads(path.read_text())


def load_bundle():
    return {
        "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "manifest": read_json(HERE / "batch-manifest.json"),
        "research": {k: read_json(HERE / f"research-{k}.json")
                     for k in ("departments", "boards", "stable-offices")},
    }


def validate_bundle(bundle):
    data, universe, manifest = (bundle[k] for k in ("catalog", "universe", "manifest"))
    schema = read_json(PARENT / "schema.json")
    errors = core.validate_catalog(data, schema)
    accounting_schema = read_json(HERE / "accounting.schema.json")
    Draft202012Validator.check_schema(accounting_schema)
    errors += [f"accounting-schema:{'/'.join(map(str, e.absolute_path))}:{e.message}"
               for e in Draft202012Validator(accounting_schema, format_checker=FormatChecker()).iter_errors(
                   {"universe": universe, "manifest": manifest})]
    if errors:
        return errors

    parent = read_json(PARENT / "catalog.json")
    paths = [entry["path"] for entry in manifest["parent_files"]]
    if set(paths) != PARENT_PATHS or len(paths) != len(PARENT_PATHS):
        errors.append("parent:unexpected-file-set")
    else:
        for entry in manifest["parent_files"]:
            if hashlib.sha256((REPO / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
                errors.append(f"parent:changed:{entry['path']}")

    for field in ("schema_version", "release_status", "canonical_ontology_version", "scope", "protected_files",
                  "domains", "families", "role_types", "jurisdictions"):
        if data[field] != parent[field]:
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{field}")
    for table in ("bodies", "sources", "positions"):
        current = {r["id"]: r for r in data[table]}
        for row in parent[table]:
            if current.get(row["id"]) != row:
                errors.append(f"inheritance:row-changed:{table}:{row['id']}")
    positions = {p["id"]: p for p in data["positions"]}
    bodies = {b["id"]: b for b in data["bodies"]}
    sources = {s["id"]: s for s in data["sources"]}
    parent_ids = {p["id"] for p in parent["positions"]}
    new_ids = set(positions) - parent_ids
    if set(manifest["parent_position_ids"]) != parent_ids:
        errors.append("manifest:parent-ids")
    if set(manifest["new_position_ids"]) != new_ids:
        errors.append("manifest:new-position-ids")
    if set(manifest["new_source_ids"]) != set(sources) - {s["id"] for s in parent["sources"]}:
        errors.append("manifest:new-source-ids")
    if manifest["created_on"] != data["created_on"] or universe["observed_on"] != data["created_on"]:
        errors.append("date:snapshot-accounting-mismatch")

    # Reconcile every raw research seed to an appended position; no implicit drops or approvals.
    all_seeds = []
    new_sources = []
    for research in bundle["research"].values():
        all_seeds.extend(research["position_seeds"])
        new_sources.extend(research["sources"])
    if len({s["key"] for s in all_seeds}) != len(all_seeds):
        errors.append("research:duplicate-seed-key")
    if len({s["id"] for s in new_sources}) != len(new_sources):
        errors.append("research:duplicate-source-id")
    if {s["id"] for s in new_sources} != set(manifest["new_source_ids"]):
        errors.append("research:new-source-set")
    for s in new_sources:
        if sources.get(s["id"]) != s:
            errors.append(f"research:source-changed:{s['id']}")
    appended = {positions[pid]["key"]: positions[pid] for pid in new_ids}
    if set(appended) != {s["key"] for s in all_seeds}:
        errors.append("research:seed-disposition-set")
    for seed in all_seeds:
        if set(seed) != {"key", "title", "body", "jurisdiction", "family_key", "role_type_ids",
                         "cardinality_kind", "source_ids", "locator", "limit"}:
            errors.append(f"research:unexpected-seed-fields:{seed.get('key', 'unknown')}")
        p = appended.get(seed["key"])
        if not p:
            continue
        expected_evidence = [{"source_id": sid, "locator": seed["locator"], "claim_scope": "existence_and_label_only"}
                             for sid in seed["source_ids"]]
        checks = {
            "title": seed["title"], "jurisdiction_id": seed["jurisdiction"],
            "role_type_ids": seed["role_type_ids"], "limitations": seed["limit"], "evidence": expected_evidence,
            "record_kind": "position_pool" if seed["cardinality_kind"] == "pool" else "identifiable_position",
        }
        if any(p[k] != v for k, v in checks.items()) or bodies[p["body_id"]]["label"] != seed["body"]:
            errors.append(f"research:position-changed:{seed['key']}")
        if p["record_kind"] == "position_pool" and p["pool_boundary"] != seed["limit"]:
            errors.append(f"research:pool-boundary-changed:{seed['key']}")
        if set(p["role_type_ids"]) & {"advisory_chair", "advisory_member"} and p["function_facets"] != ["advisory"]:
            errors.append(f"classification:advisory-not-governing:{p['id']}")

    counts = manifest["source_row_accounting"]
    expected_counts = {
        "secretary_rows": 16,
        "new_secretary_positions": len(bundle["research"]["departments"]["position_seeds"]),
        "existing_secretary_positions_reused": 1,
        "new_governance_positions": len(bundle["research"]["boards"]["position_seeds"]),
        "new_state_territory_positions": len(bundle["research"]["stable-offices"]["position_seeds"]),
        "total_new_positions": len(new_ids),
    }
    if counts != expected_counts or len(all_seeds) != len(new_ids):
        errors.append("accounting:new-position-counts")
    dispositions = manifest["department_secretary_dispositions"]
    if sorted(d["row_number"] for d in dispositions) != list(range(1, 17)):
        errors.append("accounting:secretary-row-sequence")
    if len({d["body_label"] for d in dispositions}) != 16:
        errors.append("accounting:duplicate-secretary-body")
    if len({d["position_id"] for d in dispositions}) != 16:
        errors.append("accounting:duplicate-secretary-position")
    observed = Counter(d["disposition"] for d in dispositions)
    if observed != {"new_position": 15, "existing_position_reused": 1}:
        errors.append("accounting:secretary-dispositions")
    expected_dept_new = {p["id"] for p in appended.values()
                         if any(e["source_id"] == "batch2-secretaries" for e in p["evidence"])}
    if {d["position_id"] for d in dispositions if d["disposition"] == "new_position"} != expected_dept_new:
        errors.append("accounting:secretary-new-id-set")
    for d in dispositions:
        p = positions.get(d["position_id"])
        expected_set = parent_ids if d["disposition"] == "existing_position_reused" else new_ids
        if not p or p["id"] not in expected_set or "department_secretary" not in p["role_type_ids"]:
            errors.append(f"accounting:secretary-office:{d['row_number']}")
        elif bodies[p["body_id"]]["label"] != d["body_label"]:
            errors.append(f"accounting:secretary-body:{d['row_number']}")

    # This denominator applies ONLY to the one inspected body-index table.
    rows = universe["rows"]
    if len(rows) != manifest["directory_row_count"] or len(rows) != universe["expected_row_count"]:
        errors.append("universe:row-count")
    if sorted(r["row_number"] for r in rows) != list(range(1, 198)):
        errors.append("universe:row-sequence")
    for field in ("row_id", "label"):
        if len({r[field] for r in rows}) != len(rows):
            errors.append(f"universe:duplicate:{field}")
    for r in rows:
        rid = r["row_id"]
        if sources.get(r["source_id"], {}).get("access_state") != "html_read":
            errors.append(f"universe:unread-source:{rid}")
        if any(bid not in bodies or bodies[bid]["jurisdiction_id"] != "AU" for bid in r["context_ids"]):
            errors.append(f"universe:invalid-context:{rid}")
        expected_positions = {p["id"] for p in positions.values() if p["body_id"] in r["context_ids"]}
        if set(r["position_ids"]) != expected_positions:
            errors.append(f"universe:position-link-set:{rid}")
        if r["disposition"] != ("candidate_context_link" if r["context_ids"] else "unlinked"):
            errors.append(f"universe:disposition:{rid}")
        if bool(r["context_ids"]) != bool(r["link_basis"]):
            errors.append(f"universe:link-basis:{rid}")
        if r["position_coverage"] != ("sampled" if expected_positions else "not_started"):
            errors.append(f"universe:position-coverage:{rid}")
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({"new_positions": len(bundle["manifest"]["new_position_ids"]),
                   "directory_body_rows": len(bundle["universe"]["rows"]),
                   "directory_dispositions": dict(Counter(r["disposition"] for r in bundle["universe"]["rows"])),
                   "department_secretary_rows": bundle["manifest"]["source_row_accounting"]["secretary_rows"]})
    return result


def main():
    try:
        bundle = load_bundle()
        errors = validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "errors": [f"input:{exc}"], "summary": None}))
        return 1
    print(json.dumps({"ok": not errors, "errors": errors,
                      "summary": summary(bundle) if not errors else None}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
