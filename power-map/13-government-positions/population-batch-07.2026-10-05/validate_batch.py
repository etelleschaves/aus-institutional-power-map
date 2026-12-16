"""Read-only validation of the bounded, unreviewed integrity-office sample.

The immutable documentary seals record exactly which evidence was inspected;
they do not certify its truth, currentness, legal identity or human approval.
The actual batch-six bundle, including its PDF receipts, must validate before a
temporary legacy compatibility projection of this catalogue can be inspected.
No projected source state is written back to the bundle or the filesystem.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-06.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
RESEARCH_KEYS = ("east", "south", "territories")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
CATEGORIES = ("audit", "ombudsman", "electoral", "anti_corruption")
SELECTED = {f"{jur.lower()}_{category}" for jur in JURISDICTIONS for category in CATEGORIES}
SELECTION_BASIS = "Bounded state and territory integrity and electoral office sampling"
ROLE_BY_CATEGORY = {
    "audit": "auditor_general", "ombudsman": "ombudsman",
    "electoral": "electoral_commissioner", "anti_corruption": "anti_corruption_commissioner",
}
ROLE_IDS = tuple(ROLE_BY_CATEGORY.values()) + ("integrity_deputy",)
OBSERVED_ON = "2026-10-05"
# Frozen from the final independently inspected research and integration.
# Canonical JSON hashes deliberately avoid embedding duplicate documentary prose.
RESEARCH_DIGESTS = {
    "east": "96239d8cc4c3ed39d78f9033a6479a0379ed8a48d1914e8b4b33ff8cea714404",
    "south": "f01c27e6ae974925a6fed363ca4ee3f1ed02865d06e1bd9cb9aa2152b926191f",
    "territories": "23b26d1c0f12e2aeed4f54dbe8850b942986b88a04b5e6aad3d4f871979fb761",
}
MANIFEST_DIGEST = "df5e4f6894956d9d3e4d7d3a2a7ba5bd4c1a8b9d6112c2f25f97fd3f5214499f"
SAMPLE_DIGEST = "33293ae10c1559a83acdd03556696e2d86e5e471a40d6408e36b49ff53ca5dad"
FROZEN_POSITION_IDS = {
    "nsw_audit_auditor_general": "gpo-0277", "nsw_ombudsman_head": "gpo-0278",
    "nsw_electoral_commissioner": "gpo-0279", "nsw_icac_chief_commissioner": "gpo-0280",
    "vic_audit_auditor_general": "gpo-0281", "vic_audit_deputy": "gpo-0282",
    "vic_ombudsman_head": "gpo-0283", "vic_electoral_commissioner": "gpo-0284",
    "vic_ibac_commissioner": "gpo-0285", "qld_audit_auditor_general": "gpo-0286",
    "qld_ombudsman_head": "gpo-0287", "qld_electoral_commissioner": "gpo-0288",
    "qld_ccc_chairperson": "gpo-0289", "wa_auditor_general": "gpo-0290",
    "wa_ombudsman": "gpo-0291", "wa_deputy_ombudsman": "gpo-0292",
    "wa_electoral_commissioner": "gpo-0293", "wa_deputy_electoral_commissioner": "gpo-0294",
    "wa_ccc_commissioner": "gpo-0295", "wa_ccc_deputy_commissioner": "gpo-0296",
    "sa_auditor_general": "gpo-0297", "sa_deputy_auditor_general": "gpo-0298",
    "sa_ombudsman": "gpo-0299", "sa_deputy_ombudsman": "gpo-0300",
    "sa_electoral_commissioner": "gpo-0301", "sa_icac_commissioner": "gpo-0302",
    "sa_icac_deputy_commissioner": "gpo-0303", "tas_auditor_general": "gpo-0304",
    "tas_deputy_auditor_general": "gpo-0305", "tas_ombudsman": "gpo-0306",
    "tas_electoral_commissioner": "gpo-0307", "tas_integrity_chief_commissioner": "gpo-0308",
    "act_auditor_general": "gpo-0309", "act_ombudsman": "gpo-0310",
    "act_electoral_commissioner": "gpo-0311", "act_integrity_commissioner": "gpo-0312",
    "nt_auditor_general": "gpo-0313", "nt_electoral_commissioner": "gpo-0314",
    "nt_integrity_ethics_commissioner": "gpo-0315",
}
FROZEN_BODY_IDS = {
    "nsw_audit": "gpb-0129", "nsw_ombudsman": "gpb-0130", "nsw_electoral": "gpb-0131",
    "nsw_anti_corruption": "gpb-0132", "vic_audit": "gpb-0133", "vic_ombudsman": "gpb-0134",
    "vic_electoral": "gpb-0135", "vic_anti_corruption": "gpb-0136", "qld_audit": "gpb-0137",
    "qld_ombudsman": "gpb-0138", "qld_electoral": "gpb-0139", "qld_anti_corruption": "gpb-0140",
    "wa_audit": "gpb-0141", "wa_ombudsman": "gpb-0142", "wa_electoral": "gpb-0143",
    "wa_anti_corruption": "gpb-0144", "sa_audit": "gpb-0145", "sa_ombudsman": "gpb-0146",
    "sa_electoral": "gpb-0147", "sa_anti_corruption": "gpb-0148", "tas_audit": "gpb-0149",
    "tas_ombudsman": "gpb-0150", "tas_electoral": "gpb-0151", "tas_anti_corruption": "gpb-0152",
    "act_audit": "gpb-0153", "act_ombudsman": "gpb-0154", "act_electoral": "gpb-0155",
    "act_anti_corruption": "gpb-0156", "nt_audit": "gpb-0157", "nt_electoral": "gpb-0158",
    "nt_anti_corruption": "gpb-0159",
}


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent_validator = import_file("spine_batch7_actual_parent6", PARENT / "validate_batch.py")
core = import_file("spine_batch7_legacy_core", CORE / "validate.py")


def read_json(path):
    return json.loads(path.read_text())


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bundle():
    return {
        "schema": read_json(HERE / "schema.json"),
        "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "sample": read_json(HERE / "jurisdiction-sample.json"),
        "integrity_sample": read_json(HERE / "integrity-sample.json"),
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
    file_hash = obj({
        "path": text, "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
    })
    counts = obj({key: count for key in (
        "positions", "identifiable_positions", "position_pools", "role_templates",
        "institutional_contexts", "sources", "added_positions", "added_bodies", "added_sources",
        "selected_category_rows", "sampled_category_rows", "deferred_category_rows",
    )} | {
        "sources_by_access": obj({state: count for state in (
            "html_read", "discovery_only", "unavailable", "pdf_read")}),
        "added_positions_by_jurisdiction": obj({jur: count for jur in JURISDICTIONS}),
    })
    return obj({
        "batch_id": {"const": "government-positions-batch-07"}, "created_on": {"const": OBSERVED_ON},
        "status": {"const": "local_research_unreviewed"}, "holders_included": {"const": False},
        "canonical_import_authorized": {"const": False}, "national_completeness_claim": {"const": False},
        "parent_files": array(file_hash, 9, 9), "selected_institution_keys": strings(32),
        "added_position_ids": strings(39), "added_body_ids": strings(31), "added_source_ids": strings(65),
        "inherited_pdf_source_ids": strings(3), "expected_counts": counts,
        "schema_extension": obj({
            "base_version": {"const": "0.1.0"}, "local_version": {"const": "0.1.1"},
            "change": text, "validation_bridge": text, "canonical_ontology_changed": {"const": False},
        }),
        "historical_indexes": obj({"body_universe": text, "jurisdiction_sample": text, "integrity_sample": text}),
        "limits": text,
    })


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    jurisdiction = {"enum": list(JURISDICTIONS)}
    category = {"enum": list(CATEGORIES)}
    disposition_status = {"enum": ["sampled", "deferred"]}
    source = copy.deepcopy(catalog_schema["properties"]["sources"]["items"])
    source["properties"]["access_state"] = {"enum": ["html_read", "discovery_only", "unavailable"]}
    source["properties"]["accessed_on"] = {"const": OBSERVED_ON}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jurisdiction,
        "family_key": {"const": "integrity"},
        "role_type_ids": array({"enum": list(ROLE_IDS)}, 1, 1),
        "cardinality_kind": {"const": "singleton"}, "position_form": {"const": "office"},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction": jurisdiction, "category": category, "status": disposition_status,
        "source_ids": strings(1), "seed_keys": strings(), "gaps": strings(1),
        "selection_basis": {"const": SELECTION_BASIS},
    })
    research = obj({
        "sources": array(source, 1), "position_seeds": array(seed),
        "institution_dispositions": array(disposition, 1),
    })
    sample_row = obj({
        "row_id": text, "institution_key": {"enum": sorted(SELECTED)}, "label": text,
        "jurisdiction_id": jurisdiction, "category": category,
        "disposition": disposition_status, "source_ids": strings(1),
        "context_ids": strings(), "position_ids": strings(),
        "canonical_entity_id": {"type": "null"}, "link_basis": text, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": text, "observed_on": {"const": OBSERVED_ON}, "universe_status": text,
        "selection_rule": text, "jurisdiction_ids": array(jurisdiction, 8, 8),
        "categories": array(category, 4, 4), "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"}, "rows": array(sample_row, 32, 32),
    })
    return obj({
        "schema": {"const": catalog_schema}, "catalog": catalog_schema,
        "universe": {"const": read_json(PARENT / "body-universe.json")},
        "sample": {"const": read_json(PARENT / "jurisdiction-sample.json")},
        "integrity_sample": sample, "manifest": manifest_schema(),
        "research": obj({key: research for key in RESEARCH_KEYS}),
    })


def legacy_projection(data):
    """Transient compatibility copy; stored PDF provenance is never rewritten."""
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
        "record_kind": "identifiable_position", "position_form": "office", "body_id": body_id,
        "jurisdiction_id": seed["jurisdiction"],
        "government_level": "territory" if seed["jurisdiction"] in {"ACT", "NT"} else "state",
        "role_type_ids": seed["role_type_ids"], "function_facets": ["oversight"],
        "classification_status": "analyst_proposed", "identity_status": "provisional",
        "canonical_entity_id": None, "existence_basis": "public_source_description",
        "current_status": "not_assessed", "vacancy_status": "not_assessed",
        "observed_on": OBSERVED_ON, "valid_from": None, "valid_to": None,
        "capacity": None, "pool_boundary": None,
        "evidence": [{"source_id": sid, "locator": seed["locator"],
                      "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        "limitations": seed["limit"], "review_status": "unreviewed",
    }


def computed_counts(data, parent, dispositions):
    new_sources = data["sources"][len(parent["sources"]):]
    return {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "sources": len(data["sources"]),
        "added_positions": len(data["positions"]) - len(parent["positions"]),
        "added_bodies": len(data["bodies"]) - len(parent["bodies"]),
        "added_sources": len(new_sources), "selected_category_rows": len(dispositions),
        "sampled_category_rows": sum(d["status"] == "sampled" for d in dispositions),
        "deferred_category_rows": sum(d["status"] == "deferred" for d in dispositions),
        "sources_by_access": dict(Counter(s["access_state"] for s in data["sources"])),
        "added_positions_by_jurisdiction": dict(Counter(
            p["jurisdiction_id"] for p in data["positions"][len(parent["positions"]):])),
    }


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    # Full schema 0.1.1 validation, not a permissive pre-bridge approximation.
    catalog_schema = expected_catalog_schema()
    schema = contract_schema(catalog_schema)
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, error.absolute_path))}:{error.validator}"
              for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, manifest = bundle["catalog"], bundle["manifest"]
    sample = bundle["integrity_sample"]
    parent = read_json(PARENT / "catalog.json")
    for group in RESEARCH_KEYS:
        if canonical_digest(bundle["research"][group]) != RESEARCH_DIGESTS.get(group):
            errors.append(f"seal:documented-research-changed:{group}")
    if canonical_digest(manifest) != MANIFEST_DIGEST:
        errors.append("seal:manifest-changed")
    if canonical_digest(sample) != SAMPLE_DIGEST:
        errors.append("seal:integrity-sample-changed")
    for filename in ("schema.json", "body-universe.json", "jurisdiction-sample.json"):
        if (HERE / filename).read_bytes() != (PARENT / filename).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{filename}")
    for table in ("positions", "bodies", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"positions", "bodies", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    # Do not follow arbitrary candidate paths: the documentary seal must pass.
    if errors:
        return errors
    for entry in manifest["parent_files"]:
        path = REPO / entry["path"]
        if path.resolve().parent not in {PARENT.resolve(), CORE.resolve()}:
            errors.append(f"parent:unexpected-path:{entry['path']}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            errors.append(f"parent:changed:{entry['path']}")
    for name in ("sources", "positions", "bodies", "role_types"):
        ids = [row["id"] for row in data[name]]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate:{name}")
    if errors:
        return errors

    new_positions = data["positions"][len(parent["positions"]):]
    new_bodies = data["bodies"][len(parent["bodies"]):]
    new_sources = data["sources"][len(parent["sources"]):]
    positions = {row["key"]: row for row in new_positions}
    bodies = {row["id"]: row for row in new_bodies}
    sources = {row["id"]: row for row in new_sources}
    new_ids = [row["id"] for row in new_positions]
    body_ids = [row["id"] for row in new_bodies]
    source_ids = [row["id"] for row in new_sources]
    for field, actual in (("added_position_ids", new_ids), ("added_body_ids", body_ids),
                          ("added_source_ids", source_ids)):
        if manifest[field] != actual:
            errors.append(f"manifest:appended-row-order:{field}")
    if (len(new_positions), len(data["positions"]), len(new_bodies), len(data["bodies"])) != (39, 315, 31, 159):
        errors.append("counts:position-or-body-total")
    if Counter(p["record_kind"] for p in data["positions"]) != {
            "identifiable_position": 285, "position_pool": 30}:
        errors.append("counts:record-kind-total")
    if any(source["access_state"] == "pdf_read" for source in new_sources):
        errors.append("evidence:new-pdf-prohibited")
    inherited_pdf_ids = [s["id"] for s in parent["sources"] if s["access_state"] == "pdf_read"]
    if [s["id"] for s in data["sources"] if s["access_state"] == "pdf_read"] != inherited_pdf_ids:
        errors.append("evidence:inherited-pdf-provenance-changed")
    if manifest["inherited_pdf_source_ids"] != inherited_pdf_ids:
        errors.append("manifest:inherited-pdf-source-set")

    seeds, research_sources, dispositions = [], [], []
    source_owners = defaultdict(set)
    seed_institutions = {}
    for group in RESEARCH_KEYS:
        research = bundle["research"][group]
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        dispositions.extend(research["institution_dispositions"])
        local_seeds = {seed["key"]: seed for seed in research["position_seeds"]}
        local_sources = {source["id"] for source in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for disposition in research["institution_dispositions"]:
            institution = disposition["institution_key"]
            jurisdiction, category = disposition["jurisdiction"], disposition["category"]
            if institution != f"{jurisdiction.lower()}_{category}":
                errors.append(f"research:institution-jurisdiction-category:{institution}")
            seed_keys = disposition["seed_keys"]
            if disposition["status"] == "sampled" and not 1 <= len(seed_keys) <= 2:
                errors.append(f"research:sampled-office-count:{institution}")
            if disposition["status"] == "deferred" and seed_keys:
                errors.append(f"research:deferred-has-offices:{institution}")
            if (disposition["status"] == "deferred") != (institution == "nt_ombudsman"):
                errors.append(f"research:unexpected-deferral:{institution}")
            assigned_seeds.extend(seed_keys)
            assigned_sources.update(disposition["source_ids"])
            if not set(disposition["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{institution}")
            for sid in disposition["source_ids"]:
                source_owners[sid].add(institution)
            for key in seed_keys:
                seed_institutions[key] = institution
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (jurisdiction, disposition["label"]):
                    errors.append(f"research:seed-institution:{key}")
                    continue
                if not set(seed["source_ids"]).issubset(disposition["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
                if seed["role_type_ids"][0] not in {ROLE_BY_CATEGORY[category], "integrity_deputy"}:
                    errors.append(f"research:template-category:{key}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:seed-accounting:{group}")
        if assigned_sources != local_sources:
            errors.append(f"research:source-accounting:{group}")
    for label, rows, field in (("seed", seeds, "key"), ("source", research_sources, "id"),
                               ("institution", dispositions, "institution_key")):
        values = [row[field] for row in rows]
        if len(values) != len(set(values)):
            errors.append(f"research:duplicate-{label}")
    if Counter(d["institution_key"] for d in dispositions) != Counter(SELECTED):
        errors.append("research:selected-institution-accounting")
    if any(len(owners) > 1 and owners != {"nt_ombudsman", "nt_anti_corruption"}
           for owners in source_owners.values()):
        errors.append("research:unexpected-shared-source")
    if research_sources != new_sources:
        errors.append("research:catalog-source-order-or-facts")
    if manifest["selected_institution_keys"] != [d["institution_key"] for d in dispositions]:
        errors.append("manifest:selected-institution-accounting")
    if manifest["expected_counts"] != computed_counts(data, parent, dispositions):
        errors.append("manifest:computed-counts-mismatch")
    if len(positions) != len(new_positions) or Counter(s["key"] for s in seeds) != Counter(positions.keys()):
        errors.append("research:seed-position-accounting")
    if {p["key"]: p["id"] for p in new_positions} != FROZEN_POSITION_IDS:
        errors.append("identity:position-id-map-drift")
    if set(bodies) != set(FROZEN_BODY_IDS.values()):
        errors.append("identity:body-id-set-drift")

    seed_map = {seed["key"]: seed for seed in seeds}
    disposition_map = {d["institution_key"]: d for d in dispositions}
    for seed in seeds:
        key = seed["key"]
        institution = seed_institutions.get(key)
        if positions.get(key) != expected_position(seed, FROZEN_BODY_IDS.get(institution)):
            errors.append(f"research:position-projection-mismatch:{key}")
        if any(sid not in sources or sources[sid]["access_state"] != "html_read" for sid in seed["source_ids"]):
            errors.append(f"evidence:office-source-not-read-html:{key}")
    for disposition in dispositions:
        institution = disposition["institution_key"]
        if not disposition["seed_keys"]:
            if institution in FROZEN_BODY_IDS:
                errors.append(f"research:deferred-body-minted:{institution}")
            continue
        expected_body = {
            "id": FROZEN_BODY_IDS.get(institution), "label": disposition["label"],
            "jurisdiction_id": disposition["jurisdiction"], "context_kind": "institutional_context",
            "canonical_entity_id": None, "identity_status": "provisional",
            "source_ids": first_seen(sid for key in disposition["seed_keys"]
                                     for sid in seed_map[key]["source_ids"]),
        }
        if bodies.get(expected_body["id"]) != expected_body:
            errors.append(f"research:body-projection-mismatch:{institution}")
    if "nt_integrity_ethics_commissioner" not in positions or any(
            key in positions for key in ("nt_ombudsman", "nt_deputy_ombudsman", "nt_icac_commissioner")):
        errors.append("identity:nt-transition-office-split")
    if (len(sample["rows"]) != 32 or
            Counter(row["institution_key"] for row in sample["rows"]) != Counter(SELECTED)):
        errors.append("sample:institution-accounting")
    if len({row["row_id"] for row in sample["rows"]}) != 32:
        errors.append("sample:duplicate-row-id")
    if set(sample["jurisdiction_ids"]) != set(JURISDICTIONS) or set(sample["categories"]) != set(CATEGORIES):
        errors.append("sample:selection-dimensions")
    assigned_positions, assigned_bodies = [], []
    for row in sample["rows"]:
        disposition = disposition_map.get(row["institution_key"])
        if disposition is None:
            errors.append(f"sample:unknown-institution:{row['row_id']}")
            continue
        context_ids = [FROZEN_BODY_IDS[row["institution_key"]]] if disposition["seed_keys"] else []
        position_ids = [FROZEN_POSITION_IDS[key] for key in disposition["seed_keys"]]
        projection = {
            "institution_key": disposition["institution_key"], "label": disposition["label"],
            "jurisdiction_id": disposition["jurisdiction"], "category": disposition["category"],
            "disposition": disposition["status"], "source_ids": disposition["source_ids"],
            "context_ids": context_ids, "position_ids": position_ids,
            "canonical_entity_id": None, "gaps": disposition["gaps"],
        }
        if any(row[key] != value for key, value in projection.items()):
            errors.append(f"sample:disposition-projection-mismatch:{row['row_id']}")
        assigned_positions.extend(row["position_ids"])
        assigned_bodies.extend(row["context_ids"])
    if Counter(assigned_positions) != Counter(new_ids) or Counter(assigned_bodies) != Counter(body_ids):
        errors.append("sample:record-reference-accounting")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in data["positions"])
    for position in new_positions:
        if title_counts[(position["body_id"], " ".join(position["title"].casefold().split()))] != 1:
            errors.append(f"identity:duplicate-body-title:{position['id']}")
    parent_body_keys = {(b["jurisdiction_id"], b["label"].casefold()) for b in parent["bodies"]}
    if any((b["jurisdiction_id"], b["label"].casefold()) in parent_body_keys for b in new_bodies):
        errors.append("identity:preexisting-body-context-duplicated")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        if cell["jurisdiction_id"] not in JURISDICTIONS or cell["domain"] != "oversight":
            continue
        additions = [p for p in new_positions if p["jurisdiction_id"] == cell["jurisdiction_id"]]
        cell["status"] = "sampled"
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = first_seen(cell["source_ids"] + [
            evidence["source_id"] for p in additions for evidence in p["evidence"]])
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")
    if errors:
        return errors

    # Crucial bridge gate: inspect the actual immutable parent, never this bundle
    # with its appended offices disguised as batch six. This checks PDF receipts.
    parent_bundle = parent_validator.load_bundle()
    parent_errors = parent_validator.validate_bundle(parent_bundle)
    if parent_errors:
        return [f"parent6-validation:{error}" for error in parent_errors]
    errors.extend(core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json")))
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "new_contexts": len(bundle["manifest"]["added_body_ids"]),
        "integrity_category_rows": len(bundle["integrity_sample"]["rows"]),
        "deferred_category_rows": sum(row["disposition"] == "deferred" for row in bundle["integrity_sample"]["rows"]),
        "historical_universe_and_sample_unchanged": True,
        "inherited_pdf_receipts_validated_in_actual_parent": True,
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
