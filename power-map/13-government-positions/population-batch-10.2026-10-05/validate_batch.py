"""Read-only validation of bounded state and territory service leadership.

Sector rows are a navigation sample, not a service-delivery or staffing census.
One described department head can support several sector rows without creating
duplicate positions or contexts. Validate actual parent-nine provenance before
a private legacy projection; never persist that compatibility copy.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-09.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-05"
RESEARCH_KEYS = ("east", "south", "territories")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
CATEGORIES = ("health", "education", "transport", "housing")
SELECTED = {f"{jur.lower()}_{category}" for jur in JURISDICTIONS for category in CATEGORIES}
SELECTION_BASIS = "Bounded service-delivery leadership sampling"
FACETS = {"administration": "administration"}
ROLE_IDS = ("department_secretary", "director_general", "agency_head")
HISTORICAL_FILES = ("schema.json", "body-universe.json", "jurisdiction-sample.json",
                    "integrity-sample.json", "court-sample.json", "specialist-sample.json")
# Seals bind the inspected source notes; projections below independently enforce
# semantics even when tests deliberately reseal mutated documentary inputs.
RESEARCH_DIGESTS = {
    "east": "9fcacf4b8272f41a7e2b65512cede9d2234488cbd4739958ce5f33ffd1eb2aad",
    "south": "6e12afeeedde6579bfcf6e0adfb8d542dcfc2dcc7339619d8e01337bd53e3d75",
    "territories": "90ee405f6da090d98c4bb25a0e4b6c93dea90d6ea5b69f7459d9d7a7b2d6dcbf",
}
MANIFEST_DIGEST = "96f2fe8926ebd86d314f43500273ce422e72a2c7e9e150234ddd18b2cc225de3"
SAMPLE_DIGEST = "cc4de22bfb9292c9acd95884d18c04e5fe11f94b00030069aea2679ea3de353f"
FROZEN_POSITION_IDS = {
    "nsw_health_secretary": "gpo-0386",
    "nsw_education_secretary": "gpo-0387",
    "nsw_transport_secretary": "gpo-0388",
    "nsw_dcj_secretary": "gpo-0389",
    "vic_health_secretary": "gpo-0390",
    "vic_education_secretary": "gpo-0391",
    "vic_transport_secretary": "gpo-0392",
    "vic_dffh_secretary": "gpo-0393",
    "qld_health_director_general": "gpo-0394",
    "qld_education_director_general": "gpo-0395",
    "qld_transport_director_general": "gpo-0396",
    "qld_housing_director_general": "gpo-0397",
    "wa_health_director_general": "gpo-0398",
    "wa_education_director_general": "gpo-0399",
    "wa_transport_major_infrastructure_director_general": "gpo-0400",
    "wa_housing_works_director_general": "gpo-0401",
    "sa_health_wellbeing_chief_executive": "gpo-0402",
    "sa_education_chief_executive": "gpo-0403",
    "sa_infrastructure_transport_chief_executive": "gpo-0404",
    "sa_housing_trust_chief_executive": "gpo-0405",
    "tas_health_secretary": "gpo-0406",
    "tas_education_children_young_people_secretary": "gpo-0407",
    "tas_building_secretary": "gpo-0408",
    "tas_homes_chief_executive_officer": "gpo-0409",
    "act_hcs_director_general": "gpo-0410",
    "act_education_director_general": "gpo-0411",
    "act_city_environment_director_general": "gpo-0412",
    "nt_health_chief_executive_officer": "gpo-0413",
    "nt_education_chief_executive": "gpo-0414",
    "nt_logistics_infrastructure_chief_executive_officer": "gpo-0415",
    "nt_housing_local_government_chief_executive_officer": "gpo-0416",
}
FROZEN_CONTEXT_IDS = {
    "nsw_health": "gpb-0198", "nsw_education": "gpb-0199",
    "nsw_transport": "gpb-0200", "nsw_housing": "gpb-0201",
    "vic_health": "gpb-0202", "vic_education": "gpb-0203",
    "vic_transport": "gpb-0204", "vic_housing": "gpb-0205",
    "qld_health": "gpb-0206", "qld_education": "gpb-0207",
    "qld_transport": "gpb-0208", "qld_housing": "gpb-0209",
    "wa_health": "gpb-0210", "wa_education": "gpb-0211",
    "wa_transport": "gpb-0212", "wa_housing": "gpb-0213",
    "sa_health": "gpb-0214", "sa_education": "gpb-0215",
    "sa_transport": "gpb-0216", "sa_housing": "gpb-0217",
    "tas_health": "gpb-0218", "tas_education": "gpb-0219",
    "tas_transport": "gpb-0220", "tas_housing": "gpb-0221",
    "act_health": "gpb-0222", "act_education": "gpb-0223",
    "act_transport": "gpb-0224", "act_housing": "gpb-0222",
    "nt_health": "gpb-0225", "nt_education": "gpb-0226",
    "nt_transport": "gpb-0227", "nt_housing": "gpb-0228",
}
REUSED_CONTEXT_IDS = {}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch10_actual_parent9", PARENT / "validate_batch.py")
core = import_file("spine_batch10_legacy_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bundle():
    files = {"schema": "schema.json", "catalog": "catalog.json", "universe": "body-universe.json",
             "sample": "jurisdiction-sample.json", "integrity_sample": "integrity-sample.json",
             "court_sample": "court-sample.json", "specialist_sample": "specialist-sample.json",
             "service_sample": "service-sample.json",
             "manifest": "batch-manifest.json"}
    return {key: read_json(HERE / name) for key, name in files.items()} | {
        "research": {key: read_json(HERE / f"research-{key}.json") for key in RESEARCH_KEYS}}


def obj(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def array(items, minimum=0, maximum=None):
    result = {"type": "array", "items": items, "minItems": minimum, "uniqueItems": True}
    if maximum is not None:
        result["maxItems"] = maximum
    return result


def strings(minimum=0):
    return array({"type": "string", "minLength": 1}, minimum)


def expected_catalog_schema():
    return parent_validator.expected_catalog_schema()


def manifest_schema():
    text = {"type": "string", "minLength": 1}
    count = {"type": "integer", "minimum": 0}
    file_hash = obj({"path": text, "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}})
    counts = obj({key: count for key in (
        "positions", "identifiable_positions", "position_pools", "role_templates", "institutional_contexts",
        "sources", "added_positions", "added_bodies", "reused_bodies", "added_sources",
        "selected_category_rows", "sampled_category_rows", "deferred_category_rows",
    )} | {
        "sources_by_access": obj({state: count for state in (
            "html_read", "discovery_only", "unavailable", "pdf_read")}),
        "added_positions_by_jurisdiction": obj({jur: count for jur in JURISDICTIONS}),
        "added_positions_by_family": obj({family: count for family in FACETS}),
        "added_positions_by_form": obj({form: count for form in ("office", "organisational_job")}),
    })
    return obj({
        "batch_id": {"const": "government-positions-batch-10"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 12, 12), "selected_institution_keys": strings(32),
        "added_position_ids": strings(), "added_body_ids": strings(), "reused_body_ids": strings(),
        "added_source_ids": strings(), "inherited_pdf_source_ids": strings(3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({key: text for key in (
            "body_universe", "jurisdiction_sample", "integrity_sample", "court_sample", "specialist_sample", "service_sample")}),
        "limits": text,
    })


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    jurisdiction, category = {"enum": list(JURISDICTIONS)}, {"enum": list(CATEGORIES)}
    role_ids = list(ROLE_IDS)
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"enum": list(FACETS)}, "role_type_ids": array({"enum": role_ids}, 1, 1),
        "cardinality_kind": {"const": "singleton"}, "position_form": {"const": "organisational_job"},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": sorted(SELECTED)}, "label": text, "jurisdiction": jurisdiction,
        "category": category, "status": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "seed_keys": array(text, 0, 1), "gaps": strings(1), "selection_basis": {"const": SELECTION_BASIS},
    })
    research = obj({"sources": array(source, 1), "position_seeds": array(seed),
                    "institution_dispositions": array(disposition, 1)})
    row = obj({
        "row_id": {"type": "string", "pattern": "^svc-[0-9]{4}$"}, "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction_id": jurisdiction, "category": category, "disposition": {"enum": ["sampled", "deferred"]},
        "source_ids": strings(1), "context_ids": array(text, 0, 1), "position_ids": array(text, 0, 1),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": {"const": "state-territory-service-leadership-batch-10"},
        "observed_on": {"const": OBSERVED_ON},
        "universe_status": {"const": "bounded_category_selection_not_exhaustive"},
        "selection_rule": text, "jurisdiction_ids": array(jurisdiction, 8, 8),
        "categories": array(category, 4, 4), "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"}, "rows": array(row, 32, 32),
    })
    return obj({
        "schema": {"const": catalog_schema}, "catalog": catalog_schema,
        "universe": {"const": read_json(PARENT / "body-universe.json")},
        "sample": {"const": read_json(PARENT / "jurisdiction-sample.json")},
        "integrity_sample": {"const": read_json(PARENT / "integrity-sample.json")},
        "court_sample": {"const": read_json(PARENT / "court-sample.json")},
        "specialist_sample": {"const": read_json(PARENT / "specialist-sample.json")},
        "service_sample": sample, "manifest": manifest_schema(),
        "research": obj({key: research for key in RESEARCH_KEYS}),
    })


def legacy_projection(data):
    """Private compatibility copy only, after actual inherited provenance passes."""
    projected = copy.deepcopy(data)
    projected["schema_version"] = "0.1.0"
    for source in projected["sources"]:
        if source["access_state"] == "pdf_read":
            source["access_state"] = "html_read"
    return projected


def first_seen(values):
    return list(dict.fromkeys(values))


def expected_position(seed, body_id):
    return {
        "id": FROZEN_POSITION_IDS.get(seed["key"]), "key": seed["key"], "title": seed["title"],
        "record_kind": "identifiable_position", "position_form": seed["position_form"],
        "body_id": body_id, "jurisdiction_id": seed["jurisdiction"],
        "government_level": "territory" if seed["jurisdiction"] in {"ACT", "NT"} else "state",
        "role_type_ids": seed["role_type_ids"], "function_facets": [FACETS[seed["family_key"]]],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": None,
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def computed_counts(data, parent, dispositions, seeds):
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "sources": len(data["sources"]), "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]),
        "reused_bodies": len(set(REUSED_CONTEXT_IDS.values())),
        "added_sources": len(data["sources"]) - len(parent["sources"]),
        "selected_category_rows": len(dispositions),
        "sampled_category_rows": sum(d["status"] == "sampled" for d in dispositions),
        "deferred_category_rows": sum(d["status"] == "deferred" for d in dispositions),
        "sources_by_access": {s: sum(r["access_state"] == s for r in data["sources"])
                              for s in ("html_read", "discovery_only", "unavailable", "pdf_read")},
        "added_positions_by_jurisdiction": {j: sum(s["jurisdiction"] == j for s in seeds) for j in JURISDICTIONS},
        "added_positions_by_family": {f: sum(s["family_key"] == f for s in seeds) for f in FACETS},
        "added_positions_by_form": {f: sum(s["position_form"] == f for s in seeds)
                                    for f in ("office", "organisational_job")},
    }


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    schema = contract_schema(expected_catalog_schema())
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, e.absolute_path))}:{e.validator}"
              for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, manifest, sample = bundle["catalog"], bundle["manifest"], bundle["service_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:service-sample-changed")
    for name in HISTORICAL_FILES:
        if (HERE / name).read_bytes() != (PARENT / name).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{name}")
    for table in ("positions", "bodies", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "bodies", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    if errors:
        return errors
    expected_paths = {PARENT / name for name in HISTORICAL_FILES + (
        "catalog.json", "verification.json", "validate_batch.py", "test_batch.py")} | {
        CORE / "schema.json", CORE / "validate.py"}
    actual_paths = [REPO / entry["path"] for entry in manifest["parent_files"]]
    if Counter(actual_paths) != Counter(expected_paths):
        return ["parent:unexpected-path-set"]
    for entry, path in zip(manifest["parent_files"], actual_paths):
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            errors.append(f"parent:changed:{entry['path']}")
    for table in ("positions", "bodies", "sources", "role_types"):
        ids = [r["id"] for r in data[table]]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate:{table}")
    if errors:
        return errors
    new_positions, new_bodies, new_sources = (data[t][len(parent[t]):] for t in ("positions", "bodies", "sources"))
    positions = {r["key"]: r for r in new_positions}
    bodies, sources, roles = ({r["id"]: r for r in rows}
                             for rows in (data["bodies"], new_sources, data["role_types"]))
    new_ids, new_body_ids, new_source_ids = ([r["id"] for r in rows] for rows in (new_positions, new_bodies, new_sources))
    for field, actual in (("added_position_ids", new_ids), ("added_body_ids", new_body_ids), ("added_source_ids", new_source_ids)):
        if manifest[field] != actual:
            errors.append(f"manifest:appended-row-order:{field}")
    pdf_ids = [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"]
    if [s["id"] for s in data["sources"] if s["access_state"] == "pdf_read"] != pdf_ids:
        errors.append("evidence:new-pdf-or-inherited-provenance-change")
    if manifest["inherited_pdf_source_ids"] != pdf_ids:
        errors.append("manifest:inherited-pdf-source-set")
    seeds, research_sources, dispositions = [], [], []
    source_owners, seed_institutions = defaultdict(set), defaultdict(set)
    for group in RESEARCH_KEYS:
        research = bundle["research"][group]
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        dispositions.extend(research["institution_dispositions"])
        local_seeds = {s["key"]: s for s in research["position_seeds"]}
        local_sources = {s["id"] for s in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for d in research["institution_dispositions"]:
            institution, jur, category = d["institution_key"], d["jurisdiction"], d["category"]
            if institution != f"{jur.lower()}_{category}":
                errors.append(f"research:institution-jurisdiction-category:{institution}")
            if d["status"] != ("sampled" if d["seed_keys"] else "deferred") or len(d["seed_keys"]) > 1:
                errors.append(f"research:bounded-sampling-disposition:{institution}")
            assigned_seeds.extend(d["seed_keys"])
            assigned_sources.update(d["source_ids"])
            if not set(d["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{institution}")
            for sid in d["source_ids"]:
                source_owners[sid].add(jur)
            for key in d["seed_keys"]:
                seed_institutions[key].add(institution)
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (jur, d["label"]):
                    errors.append(f"research:seed-institution:{key}")
                    continue
                if not set(seed["source_ids"]).issubset(d["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
        if set(assigned_seeds) != set(local_seeds):
            errors.append(f"research:seed-accounting:{group}")
        if assigned_sources != local_sources:
            errors.append(f"research:source-accounting:{group}")
    for label, rows, key in (("seed", seeds, "key"), ("source", research_sources, "id"),
                             ("institution", dispositions, "institution_key")):
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append(f"research:duplicate-{label}")
    if Counter(d["institution_key"] for d in dispositions) != Counter(SELECTED):
        errors.append("research:32-category-row-accounting")
    for sid, jurisdictions in source_owners.items():
        if len(jurisdictions) != 1:
            errors.append(f"research:cross-jurisdiction-source-ownership:{sid}")
    if research_sources != new_sources:
        errors.append("research:catalog-source-order-or-facts")
    if manifest["selected_institution_keys"] != [d["institution_key"] for d in dispositions]:
        errors.append("manifest:selected-institution-accounting")
    if manifest["reused_body_ids"] != first_seen(REUSED_CONTEXT_IDS.values()):
        errors.append("manifest:reused-body-accounting")
    if manifest["expected_counts"] != computed_counts(data, parent, dispositions, seeds):
        errors.append("manifest:computed-counts-mismatch")
    if len(positions) != len(new_positions) or Counter(s["key"] for s in seeds) != Counter(positions.keys()):
        errors.append("research:seed-position-accounting")
    if {p["key"]: p["id"] for p in new_positions} != FROZEN_POSITION_IDS:
        errors.append("identity:position-id-map-drift")
    seed_map = {s["key"]: s for s in seeds}
    disposition_map = {d["institution_key"]: d for d in dispositions}
    for seed in seeds:
        key = seed["key"]
        context_ids = {FROZEN_CONTEXT_IDS.get(i) for i in seed_institutions.get(key, set())}
        if len(context_ids) != 1 or None in context_ids:
            errors.append(f"identity:shared-head-context-disagreement:{key}")
        context_id = next(iter(context_ids)) if len(context_ids) == 1 else None
        if positions.get(key) != expected_position(seed, context_id):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:role-source-not-read-html:{key}")
        if roles.get(seed["role_type_ids"][0], {}).get("family_id") != seed["family_key"]:
            errors.append(f"research:template-family-mismatch:{key}")
        expected_form = "organisational_job"
        if seed["position_form"] != expected_form:
            errors.append(f"research:position-form-mismatch:{key}")
    expected_new_ids = []
    context_seed_keys = defaultdict(set)
    for d in dispositions:
        institution = d["institution_key"]
        context_id = FROZEN_CONTEXT_IDS.get(institution)
        if not d["seed_keys"]:
            if context_id is not None:
                errors.append(f"identity:deferred-context-minted:{institution}")
            continue
        if institution in REUSED_CONTEXT_IDS:
            old = next((b for b in parent["bodies"] if b["id"] == REUSED_CONTEXT_IDS[institution]), None)
            if old is None or context_id != old["id"] or (d["label"], d["jurisdiction"]) != (old["label"], old["jurisdiction_id"]):
                errors.append(f"identity:inexact-parent-context-reuse:{institution}")
            continue
        if context_id not in expected_new_ids:
            expected_new_ids.append(context_id)
        context_seed_keys[context_id].update(d["seed_keys"])
        expected_body = {
            "id": context_id, "label": d["label"], "jurisdiction_id": d["jurisdiction"],
            "context_kind": "institutional_context", "canonical_entity_id": None, "identity_status": "provisional",
            "source_ids": first_seen(sid for key in d["seed_keys"] for sid in seed_map[key]["source_ids"]),
        }
        if bodies.get(context_id) != expected_body:
            errors.append(f"research:body-projection-mismatch:{institution}")
    if new_body_ids != expected_new_ids:
        errors.append("identity:append-only-context-accounting")
    if set(FROZEN_CONTEXT_IDS) != {d["institution_key"] for d in dispositions if d["status"] == "sampled"}:
        errors.append("identity:sampled-context-map")
    if any(len(keys) != 1 for keys in context_seed_keys.values()):
        errors.append("identity:shared-context-different-heads")
    if Counter(row["institution_key"] for row in sample["rows"]) != Counter(SELECTED):
        errors.append("sample:institution-accounting")
    if len({r["row_id"] for r in sample["rows"]}) != 32:
        errors.append("sample:duplicate-row-id")
    if [(row["row_id"], row["institution_key"]) for row in sample["rows"]] != [
        (f"svc-{number:04d}", d["institution_key"]) for number, d in enumerate(dispositions, 1)
    ]:
        errors.append("sample:stable-row-identity-or-order")
    assigned_positions, assigned_contexts = [], []
    for row in sample["rows"]:
        d = disposition_map.get(row["institution_key"])
        if d is None:
            errors.append(f"sample:unknown-institution:{row['row_id']}")
            continue
        context_id = FROZEN_CONTEXT_IDS.get(row["institution_key"])
        expected = {
            "institution_key": d["institution_key"], "label": d["label"], "jurisdiction_id": d["jurisdiction"],
            "category": d["category"], "disposition": d["status"], "source_ids": d["source_ids"],
            "context_ids": [context_id] if context_id else [],
            "position_ids": [FROZEN_POSITION_IDS.get(key) for key in d["seed_keys"]],
            "canonical_entity_id": None, "gaps": d["gaps"],
        }
        if any(row[key] != value for key, value in expected.items()):
            errors.append(f"sample:disposition-projection-mismatch:{row['row_id']}")
        assigned_positions.extend(row["position_ids"])
        assigned_contexts.extend(row["context_ids"])
    if set(assigned_positions) != set(new_ids):
        errors.append("sample:position-reference-accounting")
    if Counter(assigned_contexts) != Counter(FROZEN_CONTEXT_IDS.values()):
        errors.append("sample:context-reference-accounting")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"])
    if any(title_counts[(p["body_id"], " ".join(p["title"].casefold().split()))] != 1 for p in new_positions):
        errors.append("identity:duplicate-body-title")
    old_contexts = {(b["jurisdiction_id"], b["label"].casefold()) for b in parent["bodies"]}
    if any((b["jurisdiction_id"], b["label"].casefold()) in old_contexts for b in new_bodies):
        errors.append("identity:preexisting-context-duplicated")
    new_context_keys = [(b["jurisdiction_id"], " ".join(b["label"].casefold().split())) for b in new_bodies]
    if len(new_context_keys) != len(set(new_context_keys)):
        errors.append("identity:shared-department-context-duplicated")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        additions = [p for p in new_positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and cell["domain"] == "public_administration"]
        if additions:
            cell["status"] = "sampled"
            cell["record_ids"].extend(p["id"] for p in additions)
            cell["source_ids"] = first_seen(cell["source_ids"] + [e["source_id"] for p in additions for e in p["evidence"]])
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent9-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "service_category_rows": len(bundle["service_sample"]["rows"]),
        "deferred_category_rows": sum(r["disposition"] == "deferred" for r in bundle["service_sample"]["rows"]),
        "all_five_historical_indexes_unchanged": True,
        "actual_parent9_and_inherited_pdf_receipts_validated": True,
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
