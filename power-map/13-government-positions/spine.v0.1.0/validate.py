"""Read-only validation of the local government-position spine. No DB or network I/O."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PROTECTED = {
    "power-map/01-ontology/Canonical_glossary.md",
    "power-map/01-ontology/controlled-vocabulary.v0.2.0.json",
    "power-map/01-ontology/schemas/entity.schema.v0.2.0.json",
    "power-map/01-ontology/schemas/relationship.schema.v0.2.0.json",
    "power-map/01-ontology/releases/ontology-release.v0.3.0.json",
}


def validate_catalog(data, schema, repository=REPO):
    """Return errors; schema success is not source verification or human approval."""
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [f"schema:{'/'.join(map(str, e.absolute_path))}: {e.message}"
              for e in validator.iter_errors(data)]
    if errors:
        return errors

    tables = {}
    for name in ("sources", "families", "role_types", "jurisdictions", "bodies", "positions"):
        counts = Counter(row["id"] for row in data[name])
        errors.extend(f"duplicate:{name}:{key}" for key, n in counts.items() if n > 1)
        tables[name] = {row["id"]: row for row in data[name]}
    if errors:
        return errors
    sources, families, types, jurisdictions, bodies, positions = (
        tables[n] for n in ("sources", "families", "role_types", "jurisdictions", "bodies", "positions")
    )

    def refs(values, table, context):
        for value in values:
            if value not in table:
                errors.append(f"reference:{context}:{value}")

    for name in ("families", "jurisdictions", "bodies"):
        for row in data[name]:
            refs(row["source_ids"], sources, f"{name}:{row['id']}")
    for family in families.values():
        refs([family["domain"]], data["domains"], f"family-domain:{family['id']}")
    for role in types.values():
        refs([role["family_id"]], families, f"type-family:{role['id']}")
    for source in sources.values():
        if source["accessed_on"] > data["created_on"]:
            errors.append(f"date:source-after-snapshot:{source['id']}")

    for j in jurisdictions.values():
        parent = j["parent_id"]
        if parent is not None:
            refs([parent], jurisdictions, f"jurisdiction-parent:{j['id']}")
        if (parent is None) != (j["parent_relation"] is None):
            errors.append(f"jurisdiction:untyped-parent:{j['id']}")
        if j["level"] in {"state", "commonwealth"}:
            if jurisdictions.get(parent, {}).get("level") != "country":
                errors.append(f"jurisdiction:federation-not-subordination:{j['id']}")
        seen = {j["id"]}
        while parent in jurisdictions:
            if parent in seen:
                errors.append(f"jurisdiction:cycle:{j['id']}")
                break
            seen.add(parent)
            parent = jurisdictions[parent]["parent_id"]

    for body in bodies.values():
        refs([body["jurisdiction_id"]], jurisdictions, f"body-jurisdiction:{body['id']}")
    keys = Counter(p["key"] for p in positions.values())
    errors.extend(f"duplicate:position-key:{key}" for key, n in keys.items() if n > 1)
    for p in positions.values():
        pid = p["id"]
        refs([p["body_id"]], bodies, f"position-body:{pid}")
        refs([p["jurisdiction_id"]], jurisdictions, f"position-jurisdiction:{pid}")
        refs(p["role_type_ids"], types, f"position-type:{pid}")
        if p["government_level"] != jurisdictions.get(p["jurisdiction_id"], {}).get("level"):
            errors.append(f"position:level-mismatch:{pid}")
        if p["jurisdiction_id"] != bodies.get(p["body_id"], {}).get("jurisdiction_id"):
            errors.append(f"position:body-jurisdiction-mismatch:{pid}")
        if "unknown" in p["function_facets"] and len(p["function_facets"]) > 1:
            errors.append(f"position:mixed-unknown-facet:{pid}")
        if p["observed_on"] > data["created_on"]:
            errors.append(f"date:observation-after-snapshot:{pid}")
        if p["valid_from"] and p["valid_to"] and p["valid_from"] > p["valid_to"]:
            errors.append(f"date:reversed-validity:{pid}")
        for e in p["evidence"]:
            refs([e["source_id"]], sources, f"position-evidence:{pid}")
            source = sources.get(e["source_id"])
            if source:
                if source["access_state"] != "html_read":
                    errors.append(f"evidence:unread-source:{pid}:{source['id']}")
                if source["accessed_on"] > p["observed_on"]:
                    errors.append(f"date:source-after-observation:{pid}")
    if errors:
        return errors

    expected_cells = {(j["id"], d) for j in jurisdictions.values() if j["level"] != "country"
                      for d in data["domains"]}
    actual_cells = [(c["jurisdiction_id"], c["domain"]) for c in data["coverage"]]
    if len(actual_cells) != len(set(actual_cells)):
        errors.append("coverage:duplicate-cell")
    if set(actual_cells) != expected_cells:
        errors.append("coverage:incomplete-or-extra-matrix")
    for cell in data["coverage"]:
        context = f"{cell['jurisdiction_id']}:{cell['domain']}"
        refs(cell["source_ids"], sources, f"coverage-source:{context}")
        expected_records = {
            p["id"] for p in positions.values()
            if p["jurisdiction_id"] == cell["jurisdiction_id"]
            and any(families[types[t]["family_id"]]["domain"] == cell["domain"]
                    for t in p["role_type_ids"])
        }
        if set(cell["record_ids"]) != expected_records:
            errors.append(f"coverage:record-membership:{context}")
        status = "sampled" if expected_records else "route_only" if cell["source_ids"] else "not_surveyed"
        if cell["status"] != status:
            errors.append(f"coverage:status:{context}")
        required_sources = {e["source_id"] for pid in expected_records for e in positions[pid]["evidence"]}
        if not required_sources.issubset(set(cell["source_ids"])):
            errors.append(f"coverage:missing-evidence-source:{context}")

    protected_paths = [p["path"] for p in data["protected_files"]]
    if set(protected_paths) != PROTECTED or len(protected_paths) != len(PROTECTED):
        errors.append("protected:unexpected-file-set")
    else:
        for entry in data["protected_files"]:
            path = repository / entry["path"]
            if not path.is_file():
                errors.append(f"protected:missing:{entry['path']}")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                errors.append(f"protected:changed:{entry['path']}")
    return errors


def summary(data):
    return {
        "families": len(data["families"]),
        "role_templates": len(data["role_types"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "institutional_contexts": len(data["bodies"]),
        "sources_by_access": dict(Counter(s["access_state"] for s in data["sources"])),
        "coverage_by_state": dict(Counter(c["status"] for c in data["coverage"])),
        "seed_records_by_jurisdiction": dict(Counter(p["jurisdiction_id"] for p in data["positions"])),
        "national_completeness": "unknown; no denominator",
    }


def review_warnings(data):
    """Same-title jobs are a review question, not an identity constraint or auto-merge."""
    titles = Counter((p["body_id"], p["title"].casefold()) for p in data["positions"])
    return [f"identity-review:same-body-title:{key}" for key, n in titles.items() if n > 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=HERE / "catalog.json")
    args = parser.parse_args()
    try:
        data = json.loads(args.catalog.read_text())
        schema = json.loads((HERE / "schema.json").read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [f"input:{exc}"], "summary": None}))
        return 1
    errors = validate_catalog(data, schema)
    print(json.dumps({"ok": not errors, "errors": errors,
                      "warnings": review_warnings(data) if not errors else [],
                      "summary": summary(data) if not errors else None}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
