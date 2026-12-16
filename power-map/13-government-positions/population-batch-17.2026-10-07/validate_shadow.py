#!/usr/bin/env python3
"""Validate the bounded shadow-role overlay without canonical or database writes."""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-16.2026-10-07"
PARENT_SHA = "5a4b9e996cff9f5833af049c5c96df26604d870b4c4add55b46ec41fb3bd37cd"
# Binds the supplied object, not a separately reloaded original file. This is a
# frozen reviewed research packet: additions and coordinated edits require a
# new reviewed packet, not merely compatible catalogue record shapes.
RESEARCH_CANONICAL_SHA = "69ecca03214a4c2c0cd50289c5ff0e1a0d0e9dc8edfa8b0a5a2f23136f4e2725"
TABLE_SHA = "5bf5f70965f258657bda72592ef601ef960979d09a700234a6058491609cc5aa"
PROSE_SHA = "a41054e4547c2324e2d580b7c894b71aaecd028f32aac994dfcb903339a44a76"
DATE = "2026-10-07"
IDS = [f"gpo-{n:04d}" for n in range(588, 630)]
SOURCE_IDS = ["b17-shadow-peo", "b17-shadow-feb17", "b17-shadow-mar16", "b17-shadow-aph-attempt"]
SOURCE_URLS = [
    "https://peo.gov.au/understand-our-parliament/parliament-and-its-people/people-in-parliament/ministers-and-shadow-ministers",
    "https://www.liberal.org.au/2026/02/17/shadow-ministerial-arrangements",
    "https://www.liberal.org.au/2026/03/16/appointments-to-shadow-ministry",
    "https://www.aph.gov.au/Senators_and_Members/Members/Shadow_Ministry",
]
LATER_LABELS = ["Shadow Minister for Water", "Shadow Minister for Veterans' Affairs",
                "Shadow Assistant Treasurer", "Shadow Minister for Financial Services",
                "Shadow Minister for Emergency Services and Tourism"]
