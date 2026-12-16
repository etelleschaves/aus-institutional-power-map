"""Read-only validation of bounded intermediate and specialist court roles.

Documentary seals are separate from semantic projections. Specialist contexts
may be scoped functions, not separate legal entities or additional paid posts.
Validate the actual parent-eight bundle recursively before a private legacy
projection; never rewrite inherited evidence, source states or indexes.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-08.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
OBSERVED_ON = "2026-10-05"
RESEARCH_KEYS = ("east", "south", "territories")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
CATEGORIES = ("intermediate_court", "coroners_court", "childrens_court", "land_environment")
SELECTED = {f"{jur.lower()}_{category}" for jur in JURISDICTIONS for category in CATEGORIES}
SELECTION_BASIS = "Bounded intermediate and specialist court sampling"
FACETS = {"judicial": "judicial", "court_support": "court_administration", "tribunal": "tribunal"}
HISTORICAL_FILES = ("schema.json", "body-universe.json", "jurisdiction-sample.json",
                    "integrity-sample.json", "court-sample.json")
# Canonical sorted-JSON seals freeze inspected documentary descriptions, not
# legal identity, currentness, holder relationships or staffing quantities.
RESEARCH_DIGESTS = {
    "east": "a4416aca4857de7bd3e7f564d53f4dd9eeaa3e024af3f995803d0eeccf203983",
    "south": "0b437a6a1fb7db8b830aa8cd302327969017df0c48cf56c199e9258df540f84a",
    "territories": "3b83f35b7a810c7ccdfd8aa9cb8d891e7239d28e462c65eaf61e17df1a7de2fa",
}
MANIFEST_DIGEST = "9f62fc8c0b5f41a06d22a81c0f3d9e4f29e739817209fb319bbfbe886f4afbd0"
SAMPLE_DIGEST = "3ca685561e923ca31847957d4bde5d05e237d870516f4f492a2f9d95bc0f5042"
FROZEN_POSITION_IDS = {
    "nsw_district_chief_judge": "gpo-0358", "nsw_district_principal_registrar": "gpo-0359",
    "nsw_state_coroner": "gpo-0360", "nsw_childrens_president": "gpo-0361",
    "nsw_land_environment_chief_judge": "gpo-0362", "nsw_land_environment_registrar": "gpo-0363",
    "vic_county_chief_judge": "gpo-0364", "vic_state_coroner": "gpo-0365",
    "vic_childrens_president": "gpo-0366", "qld_district_chief_judge": "gpo-0367",
    "qld_state_coroner": "gpo-0368", "qld_childrens_president": "gpo-0369",
    "qld_land_president": "gpo-0370", "wa_district_chief_judge": "gpo-0371",
    "wa_district_principal_registrar": "gpo-0372", "wa_state_coroner": "gpo-0373",
    "wa_childrens_president": "gpo-0374", "wa_childrens_registrar": "gpo-0375",
    "sa_district_chief_judge": "gpo-0376", "sa_state_coroner": "gpo-0377",
    "sa_youth_judge": "gpo-0378", "sa_youth_court_registrar": "gpo-0379",
    "sa_erd_senior_judge": "gpo-0380", "tas_chief_coroner": "gpo-0381",
    "act_coroners_chief_coroner": "gpo-0382", "act_coroners_registrar": "gpo-0383",
    "nt_coroners_territory_coroner": "gpo-0384", "nt_youth_managing_judge": "gpo-0385",
}
FROZEN_CONTEXT_IDS = {
    "nsw_intermediate_court": "gpb-0176", "nsw_coroners_court": "gpb-0177",
    "nsw_childrens_court": "gpb-0178", "nsw_land_environment": "gpb-0179",
    "vic_intermediate_court": "gpb-0180", "vic_coroners_court": "gpb-0181",
    "vic_childrens_court": "gpb-0182", "qld_intermediate_court": "gpb-0183",
    "qld_coroners_court": "gpb-0184", "qld_childrens_court": "gpb-0185",
    "qld_land_environment": "gpb-0186", "wa_intermediate_court": "gpb-0187",
    "wa_coroners_court": "gpb-0188", "wa_childrens_court": "gpb-0189",
    "sa_intermediate_court": "gpb-0190", "sa_coroners_court": "gpb-0191",
    "sa_childrens_court": "gpb-0192", "sa_land_environment": "gpb-0193",
    "tas_coroners_court": "gpb-0194", "act_coroners_court": "gpb-0195",
    "nt_coroners_court": "gpb-0196", "nt_childrens_court": "gpb-0197",
}
REUSED_CONTEXT_IDS = {}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch9_actual_parent8", PARENT / "validate_batch.py")
core = import_file("spine_batch9_legacy_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bundle():
    files = {"schema": "schema.json", "catalog": "catalog.json", "universe": "body-universe.json",
             "sample": "jurisdiction-sample.json", "integrity_sample": "integrity-sample.json",
             "court_sample": "court-sample.json", "specialist_sample": "specialist-sample.json",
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
        "batch_id": {"const": "government-positions-batch-09"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 11, 11), "selected_institution_keys": strings(32),
        "added_position_ids": strings(), "added_body_ids": strings(), "reused_body_ids": strings(),
        "added_source_ids": strings(), "inherited_pdf_source_ids": strings(3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({key: text for key in (
            "body_universe", "jurisdiction_sample", "integrity_sample", "court_sample", "specialist_sample")}),
        "limits": text,
    })


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    jurisdiction, category = {"enum": list(JURISDICTIONS)}, {"enum": list(CATEGORIES)}
    role_ids = [r["id"] for r in read_json(PARENT / "catalog.json")["role_types"]
                if r["family_id"] in FACETS and r["id"] != "chief_justice"]
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"enum": list(FACETS)}, "role_type_ids": array({"enum": role_ids}, 1, 1),
        "cardinality_kind": {"const": "singleton"}, "position_form": {"enum": ["office", "organisational_job"]},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": sorted(SELECTED)}, "label": text, "jurisdiction": jurisdiction,
        "category": category, "status": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "seed_keys": strings(), "gaps": strings(1), "selection_basis": {"const": SELECTION_BASIS},
    })
    research = obj({"sources": array(source, 1), "position_seeds": array(seed),
                    "institution_dispositions": array(disposition, 1)})
    row = obj({
        "row_id": text, "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction_id": jurisdiction, "category": category, "disposition": {"enum": ["sampled", "deferred"]},
        "source_ids": strings(1), "context_ids": strings(), "position_ids": strings(),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": text, "observed_on": {"const": OBSERVED_ON}, "universe_status": text,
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
        "specialist_sample": sample, "manifest": manifest_schema(),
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
    data, manifest, sample = bundle["catalog"], bundle["manifest"], bundle["specialist_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:specialist-sample-changed")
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
    source_owners, seed_institutions = defaultdict(set), {}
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
            if d["status"] != ("sampled" if d["seed_keys"] else "deferred") or len(d["seed_keys"]) > 2:
                errors.append(f"research:bounded-sampling-disposition:{institution}")
            assigned_seeds.extend(d["seed_keys"])
            assigned_sources.update(d["source_ids"])
            if not set(d["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{institution}")
            for sid in d["source_ids"]:
                source_owners[sid].add(jur)
            families = []
            for key in d["seed_keys"]:
                seed_institutions[key] = institution
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (jur, d["label"]):
                    errors.append(f"research:seed-institution:{key}")
                    continue
                families.append(seed["family_key"])
                if not set(seed["source_ids"]).issubset(d["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
            if sum(f in {"judicial", "tribunal"} for f in families) > 1 or families.count("court_support") > 1:
                errors.append(f"research:leadership-registry-budget:{institution}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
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
        if positions.get(key) != expected_position(seed, FROZEN_CONTEXT_IDS.get(seed_institutions.get(key))):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:role-source-not-read-html:{key}")
        if roles.get(seed["role_type_ids"][0], {}).get("family_id") != seed["family_key"]:
            errors.append(f"research:template-family-mismatch:{key}")
        expected_form = "office" if seed["family_key"] == "judicial" or seed["role_type_ids"] == ["tribunal_president"] else "organisational_job"
        if seed["position_form"] != expected_form:
            errors.append(f"research:position-form-mismatch:{key}")
    expected_new_ids = []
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
        expected_new_ids.append(context_id)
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
    if len(set(FROZEN_CONTEXT_IDS.values())) != len(FROZEN_CONTEXT_IDS):
        errors.append("identity:unreviewed-context-coalescing")
    if Counter(row["institution_key"] for row in sample["rows"]) != Counter(SELECTED):
        errors.append("sample:institution-accounting")
    if len({r["row_id"] for r in sample["rows"]}) != 32:
        errors.append("sample:duplicate-row-id")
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
    if Counter(assigned_positions) != Counter(new_ids):
        errors.append("sample:position-reference-accounting")
    if Counter(assigned_contexts) != Counter(FROZEN_CONTEXT_IDS.values()):
        errors.append("sample:context-reference-accounting")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"])
    if any(title_counts[(p["body_id"], " ".join(p["title"].casefold().split()))] != 1 for p in new_positions):
        errors.append("identity:duplicate-body-title")
    old_contexts = {(b["jurisdiction_id"], b["label"].casefold()) for b in parent["bodies"]}
    if any((b["jurisdiction_id"], b["label"].casefold()) in old_contexts for b in new_bodies):
        errors.append("identity:preexisting-context-duplicated")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        additions = [p for p in new_positions if p["jurisdiction_id"] == cell["jurisdiction_id"]
                     and cell["domain"] == ("tribunals" if p["function_facets"] == ["tribunal"] else "courts")]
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
        return [f"parent8-validation:{error}" for error in parent_errors]
    return core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json"))


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "specialist_category_rows": len(bundle["specialist_sample"]["rows"]),
        "deferred_category_rows": sum(r["disposition"] == "deferred" for r in bundle["specialist_sample"]["rows"]),
        "all_four_historical_indexes_unchanged": True,
        "actual_parent8_and_inherited_pdf_receipts_validated": True,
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
