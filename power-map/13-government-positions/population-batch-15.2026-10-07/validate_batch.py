"""Read-only validation of a bounded hospital and emergency leadership tranche.

Inherited research and PDF receipts are checked through the real parent bundle
before a private compatibility copy enters the generic semantic validator. A
source-described job is not a person, staffing count, legal rank or power.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-14.2026-10-07"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-07"
HISTORICAL_KEYS = {
    "schema": "schema.json", "universe": "body-universe.json",
    "sample": "jurisdiction-sample.json", "integrity_sample": "integrity-sample.json",
    "court_sample": "court-sample.json", "specialist_sample": "specialist-sample.json",
    "service_sample": "service-sample.json", "local_sample": "local-sample.json",
    "rural_sample": "rural-sample.json", "frontline_sample": "frontline-sample.json",
    "school_sample": "school-leadership-sample.json",
}
HISTORICAL_FILES = tuple(HISTORICAL_KEYS.values())


FROZEN_ROLE_FACTS = [
    {"position_id": "gpo-0499", "key": "act_canberra_hospital_general_manager", "title": "General Manager Canberra Hospital", "body": "Canberra Hospital", "jurisdiction": "ACT", "family_key": "public_institutions", "role_type_ids": ["service_institution_manager"], "source_ids": ["b15-health-chs-structure"], "role_kind": "hospital_site_manager", "body_id": "gpb-0265", "portfolio": None, "portfolio_presentation": "not_separately_recorded", "scope_level": "hospital_site", "related_provider_context_id": "gpb-0256", "scope_source_ids": ["b15-health-chs-about", "b15-health-chs-governance"]},
    {"position_id": "gpo-0500", "key": "act_canberra_hospital_director_medical_services", "title": "Director Medical Services", "body": "Canberra Hospital", "jurisdiction": "ACT", "family_key": "public_institutions", "role_type_ids": ["health_clinical_director"], "source_ids": ["b15-health-chs-structure"], "role_kind": "hospital_site_medical_director", "body_id": "gpb-0265", "portfolio": None, "portfolio_presentation": "not_separately_recorded", "scope_level": "hospital_site", "related_provider_context_id": "gpb-0256", "scope_source_ids": ["b15-health-chs-about", "b15-health-chs-governance"]},
    {"position_id": "gpo-0501", "key": "qld_cairns_hhs_chief_medical_officer", "title": "Chief Medical Officer", "body": "Cairns and Hinterland Hospital and Health Service", "jurisdiction": "QLD", "family_key": "public_institutions", "role_type_ids": ["health_clinical_director"], "source_ids": ["b15-health-cairns-structure"], "role_kind": "provider_medical_leader", "body_id": "gpb-0255", "portfolio": None, "portfolio_presentation": "not_separately_recorded", "scope_level": "health_service_provider", "related_provider_context_id": None, "scope_source_ids": ["b15-health-cairns-board"]},
    {"position_id": "gpo-0502", "key": "vic_rch_executive_director_nursing_chief_nursing_officer", "title": "Executive Director Nursing and Chief Nursing Officer", "body": "The Royal Children's Hospital", "jurisdiction": "VIC", "family_key": "public_institutions", "role_type_ids": ["health_clinical_director"], "source_ids": ["b15-health-rch-executive"], "role_kind": "hospital_nursing_leader", "body_id": "gpb-0254", "portfolio": None, "portfolio_presentation": "compound_title_preserved", "scope_level": "hospital_institution", "related_provider_context_id": None, "scope_source_ids": ["b15-health-rch-about"]},
    {"position_id": "gpo-0503", "key": "act_fire_rescue_operations_superintendent", "title": "Superintendent", "body": "ACT Fire & Rescue", "jurisdiction": "ACT", "family_key": "defence_security", "role_type_ids": ["emergency_operational_leader"], "source_ids": ["b15-emergency-act-structure"], "role_kind": "fire_operations_leader", "body_id": "gpb-0264", "portfolio": "Operations", "portfolio_presentation": "separate_from_title", "scope_level": "service_operational_portfolio", "related_provider_context_id": None, "scope_source_ids": ["b15-emergency-act-public-context"]},
    {"position_id": "gpo-0504", "key": "qld_qas_north_rural_remote_operations_deputy", "title": "Deputy Commissioner Operations, North, Rural and Remote", "body": "Queensland Ambulance Service", "jurisdiction": "QLD", "family_key": "defence_security", "role_type_ids": ["emergency_operational_leader"], "source_ids": ["b15-emergency-qas-structure"], "role_kind": "ambulance_operations_leader", "body_id": "gpb-0262", "portfolio": "Operations, North, Rural and Remote", "portfolio_presentation": "embedded_in_title", "scope_level": "service_operational_portfolio", "related_provider_context_id": None, "scope_source_ids": ["b15-emergency-qas-structure"]},
]
FROZEN_CONTEXT_FACTS = [
    {"institution_key": "act_canberra_hospital", "label": "Canberra Hospital", "jurisdiction": "ACT", "context_id": "gpb-0265", "context_action": "add", "scope_level": "hospital_site", "related_provider_context_id": "gpb-0256", "role_budget": ["hospital_site_manager", "hospital_site_medical_director"], "source_ids": ["b15-health-chs-structure", "b15-health-chs-about", "b15-health-chs-governance", "b15-health-canberra-location-attempt", "b15-health-chs-locations-attempt"], "scope_source_ids": ["b15-health-chs-about", "b15-health-chs-governance"], "seed_keys": ["act_canberra_hospital_general_manager", "act_canberra_hospital_director_medical_services"], "observation_ids": ["cro-0001", "cro-0002"]},
    {"institution_key": "qld_cairns_hhs", "label": "Cairns and Hinterland Hospital and Health Service", "jurisdiction": "QLD", "context_id": "gpb-0255", "context_action": "reuse", "scope_level": "health_service_provider", "related_provider_context_id": None, "role_budget": ["provider_medical_leader"], "source_ids": ["b15-health-cairns-structure", "b15-health-cairns-board"], "scope_source_ids": ["b15-health-cairns-board"], "seed_keys": ["qld_cairns_hhs_chief_medical_officer"], "observation_ids": ["cro-0003"]},
    {"institution_key": "vic_rch", "label": "The Royal Children's Hospital", "jurisdiction": "VIC", "context_id": "gpb-0254", "context_action": "reuse", "scope_level": "hospital_institution", "related_provider_context_id": None, "role_budget": ["hospital_nursing_leader"], "source_ids": ["b15-health-rch-executive", "b15-health-rch-about"], "scope_source_ids": ["b15-health-rch-about"], "seed_keys": ["vic_rch_executive_director_nursing_chief_nursing_officer"], "observation_ids": ["cro-0004"]},
    {"institution_key": "act_fire_rescue", "label": "ACT Fire & Rescue", "jurisdiction": "ACT", "context_id": "gpb-0264", "context_action": "reuse", "scope_level": "service_operational_portfolio", "related_provider_context_id": None, "role_budget": ["fire_operations_leader"], "source_ids": ["b15-emergency-act-structure", "b15-emergency-act-public-context"], "scope_source_ids": ["b15-emergency-act-public-context"], "seed_keys": ["act_fire_rescue_operations_superintendent"], "observation_ids": ["cro-0005"]},
    {"institution_key": "qld_qas", "label": "Queensland Ambulance Service", "jurisdiction": "QLD", "context_id": "gpb-0262", "context_action": "reuse", "scope_level": "service_operational_portfolio", "related_provider_context_id": None, "role_budget": ["ambulance_operations_leader"], "source_ids": ["b15-emergency-qas-structure"], "scope_source_ids": ["b15-emergency-qas-structure"], "seed_keys": ["qld_qas_north_rural_remote_operations_deputy"], "observation_ids": ["cro-0006"]},
]
FROZEN_SOURCE_FACTS = [
    {"id": "b15-health-chs-structure", "url": "https://www.canberrahealthservices.act.gov.au/about-us/Our-structure-and-executive-team", "access_state": "html_read"},
    {"id": "b15-health-cairns-structure", "url": "https://www.cairns-hinterland.health.qld.gov.au/about-us/who-we-are/organisational-structure", "access_state": "html_read"},
    {"id": "b15-health-rch-executive", "url": "https://www.rch.org.au/rch/about-us/executive/", "access_state": "html_read"},
    {"id": "b15-health-chs-governance", "url": "https://www.canberrahealthservices.act.gov.au/about-us/governance", "access_state": "html_read"},
    {"id": "b15-health-canberra-location-attempt", "url": "https://www.canberrahealthservices.act.gov.au/locations-and-directions/canberra-hospital", "access_state": "unavailable"},
    {"id": "b15-health-cairns-board", "url": "https://www.cairns-hinterland.health.qld.gov.au/about-us/who-we-are/board", "access_state": "html_read"},
    {"id": "b15-health-rch-about", "url": "https://www.rch.org.au/rch/about/", "access_state": "html_read"},
    {"id": "b15-health-chs-locations-attempt", "url": "https://www.canberrahealthservices.act.gov.au/locations-and-directions", "access_state": "unavailable"},
    {"id": "b15-health-chs-about", "url": "https://www.canberrahealthservices.act.gov.au/about-us", "access_state": "html_read"},
    {"id": "b15-emergency-act-structure", "url": "https://data.esa.act.gov.au/about-esa/organisational-structure", "access_state": "html_read"},
    {"id": "b15-emergency-act-public-context", "url": "https://esa.act.gov.au/about-us", "access_state": "html_read"},
    {"id": "b15-emergency-qas-structure", "url": "https://www.ambulance.qld.gov.au/about/organisational-structure", "access_state": "html_read"},
]
FROZEN_POSITION_IDS = {r["key"]: r["position_id"] for r in FROZEN_ROLE_FACTS}
DOCUMENT_DIGESTS = {
    "research": "8143ee5447a3589574e7cc51cac8ce19455bcaa6951d655d53fbfa685a530bdc",
    "taxonomy": "d8b8937ee5cdb742bd2b177a5c8095df8d364a88d6900667d3c5d7d4de0f38d6",
    "clinical_sample": "8b300c97cb13d39481415e8349eb22ff309ec7a3a82f5fc05386da358f7408bd",
    "manifest": "77c89469de5a89561ea2427e6143d3d872ea9b624136563e15eff0b483ef3437",
}


def expected_templates():
    return [{"id": "emergency_operational_leader", "label": "Emergency-service operational leader", "family_id": "defence_security", "status": "analytical_template", "existence_rule": "Requires institution-specific public evidence for an operational-leadership role in an emergency service, retaining the exact title and any separately published portfolio. This analytical grouping is not an agency-chief, military-rank or statutory-command equivalence; it implies no station or incident-command authority, permanent capacity or universal applicability."}]



def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch15_actual_parent14", PARENT / "validate_batch.py")
core = import_file("spine_batch15_generic_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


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


def first_seen(values):
    return list(dict.fromkeys(values))


def legacy_projection(data):
    """Private generic-core compatibility copy; never persisted as provenance."""
    projected = copy.deepcopy(data)
    projected["schema_version"] = "0.1.0"
    for source in projected["sources"]:
        if source["access_state"] == "pdf_read":
            source["access_state"] = "html_read"
    return projected


def expected_position(seed, body_id, position_id):
    return {
        "id": position_id, "key": seed["key"], "title": seed["title"],
        "record_kind": "identifiable_position", "position_form": "organisational_job",
        "body_id": body_id, "jurisdiction_id": seed["jurisdiction"],
        "government_level": "territory" if seed["jurisdiction"] == "ACT" else "state",
        "role_type_ids": seed["role_type_ids"],
        "function_facets": ["defence" if seed["family_key"] == "defence_security" else "service_delivery"],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": None,
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def load_bundle():
    files = HISTORICAL_KEYS | {
        "catalog": "catalog.json", "research": "research-leadership.json",
        "taxonomy": "taxonomy-extension.json", "clinical_sample": "clinical-operational-sample.json",
        "manifest": "batch-manifest.json",
    }
    return {key: read_json(HERE / name) for key, name in files.items()}


def contract_schema():
    catalog = expected_catalog_schema()
    text = {"type": "string", "minLength": 1}
    count = {"type": "integer", "minimum": 0}
    null = {"type": "null"}
    false = {"const": False}
    date = {"const": OBSERVED_ON}
    institution = {"enum": [d["institution_key"] for d in FROZEN_CONTEXT_FACTS]}
    role_key = {"enum": list(FROZEN_POSITION_IDS)}
    jurisdiction = {"enum": ["ACT", "QLD", "VIC"]}
    scope_level = {"enum": ["hospital_site", "health_service_provider", "hospital_institution",
                             "service_operational_portfolio"]}
    role_id = {"enum": ["service_institution_manager", "health_clinical_director", "emergency_operational_leader"]}
    role_kind = {"enum": [r["role_kind"] for r in FROZEN_ROLE_FACTS]}
    maybe_text = {"anyOf": [text, null]}
    source = copy.deepcopy(catalog["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = date
    seed = obj({
        "key": role_key, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"enum": ["public_institutions", "defence_security"]},
        "role_type_ids": array(role_id, 1, 1), "cardinality_kind": {"const": "singleton"},
        "position_form": {"const": "organisational_job"}, "source_ids": strings(1, 1),
        "locator": text, "limit": text, "role_kind": role_kind, "pool_boundary": null,
    })
    observation = obj({
        "id": text, "key": role_key, "body_id": text, "exact_title": text,
        "portfolio": maybe_text, "portfolio_presentation": {"enum": ["not_separately_recorded",
            "compound_title_preserved", "separate_from_title", "embedded_in_title"]},
        "scope_level": scope_level, "related_provider_context_id": maybe_text,
        "source_ids": strings(1, 1), "scope_source_ids": strings(1, 2), "locator": text,
        "interpretation": text, "display_title_constructed": false, "authority_edge_asserted": false,
        "review_status": {"const": "unreviewed"},
    })
    common_context = {
        "institution_key": institution, "label": text, "context_id": text,
        "context_action": {"enum": ["add", "reuse"]}, "scope_level": scope_level,
        "related_provider_context_id": maybe_text, "role_budget": array(role_kind, 1, 2),
        "source_ids": strings(1, 5), "scope_source_ids": strings(1, 2),
        "observation_ids": strings(1, 2), "gaps": strings(1),
    }
    disposition = obj(common_context | {
        "jurisdiction": jurisdiction, "status": {"const": "full_sample"},
        "seed_keys": array(role_key, 1, 2),
        "selection_basis": {"const": "Bounded clinical and operational leadership follow-up"},
    })
    sample_row = obj(common_context | {
        "id": text, "jurisdiction_id": jurisdiction, "position_ids": strings(1, 2),
        "disposition": {"const": "full_sample"}, "canonical_entity_id": null,
    })
    decision = obj({
        "id": text, "position_key": role_key, "role_type_id": role_id,
        "template_action": {"enum": ["add", "reuse"]}, "observation_id": text,
        "source_ids": strings(1, 1), "decision": {"const": "bounded_analytical_mapping"},
        "same_as_role_type_ids": strings(0, 0), "hierarchy_asserted": false,
        "universal_applicability_asserted": false, "rationale": text,
        "review_status": {"const": "unreviewed"},
    })
    counts = obj({key: count for key in (
        "positions", "identifiable_positions", "position_pools", "role_templates", "institutional_contexts",
        "jurisdictions", "coverage_cells", "sources", "added_positions", "added_role_templates", "added_bodies",
        "reused_bodies", "added_sources", "added_jurisdictions", "added_coverage_cells", "updated_coverage_cells",
        "selected_institution_rows", "full_sample_rows", "partial_sample_rows", "deferred_rows", "role_observations",
    )} | {"sources_by_access": obj({state: count for state in (
        "html_read", "discovery_only", "unavailable", "pdf_read")})})
    return obj({key: {"const": read_json(PARENT / name)} for key, name in HISTORICAL_KEYS.items()} | {
        "catalog": catalog,
        "research": obj({"observed_on": date, "sources": array(source, 12, 12),
            "position_seeds": array(seed, 6, 6), "role_observations": array(observation, 6, 6),
            "institution_dispositions": array(disposition, 5, 5)}),
        "taxonomy": obj({
            "extension_id": {"const": "clinical-operational-leadership-batch-15"}, "observed_on": date,
            "status": {"const": "local_research_unreviewed"}, "canonical_ontology_version": {"const": "0.3.0"},
            "canonical_ontology_changed": false, "schema_version": {"const": "0.1.1"},
            "inherited_template_count": {"const": 213}, "added_template_count": {"const": 1},
            "combined_template_count": {"const": 214},
            "templates": array(catalog["properties"]["role_types"]["items"], 1, 1),
            "mapping_decisions": array(decision, 6, 6), "inherited_templates_changed": false, "limits": text,
        }),
        "clinical_sample": obj({
            "sample_id": {"const": "clinical-operational-leadership-batch-15"}, "observed_on": date,
            "universe_status": {"const": "bounded_role_selection_not_exhaustive"},
            "national_completion_percentage": null, "jurisdiction_completeness": {"const": "unknown"},
            "rows": array(sample_row, 5, 5),
        }),
        "manifest": obj({
            "batch_id": {"const": "government-positions-batch-15"}, "created_on": date,
            "status": {"const": "local_research_unreviewed"}, "holders_included": false,
            "canonical_import_authorized": false, "national_completeness_claim": false,
            "parent_files": array(obj({"path": text, "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}}), 17, 17),
            "selected_institution_keys": strings(5, 5), "added_position_ids": strings(6, 6),
            "added_role_type_ids": strings(1, 1), "added_body_ids": strings(1, 1),
            "reused_body_ids": strings(4, 4), "added_jurisdiction_ids": strings(0, 0),
            "added_source_ids": strings(12, 12), "inherited_pdf_source_ids": strings(3, 3),
            "expected_counts": counts,
            "taxonomy_extension": obj({"file": {"const": "taxonomy-extension.json"},
                "canonical_ontology_changed": false, "schema_changed": false,
                "inherited_templates_unchanged": {"const": True}}), "limits": text,
        }),
    })


def expected_coverage(parent, positions, dispositions):
    coverage = copy.deepcopy(parent["coverage"])
    domain_by_role = {"service_institution_manager": "service_delivery",
                      "health_clinical_director": "service_delivery",
                      "emergency_operational_leader": "defence_security"}
    for cell in coverage:
        additions = [p for p in positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and domain_by_role.get(p["role_type_ids"][0]) == cell["domain"]]
        if not additions:
            continue
        keys = {p["key"] for p in additions}
        selected = [d for d in dispositions if keys.intersection(d["seed_keys"])]
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = first_seen(cell["source_ids"] + [sid for d in selected for sid in d["scope_source_ids"]]
                                        + [e["source_id"] for p in additions for e in p["evidence"]])
    return coverage


def computed_counts(data, parent, research):
    dispositions = research["institution_dispositions"]
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "jurisdictions": len(data["jurisdictions"]), "coverage_cells": len(data["coverage"]),
        "sources": len(data["sources"]), "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_role_templates": len(data["role_types"]) - len(parent["role_types"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]),
        "reused_bodies": len({d["context_id"] for d in dispositions if d["context_action"] == "reuse"}),
        "added_sources": len(data["sources"]) - len(parent["sources"]),
        "added_jurisdictions": len(data["jurisdictions"]) - len(parent["jurisdictions"]),
        "added_coverage_cells": len(data["coverage"]) - len(parent["coverage"]),
        "updated_coverage_cells": sum(a != b for a, b in zip(parent["coverage"], data["coverage"])),
        "selected_institution_rows": len(dispositions),
        "full_sample_rows": sum(d["status"] == "full_sample" for d in dispositions),
        "partial_sample_rows": sum(d["status"] == "partial_sample" for d in dispositions),
        "deferred_rows": sum(d["status"] == "deferred" for d in dispositions),
        "role_observations": len(research["role_observations"]),
        "sources_by_access": {state: sum(s["access_state"] == state for s in data["sources"])
                              for state in ("html_read", "discovery_only", "unavailable", "pdf_read")},
    }


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    schema = contract_schema()
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, e.absolute_path))}:{e.validator}"
              for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, research, taxonomy, manifest = (bundle[key] for key in ("catalog", "research", "taxonomy", "manifest"))
    parent = read_json(PARENT / "catalog.json")
    for key, digest in DOCUMENT_DIGESTS.items():
        if canonical_digest(bundle[key]) != digest:
            errors.append(f"seal:document-changed:{key}")
    for name in HISTORICAL_FILES:
        if (HERE / name).read_bytes() != (PARENT / name).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{name}")
    for table in ("positions", "sources", "role_types", "bodies"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "sources", "role_types", "bodies", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-jurisdictions-changed:{key}")
    expected_paths = {PARENT / name for name in HISTORICAL_FILES + (
        "catalog.json", "verification.json", "validate_batch.py", "test_batch.py")} | {
        CORE / "schema.json", CORE / "validate.py"}
    actual_paths = [REPO / entry["path"] for entry in manifest["parent_files"]]
    if Counter(actual_paths) != Counter(expected_paths):
        errors.append("parent:unexpected-path-set")
    elif any(hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]
             for entry, path in zip(manifest["parent_files"], actual_paths)):
        errors.append("parent:changed-file")
    if errors:
        return errors
    for table in ("sources", "families", "role_types", "jurisdictions", "bodies", "positions"):
        ids = [r["id"] for r in data[table]]
        if len(set(ids)) != len(ids):
            errors.append(f"duplicate:{table}")
    new_positions, new_sources, new_templates, new_bodies = (
        data[table][len(parent[table]):] for table in ("positions", "sources", "role_types", "bodies"))
    seeds, observations, dispositions = (research[key] for key in (
        "position_seeds", "role_observations", "institution_dispositions"))
    if new_sources != research["sources"]:
        errors.append("research:source-projection-or-order")
    if new_templates != expected_templates() or taxonomy["templates"] != expected_templates():
        errors.append("taxonomy:frozen-operational-template")
    if [p["key"] for p in new_positions] != list(FROZEN_POSITION_IDS) or {
            p["key"]: p["id"] for p in new_positions} != FROZEN_POSITION_IDS:
        errors.append("identity:position-id-map-or-order")
    if [s["key"] for s in seeds] != list(FROZEN_POSITION_IDS):
        errors.append("research:seed-accounting-or-order")
    if [o["key"] for o in observations] != list(FROZEN_POSITION_IDS):
        errors.append("research:observation-accounting-or-order")
    if [d["institution_key"] for d in dispositions] != [d["institution_key"] for d in FROZEN_CONTEXT_FACTS]:
        errors.append("research:institution-accounting-or-order")
    positions = {p["key"]: p for p in new_positions}
    sources = {s["id"]: s for s in new_sources}
    if list(sources) != [s["id"] for s in FROZEN_SOURCE_FACTS]:
        errors.append("research:frozen-source-accounting-or-order")
    for fact in FROZEN_SOURCE_FACTS:
        if any(sources.get(fact["id"], {}).get(field) != value for field, value in fact.items()):
            errors.append(f"evidence:frozen-source-url-and-access:{fact['id']}")
    for index, fact in enumerate(FROZEN_ROLE_FACTS):
        seed, observation, decision = seeds[index], observations[index], taxonomy["mapping_decisions"][index]
        key = fact["key"]
        if any(seed[field] != fact[field] for field in (
                "key", "title", "body", "jurisdiction", "family_key", "role_type_ids", "source_ids", "role_kind")):
            errors.append(f"research:frozen-role-scope-and-title:{key}")
        if positions.get(key) != expected_position(seed, fact["body_id"], fact["position_id"]):
            errors.append(f"research:position-projection:{key}")
        expected_observation = {
            "id": f"cro-{index + 1:04d}", "key": key, "body_id": fact["body_id"], "exact_title": fact["title"],
            "portfolio": fact["portfolio"], "portfolio_presentation": fact["portfolio_presentation"],
            "scope_level": fact["scope_level"], "related_provider_context_id": fact["related_provider_context_id"],
            "source_ids": fact["source_ids"], "scope_source_ids": fact["scope_source_ids"], "locator": seed["locator"],
        }
        if any(observation[field] != value for field, value in expected_observation.items()):
            errors.append(f"research:frozen-title-portfolio-observation:{key}")
        for sid in fact["source_ids"] + fact["scope_source_ids"]:
            if sources.get(sid, {}).get("access_state") != "html_read":
                errors.append(f"evidence:required-source-not-read-html:{sid}")
        expected_decision = {
            "id": f"cld-{index + 1:04d}", "position_key": key, "role_type_id": fact["role_type_ids"][0],
            "template_action": "add" if index >= 4 else "reuse", "observation_id": observation["id"],
            "source_ids": fact["source_ids"], "rationale": observation["interpretation"],
        }
        if any(decision[field] != value for field, value in expected_decision.items()):
            errors.append(f"taxonomy:decision-observation-projection:{key}")
    expected_bodies = []
    for index, fact in enumerate(FROZEN_CONTEXT_FACTS):
        disposition = dispositions[index]
        if any(disposition[field] != value for field, value in fact.items()):
            errors.append(f"identity:frozen-institution-disposition:{fact['institution_key']}")
        selected = [p for p in new_positions if p["key"] in fact["seed_keys"]]
        if fact["context_action"] == "add":
            expected_bodies.append({
                "id": fact["context_id"], "label": fact["label"], "jurisdiction_id": fact["jurisdiction"],
                "context_kind": "institutional_context", "canonical_entity_id": None,
                "source_ids": first_seen(fact["scope_source_ids"] + [e["source_id"] for p in selected for e in p["evidence"]]),
                "identity_status": "provisional",
            })
        elif not any(b["id"] == fact["context_id"] and b["label"] == fact["label"]
                     and b["jurisdiction_id"] == fact["jurisdiction"] for b in parent["bodies"]):
            errors.append(f"identity:reused-context-not-in-parent:{fact['institution_key']}")
        expected_sample = {k: v for k, v in disposition.items() if k not in {
            "jurisdiction", "status", "seed_keys", "selection_basis"}}
        expected_sample.update({
            "id": f"cls-{index + 1:04d}", "jurisdiction_id": fact["jurisdiction"],
            "position_ids": [FROZEN_POSITION_IDS[key] for key in fact["seed_keys"]],
            "disposition": disposition["status"], "canonical_entity_id": None,
        })
        if bundle["clinical_sample"]["rows"][index] != expected_sample:
            errors.append(f"sample:institution-projection:{fact['institution_key']}")
    if new_bodies != expected_bodies:
        errors.append("identity:new-hospital-site-context-projection")
    for field, actual in (
        ("selected_institution_keys", [d["institution_key"] for d in FROZEN_CONTEXT_FACTS]),
        ("added_position_ids", [p["id"] for p in new_positions]),
        ("added_role_type_ids", [r["id"] for r in new_templates]),
        ("added_body_ids", [b["id"] for b in new_bodies]),
        ("reused_body_ids", [d["context_id"] for d in FROZEN_CONTEXT_FACTS if d["context_action"] == "reuse"]),
        ("added_source_ids", [s["id"] for s in new_sources]),
    ):
        if manifest[field] != actual:
            errors.append(f"manifest:appended-accounting-or-order:{field}")
    pdf_ids = [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"]
    if manifest["inherited_pdf_source_ids"] != pdf_ids or [
            s["id"] for s in data["sources"] if s["access_state"] == "pdf_read"] != pdf_ids:
        errors.append("evidence:inherited-pdf-provenance-only")
    if manifest["expected_counts"] != computed_counts(data, parent, research):
        errors.append("manifest:computed-counts-mismatch")
    if data["coverage"] != expected_coverage(parent, new_positions, dispositions):
        errors.append("coverage:only-five-reference-lists-may-extend")
    keys = [p["key"] for p in data["positions"]]
    if len(keys) != len(set(keys)):
        errors.append("identity:duplicate-position-key")
    # Exact titles may legitimately recur under distinct portfolios. This tranche
    # freezes contextual keys and observations, not a universal body/title ban.
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent14-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": 6, "new_templates": 1, "new_contexts": 1, "reused_contexts": 4,
        "role_observations": 6, "all_ten_historical_indexes_unchanged": True,
        "actual_parent14_and_inherited_pdf_receipts_validated": True,
        "coverage_status_and_next_action_unchanged": True,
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
