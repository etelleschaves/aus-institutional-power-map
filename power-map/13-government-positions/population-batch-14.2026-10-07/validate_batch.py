"""Read-only validation of two distinct school leadership title categories.

The real batch-thirteen catalogue is validated separately at its original 211
templates. Only after its inherited provenance passes may a private compatibility
copy of this 213-template catalogue enter the generic spine semantic validator.
Neither a title category nor displayed staff names establish a staffing count.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-13.2026-10-07"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-07"
HISTORICAL_FILES = (
    "schema.json", "body-universe.json", "jurisdiction-sample.json",
    "integrity-sample.json", "court-sample.json", "specialist-sample.json",
    "service-sample.json", "local-sample.json", "rural-sample.json",
    "frontline-sample.json",
)
HISTORICAL_KEYS = {
    "schema": "schema.json", "universe": "body-universe.json",
    "sample": "jurisdiction-sample.json", "integrity_sample": "integrity-sample.json",
    "court_sample": "court-sample.json", "specialist_sample": "specialist-sample.json",
    "service_sample": "service-sample.json", "local_sample": "local-sample.json",
    "rural_sample": "rural-sample.json", "frontline_sample": "frontline-sample.json",
}
FROZEN_POSITION_IDS = {
    "wa_perth_modern_associate_principal_pool": "gpo-0497",
    "nt_darwin_high_assistant_principal_pool": "gpo-0498",
}
FROZEN_CONTEXT_IDS = {"wa_perth_modern": "gpb-0257", "nt_darwin_high": "gpb-0260"}
FROZEN_INSTITUTIONS = {
    "wa_perth_modern": ("Perth Modern School", "WA", "school_associate_principal"),
    "nt_darwin_high": ("Darwin High School", "NT", "school_assistant_principal"),
}
DOCUMENT_DIGESTS = {
    "research": "9f0f734e346ad09ab6b04a1aa6dae4dedf4e9a2a84ae1678dd6813090fcc12b2",
    "taxonomy": "9aa022644263223249d80520171daff31dfa522c60c5756e1792f80fa1697b44",
    "school_sample": "79d76a76bcd6cae52b020cac1e77f06d05f94b8eaae1ff2ab20dcacc7a6d80e8",
    "manifest": "ecd523828fc662f57794dedf3ee398988d8dd85dcb5096c36dc7c0618b59a357",
}
FROZEN_SOURCE_IDS = {
    "wa_perth_modern": ("b14-schools-perth-leadership", "b14-schools-perth-public-context"),
    "nt_darwin_high": ("b14-schools-darwin-staff", "b14-schools-darwin-public-context"),
}
FROZEN_BASE_LABELS = {"wa_perth_modern": "Associate Principal", "nt_darwin_high": "Assistant Principal"}
FROZEN_QUALIFIERS = {
    "wa_perth_modern": [None],
    "nt_darwin_high": ["HR, Operations and Work Health Safety", "Teaching and Learning", "Wellbeing",
                       "Year 11", "Year 12 and SIEU", "Year 10"],
}
FROZEN_PARENT_SELECTIONS = {"wa_perth_modern": "fls-0005", "nt_darwin_high": "fls-0008"}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch14_actual_parent13", PARENT / "validate_batch.py")
core = import_file("spine_batch14_generic_core", CORE / "validate.py")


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


def load_bundle():
    files = HISTORICAL_KEYS | {
        "catalog": "catalog.json", "research": "research-schools.json",
        "taxonomy": "taxonomy-extension.json", "school_sample": "school-leadership-sample.json",
        "manifest": "batch-manifest.json",
    }
    return {key: read_json(HERE / name) for key, name in files.items()}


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


def expected_position(seed, body_id):
    return {
        "id": FROZEN_POSITION_IDS.get(seed["key"]), "key": seed["key"], "title": seed["title"],
        "record_kind": "position_pool", "position_form": "aggregate", "body_id": body_id,
        "jurisdiction_id": seed["jurisdiction"],
        "government_level": "territory" if seed["jurisdiction"] == "NT" else "state",
        "role_type_ids": seed["role_type_ids"], "function_facets": ["service_delivery"],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": seed["pool_boundary"],
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def expected_templates():
    return [{
        "id": role_id, "label": "Public school " + label.lower(), "family_id": "public_institutions",
        "status": "analytical_template",
        "existence_rule": f"Requires institution-specific public evidence for {label} wording, including any published qualifiers. "
        "This is a label-preserving analytical category, not a universal synonym for Deputy Principal or another leadership title. "
        "A grouped description has unknown capacity and does not establish seniority, reporting powers, seats or people.",
    } for role_id, label in (("school_associate_principal", "Associate Principal"),
                             ("school_assistant_principal", "Assistant Principal"))]


def contract_schema():
    catalog = expected_catalog_schema()
    text = {"type": "string", "minLength": 1}
    count = {"type": "integer", "minimum": 0}
    null = {"type": "null"}
    false = {"const": False}
    date = {"const": OBSERVED_ON}
    institution = {"enum": list(FROZEN_INSTITUTIONS)}
    jurisdiction = {"enum": ["WA", "NT"]}
    roles = {"enum": [r["id"] for r in expected_templates()]}
    source = copy.deepcopy(catalog["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = date
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"const": "public_institutions"}, "role_type_ids": array(roles, 1, 1),
        "cardinality_kind": {"const": "pool"}, "position_form": {"const": "aggregate"},
        "source_ids": strings(1, 1), "locator": text, "limit": text,
        "role_kind": {"enum": [r["id"] + "_pool" for r in expected_templates()]}, "pool_boundary": text,
    })
    observation = obj({
        "id": text, "institution_key": institution, "body_id": text, "base_label": text,
        "unqualified_label_observed": {"type": "boolean"},
        "labels": array(obj({"exact_label": text, "qualifier": {"anyOf": [text, null]}}), 1),
        "source_ids": strings(1, 1), "locator": text, "interpretation": text,
        "counts_as_positions": false, "review_status": {"const": "unreviewed"},
    })
    disposition = obj({
        "institution_key": institution, "label": text, "jurisdiction": jurisdiction, "body_id": text,
        "role_budget": strings(1, 1), "status": {"const": "category_evidenced"},
        "source_ids": strings(2, 2), "scope_source_ids": strings(1, 1), "seed_keys": strings(1, 1),
        "observation_ids": strings(1, 1), "parent_selection_id": text,
        "parent_deputy_gap_status": {"const": "unchanged_deferred"}, "gaps": strings(1),
        "selection_basis": {"const": "Bounded school-leadership title distinction follow-up"},
    })
    decision = obj({
        "id": text, "role_type_id": roles, "institution_key": institution,
        "observation_ids": strings(1, 1), "source_ids": strings(1, 1),
        "decision": {"const": "distinct_label_preserving_template"}, "same_as_role_type_ids": strings(0, 0),
        "hierarchy_asserted": false, "universal_applicability_asserted": false,
        "rationale": text, "review_status": {"const": "unreviewed"},
    })
    sample_row = obj({
        "id": text, "institution_key": institution, "label": text, "jurisdiction_id": jurisdiction,
        "context_id": text, "position_id": text, "role_type_id": roles,
        "observation_ids": strings(1, 1), "source_ids": strings(2, 2), "scope_source_ids": strings(1, 1),
        "disposition": {"const": "category_evidenced"}, "parent_selection_id": text,
        "parent_deputy_gap_status": {"const": "unchanged_deferred"}, "canonical_entity_id": null,
        "gaps": strings(1),
    })
    counts = obj({key: count for key in (
        "positions", "identifiable_positions", "position_pools", "role_templates", "institutional_contexts",
        "jurisdictions", "coverage_cells", "sources", "added_positions", "added_role_templates", "added_bodies",
        "reused_bodies", "added_sources", "added_jurisdictions", "added_coverage_cells", "updated_coverage_cells",
        "selected_institution_rows", "title_observation_groups", "distinct_label_observations",
    )} | {"sources_by_access": obj({state: count for state in (
        "html_read", "discovery_only", "unavailable", "pdf_read")})})
    return obj({key: {"const": read_json(PARENT / name)} for key, name in HISTORICAL_KEYS.items()} | {
        "catalog": catalog,
        "research": obj({"observed_on": date, "sources": array(source, 4, 4),
                         "position_seeds": array(seed, 2, 2), "title_observations": array(observation, 2, 2),
                         "institution_dispositions": array(disposition, 2, 2)}),
        "taxonomy": obj({
            "extension_id": {"const": "school-leadership-labels-batch-14"}, "observed_on": date,
            "status": {"const": "local_research_unreviewed"}, "canonical_ontology_version": {"const": "0.3.0"},
            "canonical_ontology_changed": false, "schema_version": {"const": "0.1.1"},
            "inherited_template_count": {"const": 211}, "added_template_count": {"const": 2},
            "combined_template_count": {"const": 213},
            "templates": array(catalog["properties"]["role_types"]["items"], 2, 2),
            "decisions": array(decision, 2, 2), "inherited_school_deputy_changed": false,
            "inherited_deputy_gaps_resolved": false, "limits": text,
        }),
        "school_sample": obj({
            "sample_id": {"const": "school-leadership-title-follow-up-batch-14"}, "observed_on": date,
            "universe_status": {"const": "bounded_title_follow_up_not_exhaustive"},
            "national_completion_percentage": null, "jurisdiction_completeness": {"const": "unknown"},
            "rows": array(sample_row, 2, 2),
        }),
        "manifest": obj({
            "batch_id": {"const": "government-positions-batch-14"}, "created_on": date,
            "status": {"const": "local_research_unreviewed"}, "holders_included": false,
            "canonical_import_authorized": false, "national_completeness_claim": false,
            "parent_files": array(obj({"path": text, "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}}), 16, 16),
            "selected_institution_keys": strings(2, 2), "added_position_ids": strings(2, 2),
            "added_role_type_ids": strings(2, 2), "added_body_ids": strings(0, 0),
            "reused_body_ids": strings(2, 2), "added_jurisdiction_ids": strings(0, 0),
            "added_source_ids": strings(4, 4), "inherited_pdf_source_ids": strings(3, 3),
            "expected_counts": counts,
            "taxonomy_extension": obj({"file": {"const": "taxonomy-extension.json"},
                "canonical_ontology_changed": false, "schema_changed": false,
                "inherited_templates_unchanged": {"const": True},
                "inherited_school_deputy_unchanged": {"const": True}, "school_deputy_gaps_resolved": false}),
            "limits": text,
        }),
    })


def expected_coverage(parent, positions, dispositions):
    coverage = copy.deepcopy(parent["coverage"])
    for cell in coverage:
        additions = [p for p in positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and cell["domain"] == "service_delivery"]
        if not additions:
            continue
        selected = [d for d in dispositions if d["jurisdiction"] == cell["jurisdiction_id"] and d["seed_keys"]]
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = first_seen(cell["source_ids"] + [sid for d in selected for sid in d["scope_source_ids"]]
                                        + [e["source_id"] for p in additions for e in p["evidence"]])
    return coverage


def computed_counts(data, parent, research):
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "jurisdictions": len(data["jurisdictions"]), "coverage_cells": len(data["coverage"]),
        "sources": len(data["sources"]), "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_role_templates": len(data["role_types"]) - len(parent["role_types"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]),
        "reused_bodies": len({d["body_id"] for d in research["institution_dispositions"]}),
        "added_sources": len(data["sources"]) - len(parent["sources"]),
        "added_jurisdictions": len(data["jurisdictions"]) - len(parent["jurisdictions"]),
        "added_coverage_cells": len(data["coverage"]) - len(parent["coverage"]),
        "updated_coverage_cells": sum(a != b for a, b in zip(parent["coverage"], data["coverage"])),
        "selected_institution_rows": len(research["institution_dispositions"]),
        "title_observation_groups": len(research["title_observations"]),
        "distinct_label_observations": sum(len(o["labels"]) for o in research["title_observations"]),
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
    for table in ("positions", "sources", "role_types"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "sources", "role_types", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-context-changed:{key}")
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
    new_positions, new_sources, new_templates = (
        data[table][len(parent[table]):] for table in ("positions", "sources", "role_types"))
    seeds, observations, dispositions = (research[key] for key in (
        "position_seeds", "title_observations", "institution_dispositions"))
    if new_sources != research["sources"]:
        errors.append("research:source-projection-or-order")
    if new_templates != expected_templates() or taxonomy["templates"] != expected_templates():
        errors.append("taxonomy:frozen-label-preserving-templates")
    if [p["key"] for p in new_positions] != list(FROZEN_POSITION_IDS) or {
            p["key"]: p["id"] for p in new_positions} != FROZEN_POSITION_IDS:
        errors.append("identity:position-id-map-or-order")
    if [s["key"] for s in seeds] != list(FROZEN_POSITION_IDS):
        errors.append("research:seed-accounting-or-order")
    if [d["institution_key"] for d in dispositions] != list(FROZEN_INSTITUTIONS):
        errors.append("research:institution-accounting-or-order")
    if [o["institution_key"] for o in observations] != list(FROZEN_INSTITUTIONS):
        errors.append("research:observation-accounting-or-order")
    positions = {p["key"]: p for p in new_positions}
    sources = {s["id"]: s for s in new_sources}
    if list(sources) != [sid for pair in FROZEN_SOURCE_IDS.values() for sid in pair]:
        errors.append("research:frozen-source-accounting-or-order")
    for index, institution in enumerate(FROZEN_INSTITUTIONS):
        label, jurisdiction, role_id = FROZEN_INSTITUTIONS[institution]
        context_id = FROZEN_CONTEXT_IDS[institution]
        role_source, scope_source = FROZEN_SOURCE_IDS[institution]
        seed = seeds[index]
        observation = observations[index]
        disposition = dispositions[index]
        key = list(FROZEN_POSITION_IDS)[index]
        expected_seed_facts = {
            "key": key, "title": FROZEN_BASE_LABELS[institution] + " roles — grouped description",
            "body": label, "jurisdiction": jurisdiction, "family_key": "public_institutions",
            "role_type_ids": [role_id], "role_kind": role_id + "_pool", "source_ids": [role_source],
            "cardinality_kind": "pool", "position_form": "aggregate",
        }
        if any(seed[field] != value for field, value in expected_seed_facts.items()):
            errors.append(f"research:frozen-title-category:{institution}")
        if positions.get(key) != expected_position(seed, context_id):
            errors.append(f"research:position-projection:{institution}")
        for sid in (role_source, scope_source):
            if sources.get(sid, {}).get("access_state") != "html_read":
                errors.append(f"evidence:required-source-not-read-html:{sid}")
        base_label = FROZEN_BASE_LABELS[institution]
        expected_labels = [{"exact_label": base_label + (" " + q if q else ""), "qualifier": q}
                           for q in FROZEN_QUALIFIERS[institution]]
        observation_facts = {
            "id": f"slo-{index + 1:04d}", "institution_key": institution, "body_id": context_id,
            "base_label": base_label, "unqualified_label_observed": institution == "wa_perth_modern",
            "labels": expected_labels, "source_ids": [role_source], "locator": seed["locator"],
        }
        if any(observation[field] != value for field, value in observation_facts.items()):
            errors.append(f"research:frozen-qualified-label-observation:{institution}")
        disposition_facts = {
            "institution_key": institution, "label": label, "jurisdiction": jurisdiction,
            "body_id": context_id, "role_budget": [role_id + "_pool"],
            "source_ids": [role_source, scope_source], "scope_source_ids": [scope_source],
            "seed_keys": [key], "observation_ids": [observation["id"]],
            "parent_selection_id": FROZEN_PARENT_SELECTIONS[institution],
        }
        if any(disposition[field] != value for field, value in disposition_facts.items()):
            errors.append(f"identity:frozen-institution-disposition:{institution}")
        expected_sample = {
            "id": f"sls-{index + 1:04d}", "institution_key": institution, "label": label,
            "jurisdiction_id": jurisdiction, "context_id": context_id, "position_id": FROZEN_POSITION_IDS[key],
            "role_type_id": role_id, "observation_ids": [observation["id"]],
            "source_ids": disposition["source_ids"], "scope_source_ids": disposition["scope_source_ids"],
            "disposition": disposition["status"], "parent_selection_id": disposition["parent_selection_id"],
            "parent_deputy_gap_status": "unchanged_deferred", "canonical_entity_id": None,
            "gaps": disposition["gaps"],
        }
        if bundle["school_sample"]["rows"][index] != expected_sample:
            errors.append(f"sample:institution-projection:{institution}")
        decision = taxonomy["decisions"][index]
        expected_decision_facts = {
            "id": f"sld-{index + 1:04d}", "role_type_id": role_id, "institution_key": institution,
            "observation_ids": [observation["id"]], "source_ids": [role_source],
        }
        if any(decision[field] != value for field, value in expected_decision_facts.items()):
            errors.append(f"taxonomy:decision-observation-projection:{institution}")
        parent_row = next((r for r in bundle["frontline_sample"]["rows"]
                           if r["row_id"] == FROZEN_PARENT_SELECTIONS[institution]), {})
        if parent_row.get("institution_key") != institution or parent_row.get("context_ids") != [context_id] or parent_row.get("disposition") != "partial_sample":
            errors.append(f"identity:parent-school-context-or-deputy-gap:{institution}")
    for field, actual in (
        ("selected_institution_keys", list(FROZEN_INSTITUTIONS)),
        ("added_position_ids", [p["id"] for p in new_positions]),
        ("added_role_type_ids", [r["id"] for r in new_templates]),
        ("reused_body_ids", list(FROZEN_CONTEXT_IDS.values())),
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
        errors.append("coverage:only-two-reference-lists-may-extend")
    keys = [p["key"] for p in data["positions"]]
    titles = [(p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"]]
    if len(keys) != len(set(keys)) or len(titles) != len(set(titles)):
        errors.append("identity:duplicate-position-key-or-body-title")
    if errors:
        return errors
    parent_errors = parent_validator.validate_bundle(parent_validator.load_bundle())
    if parent_errors:
        return [f"parent13-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": 2, "new_templates": 2, "new_contexts": 0, "reused_contexts": 2,
        "label_observations_not_seats": 7, "all_nine_historical_indexes_unchanged": True,
        "actual_parent13_and_inherited_pdf_receipts_validated": True,
        "school_deputy_gaps_resolved": False,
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
