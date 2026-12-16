"""Read-only validation of bounded rural, remote and local-authority research.

Governance pools are descriptive aggregates, not counted seats or people.
Scope containment is not delegation or authority. Actual parent-eleven provenance
must pass before any private legacy projection, which is never persisted.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-11.2026-10-07"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-07"
RESEARCH_KEYS = ("east", "south", "territories")
PARENT_JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "NT")
ROLE_KINDS = ("governance_head", "councillor_pool", "administrator_pool", "administrative_head", "local_authority_pool")
ROLE_IDS = ("mayor", "shire_president", "local_administrator", "councillor",
            "local_ceo", "local_general_manager", "local_authority_member")
SELECTION_BASIS = "Bounded rural remote and Indigenous local-governance sampling"
HISTORICAL_FILES = (
    "schema.json", "body-universe.json", "jurisdiction-sample.json",
    "integrity-sample.json", "court-sample.json", "specialist-sample.json",
    "service-sample.json", "local-sample.json",
)
SELECTIONS = {
    "nsw_bourke": ("NSW-BOURKE", "NSW", "council", "nsw_bourke"),
    "vic_buloke": ("VIC-BULOKE", "VIC", "council", "vic_buloke"),
    "qld_aurukun": ("QLD-AURUKUN", "QLD", "council", "qld_aurukun"),
    "tas_central_highlands": ("TAS-CENTRAL-HIGHLANDS", "TAS", "council", "tas_central_highlands"),
    "wa_halls_creek": ("WA-HALLS-CREEK", "WA", "council", "wa_halls_creek"),
    "sa_coober_pedy": ("SA-COOBER-PEDY", "SA", "council", "sa_coober_pedy"),
    "nt_tiwi": ("NT-TIWI", "NT", "council", "nt_tiwi"),
    "nt_central_desert": ("NT-CENTRAL-DESERT", "NT", "council", "nt_central_desert"),
    "nt_milikapiti": ("NT-TIWI", "NT", "local_authority", "nt_tiwi"),
    "nt_yuendumu": ("NT-CENTRAL-DESERT", "NT", "local_authority", "nt_central_desert"),
}
ROLE_BUDGETS = {
    key: (("local_authority_pool",) if row[2] == "local_authority" else
          ("governance_head", "administrator_pool", "administrative_head") if key == "sa_coober_pedy" else
          ("governance_head", "councillor_pool", "administrative_head"))
    for key, row in SELECTIONS.items()
}
SCOPE_NOTES = (
    "Bounded analytical council-area scope, not a gazetted boundary, canonical legal entity or complete council census. "
    "Parent relation records geographic scope only, not authority. Rural, remote and Indigenous sampling contexts are "
    "analytical selection rationales, not official statistical classifications or uniform legal categories."
)
COVERAGE_NEXT_ACTION = (
    "Expand evidence-backed rural, remote and local-authority roles; review geographic and institutional identities "
    "without assuming a uniform council model."
)
# Frozen documentary evidence and identity maps; projections independently
# enforce scope ownership, role budgets, evidence and append-only semantics.
RESEARCH_DIGESTS = {
    "east": "6b5f7a42dd353f672131d30890168f1e9a697651f87acd9efa9b9669b1c68ce7",
    "south": "8a2977dab3f4afef03b316fba8103f839eb949f0ce9b4d23c6ffa6b1526ec8cd",
    "territories": "e6699d97662c04c32bbc88791263ca3f79dc86e63426d30b5ab0178d8ff196ba",
}
MANIFEST_DIGEST = "f2fac7758fc11af14c67d7fb31e6131f6a0fc5e2aaddbfeeac647e5a2b8e161c"
SAMPLE_DIGEST = "6601e668d94b5349fed7fe0cfa802ddd729ed77e86cd2fa817b882f27450e008"
FROZEN_POSITION_IDS = {
    "nsw_bourke_mayor": "gpo-0459",
    "nsw_bourke_councillor_pool": "gpo-0460",
    "nsw_bourke_general_manager": "gpo-0461",
    "vic_buloke_mayor": "gpo-0462",
    "vic_buloke_councillor_pool": "gpo-0463",
    "qld_aurukun_mayor": "gpo-0464",
    "qld_aurukun_councillor_pool": "gpo-0465",
    "qld_aurukun_chief_executive_officer": "gpo-0466",
    "tas_central_highlands_mayor": "gpo-0467",
    "tas_central_highlands_councillor_pool": "gpo-0468",
    "tas_central_highlands_general_manager": "gpo-0469",
    "wa_halls_creek_president": "gpo-0470",
    "wa_halls_creek_councillor_pool": "gpo-0471",
    "wa_halls_creek_chief_executive_officer": "gpo-0472",
    "sa_coober_pedy_principal_administrator": "gpo-0473",
    "sa_coober_pedy_supporting_administrator_pool": "gpo-0474",
    "sa_coober_pedy_chief_executive_officer": "gpo-0475",
    "nt_tiwi_mayor": "gpo-0476",
    "nt_tiwi_councillor_pool": "gpo-0477",
    "nt_tiwi_chief_executive_officer": "gpo-0478",
    "nt_central_desert_president": "gpo-0479",
    "nt_central_desert_councillor_pool": "gpo-0480",
    "nt_central_desert_chief_executive_officer": "gpo-0481",
    "nt_milikapiti_local_authority_pool": "gpo-0482",
    "nt_yuendumu_local_authority_pool": "gpo-0483",
}
FROZEN_CONTEXT_IDS = {
    "nsw_bourke": "gpb-0243", "vic_buloke": "gpb-0244",
    "qld_aurukun": "gpb-0245", "tas_central_highlands": "gpb-0246",
    "wa_halls_creek": "gpb-0247", "sa_coober_pedy": "gpb-0248",
    "nt_tiwi": "gpb-0249", "nt_central_desert": "gpb-0250",
    "nt_milikapiti": "gpb-0251", "nt_yuendumu": "gpb-0252",
}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch12_actual_parent11", PARENT / "validate_batch.py")
core = import_file("spine_batch12_legacy_core", CORE / "validate.py")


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
             "rural_sample": "rural-sample.json",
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
        "added_sources", "added_jurisdictions", "added_coverage_cells", "selected_institution_rows",
        "selected_council_rows", "selected_local_authority_rows", "full_sample_rows", "partial_sample_rows", "deferred_rows",
    )} | {
        "sources_by_access": obj({state: count for state in ("html_read", "discovery_only", "unavailable", "pdf_read")}),
        "added_positions_by_parent_jurisdiction": obj({jur: count for jur in PARENT_JURISDICTIONS}),
        "added_positions_by_family": obj({"local": count}),
        "added_positions_by_form": obj({form: count for form in ("office", "organisational_job", "aggregate")}),
        "added_positions_by_role_kind": obj({kind: count for kind in ROLE_KINDS}),
    })
    return obj({
        "batch_id": {"const": "government-positions-batch-12"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 14, 14), "selected_institution_keys": strings(10, 10),
        "added_position_ids": strings(), "added_body_ids": strings(), "reused_body_ids": strings(0, 0),
        "added_jurisdiction_ids": strings(8, 8), "added_source_ids": strings(),
        "inherited_pdf_source_ids": strings(3, 3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({key: text for key in (
            "body_universe", "jurisdiction_sample", "integrity_sample", "court_sample", "specialist_sample",
            "service_sample", "local_sample", "rural_sample")}),
        "limits": text,
    })


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    scope = {"enum": first_seen(s[0] for s in SELECTIONS.values())}
    parent = {"enum": list(PARENT_JURISDICTIONS)}
    selection_kind = {"enum": ["council", "local_authority"]}
    owner = {"enum": [key for key, row in SELECTIONS.items() if row[2] == "council"]}
    role_budget = array({"enum": list(ROLE_KINDS)}, 1, 3)
    status = {"enum": ["full_sample", "partial_sample", "deferred"]}
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": scope,
        "family_key": {"const": "local"}, "role_type_ids": array({"enum": list(ROLE_IDS)}, 1, 1),
        "role_kind": {"enum": list(ROLE_KINDS)}, "cardinality_kind": {"enum": ["singleton", "pool"]},
        "position_form": {"enum": ["office", "organisational_job", "aggregate"]},
        "pool_boundary": {"anyOf": [text, {"type": "null"}]},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": list(SELECTIONS)}, "label": text, "parent_jurisdiction": parent,
        "scope_id": scope, "selection_kind": selection_kind, "scope_owner_key": owner,
        "sampling_context": text, "role_budget": role_budget, "status": status,
        "source_ids": strings(1), "scope_source_ids": strings(1), "seed_keys": strings(0, 3),
        "gaps": strings(1), "selection_basis": {"const": SELECTION_BASIS},
    })
    research = obj({"sources": array(source, 1), "position_seeds": array(seed),
                    "institution_dispositions": array(disposition, 1)})
    row = obj({
        "row_id": {"type": "string", "pattern": "^rgs-[0-9]{4}$"},
        "institution_key": {"enum": list(SELECTIONS)}, "label": text, "parent_jurisdiction_id": parent,
        "scope_id": scope, "selection_kind": selection_kind, "scope_owner_key": owner,
        "sampling_context": text, "role_budget": role_budget, "disposition": status,
        "source_ids": strings(1), "context_ids": strings(0, 1), "position_ids": strings(0, 3),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": {"const": "rural-remote-local-governance-batch-12"}, "observed_on": {"const": OBSERVED_ON},
        "universe_status": {"const": "bounded_governance_selection_not_exhaustive"}, "selection_rule": text,
        "parent_jurisdiction_ids": array(parent, 7, 7), "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"}, "rows": array(row, 10, 10),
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
        "rural_sample": sample, "manifest": manifest_schema(),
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
        "jurisdiction_id": seed["jurisdiction"], "government_level": "local",
        "role_type_ids": seed["role_type_ids"], "function_facets": ["local_government"],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": seed["pool_boundary"],
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def expected_scope(disposition):
    return {
        "id": disposition["scope_id"], "label": disposition["label"] + " — local-government research scope",
        "level": "local", "parent_id": disposition["parent_jurisdiction"],
        "parent_relation": "scope_containment_not_authority", "notes": SCOPE_NOTES,
        "source_ids": disposition["scope_source_ids"],
    }


def expected_cells(disposition, positions, domains, dispositions):
    ids = [p["id"] for p in positions if p["jurisdiction_id"] == disposition["scope_id"]]
    scope_sources = [sid for d in dispositions if d["scope_id"] == disposition["scope_id"] for sid in d["scope_source_ids"]]
    sources = first_seen(scope_sources + [
        e["source_id"] for p in positions if p["id"] in ids for e in p["evidence"]])
    return [{
        "jurisdiction_id": disposition["scope_id"], "domain": domain,
        "status": ("sampled" if ids else "route_only") if domain == "local_government" else "not_surveyed",
        "record_ids": ids if domain == "local_government" else [],
        "source_ids": sources if domain == "local_government" else [],
        "denominator": None, "completion_percentage": None, "next_action": COVERAGE_NEXT_ACTION,
    } for domain in domains]


def computed_counts(data, parent, dispositions, seeds):
    parent_by_scope = {s[0]: s[1] for s in SELECTIONS.values() if s[0]}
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
        "selected_institution_rows": len(dispositions),
        "selected_council_rows": sum(d["selection_kind"] == "council" for d in dispositions),
        "selected_local_authority_rows": sum(d["selection_kind"] == "local_authority" for d in dispositions),
        "full_sample_rows": sum(d["status"] == "full_sample" for d in dispositions),
        "partial_sample_rows": sum(d["status"] == "partial_sample" for d in dispositions),
        "deferred_rows": sum(d["status"] == "deferred" for d in dispositions),
        "sources_by_access": {s: sum(r["access_state"] == s for r in data["sources"])
                              for s in ("html_read", "discovery_only", "unavailable", "pdf_read")},
        "added_positions_by_parent_jurisdiction": {j: sum(parent_by_scope[s["jurisdiction"]] == j for s in seeds)
                                                   for j in PARENT_JURISDICTIONS},
        "added_positions_by_family": {"local": len(seeds)},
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
    data, manifest, sample = bundle["catalog"], bundle["manifest"], bundle["rural_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:rural-sample-changed")
    for name in HISTORICAL_FILES:
        if (HERE / name).read_bytes() != (PARENT / name).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{name}")
    for table in ("positions", "bodies", "sources", "jurisdictions", "coverage"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "bodies", "sources", "jurisdictions", "coverage"} and data.get(key) != parent.get(key):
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
    new_positions, new_bodies, new_sources, new_scopes = (
        data[t][len(parent[t]):] for t in ("positions", "bodies", "sources", "jurisdictions"))
    positions = {r["key"]: r for r in new_positions}
    bodies, sources, roles = ({r["id"]: r for r in rows}
                             for rows in (new_bodies, new_sources, data["role_types"]))
    new_ids, new_body_ids, new_source_ids, new_scope_ids = (
        [r["id"] for r in rows] for rows in (new_positions, new_bodies, new_sources, new_scopes))
    for field, actual in (("added_position_ids", new_ids), ("added_body_ids", new_body_ids),
                          ("added_source_ids", new_source_ids), ("added_jurisdiction_ids", new_scope_ids)):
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
            if (d["scope_id"], d["parent_jurisdiction"], d["selection_kind"], d["scope_owner_key"]) != SELECTIONS[institution]:
                errors.append(f"research:institution-scope-parent-selection:{institution}")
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
                source_owners[sid].add(d["parent_jurisdiction"])
            role_kinds = []
            for key in d["seed_keys"]:
                seed_institutions[key].add(institution)
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (d["scope_id"], d["label"]):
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
        errors.append("research:10-selection-row-accounting-or-order")
    for sid, jurisdictions in source_owners.items():
        if len(jurisdictions) != 1:
            errors.append(f"research:cross-parent-jurisdiction-source-ownership:{sid}")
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
            errors.append(f"identity:seed-council-context:{key}")
        if positions.get(key) != expected_position(seed, context_id):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:role-source-not-read-html:{key}")
        if roles.get(seed["role_type_ids"][0], {}).get("family_id") != "local":
            errors.append(f"research:template-family-mismatch:{key}")
        allowed = {
            "governance_head": ({"mayor", "shire_president", "local_administrator"}, "singleton", "office"),
            "administrator_pool": ({"local_administrator"}, "pool", "aggregate"),
            "local_authority_pool": ({"local_authority_member"}, "pool", "aggregate"),
            "councillor_pool": ({"councillor"}, "pool", "aggregate"),
            "administrative_head": ({"local_ceo", "local_general_manager"}, "singleton", "organisational_job"),
        }
        templates, cardinality, form = allowed[seed["role_kind"]]
        if seed["role_type_ids"][0] not in templates or (seed["cardinality_kind"], seed["position_form"]) != (cardinality, form):
            errors.append(f"research:role-kind-cardinality-form:{key}")
        if (seed["pool_boundary"] is not None) != (cardinality == "pool"):
            errors.append(f"research:pool-boundary-kind:{key}")
    expected_bodies, expected_scopes = [], []
    for d in dispositions:
        institution = d["institution_key"]
        if d["selection_kind"] == "council":
            expected_scopes.append(expected_scope(d))
        context_id = FROZEN_CONTEXT_IDS.get(institution)
        if not d["seed_keys"]:
            if context_id is not None:
                errors.append(f"identity:unseeded-context-minted:{institution}")
            continue
        expected_bodies.append({
            "id": context_id, "label": d["label"], "jurisdiction_id": d["scope_id"],
            "context_kind": "institutional_context", "canonical_entity_id": None, "identity_status": "provisional",
            "source_ids": first_seen(d["scope_source_ids"] + [sid for key in d["seed_keys"] for sid in seed_map[key]["source_ids"]]),
        })
    if new_bodies != expected_bodies:
        errors.append("research:body-projection-mismatch-or-order")
    if new_scopes != expected_scopes or new_scope_ids != [s[0] for s in SELECTIONS.values() if s[2] == "council"]:
        errors.append("research:scope-projection-mismatch-or-order")
    if set(FROZEN_CONTEXT_IDS) != {d["institution_key"] for d in dispositions if d["seed_keys"]}:
        errors.append("identity:sampled-context-map")
    if len(set(FROZEN_CONTEXT_IDS.values())) != len(FROZEN_CONTEXT_IDS):
        errors.append("identity:shared-context-between-councils")
    if [(r["row_id"], r["institution_key"]) for r in sample["rows"]] != [
        (f"rgs-{number:04d}", key) for number, key in enumerate(SELECTIONS, 1)
    ]:
        errors.append("sample:stable-row-identity-or-order")
    if sample["parent_jurisdiction_ids"] != list(PARENT_JURISDICTIONS):
        errors.append("sample:parent-jurisdiction-order")
    assigned_positions, assigned_contexts = [], []
    for row in sample["rows"]:
        d = disposition_map.get(row["institution_key"])
        if d is None:
            errors.append(f"sample:unknown-institution:{row['row_id']}")
            continue
        context_id = FROZEN_CONTEXT_IDS.get(row["institution_key"])
        expected = {
            "institution_key": d["institution_key"], "label": d["label"], "parent_jurisdiction_id": d["parent_jurisdiction"],
            "scope_id": d["scope_id"], "selection_kind": d["selection_kind"], "scope_owner_key": d["scope_owner_key"],
            "sampling_context": d["sampling_context"], "role_budget": d["role_budget"], "disposition": d["status"],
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
        errors.append("identity:duplicate-council-context")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for d in dispositions:
        if d["selection_kind"] == "council":
            expected_coverage.extend(expected_cells(d, new_positions, data["domains"], dispositions))
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent11-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "new_local_scopes": len(bundle["manifest"]["added_jurisdiction_ids"]),
        "rural_selection_rows": len(bundle["rural_sample"]["rows"]),
        "local_authority_rows": sum(r["selection_kind"] == "local_authority" for r in bundle["rural_sample"]["rows"]),
        "deferred_rows": sum(r["disposition"] == "deferred" for r in bundle["rural_sample"]["rows"]),
        "all_seven_historical_indexes_unchanged": True,
        "actual_parent11_and_inherited_pdf_receipts_validated": True,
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
