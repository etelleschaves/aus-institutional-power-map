"""Read-only, deterministic coverage checkpoint. Outputs JSON or Markdown to stdout.

This measures the local snapshot, not Australian establishment completeness.
It never fetches sources, updates a catalogue, imports records or approves them.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
ROOT = HERE.parents[2]
LATEST = AREA / "population-batch-15.2026-10-07"
MAIN_SCOPES = ("AU", "NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")
SPECIAL_SCOPES = ("JBT", "CX", "CC", "NF", "ACI", "CSI", "HIMI", "AAT")
SNAPSHOTS = ("spine.v0.1.0",) + tuple(
    f"population-batch-{n:02d}.2026-10-{'05' if n <= 10 else '07'}"
    for n in range(2, 16)
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def counts(rows):
    kinds = Counter(p["record_kind"] for p in rows)
    return {"descriptions": len(rows), "identifiable": kinds["identifiable_position"],
            "pools": kinds["position_pool"]}


def snapshot_paths():
    # A dated checkpoint must not change when a later batch is created.
    return [AREA / name / "catalog.json" for name in SNAPSHOTS]


def catalogue_metrics(c):
    """Compute from records, not manifest counts or textual summary claims."""
    p = c["positions"]
    templates = {r["id"]: r for r in c["role_types"]}
    families = {f["id"]: f for f in c["families"]}
    sources = {s["id"]: s for s in c["sources"]}
    bodies = {b["id"]: b for b in c["bodies"]}
    jurisdictions = {j["id"]: j for j in c["jurisdictions"]}
    errors = []
    for name in ("positions", "role_types", "families", "sources", "bodies", "jurisdictions"):
        if len({x["id"] for x in c[name]}) != len(c[name]):
            errors.append(f"Duplicate ID in {name}")
    for row in p:
        if row["jurisdiction_id"] not in jurisdictions or row["body_id"] not in bodies:
            errors.append(f"Missing context or jurisdiction: {row['id']}")
        elif bodies[row["body_id"]]["jurisdiction_id"] != row["jurisdiction_id"]:
            errors.append(f"Context jurisdiction mismatch: {row['id']}")
        for t in row["role_type_ids"]:
            if t not in templates or templates[t]["family_id"] not in families:
                errors.append(f"Missing role template or family: {row['id']} {t}")
        if not row["evidence"]:
            errors.append(f"No direct evidence: {row['id']}")
        for e in row["evidence"]:
            if e["source_id"] not in sources:
                errors.append(f"Missing source: {row['id']}")
            elif sources[e["source_id"]]["access_state"] not in {"html_read", "pdf_read"}:
                errors.append(f"Unread direct position evidence: {row['id']}")
    if errors:
        raise ValueError("; ".join(errors))
    position_families = {r["id"]: {templates[t]["family_id"] for t in r["role_type_ids"]} for r in p}
    position_domains = {r["id"]: {families[f]["domain"] for f in position_families[r["id"]]} for r in p}
    template_rows = []
    for t in c["role_types"]:
        rows = [r for r in p if t["id"] in r["role_type_ids"]]
        template_rows.append({"id": t["id"], "label": t["label"], "family_id": t["family_id"],
                              **counts(rows), "position_ids": [r["id"] for r in rows]})
    family_rows = []
    for f in c["families"]:
        rows = [r for r in p if f["id"] in position_families[r["id"]]]
        tt = [t for t in template_rows if t["family_id"] == f["id"]]
        family_rows.append({"id": f["id"], "label": f["label"], "domain": f["domain"],
                            **counts(rows), "templates": len(tt),
                            "used_templates": sum(t["descriptions"] > 0 for t in tt),
                            "jurisdictions": sorted({r["jurisdiction_id"] for r in rows}),
                            "unused_template_ids": [t["id"] for t in tt if not t["descriptions"]]})
    expected_cells = {(j["id"], d) for j in c["jurisdictions"] if j["level"] != "country" for d in c["domains"]}
    actual_cells = [(x["jurisdiction_id"], x["domain"]) for x in c["coverage"]]
    if len(actual_cells) != len(set(actual_cells)) or set(actual_cells) != expected_cells:
        errors.append("Coverage cells do not exactly match non-country scopes × domains")
    for cell in c["coverage"]:
        ids = [r["id"] for r in p if r["jurisdiction_id"] == cell["jurisdiction_id"] and cell["domain"] in position_domains[r["id"]]]
        if set(ids) != set(cell["record_ids"]) or len(set(cell["record_ids"])) != len(cell["record_ids"]):
            errors.append(f"Coverage membership mismatch: {cell['jurisdiction_id']}/{cell['domain']}")
        if bool(ids) != (cell["status"] == "sampled"):
            errors.append(f"Coverage status mismatch: {cell['jurisdiction_id']}/{cell['domain']}")
        if cell["denominator"] is not None or cell["completion_percentage"] is not None:
            errors.append("Unexpected completeness assertion")
        if any(s not in sources for s in cell["source_ids"]):
            errors.append("Missing coverage source")
    if errors:
        raise ValueError("; ".join(errors))
    jurisdiction_rows = []
    for j in c["jurisdictions"]:
        rows = [r for r in p if r["jurisdiction_id"] == j["id"]]
        cells = [x for x in c["coverage"] if x["jurisdiction_id"] == j["id"]]
        jurisdiction_rows.append({"id": j["id"], "label": j["label"], "level": j["level"],
                                  "parent_id": j["parent_id"], **counts(rows),
                                  "body_contexts": len({r["body_id"] for r in rows}),
                                  "cells": {x["domain"]: {"status": x["status"], "descriptions": len(x["record_ids"])} for x in cells}})
    domain_rows = []
    for d in c["domains"]:
        rows = [r for r in p if d in position_domains[r["id"]]]
        domain_rows.append({"id": d, **counts(rows),
                            "coverage_statuses": dict(sorted(Counter(x["status"] for x in c["coverage"] if x["domain"] == d).items()))})
    referenced = {e["source_id"] for r in p for e in r["evidence"]}
    urls = Counter(s["url"] for s in c["sources"])
    dimensions = ("position_form", "function_facets", "current_status", "vacancy_status", "review_status",
                  "identity_status", "classification_status", "observed_on")
    dimensions = {key: dict(sorted(Counter(v for r in p for v in (r[key] if isinstance(r[key], list) else [r[key]])).items())) for key in dimensions}
    return {"totals": {**counts(p), "templates": len(templates), "used_templates": sum(t["descriptions"] > 0 for t in template_rows),
                        "unused_templates": sum(not t["descriptions"] for t in template_rows), "families": len(families),
                        "unpopulated_families": [f["id"] for f in family_rows if not f["descriptions"]],
                        "contexts": len(bodies), "contexts_with_descriptions": len({r["body_id"] for r in p}),
                        "jurisdiction_nodes": len(jurisdictions), "office_bearing_scope_candidates": len(jurisdictions)-1,
                        "coverage_cells": len(c["coverage"]), "coverage_statuses": dict(sorted(Counter(x["status"] for x in c["coverage"]).items())),
                        "multi_template_descriptions": sum(len(r["role_type_ids"]) > 1 for r in p),
                        "multi_family_descriptions": sum(len(v) > 1 for v in position_families.values()),
                        "multi_facet_descriptions": sum(len(r["function_facets"]) > 1 for r in p)},
            "families": family_rows, "templates": template_rows, "jurisdictions": jurisdiction_rows, "domains": domain_rows,
            "dimensions": dimensions,
            "not_surveyed_by_scope_group": {
                "main_nine": sum(x["status"] == "not_surveyed" and x["jurisdiction_id"] in MAIN_SCOPES for x in c["coverage"]),
                "eight_special_territories": sum(x["status"] == "not_surveyed" and x["jurisdiction_id"] in SPECIAL_SCOPES for x in c["coverage"]),
                "local_scopes": sum(x["status"] == "not_surveyed" and jurisdictions[x["jurisdiction_id"]]["level"] == "local" for x in c["coverage"])},
            "evidence": {"source_observations": len(sources), "distinct_exact_urls": len(urls),
                         "sources_by_access": dict(sorted(Counter(s["access_state"] for s in c["sources"]).items())),
                         "sources_by_access_date": dict(sorted(Counter(s["accessed_on"] for s in c["sources"]).items())),
                         "direct_position_links": sum(len(r["evidence"]) for r in p),
                         "direct_position_source_ids": len(referenced), "direct_position_exact_urls": len({sources[s]["url"] for s in referenced}),
                         "direct_links_by_access": dict(sorted(Counter(sources[e["source_id"]]["access_state"] for r in p for e in r["evidence"]).items())),
                         "direct_source_ids_by_access": dict(sorted(Counter(sources[s]["access_state"] for s in referenced).items())),
                         "claim_scopes": dict(sorted(Counter(e["claim_scope"] for r in p for e in r["evidence"]).items())),
                         "valid_from_known": sum(r["valid_from"] is not None for r in p),
                         "valid_to_known": sum(r["valid_to"] is not None for r in p),
                         "capacity_known": sum(r["capacity"] is not None for r in p),
                         "repeated_exact_urls": [{"url": u, "observations": n} for u,n in sorted(urls.items()) if n > 1]},
            "integrity_checks": {"coverage_membership_exact": True, "context_jurisdictions_match": True,
                                 "all_direct_evidence_read": True, "all_completeness_denominators_null": True}}


def build_audit():
    catalogue = read(LATEST / "catalog.json")
    metrics = catalogue_metrics(catalogue)
    history = []
    previous = 0
    for path in snapshot_paths():
        c = read(path)
        history.append({"snapshot": path.parent.name, **counts(c["positions"]),
                        "added_descriptions": len(c["positions"]) - previous,
                        "templates": len(c["role_types"]), "contexts": len(c["bodies"]),
                        "scopes": len(c["jurisdictions"]), "source_observations": len(c["sources"]),
                        "coverage_cells": len(c["coverage"]), "coverage_statuses": dict(Counter(x["status"] for x in c["coverage"]))})
        previous = len(c["positions"])
    universe = read(LATEST / "body-universe.json")
    rows = universe["rows"]
    return {"checkpoint_date": "2026-10-07", "scope": "Read-only local coverage audit; not fresh external evidence review or population",
            "catalogue_path": str((LATEST / "catalog.json").relative_to(ROOT)), "catalogue_sha256": digest(LATEST / "catalog.json"),
            "counting_rules": {"unit": "description, not person, permanent seat or establishment capacity",
                               "family_domain_counts": "Deduplicated within each group; overlap is reported, not assumed absent",
                               "function_facets": "Nonexclusive tags, not mutually exclusive constitutional branches",
                               "coverage_cells": "Research questions; applicability is not assessed by this matrix",
                               "national_completeness_percentage": None,
                               "unused_template": "No matching type tag; not proof that an entire sector is missing"},
            **metrics, "history": history,
            "commonwealth_source_index": {"source_universe": universe["universe_definition"], "rows": len(rows),
                                          "position_coverage": dict(Counter(r["position_coverage"] for r in rows)),
                                          "linked_position_ids": len({p for r in rows for p in r["position_ids"]}),
                                          "linked_context_ids": len({p for r in rows for p in r["context_ids"]}),
                                          "not_started_row_ids": [r["row_id"] for r in rows if r["position_coverage"] == "not_started"]}}


def escape(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"] +
                     ["| " + " | ".join(escape(v) for v in row) + " |" for row in rows])


def render_tables(a):
    parts = ["# Government spine coverage tables", "7 October 2026",
             "These tables are computed from the [batch fifteen catalogue](../population-batch-15.2026-10-07/catalog.json). Read the [checkpoint](README.md) for interpretation and priorities. They measure this research collection, not national completion. Identifiable descriptions and pools are different units; neither counts people or permanent seats.",
             "## Domain coverage",
             "Each domain has 40 research cells, one for each non-country scope. S means sampled, R means route only and N means not surveyed. Applicability has not been decided; N is not a finding that an institution ought to exist.",
             table(["Domain", "Identifiable", "Pools", "S", "R", "N"], [(x["id"], x["identifiable"], x["pools"], x["coverage_statuses"].get("sampled",0), x["coverage_statuses"].get("route_only",0), x["coverage_statuses"].get("not_surveyed",0)) for x in a["domains"]]),
             "## All jurisdiction and research scopes",
             "Counts use the exact scope attached to a description. State rows exclude their local scopes; the country container AUS is not an additional government or reporting parent. All sampled local scopes have only local_government sampled. Their other eleven cells remain unassessed research questions. All eight special-territory placeholders have twelve not-surveyed cells.",
             table(["Scope", "Identifiable", "Pools", "Contexts", "Sampled domains", "Route only domains"],
                   [(x["id"] + " — " + x["label"],x["identifiable"],x["pools"],x["body_contexts"], ", ".join(d for d,v in x["cells"].items() if v["status"]=="sampled") or "None", ", ".join(d for d,v in x["cells"].items() if v["status"]=="route_only") or "None") for x in a["jurisdictions"]]),
             "## Commonwealth and state and territory comparison",
             "S followed by a number is the count of descriptions in that cell, including pools. R and N are research statuses, not zero positions in the real world. Local-government R cells route to separately sampled local scopes; ACT requires its own combined-function interpretation."]
    for ds in (a["domains"][:6], a["domains"][6:]):
        parts.append(table(["Scope"]+[d["id"] for d in ds], [[j["id"]]+[("S " + str(j["cells"][d["id"]]["descriptions"])) if j["cells"][d["id"]]["status"]=="sampled" else ("R" if j["cells"][d["id"]]["status"]=="route_only" else "N") for d in ds] for j in a["jurisdictions"] if j["id"] in MAIN_SCOPES]))
    parts += ["## All role families", "Used templates means at least one description carries the type tag. An unused narrow type can coexist with relevant institutions classified under broader agency types. Family totals deduplicate compound descriptions; this snapshot has no cross-family description overlap.",
              table(["Family", "Identifiable", "Pools", "Used templates", "All templates"], [(f["label"], f["identifiable"], f["pools"], f["used_templates"], f["templates"]) for f in a["families"]]),
              "## Function facets", "Facets overlap. Do not sum them as branches. In particular, defence is the inherited tag for both military and civilian emergency roles; judicial, tribunal and court_administration remain different tags.",
              table(["Facet", "Tagged descriptions"], a["dimensions"]["function_facets"].items()),
              "## Snapshot growth", "These are preserved cumulative snapshots, not repeated independent samples. Growth of the grid in batches eleven and twelve increased not-surveyed cells without undoing prior research.",
              table(["Snapshot", "Added", "Identifiable", "Pools", "Templates", "Contexts", "Scopes", "Cells", "Sampled"], [(h["snapshot"],h["added_descriptions"],h["identifiable"],h["pools"],h["templates"],h["contexts"],h["scopes"],h["coverage_cells"],h["coverage_statuses"]["sampled"]) for h in a["history"]]),
              "## All role templates", "Every one of the 214 local templates is listed below. Counts are type-tag matches, not workforce counts. Compound descriptions can appear in two template rows; consult the position IDs in coverage-audit.json and the source catalogue before aggregating. Zero means uninstantiated in this catalogue only."]
    for f in a["families"]:
        parts += ["### " + f["label"], table(["Template", "Identifiable", "Pools"], [(t["label"]+" (`"+t["id"]+"`)",t["identifiable"],t["pools"]) for t in a["templates"] if t["family_id"]==f["id"]])]
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", action="store_true")
    parser.add_argument("--check-saved", action="store_true")
    args = parser.parse_args()
    audit = build_audit()
    if args.check_saved:
        if read(HERE / "coverage-audit.json") != audit:
            raise SystemExit("Saved audit JSON does not match recomputed metrics")
        if (HERE / "Coverage_tables.md").read_text(encoding="utf-8") != render_tables(audit):
            raise SystemExit("Saved coverage tables do not match recomputed metrics")
        print(json.dumps({"ok": True, "descriptions": audit["totals"]["descriptions"], "templates": audit["totals"]["templates"], "cells": audit["totals"]["coverage_cells"]}))
    elif args.tables:
        print(render_tables(audit), end="")
    else:
        print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