SCOPES = {
    "local_only": True, "holders_included": False, "current_roster_claim": False,
    "source_as_at": None, "identity_decisions_applied": 0,
    "canonical_import_authorized": False, "mcp_deployed": False, "outreach": "prohibited",
}
BANNED_KEYS = {
    "holder", "holders", "person_id", "person_name", "occupant", "occupants", "tenures",
    "email", "phone", "legal_powers", "appointment_edges", "reporting_edges", "salary",
    "external_id", "chamber_id",
}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def digest(rows):
    return hashlib.sha256("".join(r["title"] + "\t" + r["disposition"] + "\n"
                                  for r in rows).encode()).hexdigest()


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def validate(research=None, overlay=None, parent=None, check_files=True):
    research = read(HERE / "shadow-research.json") if research is None else research
    overlay = read(HERE / "shadow-overlay.json") if overlay is None else overlay
    parent = read(PARENT / "catalog.json") if parent is None else parent
    errors = []

    def need(condition, message):
        if not condition:
            errors.append(message)

    need(canonical_digest(research) == RESEARCH_CANONICAL_SHA,
         "supplied research differs from the complete reviewed research packet")
    need(set(overlay) == {"schema_version", "created_on", "approval_proposal_ids",
                         "parent_catalog_sha256", "scope", "role_types", "bodies",
                         "sources", "positions", "counts"}, "strict overlay top-level fields")

    def walk(obj, trail="root"):
        if isinstance(obj, dict):
            for k, v in obj.items():
                need(k not in BANNED_KEYS, f"forbidden data key: {trail}.{k}")
                walk(v, trail + "." + k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{trail}[{i}]")

    walk(overlay)
    # The research count is a zero-data guarantee, not a holders collection.
    for key, value in research.items():
        if key != "counts":
            walk(value, "research." + key)

    need(overlay.get("schema_version") == "shadow_population_overlay_v1", "overlay version")
    need(research.get("schema_version") == "shadow_population_research_v1", "research version")
    for obj in [overlay, research]:
        need(obj.get("approval_proposal_ids") == ["b16-ip-01", "b16-ip-02"], "approval proposal scope")
        need(obj.get("scope") == SCOPES, "scope cannot authorize currentness, holders or canonical writes")
    need(overlay.get("created_on") == DATE and research.get("observed_on") == DATE, "observation date")
    need(overlay.get("parent_catalog_sha256") == PARENT_SHA, "parent hash reference")
    if check_files:
        need(hashlib.sha256((PARENT / "catalog.json").read_bytes()).hexdigest() == PARENT_SHA,
             "frozen parent file changed")
        need(parent == read(PARENT / "catalog.json"), "supplied parent differs from frozen parent")
    need(len(parent["positions"]) == 587 and parent["positions"][-1]["id"] == "gpo-0587", "parent position boundary")
    need(len(parent["role_types"]) == 214 and len(parent["bodies"]) == 268, "parent taxonomy/context baseline")

    role_types = overlay.get("role_types", [])
    need(len(role_types) == 1, "one new narrow template")
    if role_types:
        role = role_types[0]
        need(role.get("id") == "shadow_minister" and role.get("family_id") == "parliament_membership",
             "parliamentary family, not executive/staff")
        need(role.get("label") == "Shadow minister" and role.get("status") == "analytical_template", "template status")
        for word in ["dated primary", "parliamentary-opposition", "Assisting", "Assistant Treasurer",
                     "assistant ministers", "secretary", "crossbench", "descriptive", "statutory"]:
            need(word in role.get("existence_rule", ""), "template boundary missing: " + word)
    family = next(f for f in parent["families"] if f["id"] == "parliament_membership")
    need(family["domain"] == "legislature", "family domain")
    bodies = overlay.get("bodies", [])
    need(len(bodies) == 1, "one opposition arrangement context")
    if bodies:
        body = bodies[0]
        need(body == {
            "id": "gpb-0269", "label": "Coalition Shadow Ministry",
            "jurisdiction_id": "AU", "context_kind": "arrangement",
            "canonical_entity_id": None, "source_ids": SOURCE_IDS[:3],
            "identity_status": "provisional",
        }, "exact approved opposition arrangement body fields")
        need(body.get("id") == "gpb-0269" and body.get("label") == "Coalition Shadow Ministry", "separate opposition context")
        need(body.get("context_kind") == "arrangement", "context is arrangement")
        need(body.get("source_ids") == SOURCE_IDS[:3], "context has explicit and explanatory evidence")
    context = research.get("context", {})
    need(context.get("id") == "gpb-0269" and context.get("not_body_ids") == ["gpb-0002"], "not executive government")
    need(context.get("source_id") == "b17-shadow-mar16" and context.get("label_status") == "exact_primary_source_label",
         "context label source")
    need(context.get("boundary_source_id") == "b17-shadow-peo", "independent parliamentary boundary source")
    for key in ["employer_claim", "executive_authority_claim", "current_arrangement_claim"]:
        need(context.get(key) is False, "unsupported context claim: " + key)

    sources = overlay.get("sources", [])
    need(sources == research.get("sources"), "source sidecar consistency")
    need([s["id"] for s in sources] == SOURCE_IDS, "four source observations")
    need([s["url"] for s in sources] == SOURCE_URLS, "primary source URLs")
    need([s["access_state"] for s in sources] == ["html_read"] * 3 + ["unavailable"], "source access states")
    need(all(s["accessed_on"] == DATE for s in sources), "retrieval observation date")
    observations = research.get("retrieval_observations", [])
    need([r["source_id"] for r in observations] == SOURCE_IDS, "retrieval observations complete")
    for row in observations:
        need(set(row) == {"source_id", "attempted_on", "outcome", "substantively_read_on",
                          "displayed_publication_date", "displayed_update_date",
                          "document_as_at", "adopted_as_position_validity"}, "strict retrieval metadata fields")
        failed = row["source_id"] == SOURCE_IDS[-1]
        expected_date = {"b17-shadow-feb17": "2026-02-17", "b17-shadow-mar16": "2026-03-16"}.get(row["source_id"])
        need(row.get("attempted_on") == DATE, "attempt date")
        need(row.get("outcome") == ("unavailable" if failed else "read"), "retrieval outcome")
        need(row.get("substantively_read_on") == (None if failed else DATE), "failed attempt is not read")
        need(row.get("displayed_publication_date") == expected_date, "publication distinct from retrieval")
        need(row.get("displayed_update_date") is None, "no unestablished update date invented")
        need(row.get("document_as_at") is None and row.get("adopted_as_position_validity") is False,
             "no as-at or validity inferred")

    table = research.get("table_occurrences", [])
    prose = research.get("prose_occurrences", [])
    need(len(table) == 89 and digest(table) == TABLE_SHA, "reviewed exact table inventory/dispositions changed")
    need(len(prose) == 59 and digest(prose) == PROSE_SHA, "reviewed prose inventory/dispositions changed")
    need([r["id"] for r in table] == [f"b17-st-{i:03d}" for i in range(1, 90)], "table occurrence IDs/order")
    need([r["rendered_title_label_ordinal"] for r in table] == list(range(1, 90)), "label ordinals not office counts")
    need([r["id"] for r in prose] == [f"b17-sp-{i:03d}" for i in range(1, 60)], "prose occurrence IDs/order")
    table_by_id = {r["id"]: r for r in table}
    admitted = [r for r in table if r["disposition"] == "admit"]
    need([r.get("position_id") for r in admitted] == IDS, "one new position per admitted title")
    seen = {}
    for row in table:
        need(row.get("source_id") == "b17-shadow-feb17" and row.get("locator"), "table primary source/locator")
        need(row.get("rationale"), "explicit title disposition rationale")
        if row["disposition"] == "duplicate_of":
            original = table_by_id.get(row.get("duplicate_of"))
            need(original is not None and original["title"] == row["title"], "duplicate exact title reference")
            need(row.get("duplicate_of") == seen.get(row["title"]), "duplicate points to first occurrence")
            if original:
                need(row.get("position_id") == original.get("position_id"), "duplicate must not add office")
        else:
            need(row.get("duplicate_of") is None, "not a duplicate")
            need(row["title"] not in seen, "unreconciled duplicate title")
            if row["disposition"] != "admit":
                need(row.get("position_id") is None, "excluded/deferred label cannot create office")
        seen.setdefault(row["title"], row["id"])
    by_title = {r["title"]: r["position_id"] for r in admitted}
    for row in prose:
        need(row.get("source_id") == "b17-shadow-feb17" and row.get("locator"), "prose evidence")
        if row["disposition"] == "corroborates_label":
            need(row.get("position_id") == by_title.get(row["title"]), "prose exact-label corroboration only")
        else:
            need(row.get("position_id") is None, "prose variant/exclusion cannot create a second office")
        need(row.get("related_table_occurrence_ids") == [t["id"] for t in table if t["title"] == row["title"]],
             "complete prose exact match references")
    groups = research.get("variant_groups", [])
    need(len(groups) == 6 and sum(len(g["table_titles"]) for g in groups) == 7, "six groups/seven deferred variants")
    deferred = {r["title"] for r in table if r["disposition"] == "deferred_variant"}
    need({t for g in groups for t in g["table_titles"]} == deferred, "all table variants accounted for")
    for group in groups:
        need(group.get("status") == "unresolved" and group.get("reviewer_identity_outcome") is None
             and group.get("canonical_application") is False, "no individual identity decision")

    positions = overlay.get("positions", [])
    need([p["id"] for p in positions] == IDS, "42 consecutive immutable local IDs")
    need([p["title"] for p in positions] == [r["title"] for r in admitted], "exact title/order, no qualifier deletion")
    need(len({p["key"] for p in positions}) == len(positions), "unique local lookup keys")
    for p, row in zip(positions, admitted):
        for key, expected in {
            "record_kind": "identifiable_position", "position_form": "office",
            "body_id": "gpb-0269", "jurisdiction_id": "AU", "government_level": "commonwealth",
            "role_type_ids": ["shadow_minister"], "function_facets": ["parliamentary"],
            "classification_status": "analyst_proposed", "identity_status": "provisional",
            "existence_basis": "public_source_description", "current_status": "not_assessed",
            "vacancy_status": "not_assessed", "observed_on": DATE, "review_status": "unreviewed",
            "valid_from": None, "valid_to": None, "capacity": None, "pool_boundary": None,
            "canonical_entity_id": None,
        }.items():
            need(p.get(key) == expected, f"{p.get('id')}: unsupported {key}")
        need(p.get("evidence") == [{"source_id": "b17-shadow-feb17", "locator": row["locator"],
                                  "claim_scope": "existence_and_label_only"}], "position source/label claim")
        need("descriptive only" in p.get("limitations", "") and "not an executive office" in p.get("limitations", "")
             and "March" in p.get("limitations", ""), "record limitations retain boundary and counterevidence")
    need(all(p["id"] not in {q["id"] for q in parent["positions"]} for p in positions), "append-only IDs")
    need(all(b["id"] not in {q["id"] for q in parent["bodies"]} for b in bodies), "append-only context ID")
    need(all(t["id"] not in {q["id"] for q in parent["role_types"]} for t in role_types), "new template only")
    later = research.get("later_counterevidence", {})
    need(later.get("source_id") == "b17-shadow-mar16" and later.get("displayed_publication_date") == "2026-03-16",
         "later source retained")
    need(later.get("new_positions_from_this_source") == 0 and later.get("adopted_as_position_validity") is False
         and later.get("reviewer_identity_outcome") is None, "later source not automatic update/lineage")
    need(later.get("selected_role_labels") == LATER_LABELS, "five exact selected later title observations")
    need(overlay.get("counts") == {"new_templates": 1, "new_contexts": 1, "new_sources": 4, "new_positions": 42},
         "overlay counts")
    expected_counts = {"table_labels": 89, "table_admit": 42, "table_excluded_category": 36,
                       "table_deferred_variant": 7, "table_deferred_tier": 1, "table_duplicate_of": 3,
                       "prose_labels": 59, "variant_groups": 6, "new_positions": 42, "holders": 0,
                       "currentness_claims": 0}
    need(research.get("counts") == expected_counts, "research counts")
    need(Counter(r["disposition"] for r in table) == Counter(
        {"admit": 42, "excluded_category": 36, "deferred_variant": 7, "deferred_tier": 1, "duplicate_of": 3}),
        "independent occurrence counts")
    schema = read(PARENT / "schema.json")
    for field in ["role_types", "bodies", "sources", "positions"]:
        validator = Draft202012Validator(schema["properties"][field]["items"], format_checker=FormatChecker())
        for obj in overlay.get(field, []):
            for error in validator.iter_errors(obj):
                errors.append(f"catalogue {field} schema: {error.message}")
    if errors:
        raise ValueError("\n".join(errors))
    return {"status": "pass", "new_positions": 42, "new_templates": 1, "new_contexts": 1,
            "source_observations": 4, "table_labels_reconciled": 89, "prose_labels_reconciled": 59,
            "deferred_table_labels": 8, "identity_decisions_applied": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=HERE)
    args = parser.parse_args()
    try:
        result = validate(read(args.directory / "shadow-research.json"),
                          read(args.directory / "shadow-overlay.json"))
    except (ValueError, KeyError, TypeError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(result, indent=2))
