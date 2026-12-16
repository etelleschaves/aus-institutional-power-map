"""Read-only validation of the fourth provisional office-population batch.

Passing checks establish internal accounting, not source truth or human approval.
No network, database writes, canonical imports or deployment occur here.
"""

import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-03.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("spine_batch4_core_validation", CORE / "validate.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
RESEARCH_KEYS = ("regulators", "culture", "enterprises")
SELECTED = {
    "Clean Energy Regulator",
    "Great Barrier Reef Marine Park Authority",
    "Civil Aviation Safety Authority",
    "Australian Maritime Safety Authority",
    "National Library of Australia",
    "National Museum of Australia",
    "National Gallery of Australia",
    "National Archives of Australia",
    "Australian Postal Corporation",
    "NBN Co Limited",
    "Australian Rail Track Corporation Limited",
    "Snowy Hydro Ltd",
}
BASE_PATH = "power-map/13-government-positions/"
PARENT_PATHS = {
    BASE_PATH + "population-batch-03.2026-10-05/" + name
    for name in ("catalog.json", "body-universe.json", "verification.json")
} | {BASE_PATH + "spine.v0.1.0/" + name for name in ("schema.json", "validate.py")}


def read_json(path):
    return json.loads(path.read_text())


def load_bundle():
    return {
        "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "manifest": read_json(HERE / "batch-manifest.json"),
        "research": {key: read_json(HERE / f"research-{key}.json") for key in RESEARCH_KEYS},
    }


def object_schema(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def string_array(minimum=0):
    return {"type": "array", "items": {"type": "string", "minLength": 1},
            "minItems": minimum, "uniqueItems": True}


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    date = {"type": "string", "format": "date"}
    count = {"type": "integer", "minimum": 0}
    seed = object_schema({
        "key": text, "title": text, "body": text, "jurisdiction": {"const": "AU"},
        "family_key": text, "role_type_ids": string_array(1),
        "cardinality_kind": {"enum": ["singleton", "pool"]},
        "source_ids": string_array(1), "locator": text, "limit": text,
    })
    disposition = object_schema({
        "directory_label": {"enum": sorted(SELECTED)}, "status": {"const": "sampled"},
        "source_ids": string_array(1), "seed_keys": string_array(1), "gaps": string_array(1),
    })
    research = object_schema({
        "sources": {"type": "array", "items": catalog_schema["properties"]["sources"]["items"],
                    "minItems": 1, "uniqueItems": True},
        "position_seeds": {"type": "array", "items": seed, "minItems": 1, "uniqueItems": True},
        "institution_dispositions": {"type": "array", "items": disposition, "minItems": 1,
                                     "uniqueItems": True},
    })
    manifest = object_schema({
        "batch_id": {"const": "government-positions-batch-04"}, "created_on": date,
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": {"type": "array", "minItems": len(PARENT_PATHS), "maxItems": len(PARENT_PATHS),
                         "uniqueItems": True, "items": object_schema({
                             "path": {"enum": sorted(PARENT_PATHS)},
                             "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}})},
        "parent_position_ids": string_array(1), "new_position_ids": string_array(1),
        "new_body_ids": string_array(1), "new_source_ids": string_array(1),
        "selected_directory_labels": string_array(1),
        "seed_dispositions": {"type": "array", "minItems": 1, "uniqueItems": True,
                              "items": object_schema({"seed_key": text, "position_id": text,
                                                      "directory_label": {"enum": sorted(SELECTED)}})},
        "counts": object_schema({key: count for key in
                                 ("new_position_records", "selected_institutions", "new_sources", "new_contexts")}),
    })
    return object_schema({
        "catalog": catalog_schema,
        "universe": read_json(HERE.parent / "population-batch-02.2026-10-05" / "accounting.schema.json")["properties"]["universe"],
        "manifest": manifest,
        "research": object_schema({key: research for key in RESEARCH_KEYS}),
    })


def validate_bundle(bundle):
    """Return errors, including malformed inputs, rather than crashing on bad field types."""
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    catalog_schema = read_json(CORE / "schema.json")
    schema = contract_schema(catalog_schema)
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, error.absolute_path))}:{error.message}"
              for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, universe, manifest = (bundle[key] for key in ("catalog", "universe", "manifest"))
    errors.extend(core.validate_catalog(data, catalog_schema))
    if errors:
        return errors
    parent = read_json(PARENT / "catalog.json")
    parent_universe = read_json(PARENT / "body-universe.json")

    paths = [entry["path"] for entry in manifest["parent_files"]]
    if set(paths) != PARENT_PATHS or len(paths) != len(set(paths)):
        errors.append("parent:unexpected-file-set")
    else:
        for entry in manifest["parent_files"]:
            if hashlib.sha256((REPO / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
                errors.append(f"parent:changed:{entry['path']}")
    for key in set(parent) | set(data):
        if key not in {"positions", "bodies", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    for table in ("positions", "bodies", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive-table:{table}")
    positions = {row["id"]: row for row in data["positions"]}
    bodies = {row["id"]: row for row in data["bodies"]}
    sources = {row["id"]: row for row in data["sources"]}
    role_types = {row["id"]: row for row in data["role_types"]}
    parent_positions = {row["id"] for row in parent["positions"]}
    new_positions = set(positions) - parent_positions
    new_bodies = set(bodies) - {row["id"] for row in parent["bodies"]}
    new_sources = set(sources) - {row["id"] for row in parent["sources"]}
    expected_sets = {"parent_position_ids": parent_positions, "new_position_ids": new_positions,
                     "new_body_ids": new_bodies, "new_source_ids": new_sources,
                     "selected_directory_labels": SELECTED}
    for key, expected in expected_sets.items():
        if set(manifest[key]) != expected:
            errors.append(f"manifest:incorrect-set:{key}")
    expected_counts = {"new_position_records": len(new_positions), "selected_institutions": len(SELECTED),
                       "new_sources": len(new_sources), "new_contexts": len(new_bodies)}
    if manifest["counts"] != expected_counts:
        errors.append("manifest:incorrect-counts")
    if manifest["created_on"] != data["created_on"]:
        errors.append("date:manifest-snapshot-mismatch")

    # One seed, one appended record, one institution disposition; no silent omissions.
    seeds, research_sources, institution_rows = [], [], []
    seed_institutions = {}
    for key, research in bundle["research"].items():
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        institution_rows.extend(research["institution_dispositions"])
        local_seeds = {row["key"]: row for row in research["position_seeds"]}
        local_sources = {row["id"] for row in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for row in research["institution_dispositions"]:
            assigned_seeds.extend(row["seed_keys"])
            assigned_sources.update(row["source_ids"])
            if not set(row["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-disposition-source:{row['directory_label']}")
            for seed_key in row["seed_keys"]:
                seed_institutions[seed_key] = row["directory_label"]
                seed = local_seeds.get(seed_key)
                if not seed or not set(seed["source_ids"]).issubset(set(row["source_ids"])):
                    errors.append(f"research:unaccounted-seed-source:{seed_key}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:local-seed-disposition-set:{key}")
        if assigned_sources != local_sources:
            errors.append(f"research:local-source-disposition-set:{key}")
    for label, rows, field in (("seed", seeds, "key"), ("source", research_sources, "id"),
                               ("institution", institution_rows, "directory_label")):
        if len({row[field] for row in rows}) != len(rows):
            errors.append(f"research:duplicate-{label}")
    if {row["directory_label"] for row in institution_rows} != SELECTED:
        errors.append("research:institution-disposition-set")
    if {row["id"] for row in research_sources} != new_sources:
        errors.append("research:new-source-set")
    for row in research_sources:
        if sources.get(row["id"]) != row:
            errors.append(f"research:source-changed:{row['id']}")
    appended = {positions[pid]["key"]: positions[pid] for pid in new_positions}
    if set(appended) != {row["key"] for row in seeds} or len(seeds) != len(new_positions):
        errors.append("research:seed-position-set")
    expected_dispositions = []
    for seed in seeds:
        position = appended.get(seed["key"])
        if not position:
            continue
        expected_dispositions.append({"seed_key": seed["key"], "position_id": position["id"],
                                      "directory_label": seed_institutions.get(seed["key"])})
        expected = {
            "title": seed["title"], "jurisdiction_id": seed["jurisdiction"],
            "role_type_ids": seed["role_type_ids"], "limitations": seed["limit"],
            "evidence": [{"source_id": sid, "locator": seed["locator"],
                          "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
            "record_kind": "position_pool" if seed["cardinality_kind"] == "pool" else "identifiable_position",
            "pool_boundary": seed["limit"] if seed["cardinality_kind"] == "pool" else None,
            "valid_from": None, "valid_to": None,
            "function_facets": (["advisory"] if any(role.startswith("advisory_") for role in seed["role_type_ids"])
                                else ["oversight"] if seed["family_key"] == "regulatory_legal"
                                else ["administration"]),
        }
        if any(position[key] != value for key, value in expected.items()):
            errors.append(f"research:position-changed:{seed['key']}")
        if bodies[position["body_id"]]["label"] != seed["body"]:
            errors.append(f"research:body-label-changed:{seed['key']}")
        if any(role_types.get(role, {}).get("family_id") != seed["family_key"] for role in seed["role_type_ids"]):
            errors.append(f"research:role-family-mismatch:{seed['key']}")
        if not set(seed["source_ids"]).issubset(new_sources):
            errors.append(f"research:seed-source-not-new:{seed['key']}")
        label = seed_institutions.get(seed["key"])
        advisory = any(role.startswith("advisory_") for role in position["role_type_ids"])
        if advisory and position["function_facets"] != ["advisory"]:
            errors.append(f"classification:advisory-only-facet:{seed['key']}")
        if seed["body"] == "National Archives of Australia — Advisory Council" and (
                not advisory or any(role.startswith("board_") for role in position["role_type_ids"])):
            errors.append(f"classification:naa-advisory-not-governing:{seed['key']}")
        if seed["key"] == "au_australia_post_other_director_pool" and position["role_type_ids"] != ["board_member"]:
            errors.append("classification:post-statutory-board-not-company-director")
        if seed["key"] in {"au_nbn_other_director_pool", "au_artc_other_director_pool",
                           "au_snowy_hydro_other_director_pool"} and position["role_type_ids"] != ["public_company_director"]:
            errors.append(f"classification:enterprise-company-director:{seed['key']}")
        if seed["key"] in {"au_artc_other_director_pool", "au_naa_advisory_other_pool"}:
            if "deputy chair" not in position["pool_boundary"].casefold():
                errors.append(f"classification:deferred-deputy-pool-boundary:{seed['key']}")
        expected_form = ("aggregate" if seed["cardinality_kind"] == "pool" else
                         "organisational_job" if seed["family_key"] == "administration" or
                         "public_enterprise_ceo" in seed["role_type_ids"] else "office")
        if position["position_form"] != expected_form:
            errors.append(f"classification:position-form:{seed['key']}")
    normalize = lambda rows: sorted(json.dumps(row, sort_keys=True) for row in rows)
    if normalize(manifest["seed_dispositions"]) != normalize(expected_dispositions):
        errors.append("manifest:seed-dispositions-mismatch")
    body_title_counts = Counter((position["body_id"], " ".join(position["title"].casefold().split()))
                                for position in positions.values())
    for pid in new_positions:
        position = positions[pid]
        title_key = (position["body_id"], " ".join(position["title"].casefold().split()))
        if body_title_counts[title_key] > 1:
            errors.append(f"identity-review:same-body-title:{pid}")
    used_new_bodies = {positions[pid]["body_id"] for pid in new_positions} & new_bodies
    if used_new_bodies != new_bodies:
        errors.append("research:unreferenced-new-context")

    for bid in new_bodies:
        expected_sources = {e["source_id"] for p in positions.values() if p["body_id"] == bid
                            for e in p["evidence"]}
        if set(bodies[bid]["source_ids"]) != expected_sources:
            errors.append(f"research:context-source-set:{bid}")
    # Freeze the small batch's adopted combined descriptions against accidental splitting.
    combined = {
        "au_cer_chair_ceo": ["regulator_head"],
        "au_casa_ceo_das": ["regulator_head", "statutory_director"],
        "au_casa_exec_finance_cfo": ["division_head", "chief_finance_officer"],
        "au_nma_deputy_corporate": ["deputy_agency_head", "chief_operating_officer"],
        "au_naa_deputy_coo": ["deputy_agency_head", "chief_operating_officer"],
        "au_australia_post_ceo_md": ["public_enterprise_ceo"],
        "au_nbn_ceo_md": ["public_enterprise_ceo"],
        "au_artc_ceo_md": ["public_enterprise_ceo"],
        "au_snowy_hydro_ceo_md": ["public_enterprise_ceo"],
    }
    for key, roles in combined.items():
        row = appended.get(key)
        if not row or row["record_kind"] != "identifiable_position" or row["role_type_ids"] != roles:
            errors.append(f"classification:combined-description:{key}")

    # The inherited body index is stable; only links for the explicitly selected rows may change.
    for key in set(universe) | set(parent_universe):
        if key != "rows" and universe.get(key) != parent_universe.get(key):
            errors.append(f"universe:metadata-changed:{key}")
    if len(universe["rows"]) != len(parent_universe["rows"]):
        errors.append("universe:row-count-changed")
        return errors
    mutable = {"context_ids", "position_ids", "disposition", "link_basis", "position_coverage"}
    selected_positions = {label: set() for label in SELECTED}
    for row in expected_dispositions:
        if row["directory_label"] in SELECTED:
            selected_positions[row["directory_label"]].add(row["position_id"])
    for row, prior in zip(universe["rows"], parent_universe["rows"]):
        rid, label = row["row_id"], prior["label"]
        if label not in SELECTED:
            if row != prior:
                errors.append(f"universe:unselected-row-changed:{rid}")
        else:
            if {key: value for key, value in row.items() if key not in mutable} != {
                    key: value for key, value in prior.items() if key not in mutable}:
                errors.append(f"universe:identity-or-source-changed:{rid}")
            expected_contexts = set(prior["context_ids"]) | {
                positions[pid]["body_id"] for pid in selected_positions[label]}
            if set(row["context_ids"]) != expected_contexts:
                errors.append(f"universe:context-set:{rid}")
        if any(context not in bodies or bodies[context]["jurisdiction_id"] != "AU" for context in row["context_ids"]):
            errors.append(f"universe:invalid-context:{rid}")
        expected_positions = {pid for pid, position in positions.items() if position["body_id"] in row["context_ids"]}
        if set(row["position_ids"]) != expected_positions:
            errors.append(f"universe:position-link-set:{rid}")
        if row["disposition"] != ("candidate_context_link" if row["context_ids"] else "unlinked"):
            errors.append(f"universe:disposition:{rid}")
        if bool(row["context_ids"]) != bool(row["link_basis"]):
            errors.append(f"universe:link-basis:{rid}")
        if row["position_coverage"] != ("sampled" if expected_positions else "not_started"):
            errors.append(f"universe:coverage:{rid}")
        if sources[row["source_id"]]["access_state"] != "html_read":
            errors.append(f"universe:unread-source:{rid}")
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({"new_positions": len(bundle["manifest"]["new_position_ids"]),
                   "selected_institutions": len(bundle["manifest"]["selected_directory_labels"]),
                   "directory_body_rows": len(bundle["universe"]["rows"]),
                   "directory_dispositions": dict(Counter(row["disposition"] for row in bundle["universe"]["rows"]))})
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
