"""Read-only validation of bounded public frontline-institution research.

Government status needs explicit institution-level evidence, not a public-sounding
name or funding alone. Deputy pools are uncounted descriptive aggregates.
Actual parent-twelve provenance must pass before a private legacy projection.
"""

import copy
import hashlib
import importlib.util
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-12.2026-10-07"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-07"
RESEARCH_KEYS = ("health", "schools", "emergency")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
SECTORS = ("health", "education", "emergency")
ROLE_KINDS = ("service_head", "school_head", "school_deputy_pool", "emergency_head")
ROLE_IDS = ("hospital_ceo", "school_principal", "school_deputy", "emergency_commissioner")
FACETS = {"public_institutions": "service_delivery", "defence_security": "defence"}
DOMAINS = {"public_institutions": "service_delivery", "defence_security": "defence_security"}
SELECTION_BASIS = "Bounded frontline-service institution leadership sampling"
HISTORICAL_FILES = (
    "schema.json", "body-universe.json", "jurisdiction-sample.json",
    "integrity-sample.json", "court-sample.json", "specialist-sample.json",
    "service-sample.json", "local-sample.json", "rural-sample.json",
)
SELECTIONS = {
    "nsw_sydney_lhd": ("NSW", "health", "health_service_provider", "public_institutions"),
    "vic_rch": ("VIC", "health", "public_hospital", "public_institutions"),
    "qld_cairns_hhs": ("QLD", "health", "health_service_provider", "public_institutions"),
    "act_chs": ("ACT", "health", "health_service_provider", "public_institutions"),
    "wa_perth_modern": ("WA", "education", "government_school", "public_institutions"),
    "sa_adelaide_high": ("SA", "education", "government_school", "public_institutions"),
    "tas_hobart_college": ("TAS", "education", "government_school", "public_institutions"),
    "nt_darwin_high": ("NT", "education", "government_school", "public_institutions"),
    "nsw_frnsw": ("NSW", "emergency", "emergency_service", "defence_security"),
    "qld_qas": ("QLD", "emergency", "emergency_service", "defence_security"),
    "sa_mfs": ("SA", "emergency", "emergency_service", "defence_security"),
    "act_fire_rescue": ("ACT", "emergency", "emergency_service", "defence_security"),
}
ROLE_BUDGETS = {
    key: (("service_head",) if row[1] == "health" else
          ("school_head", "school_deputy_pool") if row[1] == "education" else ("emergency_head",))
    for key, row in SELECTIONS.items()
}
COVERAGE_NEXT_ACTION = (
    "Expand institution-level role evidence; distinguish service sites, providers and operational bodies "
    "without claiming a complete establishment."
)
# Frozen source notes plus independently checked institutional identity facts.
RESEARCH_DIGESTS = {
    "health": "bb988e90b40f5906445ed08da6677cafcf339da7af6bea5a2e03f2b3952482a5",
    "schools": "8a468dc408f1ce29d26c700b443b9db77a4b8ff39a145175323543814fefd688",
    "emergency": "bb115f8cf2eb55109fdbf831bd647d1736994d9cc095897859f02637b52722c2",
}
MANIFEST_DIGEST = "c4f478ef5df525cc52c2d047624d8aae34ea35b2be817f4f1e256b41f7ce8de4"
SAMPLE_DIGEST = "9871ad96b14dc10c16560dfbd93ef2ba769f46095b2248f93413ea69c83e2403"
FROZEN_POSITION_IDS = {
    "nsw_sydney_lhd_chief_executive": "gpo-0484",
    "vic_rch_chief_executive_officer": "gpo-0485",
    "qld_cairns_hhs_chief_executive": "gpo-0486",
    "act_chs_chief_executive_officer": "gpo-0487",
    "wa_perth_modern_principal": "gpo-0488",
    "sa_adelaide_high_principal": "gpo-0489",
    "sa_adelaide_high_deputy_pool": "gpo-0490",
    "tas_hobart_college_principal": "gpo-0491",
    "nt_darwin_high_principal": "gpo-0492",
    "nsw_frnsw_head": "gpo-0493",
    "qld_qas_head": "gpo-0494",
    "sa_mfs_head": "gpo-0495",
    "act_fire_rescue_head": "gpo-0496",
}
FROZEN_CONTEXT_IDS = {
    "nsw_sydney_lhd": "gpb-0253", "vic_rch": "gpb-0254",
    "qld_cairns_hhs": "gpb-0255", "act_chs": "gpb-0256",
    "wa_perth_modern": "gpb-0257", "sa_adelaide_high": "gpb-0258",
    "tas_hobart_college": "gpb-0259", "nt_darwin_high": "gpb-0260",
    "nsw_frnsw": "gpb-0261", "qld_qas": "gpb-0262",
    "sa_mfs": "gpb-0263", "act_fire_rescue": "gpb-0264",
}
FROZEN_CONTEXT_FACTS = {
    "nsw_sydney_lhd": {
        "label": "Sydney Local Health District",
        "scope_source_ids": ["b13-health-slhd-organisation", "b13-health-nsw-health-structure",
                             "b13-health-nsw-district-directory", "b13-health-slhd-nsw-profile"],
    },
    "vic_rch": {"label": "The Royal Children's Hospital", "scope_source_ids": ["b13-health-rch-about"]},
    "qld_cairns_hhs": {
        "label": "Cairns and Hinterland Hospital and Health Service",
        "scope_source_ids": ["b13-health-cairns-services", "b13-health-cairns-about", "b13-health-cairns-public-body"],
    },
    "act_chs": {
        "label": "Canberra Health Services",
        "scope_source_ids": ["b13-health-chs-about", "b13-health-chs-act-directorates", "b13-health-chs-governance"],
    },
    "wa_perth_modern": {"label": "Perth Modern School", "scope_source_ids": ["b13-schools-perth-public-context"]},
    "sa_adelaide_high": {"label": "Adelaide High School", "scope_source_ids": ["b13-schools-adelaide-team"]},
    "tas_hobart_college": {
        "label": "Hobart College",
        "scope_source_ids": ["b13-schools-hobart-course-guide", "b13-schools-hobart-department-context"],
    },
    "nt_darwin_high": {"label": "Darwin High School", "scope_source_ids": ["b13-schools-darwin-public-context"]},
    "nsw_frnsw": {"label": "Fire and Rescue NSW", "scope_source_ids": ["b13-emergency-nsw-public"]},
    "qld_qas": {"label": "Queensland Ambulance Service", "scope_source_ids": ["b13-emergency-qld-structure"]},
    "sa_mfs": {
        "label": "South Australian Metropolitan Fire Service",
        "scope_source_ids": ["b13-emergency-sa-public", "b13-emergency-sa-directory"],
    },
    "act_fire_rescue": {"label": "ACT Fire & Rescue", "scope_source_ids": ["b13-emergency-act-public"]},
}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch13_actual_parent12", PARENT / "validate_batch.py")
core = import_file("spine_batch13_legacy_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bundle():
    files = {"schema": "schema.json", "catalog": "catalog.json", "universe": "body-universe.json",
             "sample": "jurisdiction-sample.json", "integrity_sample": "integrity-sample.json",
             "court_sample": "court-sample.json", "specialist_sample": "specialist-sample.json",
             "service_sample": "service-sample.json", "local_sample": "local-sample.json",
             "rural_sample": "rural-sample.json", "frontline_sample": "frontline-sample.json",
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


def strings(minimum=0, maximum=None):
    return array({"type": "string", "minLength": 1}, minimum, maximum)


def expected_catalog_schema():
    return parent_validator.expected_catalog_schema()


def manifest_schema():
    text = {"type": "string", "minLength": 1}
    count = {"type": "integer", "minimum": 0}
    file_hash = obj({"path": text, "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}})
    counts = obj({key: count for key in (
        "positions", "identifiable_positions", "position_pools", "role_templates", "institutional_contexts",
        "jurisdictions", "coverage_cells", "sources", "added_positions", "added_bodies", "reused_bodies",
        "added_sources", "added_jurisdictions", "added_coverage_cells", "updated_coverage_cells",
        "selected_institution_rows", "full_sample_rows", "partial_sample_rows", "deferred_rows",
    )} | {
        "sources_by_access": obj({state: count for state in ("html_read", "discovery_only", "unavailable", "pdf_read")}),
        "added_positions_by_jurisdiction": obj({jur: count for jur in JURISDICTIONS}),
        "added_positions_by_sector": obj({sector: count for sector in SECTORS}),
        "added_positions_by_family": obj({family: count for family in FACETS}),
        "added_positions_by_form": obj({form: count for form in ("office", "organisational_job", "aggregate")}),
        "added_positions_by_role_kind": obj({kind: count for kind in ROLE_KINDS}),
    })
    return obj({
        "batch_id": {"const": "government-positions-batch-13"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 15, 15), "selected_institution_keys": strings(12, 12),
        "added_position_ids": strings(), "added_body_ids": strings(), "reused_body_ids": strings(0, 0),
        "added_source_ids": strings(), "added_jurisdiction_ids": strings(0, 0),
        "inherited_pdf_source_ids": strings(3, 3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({key: text for key in (
            "body_universe", "jurisdiction_sample", "integrity_sample", "court_sample", "specialist_sample",
            "service_sample", "local_sample", "rural_sample", "frontline_sample")}),
        "limits": text,
    })

def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    jurisdiction = {"enum": list(JURISDICTIONS)}
    sector = {"enum": list(SECTORS)}
    kind = {"enum": ["health_service_provider", "public_hospital", "government_school", "emergency_service"]}
    role_budget = array({"enum": list(ROLE_KINDS)}, 1, 2)
    status = {"enum": ["full_sample", "partial_sample", "deferred"]}
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"enum": list(FACETS)}, "role_type_ids": array({"enum": list(ROLE_IDS)}, 1, 1),
        "role_kind": {"enum": list(ROLE_KINDS)}, "cardinality_kind": {"enum": ["singleton", "pool"]},
        "position_form": {"enum": ["office", "organisational_job", "aggregate"]},
        "pool_boundary": {"anyOf": [text, {"type": "null"}]},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": list(SELECTIONS)}, "label": text, "jurisdiction": jurisdiction,
        "sector": sector, "institution_kind": kind, "role_budget": role_budget, "status": status,
        "source_ids": strings(1), "scope_source_ids": strings(1), "seed_keys": strings(0, 2),
        "gaps": strings(1), "selection_basis": {"const": SELECTION_BASIS},
    })
    research = obj({"sources": array(source, 1), "position_seeds": array(seed),
                    "institution_dispositions": array(disposition, 1)})
    row = obj({
        "row_id": {"type": "string", "pattern": "^fls-[0-9]{4}$"},
        "institution_key": {"enum": list(SELECTIONS)}, "label": text, "jurisdiction_id": jurisdiction,
        "sector": sector, "institution_kind": kind, "role_budget": role_budget, "disposition": status,
        "source_ids": strings(1), "scope_source_ids": strings(1),
        "context_ids": strings(0, 1), "position_ids": strings(0, 2),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": {"const": "frontline-service-institutions-batch-13"}, "observed_on": {"const": OBSERVED_ON},
        "universe_status": {"const": "bounded_institution_selection_not_exhaustive"}, "selection_rule": text,
        "jurisdiction_ids": array(jurisdiction, 8, 8), "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"}, "rows": array(row, 12, 12),
    })
    return obj({
        "schema": {"const": catalog_schema}, "catalog": catalog_schema,
        "universe": {"const": read_json(PARENT / "body-universe.json")},
        "sample": {"const": read_json(PARENT / "jurisdiction-sample.json")},
        "integrity_sample": {"const": read_json(PARENT / "integrity-sample.json")},
        "court_sample": {"const": read_json(PARENT / "court-sample.json")},
        "specialist_sample": {"const": read_json(PARENT / "specialist-sample.json")},
        "service_sample": {"const": read_json(PARENT / "service-sample.json")},
        "local_sample": {"const": read_json(PARENT / "local-sample.json")},
        "rural_sample": {"const": read_json(PARENT / "rural-sample.json")},
        "frontline_sample": sample, "manifest": manifest_schema(),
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
        "record_kind": "position_pool" if seed["cardinality_kind"] == "pool" else "identifiable_position",
        "position_form": seed["position_form"], "body_id": body_id,
        "jurisdiction_id": seed["jurisdiction"],
        "government_level": "territory" if seed["jurisdiction"] in {"ACT", "NT"} else "state",
        "role_type_ids": seed["role_type_ids"], "function_facets": [FACETS[seed["family_key"]]],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": seed["pool_boundary"],
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def expected_coverage(parent, positions, dispositions):
    coverage = copy.deepcopy(parent["coverage"])
    for cell in coverage:
        additions = [p for p in positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and {"hospital_ceo": "service_delivery", "school_principal": "service_delivery",
                          "school_deputy": "service_delivery", "emergency_commissioner": "defence_security"}.get(
                              p["role_type_ids"][0]) == cell["domain"]]
        if not additions:
            continue
        selected = [d for d in dispositions if d["seed_keys"] and d["jurisdiction"] == cell["jurisdiction_id"]
                    and DOMAINS[SELECTIONS[d["institution_key"]][3]] == cell["domain"]]
        scope_sources = [sid for d in selected for sid in d["scope_source_ids"]]
        role_sources = [e["source_id"] for p in additions for e in p["evidence"]]
        cell["status"] = "sampled"
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = first_seen(cell["source_ids"] + scope_sources + role_sources)
        cell["next_action"] = COVERAGE_NEXT_ACTION
    return coverage


def computed_counts(data, parent, dispositions, seeds):
    sector_by_seed = {key: d["sector"] for d in dispositions for key in d["seed_keys"]}
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "jurisdictions": len(data["jurisdictions"]), "coverage_cells": len(data["coverage"]),
        "sources": len(data["sources"]), "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]), "reused_bodies": 0,
        "added_sources": len(data["sources"]) - len(parent["sources"]),
        "added_jurisdictions": len(data["jurisdictions"]) - len(parent["jurisdictions"]),
        "added_coverage_cells": len(data["coverage"]) - len(parent["coverage"]),
        "updated_coverage_cells": sum(a != b for a, b in zip(parent["coverage"], data["coverage"])),
        "selected_institution_rows": len(dispositions),
        "full_sample_rows": sum(d["status"] == "full_sample" for d in dispositions),
        "partial_sample_rows": sum(d["status"] == "partial_sample" for d in dispositions),
        "deferred_rows": sum(d["status"] == "deferred" for d in dispositions),
        "sources_by_access": {s: sum(r["access_state"] == s for r in data["sources"])
                              for s in ("html_read", "discovery_only", "unavailable", "pdf_read")},
        "added_positions_by_jurisdiction": {j: sum(s["jurisdiction"] == j for s in seeds) for j in JURISDICTIONS},
        "added_positions_by_sector": {sector: sum(sector_by_seed.get(s["key"]) == sector for s in seeds) for sector in SECTORS},
        "added_positions_by_family": {family: sum(s["family_key"] == family for s in seeds) for family in FACETS},
        "added_positions_by_form": {f: sum(s["position_form"] == f for s in seeds)
                                    for f in ("office", "organisational_job", "aggregate")},
        "added_positions_by_role_kind": {k: sum(s["role_kind"] == k for s in seeds) for k in ROLE_KINDS},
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
    data, manifest, sample = bundle["catalog"], bundle["manifest"], bundle["frontline_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:frontline-sample-changed")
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
    for table in ("positions", "bodies", "sources", "role_types", "jurisdictions"):
        ids = [r["id"] for r in data[table]]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate:{table}")
    if errors:
        return errors
    new_positions, new_bodies, new_sources = (
        data[t][len(parent[t]):] for t in ("positions", "bodies", "sources"))
    positions = {r["key"]: r for r in new_positions}
    bodies, sources, roles = ({r["id"]: r for r in rows}
                             for rows in (new_bodies, new_sources, data["role_types"]))
    new_ids, new_body_ids, new_source_ids = (
        [r["id"] for r in rows] for rows in (new_positions, new_bodies, new_sources))
    for field, actual in (("added_position_ids", new_ids), ("added_body_ids", new_body_ids),
                          ("added_source_ids", new_source_ids)):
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
        local_sources = {s["id"]: s for s in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for d in research["institution_dispositions"]:
            institution = d["institution_key"]
            if (d["jurisdiction"], d["sector"], d["institution_kind"]) != SELECTIONS[institution][:3]:
                errors.append(f"research:institution-jurisdiction-sector-kind:{institution}")
            if {"label": d["label"], "scope_source_ids": d["scope_source_ids"]} != FROZEN_CONTEXT_FACTS.get(institution):
                errors.append(f"identity:frozen-public-institution-context:{institution}")
            budget = ROLE_BUDGETS[institution]
            if d["role_budget"] != list(budget):
                errors.append(f"research:frozen-role-budget:{institution}")
            expected_status = "deferred" if not d["seed_keys"] else "full_sample" if len(d["seed_keys"]) == len(budget) else "partial_sample"
            if d["status"] != expected_status or len(d["seed_keys"]) > len(budget):
                errors.append(f"research:bounded-sampling-disposition:{institution}")
            if any(sid not in local_sources or local_sources[sid]["access_state"] != "html_read"
                   for sid in d["scope_source_ids"]):
                errors.append(f"evidence:scope-source-not-read-html:{institution}")
            assigned_seeds.extend(d["seed_keys"])
            assigned_sources.update(d["source_ids"])
            if not set(d["source_ids"]).issubset(local_sources) or not set(d["scope_source_ids"]).issubset(d["source_ids"]):
                errors.append(f"research:foreign-source:{institution}")
            for sid in d["source_ids"]:
                source_owners[sid].add(d["jurisdiction"])
            role_kinds = []
            for key in d["seed_keys"]:
                seed_institutions[key].add(institution)
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"], seed["family_key"]) != (d["jurisdiction"], d["label"], SELECTIONS[institution][3]):
                    errors.append(f"research:seed-institution:{key}")
                    continue
                role_kinds.append(seed["role_kind"])
                if not set(seed["source_ids"]).issubset(d["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
            if len(role_kinds) != len(set(role_kinds)):
                errors.append(f"research:duplicate-role-kind:{institution}")
            if not set(role_kinds).issubset(budget):
                errors.append(f"research:role-outside-institution-budget:{institution}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:seed-accounting:{group}")
        if assigned_sources != set(local_sources):
            errors.append(f"research:source-accounting:{group}")
    for label, rows, key in (("seed", seeds, "key"), ("source", research_sources, "id"),
                             ("institution", dispositions, "institution_key")):
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append(f"research:duplicate-{label}")
    if [d["institution_key"] for d in dispositions] != list(SELECTIONS):
        errors.append("research:12-selection-row-accounting-or-order")
    for sid, jurisdictions in source_owners.items():
        if len(jurisdictions) != 1:
            errors.append(f"research:cross-jurisdiction-source-ownership:{sid}")
    if research_sources != new_sources:
        errors.append("research:catalog-source-order-or-facts")
    if manifest["selected_institution_keys"] != [d["institution_key"] for d in dispositions]:
        errors.append("manifest:selected-institution-accounting")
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
        institutions = seed_institutions.get(key, set())
        context_id = FROZEN_CONTEXT_IDS.get(next(iter(institutions))) if len(institutions) == 1 else None
        if len(institutions) != 1 or context_id is None:
            errors.append(f"identity:seed-institution-context:{key}")
        if positions.get(key) != expected_position(seed, context_id):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:role-source-not-read-html:{key}")
        if roles.get(seed["role_type_ids"][0], {}).get("family_id") != seed["family_key"]:
            errors.append(f"research:template-family-mismatch:{key}")
        allowed = {
            "service_head": ({"hospital_ceo"}, "singleton", "organisational_job"),
            "school_head": ({"school_principal"}, "singleton", "organisational_job"),
            "school_deputy_pool": ({"school_deputy"}, "pool", "aggregate"),
            "emergency_head": ({"emergency_commissioner"}, "singleton", "office"),
        }
        templates, cardinality, form = allowed[seed["role_kind"]]
        if seed["role_type_ids"][0] not in templates or (seed["cardinality_kind"], seed["position_form"]) != (cardinality, form):
            errors.append(f"research:role-kind-cardinality-form:{key}")
        if (seed["pool_boundary"] is not None) != (cardinality == "pool"):
            errors.append(f"research:pool-boundary-kind:{key}")
        if seed["role_kind"] == "school_deputy_pool" and (
            not re.search(r"\bdeputy principals?\b", seed["title"], flags=re.I)
            or re.search(r"\b(?:assistant|associate)\b", seed["title"], flags=re.I)
        ):
            errors.append(f"research:school-deputy-category-not-exact:{key}")
    expected_bodies = []
    for d in dispositions:
        institution = d["institution_key"]
        context_id = FROZEN_CONTEXT_IDS.get(institution)
        if not d["seed_keys"]:
            if context_id is not None:
                errors.append(f"identity:unseeded-context-minted:{institution}")
            continue
        expected_bodies.append({
            "id": context_id, "label": d["label"], "jurisdiction_id": d["jurisdiction"],
            "context_kind": "institutional_context", "canonical_entity_id": None, "identity_status": "provisional",
            "source_ids": first_seen(d["scope_source_ids"] + [sid for key in d["seed_keys"] for sid in seed_map[key]["source_ids"]]),
        })
    if new_bodies != expected_bodies:
        errors.append("research:body-projection-mismatch-or-order")
    if set(FROZEN_CONTEXT_IDS) != {d["institution_key"] for d in dispositions if d["seed_keys"]}:
        errors.append("identity:sampled-context-map")
    if set(FROZEN_CONTEXT_FACTS) != set(SELECTIONS):
        errors.append("identity:public-context-facts-accounting")
    if len(set(FROZEN_CONTEXT_IDS.values())) != len(FROZEN_CONTEXT_IDS):
        errors.append("identity:site-operator-context-collapse")
    if [(r["row_id"], r["institution_key"]) for r in sample["rows"]] != [
        (f"fls-{number:04d}", key) for number, key in enumerate(SELECTIONS, 1)
    ]:
        errors.append("sample:stable-row-identity-or-order")
    if sample["jurisdiction_ids"] != list(JURISDICTIONS):
        errors.append("sample:jurisdiction-order")
    assigned_positions, assigned_contexts = [], []
    for row in sample["rows"]:
        d = disposition_map.get(row["institution_key"])
        if d is None:
            errors.append(f"sample:unknown-institution:{row['row_id']}")
            continue
        context_id = FROZEN_CONTEXT_IDS.get(row["institution_key"])
        expected = {
            "institution_key": d["institution_key"], "label": d["label"], "jurisdiction_id": d["jurisdiction"],
            "sector": d["sector"], "institution_kind": d["institution_kind"],
            "scope_source_ids": d["scope_source_ids"], "role_budget": d["role_budget"], "disposition": d["status"],
            "source_ids": d["source_ids"], "context_ids": [context_id] if context_id else [],
            "position_ids": [FROZEN_POSITION_IDS.get(key) for key in d["seed_keys"]],
            "canonical_entity_id": None, "gaps": d["gaps"],
        }
        if any(row[key] != value for key, value in expected.items()):
            errors.append(f"sample:disposition-projection-mismatch:{row['row_id']}")
        assigned_positions.extend(row["position_ids"])
        assigned_contexts.extend(row["context_ids"])
    if Counter(assigned_positions) != Counter(new_ids):
        errors.append("sample:position-reference-accounting")
    if Counter(assigned_contexts) != Counter(new_body_ids):
        errors.append("sample:context-reference-accounting")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"])
    if any(title_counts[(p["body_id"], " ".join(p["title"].casefold().split()))] != 1 for p in new_positions):
        errors.append("identity:duplicate-body-title")
    context_keys = [(b["jurisdiction_id"], " ".join(b["label"].casefold().split())) for b in data["bodies"]]
    if len(context_keys) != len(set(context_keys)):
        errors.append("identity:duplicate-institutional-context")
    if data["coverage"] != expected_coverage(parent, new_positions, dispositions):
        errors.append("coverage:non-additive-or-unexpected-change")
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent12-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "frontline_selection_rows": len(bundle["frontline_sample"]["rows"]),
        "partial_rows": sum(r["disposition"] == "partial_sample" for r in bundle["frontline_sample"]["rows"]),
        "deferred_rows": sum(r["disposition"] == "deferred" for r in bundle["frontline_sample"]["rows"]),
        "all_eight_historical_indexes_unchanged": True,
        "actual_parent12_and_inherited_pdf_receipts_validated": True,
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
