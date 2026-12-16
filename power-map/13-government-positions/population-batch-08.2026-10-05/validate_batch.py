"""Read-only validation of provisional state/territory court and tribunal roles.

Documentary seals freeze the inspected descriptions, not legal identity or
currentness. Inherited records and all three historical selection indexes stay
unchanged. The actual parent-seven bundle (and its parent-six PDF receipts) must
pass before a private legacy compatibility projection of this catalogue runs.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-07.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-05"
RESEARCH_KEYS = ("east", "south", "territories")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
CATEGORIES = ("supreme_court", "lower_court", "civil_administrative_tribunal")
SELECTED = {f"{jur.lower()}_{category}" for jur in JURISDICTIONS for category in CATEGORIES}
SELECTION_BASIS = "Bounded state and territory courts and tribunals sampling"
FACETS = {"judicial": "judicial", "court_support": "court_administration", "tribunal": "tribunal"}
PARENT_CHIEF_IDS = {
    "NSW": "gpo-0021", "VIC": "gpo-0024", "QLD": "gpo-0026", "WA": "gpo-0030",
    "SA": "gpo-0033", "TAS": "gpo-0036", "ACT": "gpo-0039", "NT": "gpo-0041",
}
# Canonical sorted-JSON seals freeze the integrated inspected files.
# They are additional controls, not substitutes for the projections below.
RESEARCH_DIGESTS = {
    "east": "ce87731065f94e4eadff821357f916a71748475f2f47623f73564249541892ee",
    "south": "f6ae796e6579b512c29dc4969264b36db30159e618368664aafd595a403eed54",
    "territories": "7f257c39d0fd8cf66e83213e368e5561f9221ce9687c8a3cb34580fe578f38f4",
}
MANIFEST_DIGEST = "8614a851399810c8a10d44bc1d7551bed4b79b0260b50d09170f81e928cff243"
SAMPLE_DIGEST = "d6eaba427d0a5bec09ce3414c72b7acf195dd5ef0f9b5fb03c2e71122bcec89c"
FROZEN_POSITION_IDS = {
    "nsw-sc-appeal-president": "gpo-0316",
    "nsw-sc-executive-director-principal-registrar": "gpo-0317",
    "nsw-local-chief-judge": "gpo-0318", "nsw-ncat-president": "gpo-0319",
    "nsw-ncat-executive-director-principal-registrar": "gpo-0320",
    "vic-sc-appeal-president": "gpo-0321", "vic-sc-prothonotary": "gpo-0322",
    "vic-magistrates-chief-magistrate": "gpo-0323", "vic-vcat-president": "gpo-0324",
    "vic-vcat-principal-registrar": "gpo-0325", "qld-sc-appeal-president": "gpo-0326",
    "qld-magistrates-chief-magistrate": "gpo-0327", "qld-qcat-president": "gpo-0328",
    "qld-qcat-principal-registrar": "gpo-0329", "wa_sc_appeal_president": "gpo-0330",
    "wa_sc_principal_registrar": "gpo-0331", "wa_magistrates_chief_magistrate": "gpo-0332",
    "wa_sat_president": "gpo-0333", "wa_sat_principal_registrar": "gpo-0334",
    "sa_sc_appeal_president": "gpo-0335", "sa_sc_court_registrar": "gpo-0336",
    "sa_magistrates_chief_magistrate": "gpo-0337", "sa_magistrates_principal_registrar": "gpo-0338",
    "sa_sacat_president": "gpo-0339", "sa_sacat_principal_registrar": "gpo-0340",
    "tas_sc_associate_judge": "gpo-0341", "tas_sc_registrar": "gpo-0342",
    "tas_magistrates_chief_magistrate": "gpo-0343", "tas_magistrates_administrator": "gpo-0344",
    "tas_tascat_president": "gpo-0345", "tas_tascat_principal_registrar": "gpo-0346",
    "act_sc_registrar": "gpo-0347", "act_mc_chief_magistrate": "gpo-0348",
    "act_mc_registrar": "gpo-0349", "act_acat_president": "gpo-0350",
    "act_acat_registrar": "gpo-0351", "nt_sc_associate_judge": "gpo-0352",
    "nt_sc_darwin_registrar": "gpo-0353", "nt_lc_chief_judge": "gpo-0354",
    "nt_lc_principal_registrar_director": "gpo-0355", "nt_ntcat_president": "gpo-0356",
    "nt_ntcat_registrar": "gpo-0357",
}
FROZEN_CONTEXT_IDS = {
    "nsw_supreme_court": "gpb-0014", "nsw_lower_court": "gpb-0160",
    "nsw_civil_administrative_tribunal": "gpb-0161", "vic_supreme_court": "gpb-0017",
    "vic_lower_court": "gpb-0162", "vic_civil_administrative_tribunal": "gpb-0163",
    "qld_supreme_court": "gpb-0019", "qld_lower_court": "gpb-0164",
    "qld_civil_administrative_tribunal": "gpb-0165", "wa_supreme_court": "gpb-0023",
    "wa_lower_court": "gpb-0166", "wa_civil_administrative_tribunal": "gpb-0167",
    "sa_supreme_court": "gpb-0026", "sa_lower_court": "gpb-0168",
    "sa_civil_administrative_tribunal": "gpb-0169", "tas_supreme_court": "gpb-0029",
    "tas_lower_court": "gpb-0170", "tas_civil_administrative_tribunal": "gpb-0171",
    "act_supreme_court": "gpb-0032", "act_lower_court": "gpb-0172",
    "act_civil_administrative_tribunal": "gpb-0173", "nt_supreme_court": "gpb-0034",
    "nt_lower_court": "gpb-0174", "nt_civil_administrative_tribunal": "gpb-0175",
}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch8_actual_parent7", PARENT / "validate_batch.py")
core = import_file("spine_batch8_legacy_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bundle():
    return {
        "schema": read_json(HERE / "schema.json"), "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "sample": read_json(HERE / "jurisdiction-sample.json"),
        "integrity_sample": read_json(HERE / "integrity-sample.json"),
        "court_sample": read_json(HERE / "court-sample.json"),
        "manifest": read_json(HERE / "batch-manifest.json"),
        "research": {key: read_json(HERE / f"research-{key}.json") for key in RESEARCH_KEYS},
    }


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
        "positions", "identifiable_positions", "position_pools", "role_templates",
        "institutional_contexts", "sources", "added_positions", "added_bodies", "reused_bodies",
        "added_sources", "selected_category_rows", "sampled_category_rows", "deferred_category_rows",
        "parent_observations", "corroborated_labels", "unresolved_observations",
    )} | {
        "sources_by_access": obj({state: count for state in (
            "html_read", "discovery_only", "unavailable", "pdf_read")}),
        "added_positions_by_jurisdiction": obj({jur: count for jur in JURISDICTIONS}),
        "added_positions_by_family": obj({family: count for family in FACETS}),
        "added_positions_by_form": obj({form: count for form in ("office", "organisational_job")}),
    })
    return obj({
        "batch_id": {"const": "government-positions-batch-08"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 10, 10), "selected_institution_keys": strings(24),
        "added_position_ids": strings(42), "added_body_ids": strings(16), "reused_body_ids": strings(8),
        "added_source_ids": strings(56), "observed_parent_position_ids": strings(8),
        "inherited_pdf_source_ids": strings(3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({"body_universe": text, "jurisdiction_sample": text,
                                    "integrity_sample": text, "court_sample": text}),
        "limits": text,
    })


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    jurisdiction = {"enum": list(JURISDICTIONS)}
    category = {"enum": list(CATEGORIES)}
    role_ids = [role["id"] for role in read_json(PARENT / "catalog.json")["role_types"]
                if role["family_id"] in FACETS and role["id"] != "chief_justice"]
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"enum": list(FACETS)}, "role_type_ids": array({"enum": role_ids}, 1, 1),
        "cardinality_kind": {"const": "singleton"},
        "position_form": {"enum": ["office", "organisational_job"]},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction": jurisdiction, "category": category,
        "status": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "seed_keys": strings(), "parent_position_ids": strings(), "gaps": strings(1),
        "selection_basis": {"const": SELECTION_BASIS},
    })
    observation = obj({
        "position_id": {"enum": list(PARENT_CHIEF_IDS.values())},
        "result": {"enum": ["label_corroborated", "unresolved"]},
        "source_ids": strings(1), "locator": text, "limits": text,
    })
    research = obj({
        "sources": array(source, 1), "position_seeds": array(seed),
        "institution_dispositions": array(disposition, 1), "parent_observations": array(observation),
    })
    row = obj({
        "row_id": text, "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction_id": jurisdiction, "category": category,
        "disposition": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "context_ids": strings(), "position_ids": strings(), "parent_position_ids": strings(),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": text, "observed_on": {"const": OBSERVED_ON}, "universe_status": text,
        "selection_rule": text, "jurisdiction_ids": array(jurisdiction, 8, 8),
        "categories": array(category, 3, 3), "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"}, "rows": array(row, 24, 24),
    })
    return obj({
        "schema": {"const": catalog_schema}, "catalog": catalog_schema,
        "universe": {"const": read_json(PARENT / "body-universe.json")},
        "sample": {"const": read_json(PARENT / "jurisdiction-sample.json")},
        "integrity_sample": {"const": read_json(PARENT / "integrity-sample.json")},
        "court_sample": sample, "manifest": manifest_schema(),
        "research": obj({key: research for key in RESEARCH_KEYS}),
    })


def legacy_projection(data):
    """Never persist this compatibility copy or its substituted source states."""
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


def computed_counts(data, parent, dispositions, observations, seeds):
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "sources": len(data["sources"]),
        "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]),
        "reused_bodies": sum(d["category"] == "supreme_court" for d in dispositions),
        "added_sources": len(data["sources"]) - len(parent["sources"]),
        "selected_category_rows": len(dispositions),
        "sampled_category_rows": sum(d["status"] == "sampled" for d in dispositions),
        "deferred_category_rows": sum(d["status"] == "deferred" for d in dispositions),
        "parent_observations": len(observations),
        "corroborated_labels": sum(o["result"] == "label_corroborated" for o in observations),
        "unresolved_observations": sum(o["result"] == "unresolved" for o in observations),
        "sources_by_access": dict(Counter(s["access_state"] for s in data["sources"])),
        "added_positions_by_jurisdiction": dict(Counter(s["jurisdiction"] for s in seeds)),
        "added_positions_by_family": dict(Counter(s["family_key"] for s in seeds)),
        "added_positions_by_form": dict(Counter(s["position_form"] for s in seeds)),
    }


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    catalog_schema = expected_catalog_schema()
    schema = contract_schema(catalog_schema)
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, error.absolute_path))}:{error.validator}"
              for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, manifest, sample = bundle["catalog"], bundle["manifest"], bundle["court_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:court-sample-changed")
    for filename in ("schema.json", "body-universe.json", "jurisdiction-sample.json", "integrity-sample.json"):
        if (HERE / filename).read_bytes() != (PARENT / filename).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{filename}")
    for table in ("positions", "bodies", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "bodies", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    if errors:
        return errors
    # Unsealed candidate paths are never followed.
    for entry in manifest["parent_files"]:
        path = REPO / entry["path"]
        if path.resolve().parent not in {PARENT.resolve(), CORE.resolve()}:
            errors.append(f"parent:unexpected-path:{entry['path']}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            errors.append(f"parent:changed:{entry['path']}")
    for name in ("positions", "bodies", "sources", "role_types"):
        ids = [row["id"] for row in data[name]]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate:{name}")
    if errors:
        return errors
    new_positions = data["positions"][len(parent["positions"]):]
    new_bodies = data["bodies"][len(parent["bodies"]):]
    new_sources = data["sources"][len(parent["sources"]):]
    positions = {row["key"]: row for row in new_positions}
    bodies = {row["id"]: row for row in data["bodies"]}
    sources = {row["id"]: row for row in new_sources}
    roles = {row["id"]: row for row in data["role_types"]}
    parent_positions = {row["id"]: row for row in parent["positions"]}
    new_ids, new_body_ids, source_ids = ([row["id"] for row in rows]
                                       for rows in (new_positions, new_bodies, new_sources))
    for field, actual in (("added_position_ids", new_ids), ("added_body_ids", new_body_ids),
                          ("added_source_ids", source_ids)):
        if manifest[field] != actual:
            errors.append(f"manifest:appended-row-order:{field}")
    inherited_pdf_ids = [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"]
    if [s["id"] for s in data["sources"] if s["access_state"] == "pdf_read"] != inherited_pdf_ids:
        errors.append("evidence:new-pdf-or-inherited-provenance-change")
    if manifest["inherited_pdf_source_ids"] != inherited_pdf_ids:
        errors.append("manifest:inherited-pdf-source-set")
    seeds, research_sources, dispositions, observations = [], [], [], []
    source_owners, seed_institutions = defaultdict(set), {}
    for group in RESEARCH_KEYS:
        research = bundle["research"][group]
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        dispositions.extend(research["institution_dispositions"])
        observations.extend(research["parent_observations"])
        local_seeds = {seed["key"]: seed for seed in research["position_seeds"]}
        local_sources = {source["id"] for source in research["sources"]}
        assigned_seeds, assigned_sources, assigned_parents = [], set(), []
        for disposition in research["institution_dispositions"]:
            institution = disposition["institution_key"]
            jur, category = disposition["jurisdiction"], disposition["category"]
            if institution != f"{jur.lower()}_{category}":
                errors.append(f"research:institution-jurisdiction-category:{institution}")
            keys = disposition["seed_keys"]
            if disposition["status"] != ("sampled" if keys else "deferred") or len(keys) > 2:
                errors.append(f"research:bounded-sampling-disposition:{institution}")
            expected_parent_ids = [PARENT_CHIEF_IDS[jur]] if category == "supreme_court" else []
            if disposition["parent_position_ids"] != expected_parent_ids:
                errors.append(f"research:parent-position-scope:{institution}")
            assigned_parents.extend(disposition["parent_position_ids"])
            if category == "supreme_court":
                inherited = parent_positions[PARENT_CHIEF_IDS[jur]]
                parent_body = bodies[inherited["body_id"]]
                if (disposition["label"], jur, FROZEN_CONTEXT_IDS.get(institution)) != (
                        parent_body["label"], parent_body["jurisdiction_id"], parent_body["id"]):
                    errors.append(f"identity:inherited-supreme-context:{institution}")
            assigned_seeds.extend(keys)
            assigned_sources.update(disposition["source_ids"])
            if not set(disposition["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{institution}")
            for sid in disposition["source_ids"]:
                source_owners[sid].add(institution)
            for key in keys:
                seed_institutions[key] = institution
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (jur, disposition["label"]):
                    errors.append(f"research:seed-institution:{key}")
                    continue
                if not set(seed["source_ids"]).issubset(disposition["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
                is_tribunal = category == "civil_administrative_tribunal"
                if is_tribunal != (seed["family_key"] == "tribunal"):
                    errors.append(f"research:tribunal-court-family-boundary:{key}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:seed-accounting:{group}")
        if assigned_sources != local_sources:
            errors.append(f"research:source-accounting:{group}")
        if Counter(assigned_parents) != Counter(o["position_id"] for o in research["parent_observations"]):
            errors.append(f"research:parent-observation-accounting:{group}")
        if any(not set(o["source_ids"]).issubset(local_sources) for o in research["parent_observations"]):
            errors.append(f"research:foreign-observation-source:{group}")
    for label, rows, field in (("seed", seeds, "key"), ("source", research_sources, "id"),
                               ("institution", dispositions, "institution_key"),
                               ("observation", observations, "position_id")):
        values = [row[field] for row in rows]
        if len(values) != len(set(values)):
            errors.append(f"research:duplicate-{label}")
    if Counter(d["institution_key"] for d in dispositions) != Counter(SELECTED):
        errors.append("research:24-category-row-accounting")
    # Shared official court-service pages can support distinct scoped roles, but
    # not cross-jurisdiction or court/tribunal identity equivalence.
    for sid, owners in source_owners.items():
        jurisdictions = {owner.split("_", 1)[0] for owner in owners}
        if len(jurisdictions) != 1:
            errors.append(f"research:cross-jurisdiction-source-ownership:{sid}")
    if research_sources != new_sources:
        errors.append("research:catalog-source-order-or-facts")
    if manifest["selected_institution_keys"] != [d["institution_key"] for d in dispositions]:
        errors.append("manifest:selected-institution-accounting")
    reused_ids = [FROZEN_CONTEXT_IDS[d["institution_key"]] for d in dispositions if d["category"] == "supreme_court"]
    if manifest["reused_body_ids"] != reused_ids:
        errors.append("manifest:reused-body-accounting")
    if manifest["expected_counts"] != computed_counts(data, parent, dispositions, observations, seeds):
        errors.append("manifest:computed-counts-mismatch")
    if Counter(o["position_id"] for o in observations) != Counter(PARENT_CHIEF_IDS.values()):
        errors.append("observations:eight-inherited-chief-justices-required")
    if manifest["observed_parent_position_ids"] != [o["position_id"] for o in observations]:
        errors.append("manifest:parent-observation-order")
    for observation in observations:
        old = parent_positions[observation["position_id"]]
        institution = f"{old['jurisdiction_id'].lower()}_supreme_court"
        for sid in observation["source_ids"]:
            if sid not in sources or institution not in source_owners[sid]:
                errors.append(f"observations:source-institution:{observation['position_id']}")
            elif observation["result"] == "label_corroborated" and sources[sid]["access_state"] != "html_read":
                errors.append(f"observations:corroboration-source-unread:{observation['position_id']}")
    if len(positions) != len(new_positions) or Counter(s["key"] for s in seeds) != Counter(positions.keys()):
        errors.append("research:seed-position-accounting")
    if {p["key"]: p["id"] for p in new_positions} != FROZEN_POSITION_IDS:
        errors.append("identity:position-id-map-drift")
    if any(p["role_type_ids"] == ["chief_justice"] for p in new_positions):
        errors.append("identity:inherited-chief-justice-duplicated")
    seed_map = {s["key"]: s for s in seeds}
    disposition_map = {d["institution_key"]: d for d in dispositions}
    expected_new_context_ids = []
    for seed in seeds:
        key = seed["key"]
        institution = seed_institutions.get(key)
        if positions.get(key) != expected_position(seed, FROZEN_CONTEXT_IDS.get(institution)):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:role-source-not-read-html:{key}")
        if roles.get(seed["role_type_ids"][0], {}).get("family_id") != seed["family_key"]:
            errors.append(f"research:template-family-mismatch:{key}")
        expected_form = "office" if seed["family_key"] == "judicial" or seed["role_type_ids"] == ["tribunal_president"] else "organisational_job"
        if seed["position_form"] != expected_form:
            errors.append(f"research:position-form-mismatch:{key}")
    for disposition in dispositions:
        institution = disposition["institution_key"]
        if disposition["category"] == "supreme_court":
            continue  # Inherited contexts are byte-for-byte preserved in prefix.
        if not disposition["seed_keys"]:
            if institution in FROZEN_CONTEXT_IDS:
                errors.append(f"research:deferred-context-minted:{institution}")
            continue
        context_id = FROZEN_CONTEXT_IDS.get(institution)
        expected_new_context_ids.append(context_id)
        expected_body = {
            "id": context_id, "label": disposition["label"], "jurisdiction_id": disposition["jurisdiction"],
            "context_kind": "institutional_context", "canonical_entity_id": None,
            "identity_status": "provisional",
            "source_ids": first_seen(sid for key in disposition["seed_keys"] for sid in seed_map[key]["source_ids"]),
        }
        if bodies.get(context_id) != expected_body:
            errors.append(f"research:body-projection-mismatch:{institution}")
    if new_body_ids != expected_new_context_ids:
        errors.append("identity:append-only-context-accounting")
    if Counter(row["institution_key"] for row in sample["rows"]) != Counter(SELECTED):
        errors.append("sample:institution-accounting")
    if len({row["row_id"] for row in sample["rows"]}) != 24:
        errors.append("sample:duplicate-row-id")
    assigned_positions, assigned_parents, assigned_contexts = [], [], []
    for row in sample["rows"]:
        disposition = disposition_map.get(row["institution_key"])
        if disposition is None:
            errors.append(f"sample:unknown-institution:{row['row_id']}")
            continue
        context_id = FROZEN_CONTEXT_IDS.get(row["institution_key"])
        expected = {
            "institution_key": disposition["institution_key"], "label": disposition["label"],
            "jurisdiction_id": disposition["jurisdiction"], "category": disposition["category"],
            "disposition": disposition["status"], "source_ids": disposition["source_ids"],
            "context_ids": [context_id] if context_id else [],
            "position_ids": [FROZEN_POSITION_IDS[key] for key in disposition["seed_keys"]],
            "parent_position_ids": disposition["parent_position_ids"],
            "canonical_entity_id": None, "gaps": disposition["gaps"],
        }
        if any(row[key] != value for key, value in expected.items()):
            errors.append(f"sample:disposition-projection-mismatch:{row['row_id']}")
        assigned_positions.extend(row["position_ids"])
        assigned_parents.extend(row["parent_position_ids"])
        assigned_contexts.extend(row["context_ids"])
    if Counter(assigned_positions) != Counter(new_ids) or Counter(assigned_parents) != Counter(PARENT_CHIEF_IDS.values()):
        errors.append("sample:position-reference-accounting")
    if Counter(assigned_contexts) != Counter(FROZEN_CONTEXT_IDS.values()):
        errors.append("sample:context-reference-accounting")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"])
    if any(title_counts[(p["body_id"], " ".join(p["title"].casefold().split()))] != 1 for p in new_positions):
        errors.append("identity:duplicate-body-title")
    parent_body_keys = {(b["jurisdiction_id"], b["label"].casefold()) for b in parent["bodies"]}
    if any((b["jurisdiction_id"], b["label"].casefold()) in parent_body_keys for b in new_bodies):
        errors.append("identity:preexisting-context-duplicated")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        if cell["jurisdiction_id"] not in JURISDICTIONS or cell["domain"] not in {"courts", "tribunals"}:
            continue
        additions = [p for p in new_positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and ((p["function_facets"] == ["tribunal"]) == (cell["domain"] == "tribunals"))]
        observations_here = [o for o in observations if o["result"] == "label_corroborated"
                             and cell["domain"] == "courts"
                             and parent_positions[o["position_id"]]["jurisdiction_id"] == cell["jurisdiction_id"]]
        cell["status"] = "sampled"
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = first_seen(cell["source_ids"] + [
            e["source_id"] for p in additions for e in p["evidence"]] + [
            sid for observation in observations_here for sid in observation["source_ids"]])
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")
    if errors:
        return errors
    actual_parent = parent_validator.load_bundle()
    parent_errors = parent_validator.validate_bundle(actual_parent)
    if parent_errors:
        return [f"parent7-validation:{error}" for error in parent_errors]
    errors.extend(core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json")))
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "court_category_rows": len(bundle["court_sample"]["rows"]),
        "inherited_chief_justice_observations": sum(len(r["parent_observations"]) for r in bundle["research"].values()),
        "all_three_historical_indexes_unchanged": True,
        "actual_parent7_and_inherited_pdf_receipts_validated": True,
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
