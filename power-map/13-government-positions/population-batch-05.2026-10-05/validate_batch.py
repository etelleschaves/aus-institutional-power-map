"""Read-only checks for the fifth provisional government-position population batch.

Internal accounting and regression checks are not source truth or human approval.
No network, database writes, canonical imports or deployments occur here.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-04.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
RESEARCH_KEYS = ("east", "southwest", "territories")
JURISDICTIONS = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
LINK_BASIS = "Provisional navigation association between the selected official institution description and sampled office labels; not canonical identity, a legal entity equivalence, appointment authority or control."
SELECTION_RULE = "Analyst-selected central coordinating and treasury/finance administration in six states and two self-governing territories, each supported by official institutional pages. This is a bounded selected-body set, not a government-wide entity census or a comparable departmental-count denominator."
SELECTED = {
    "nsw_premiers_department": [
        "NSW",
        "Premier's Department"
    ],
    "nsw_treasury": [
        "NSW",
        "NSW Treasury"
    ],
    "nsw_cabinet_office": [
        "NSW",
        "The Cabinet Office"
    ],
    "vic_department_premier_cabinet": [
        "VIC",
        "Department of Premier and Cabinet"
    ],
    "vic_department_treasury_finance": [
        "VIC",
        "Department of Treasury and Finance"
    ],
    "qld_department_premier_cabinet": [
        "QLD",
        "Department of the Premier and Cabinet"
    ],
    "qld_treasury": [
        "QLD",
        "Queensland Treasury"
    ],
    "wa_premier_cabinet": [
        "WA",
        "Department of the Premier and Cabinet"
    ],
    "wa_treasury_finance": [
        "WA",
        "Department of Treasury and Finance"
    ],
    "sa_premier_cabinet": [
        "SA",
        "Department of the Premier and Cabinet"
    ],
    "sa_treasury_finance": [
        "SA",
        "Department of Treasury and Finance"
    ],
    "tas_premier_cabinet": [
        "TAS",
        "Department of Premier and Cabinet"
    ],
    "tas_treasury_finance": [
        "TAS",
        "Department of Treasury and Finance"
    ],
    "act_cmtedd": [
        "ACT",
        "Chief Minister, Treasury and Economic Development Directorate"
    ],
    "nt_cmc": [
        "NT",
        "Department of the Chief Minister and Cabinet"
    ],
    "nt_dtf": [
        "NT",
        "Department of Treasury and Finance"
    ]
}
ADOPTED_ROLES = {
    "nsw_premiers_department_secretary": [
        "department_secretary"
    ],
    "nsw_premiers_department_deputy_investment": [
        "deputy_agency_head"
    ],
    "nsw_treasury_secretary": [
        "department_secretary"
    ],
    "nsw_treasury_deputy_economic_strategy": [
        "deputy_agency_head"
    ],
    "nsw_treasury_deputy_policy_budget": [
        "deputy_agency_head"
    ],
    "nsw_treasury_deputy_financial_management": [
        "deputy_agency_head"
    ],
    "nsw_cabinet_office_secretary": [
        "department_secretary"
    ],
    "nsw_cabinet_office_deputy_social_policy": [
        "deputy_agency_head"
    ],
    "vic_dpc_secretary": [
        "department_secretary"
    ],
    "vic_dpc_deputy_public_administration": [
        "deputy_agency_head"
    ],
    "vic_dpc_deputy_social_policy": [
        "deputy_agency_head"
    ],
    "vic_dpc_deputy_first_peoples": [
        "deputy_agency_head"
    ],
    "vic_dtf_secretary": [
        "department_secretary"
    ],
    "vic_dtf_deputy_economic": [
        "deputy_agency_head"
    ],
    "vic_dtf_deputy_budget_finance": [
        "deputy_agency_head"
    ],
    "vic_dtf_deputy_infrastructure": [
        "deputy_agency_head"
    ],
    "qld_dpc_director_general": [
        "director_general"
    ],
    "qld_treasury_under_treasurer": [
        "agency_head"
    ],
    "wa_dpc_director_general": [
        "director_general"
    ],
    "wa_dpc_deputy_aboriginal_community": [
        "deputy_agency_head"
    ],
    "wa_dpc_deputy_delivery_policy": [
        "deputy_agency_head"
    ],
    "wa_dpc_government_cio": [
        "chief_information_officer"
    ],
    "wa_dtf_under_treasurer": [
        "agency_head"
    ],
    "wa_dtf_deputy_under_treasurer_economic": [
        "deputy_agency_head"
    ],
    "wa_dtf_assistant_advisory": [
        "division_head"
    ],
    "wa_dtf_assistant_budget_governance": [
        "division_head"
    ],
    "sa_dpc_chief_executive": [
        "agency_head"
    ],
    "sa_dpc_deputy_chief_executive": [
        "deputy_agency_head"
    ],
    "sa_dpc_chief_operating_officer": [
        "chief_operating_officer"
    ],
    "sa_dpc_executive_economic_environment_infrastructure": [
        "division_head"
    ],
    "sa_dtf_under_treasurer": [
        "agency_head"
    ],
    "sa_dtf_deputy_under_treasurer_coo": [
        "deputy_agency_head",
        "chief_operating_officer"
    ],
    "sa_dtf_director_accounting_financial": [
        "branch_head"
    ],
    "sa_dtf_executive_budget_performance": [
        "branch_head"
    ],
    "tas_dpac_secretary_state_service": [
        "department_secretary"
    ],
    "tas_dpac_associate_secretary_coo": [
        "associate_agency_head",
        "chief_operating_officer"
    ],
    "tas_dpac_deputy_policy_reform": [
        "deputy_agency_head"
    ],
    "tas_dpac_chief_financial_officer": [
        "chief_finance_officer"
    ],
    "tas_dtf_secretary": [
        "department_secretary"
    ],
    "act_cmtedd_head_service_dg": [
        "director_general"
    ],
    "act_cmtedd_under_treasurer": [
        "division_head"
    ],
    "act_cmtedd_corporate_manager": [
        "division_head"
    ],
    "nt_cmc_chief_executive": [
        "agency_head"
    ],
    "nt_dtf_under_treasurer": [
        "agency_head"
    ]
}
BASE = "power-map/13-government-positions/"
PARENT_PATHS = {BASE + "population-batch-04.2026-10-05/" + name
                for name in ("catalog.json", "body-universe.json", "verification.json")} | {
                BASE + "spine.v0.1.0/" + name for name in ("schema.json", "validate.py")}
spec = importlib.util.spec_from_file_location("spine_batch5_core_validation", CORE / "validate.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)


def read_json(path):
    return json.loads(path.read_text())


def load_bundle():
    return {
        "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "sample": read_json(HERE / "jurisdiction-sample.json"),
        "manifest": read_json(HERE / "batch-manifest.json"),
        "research": {key: read_json(HERE / f"research-{key}.json") for key in RESEARCH_KEYS},
    }


def obj(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def strings(minimum=0):
    return {"type": "array", "items": {"type": "string", "minLength": 1},
            "minItems": minimum, "uniqueItems": True}


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    date = {"type": "string", "format": "date"}
    jur = {"enum": list(JURISDICTIONS)}
    institution = {"enum": sorted(SELECTED)}
    seed = obj({
        "key": text, "title": text, "body": text, "jurisdiction": jur,
        "family_key": {"const": "administration"}, "role_type_ids": strings(1),
        "cardinality_kind": {"const": "singleton"},
        "source_ids": strings(1), "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": institution, "label": text, "jurisdiction": jur,
        "status": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "seed_keys": strings(), "gaps": strings(1), "selection_basis": text,
    })
    research = obj({
        "sources": {"type": "array", "items": catalog_schema["properties"]["sources"]["items"],
                    "minItems": 1, "uniqueItems": True},
        "position_seeds": {"type": "array", "items": seed, "minItems": 1, "uniqueItems": True},
        "institution_dispositions": {"type": "array", "items": disposition, "minItems": 1,
                                     "uniqueItems": True},
    })
    sample_row = obj({
        "row_id": {"type": "string", "pattern": "^sts-[0-9]{4}$"},
        "institution_key": institution, "label": text, "jurisdiction_id": jur,
        "selection_basis": text, "source_ids": strings(1),
        "context_ids": strings(), "position_ids": strings(),
        "disposition": {"enum": ["sampled", "deferred"]},
        "canonical_entity_id": {"type": "null"}, "link_basis": {"const": LINK_BASIS}, "gaps": strings(1),
    })
    sample = obj({
        "sample_id": {"const": "state-territory-central-administration-batch-05"},
        "observed_on": date,
        "universe_status": {"const": "bounded_selection_not_exhaustive"},
        "selection_rule": {"const": SELECTION_RULE}, "jurisdiction_ids": strings(8),
        "national_completion_percentage": {"type": "null"},
        "jurisdiction_completeness": {"const": "unknown"},
        "rows": {"type": "array", "items": sample_row, "minItems": len(SELECTED),
                 "maxItems": len(SELECTED), "uniqueItems": True},
    })
    manifest = obj({
        "batch_id": {"const": "government-positions-batch-05"}, "created_on": date,
        "status": {"const": "local_research_unreviewed"},
        "holders_included": {"const": False}, "canonical_import_authorized": {"const": False},
        "national_completeness_claim": {"const": False},
        "parent_files": {"type": "array", "minItems": len(PARENT_PATHS), "maxItems": len(PARENT_PATHS),
                         "uniqueItems": True, "items": obj({
                             "path": {"enum": sorted(PARENT_PATHS)},
                             "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"}})},
        "parent_position_ids": strings(1), "new_position_ids": strings(1),
        "new_body_ids": strings(1), "new_source_ids": strings(1),
        "selected_institution_keys": strings(1), "selected_jurisdiction_ids": strings(8),
        "seed_dispositions": {"type": "array", "minItems": 1, "uniqueItems": True,
                              "items": obj({"seed_key": text, "position_id": text,
                                            "institution_key": institution})},
        "counts": obj({k: {"type": "integer", "minimum": 0} for k in (
            "new_position_records", "selected_institutions", "selected_jurisdictions",
            "new_sources", "new_contexts")}),
    })
    return obj({
        "catalog": catalog_schema,
        "universe": read_json(HERE.parent / "population-batch-02.2026-10-05" /
                              "accounting.schema.json")["properties"]["universe"],
        "sample": sample, "manifest": manifest,
        "research": obj({key: research for key in RESEARCH_KEYS}),
    })


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    catalog_schema = read_json(CORE / "schema.json")
    schema = contract_schema(catalog_schema)
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, e.absolute_path))}:{e.message}"
              for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data, universe, sample, manifest = (bundle[k] for k in ("catalog", "universe", "sample", "manifest"))
    errors.extend(core.validate_catalog(data, catalog_schema))
    if errors:
        return errors
    parent = read_json(PARENT / "catalog.json")
    if universe != read_json(PARENT / "body-universe.json"):
        errors.append("inheritance:commonwealth-universe-changed")
    for key in set(parent) | set(data):
        if key not in {"positions", "bodies", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    for table in ("positions", "bodies", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive-table:{table}")
    paths = [entry["path"] for entry in manifest["parent_files"]]
    if set(paths) != PARENT_PATHS or len(paths) != len(set(paths)):
        errors.append("parent:unexpected-file-set")
    else:
        for entry in manifest["parent_files"]:
            if hashlib.sha256((REPO / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
                errors.append(f"parent:changed:{entry['path']}")
    tables = {name: {row["id"]: row for row in data[name]}
              for name in ("positions", "bodies", "sources", "role_types", "families", "jurisdictions")}
    positions, bodies, sources, types = (tables[k] for k in ("positions", "bodies", "sources", "role_types"))
    old_positions = {p["id"] for p in parent["positions"]}
    new_ids = set(positions) - old_positions
    new_bodies = set(bodies) - {b["id"] for b in parent["bodies"]}
    new_sources = set(sources) - {s["id"] for s in parent["sources"]}
    expected_sets = {
        "parent_position_ids": old_positions, "new_position_ids": new_ids,
        "new_body_ids": new_bodies, "new_source_ids": new_sources,
        "selected_institution_keys": set(SELECTED), "selected_jurisdiction_ids": set(JURISDICTIONS),
    }
    for key, expected in expected_sets.items():
        if set(manifest[key]) != expected:
            errors.append(f"manifest:incorrect-set:{key}")
    if manifest["counts"] != {
        "new_position_records": len(new_ids), "new_sources": len(new_sources),
        "new_contexts": len(new_bodies), "selected_institutions": len(SELECTED),
        "selected_jurisdictions": len(JURISDICTIONS),
    }:
        errors.append("manifest:incorrect-counts")
    if not (manifest["created_on"] == sample["observed_on"] == data["created_on"]):
        errors.append("date:batch-snapshot-mismatch")
    if set(sample["jurisdiction_ids"]) != set(JURISDICTIONS):
        errors.append("sample:jurisdiction-set")

    seeds, research_sources, dispositions = [], [], []
    seed_institutions = {}
    for group, research in bundle["research"].items():
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        dispositions.extend(research["institution_dispositions"])
        local_seeds = {s["key"]: s for s in research["position_seeds"]}
        local_sources = {s["id"] for s in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for row in research["institution_dispositions"]:
            key = row["institution_key"]
            if [row["jurisdiction"], row["label"]] != SELECTED[key]:
                errors.append(f"research:institution-identity:{key}")
            assigned_seeds.extend(row["seed_keys"])
            assigned_sources.update(row["source_ids"])
            if not set(row["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{key}")
            if row["status"] != ("sampled" if row["seed_keys"] else "deferred"):
                errors.append(f"research:disposition-status:{key}")
            for sk in row["seed_keys"]:
                seed_institutions[sk] = key
                seed = local_seeds.get(sk)
                if not seed or not set(seed["source_ids"]).issubset(row["source_ids"]):
                    errors.append(f"research:unaccounted-seed-source:{sk}")
                elif (seed["jurisdiction"], seed["body"]) != (row["jurisdiction"], row["label"]):
                    errors.append(f"research:seed-institution-mismatch:{sk}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:local-seed-disposition-set:{group}")
        if assigned_sources != local_sources:
            errors.append(f"research:local-source-disposition-set:{group}")
    for label, rows, field in (("seed", seeds, "key"), ("source", research_sources, "id"),
                              ("institution", dispositions, "institution_key")):
        if len({r[field] for r in rows}) != len(rows):
            errors.append(f"research:duplicate-{label}")
    if {r["institution_key"] for r in dispositions} != set(SELECTED):
        errors.append("research:institution-set")
    if {r["id"] for r in research_sources} != new_sources:
        errors.append("research:source-set")
    for row in research_sources:
        if sources.get(row["id"]) != row:
            errors.append(f"research:source-changed:{row['id']}")
    appended = {positions[pid]["key"]: positions[pid] for pid in new_ids}
    if set(appended) != {s["key"] for s in seeds} or len(seeds) != len(new_ids):
        errors.append("research:seed-position-set")
    if set(appended) != set(ADOPTED_ROLES):
        errors.append("classification:adopted-key-set")
    expected_dispositions = []
    for seed in seeds:
        p = appended.get(seed["key"])
        if not p:
            continue
        pool = seed["cardinality_kind"] == "pool"
        expected = {
            "title": seed["title"], "jurisdiction_id": seed["jurisdiction"],
            "government_level": tables["jurisdictions"][seed["jurisdiction"]]["level"],
            "role_type_ids": seed["role_type_ids"], "function_facets": ["administration"],
            "position_form": "aggregate" if pool else "organisational_job",
            "record_kind": "position_pool" if pool else "identifiable_position",
            "limitations": seed["limit"], "pool_boundary": seed["limit"] if pool else None,
            "evidence": [{"source_id": sid, "locator": seed["locator"],
                          "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
            "valid_from": None, "valid_to": None, "observed_on": data["created_on"],
            "existence_basis": "public_source_description",
        }
        if any(p[k] != value for k, value in expected.items()):
            errors.append(f"research:position-changed:{seed['key']}")
        if (bodies[p["body_id"]]["label"], bodies[p["body_id"]]["jurisdiction_id"]) != (
                seed["body"], seed["jurisdiction"]):
            errors.append(f"research:body-identity:{seed['key']}")
        if p["body_id"] not in new_bodies:
            errors.append(f"research:unexpected-inherited-context:{seed['key']}")
        if any(types[role]["family_id"] != "administration" for role in p["role_type_ids"]):
            errors.append(f"classification:non-administration-role:{seed['key']}")
        if p["role_type_ids"] != ADOPTED_ROLES.get(seed["key"]):
            errors.append(f"classification:adopted-role-mismatch:{seed['key']}")
        if not set(seed["source_ids"]).issubset(new_sources):
            errors.append(f"research:seed-source-not-new:{seed['key']}")
        expected_dispositions.append({"seed_key": seed["key"], "position_id": p["id"],
                                      "institution_key": seed_institutions.get(seed["key"])})
    normalized = lambda rows: sorted(json.dumps(row, sort_keys=True) for row in rows)
    if normalized(manifest["seed_dispositions"]) != normalized(expected_dispositions):
        errors.append("manifest:seed-dispositions-mismatch")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split())) for p in positions.values())
    for pid in new_ids:
        p = positions[pid]
        if title_counts[(p["body_id"], " ".join(p["title"].casefold().split()))] != 1:
            errors.append(f"identity-review:same-body-title:{pid}")
    context_keys = Counter((b["jurisdiction_id"], b["label"]) for b in bodies.values())
    for bid in new_bodies:
        b = bodies[bid]
        if b["context_kind"] != "institutional_context":
            errors.append(f"research:context-kind:{bid}")
        used = [p for p in positions.values() if p["body_id"] == bid]
        if not used or set(b["source_ids"]) != {e["source_id"] for p in used for e in p["evidence"]}:
            errors.append(f"research:context-source-set:{bid}")
        if context_keys[(b["jurisdiction_id"], b["label"])] != 1:
            errors.append(f"identity-review:duplicate-context:{bid}")

    # Exact inherited coverage routes plus sourced additions, no altered completion metadata.
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        ps = [p for p in positions.values() if p["jurisdiction_id"] == cell["jurisdiction_id"] and
              any(tables["families"][types[t]["family_id"]]["domain"] == cell["domain"]
                  for t in p["role_type_ids"])]
        cell["record_ids"] = [p["id"] for p in ps]
        cell["source_ids"] = list(dict.fromkeys(cell["source_ids"] + [
            e["source_id"] for p in ps for e in p["evidence"]]))
        cell["status"] = "sampled" if ps else "route_only" if cell["source_ids"] else "not_surveyed"
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")

    if Counter(r["institution_key"] for r in sample["rows"]) != Counter(SELECTED.keys()):
        errors.append("sample:institution-set")
    if len({r["row_id"] for r in sample["rows"]}) != len(sample["rows"]):
        errors.append("sample:duplicate-row-id")
    research_by_institution = {r["institution_key"]: r for r in dispositions}
    expected_row_ids = {key: f"sts-{i:04d}" for i, key in enumerate(SELECTED, 1)}
    for row in sample["rows"]:
        key = row["institution_key"]
        if row["row_id"] != expected_row_ids[key]:
            errors.append(f"sample:row-identity:{key}")
        d = research_by_institution.get(key)
        if not d:
            continue
        expected_ps = {p["id"] for p in appended.values() if seed_institutions.get(p["key"]) == key}
        expected_bs = {positions[pid]["body_id"] for pid in expected_ps}
        expected = {"label": d["label"], "jurisdiction_id": d["jurisdiction"],
                    "selection_basis": d["selection_basis"], "source_ids": d["source_ids"],
                    "disposition": d["status"], "gaps": d["gaps"]}
        if any(row[k] != value for k, value in expected.items()):
            errors.append(f"sample:research-projection-mismatch:{key}")
        if set(row["position_ids"]) != expected_ps or set(row["context_ids"]) != expected_bs:
            errors.append(f"sample:link-set:{key}")
        if not set(row["source_ids"]).issubset(new_sources):
            errors.append(f"sample:unknown-source:{key}")
        if not any(sources[sid]["access_state"] == "html_read" for sid in row["source_ids"]):
            errors.append(f"sample:no-readable-institution-source:{key}")
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["new_position_ids"]),
        "selected_institutions": len(bundle["sample"]["rows"]),
        "selected_jurisdictions": len(bundle["sample"]["jurisdiction_ids"]),
        "new_positions_by_jurisdiction": dict(Counter(
            p["jurisdiction_id"] for p in bundle["catalog"]["positions"]
            if p["id"] in bundle["manifest"]["new_position_ids"])),
        "commonwealth_directory_unchanged": True,
        "commonwealth_directory_rows": len(bundle["universe"]["rows"]),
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
