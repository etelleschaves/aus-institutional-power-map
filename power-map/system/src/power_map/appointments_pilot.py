"""Capture and prepare a local appointments review package; no database writes.

Input is the explicit rendered-DOM extraction from the five approved pages.
This adapter does not fetch URLs or claim that DOM extracts are raw HTTP HTML.
All entities and assertions remain proposed, including equal-name candidates.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from jsonschema import Draft202012Validator, FormatChecker

from .db import POWER_MAP_ROOT, canonical_json
from .ids import stable_id
from .snapshot import capture_bytes


ADAPTER_VERSION = "0.1.1"
CATALOG_SOURCE_ID = "src-australian-government-directory"
HEADERS = ["Position", "Appointee", "Start Date", "End Date"]
ORIGIN = "https://www.directory.gov.au"


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def encoded(value) -> bytes:
    return (canonical_json(value) + "\n").encode("utf-8")


def name_candidate(value: str) -> str:
    """Search key only; never use this key to allocate a shared person ID."""
    name = unicodedata.normalize("NFKC", value).strip()
    name = re.sub(r"^(?:the\s+hon\.?|mr\.?|ms\.?|mrs\.?|dr\.?|prof\.?)\s+", "", name, flags=re.I)
    name = re.sub(r"(?:\s+(?:PSM|AO|AC|AM|OAM))+$", "", name)
    return " ".join(re.sub(r"[^\w]+", " ", name.casefold()).split())


def parse_date(value: str) -> str | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%d %B %Y").date().isoformat()
    except ValueError as exc:
        raise ValueError(f"Unrecognised appointment date: {value!r}") from exc


def parse_observation(observation: dict, page: dict) -> list[dict]:
    if observation["page_id"] != page["page_id"] or observation["url"] != page["url"]:
        raise ValueError("Captured page differs from approved page")
    if observation["capture_method"] != "cua_rendered_dom_table_extraction":
        raise ValueError("Unsupported capture method")
    captured = datetime.fromisoformat(observation["captured_at"].replace("Z", "+00:00"))
    if captured.tzinfo is None:
        raise ValueError("Capture timestamp needs a timezone")
    if page["title"] not in observation["page_titles"]:
        raise ValueError("Approved page title is missing")
    if observation["headings"].count("Current board appointments") != 1:
        raise ValueError("Missing or ambiguous appointment heading")
    tables = observation["tables"]
    if len(tables) != 1 or tables[0]["headers"] != HEADERS or tables[0]["table_index"] != 0:
        raise ValueError("Missing, ambiguous or changed appointment table")
    if not tables[0]["rows"]:
        raise ValueError("Empty appointment table")
    rows, keys = [], set()
    for ordinal, raw in enumerate(tables[0]["rows"], 1):
        if raw["row_index"] != ordinal or len(raw["cells"]) != 4:
            raise ValueError("Row ordinal or column count changed")
        if not all(isinstance(cell, str) for cell in raw["cells"]):
            raise ValueError("All cells must retain their source strings")
        position, person, start_raw, end_raw = raw["cells"]
        if not position or not person:
            raise ValueError("Missing position or appointee")
        for link in (raw["position_link"], raw["person_link"]):
            if link is not None and not link.startswith(ORIGIN + "/"):
                raise ValueError("Unexpected source-link origin")
        vacant = person.strip().casefold() == "vacant"
        if vacant and (start_raw or end_raw or raw["person_link"]):
            raise ValueError("Vacancy unexpectedly has dates or a person link")
        start, end = parse_date(start_raw), parse_date(end_raw)
        if start and end and end < start:
            raise ValueError("Appointment ends before it starts")
        # Stable within this source contract, but no public identifier is assumed permanent.
        key = sha256(encoded([page["url"], raw["position_link"], raw["cells"]]))
        if key in keys:
            raise ValueError("Duplicate source appointment; reconciliation required")
        keys.add(key)
        flags = []
        if not vacant:
            if not start or not end:
                flags.append("missing_term_date")
            if end == "2099-01-01":
                flags.append("end_date_2099_meaning_unresolved")
            if start and start > captured.date().isoformat():
                flags.append("future_start_under_current_heading")
            if end and end < captured.date().isoformat():
                flags.append("past_end_under_current_heading")
            if position == "Other":
                flags.append("source_role_other_requires_interpretation")
            if not raw["person_link"]:
                flags.append("missing_person_source_link")
        rows.append({
            "row_id": stable_id("arow", page["page_id"], key),
            "page_id": page["page_id"], "body_title": page["title"],
            "source_url": page["url"], "row_number": ordinal,
            "source_row": raw, "row_sha256": sha256(encoded(raw)),
            "source_locator": f"table[1]/tbody/tr[{ordinal}]",
            "json_pointer": f"/tables/0/rows/{ordinal - 1}",
            "vacant": vacant, "name_candidate_key": None if vacant else name_candidate(person),
            "valid_from_as_reported": start, "valid_to_as_reported": end,
            "flags": flags,
        })
    return rows


def validate_population(observations: list, scope: dict) -> tuple[list, list]:
    pages = {p["page_id"]: p for p in scope["source"]["pages"]}
    ids = [o["page_id"] for o in observations]
    if len(ids) != len(set(ids)) or set(ids) != set(pages):
        raise ValueError("Capture must contain each of the five approved pages exactly once")
    rows, summaries = [], []
    for observation in sorted(observations, key=lambda o: o["page_id"]):
        page = pages[observation["page_id"]]
        parsed = parse_observation(observation, page)
        rows.extend(parsed)
        occupied = sum(not r["vacant"] for r in parsed)
        vacancies = len(parsed) - occupied
        summaries.append({
            "page_id": page["page_id"], "title": page["title"], "url": page["url"],
            "occupied_rows": occupied, "vacancy_rows": vacancies,
            "occupied_delta_from_audit": occupied - page["expected_occupied_rows"],
            "vacancy_delta_from_audit": vacancies - page["expected_vacancy_rows"],
            "captured_at": observation["captured_at"],
            "last_updated_label": observation["last_updated"],
        })
    occupied_count = sum(not r["vacant"] for r in rows)
    if not 25 <= occupied_count <= 50:
        raise ValueError("Occupied-row count is outside the approved 25-50 pilot boundary")
    return rows, summaries


def make_proposals(rows: list, snapshots: dict, timestamp: str) -> dict:
    entities, events, relationships, reviews, bodies = [], [], [], [], {}
    for row in rows:
        source_id = snapshots[row["page_id"]]["evidence_source_id"]
        if row["page_id"] not in bodies:
            body_id = stable_id("ent", "appointments-proposed-body", row["source_url"])
            bodies[row["page_id"]] = body_id
            entities.append({
                "schema_version": "0.2.0", "record_type": "entity", "entity_id": body_id,
                "entity_type": "arrangement", "canonical_name": row["body_title"],
                "aliases": [], "external_ids": [], "jurisdictions": ["AU-COMMONWEALTH"],
                "status": "proposed", "valid_from": None, "valid_to": None,
                "review_status": "proposed", "confidence": "medium", "source_ids": [source_id],
                "created_at": timestamp, "updated_at": timestamp,
                "notes": "Provisional governing/advisory-body identity; human review must confirm organisation versus arrangement and distinguish the parent agency. No ABN-based parent merge.",
            })
        if row["vacant"]:
            continue
        person_id = stable_id("ent", "appointments-unresolved-person", row["row_id"])
        event_id = stable_id("evt", "appointments-proposed", row["row_id"])
        rel_id = stable_id("rel", "appointments-proposed-membership", row["row_id"])
        person = row["source_row"]["cells"][1]
        body_id = bodies[row["page_id"]]
        anchor = {k: row[k] for k in ("row_id", "json_pointer", "source_locator", "row_sha256", "source_url")}
        anchor["snapshot_id"] = snapshots[row["page_id"]]["snapshot_id"]
        anchor["snapshot_sha256"] = snapshots[row["page_id"]]["sha256"]
        entities.append({
            "schema_version": "0.2.0", "record_type": "entity", "entity_id": person_id,
            "entity_type": "person", "canonical_name": person, "aliases": [], "external_ids": [],
            "jurisdictions": ["AU-COMMONWEALTH"], "status": "proposed", "valid_from": None,
            "valid_to": None, "review_status": "proposed", "confidence": "medium",
            "source_ids": [source_id], "created_at": timestamp, "updated_at": timestamp,
            "notes": "Unresolved row-scoped person proposal. Shared names or source profile URLs do not trigger a merge. Appointment dates are not person-lifetime dates.",
        })
        events.append({
            "schema_version": "0.1.0", "record_type": "event", "event_id": event_id,
            "event_type": "appointment", "name": f"{person}: {row['source_row']['cells'][0]} — {row['body_title']}",
            "event_date": row["valid_from_as_reported"], "event_end_date": row["valid_to_as_reported"],
            "date_precision": "day" if row["valid_from_as_reported"] else "unknown",
            "decision_stage": None,
            "participants": [{"entity_id": person_id, "role": "appointee"}, {"entity_id": body_id, "role": "appointed_body"}],
            "reform_ids": [], "jurisdictions": ["AU-COMMONWEALTH"], "outcome_status": "unknown",
            "review_status": "proposed", "confidence": "medium", "source_ids": [source_id],
            "created_at": timestamp, "updated_at": timestamp,
            "attributes": {"evidence_anchor": anchor, "source_cells": row["source_row"]["cells"], "review_flags": row["flags"], "date_semantics": "as_reported_unverified"},
        })
        relationships.append({
            "schema_version": "0.2.0", "record_type": "relationship", "relationship_id": rel_id,
            "subject_id": person_id, "predicate": "MEMBER_OF", "object_id": body_id,
            "valid_from": row["valid_from_as_reported"], "valid_to": row["valid_to_as_reported"],
            "recorded_at": timestamp, "superseded_at": None, "jurisdictions": ["AU-COMMONWEALTH"],
            "reform_id": None, "assertion_type": "declared", "review_status": "proposed",
            "confidence": "medium", "source_ids": [source_id], "basis_event_ids": [event_id],
            "resistance_channels": [], "decision_stages": [],
            "qualifiers": {"source_position": row["source_row"]["cells"][0], "evidence_anchor": anchor, "review_flags": row["flags"], "date_semantics": "as_reported_unverified"},
            "created_at": timestamp, "updated_at": timestamp,
            "notes": "Proposed register-declared membership only. No exercised appointment authority or distinct persistent office inferred.",
        })
        reviews.append({
            "row_id": row["row_id"], "person_proposal_id": person_id, "body_proposal_id": body_id,
            "event_proposal_id": event_id, "relationship_proposal_id": rel_id,
            "recommendation": "review_source_identity_role_and_term",
            "evidence_anchor": anchor, "source_person_url": row["source_row"]["person_link"],
            "flags": row["flags"], "status": "pending_human_review",
            "reviewer": None, "reviewed_at": None, "decision": None,
            "target_canonical_person_id": None, "rationale": None,
        })
    return {"entities": entities, "events": events, "relationships": relationships,
            "row_review": reviews, "body_review": [{"page_id": p, "body_proposal_id": e,
                "recommended_type": "arrangement", "status": "pending_human_review",
                "target_canonical_body_id": None, "reviewer": None, "decision": None,
                "rationale": "Confirm body identity separately from its parent agency; shared ABNs do not establish equivalence."}
                for p, e in sorted(bodies.items())]}


def repeated_identity_candidates(rows: list) -> list:
    groups = defaultdict(list)
    for row in rows:
        if not row["vacant"]:
            groups[row["name_candidate_key"]].append(row)
    results = []
    for key, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        links = {m["source_row"]["person_link"] for m in members}
        same_source_profile = len(links) == 1 and None not in links
        dates_usable = all(m["valid_from_as_reported"] and m["valid_to_as_reported"] and "end_date_2099_meaning_unresolved" not in m["flags"] for m in members)
        start = max(m["valid_from_as_reported"] for m in members) if dates_usable else None
        end = min(m["valid_to_as_reported"] for m in members) if dates_usable else None
        results.append({
            "name_candidate_key": key, "row_ids": [m["row_id"] for m in members],
            "page_ids": sorted({m["page_id"] for m in members}),
            "cross_body": len({m["page_id"] for m in members}) > 1,
            "same_source_person_url": same_source_profile,
            "source_person_urls": sorted(link for link in links if link),
            "reported_term_overlap_candidate": {"from": start, "to": end} if dates_usable and start <= end else None,
            "date_status": "reported_dates_only" if dates_usable else "unresolved_dates_no_overlap_computed",
            "recommendation": "same_person_match_candidate" if same_source_profile else "hold_for_identity_corroboration",
            "reason": "Equal normalized names; shared Directory person URL adds source-internal corroboration only. Human identity and term review remain required.",
            "status": "pending_human_review", "reviewer": None, "decision": None,
            "canonical_relationship_created": False,
        })
    return results


def verify_selection_lock(path: Path, root: Path) -> dict:
    lock = json.loads(path.read_text(encoding="utf-8"))
    for item in lock["files"]:
        target = (root / item["path"]).resolve()
        if not target.is_relative_to(root.resolve()) or sha256(target.read_bytes()) != item["sha256"]:
            raise ValueError(f"Selection basis changed: {item['path']}")
    return lock


def validate_proposals(proposals: dict, schema_dir: Path) -> dict:
    count = 0
    for collection, schema_file in (("entities", "entity.schema.v0.2.0.json"), ("events", "event.schema.v0.1.0.json"), ("relationships", "relationship.schema.v0.2.0.json")):
        validator = Draft202012Validator(json.loads((schema_dir / schema_file).read_text()), format_checker=FormatChecker())
        for record in proposals[collection]:
            validator.validate(record)
            if record["review_status"] != "proposed":
                raise ValueError("Review package cannot contain verified records")
            count += 1
    entity_ids = {r["entity_id"] for r in proposals["entities"]}
    event_ids = {r["event_id"] for r in proposals["events"]}
    all_ids = [r["entity_id"] for r in proposals["entities"]] + [r["event_id"] for r in proposals["events"]] + [r["relationship_id"] for r in proposals["relationships"]]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("Duplicate proposal IDs")
    for event in proposals["events"]:
        if not all(p["entity_id"] in entity_ids for p in event["participants"]):
            raise ValueError("Unresolved internal event reference")
    for rel in proposals["relationships"]:
        if rel["predicate"] != "MEMBER_OF" or rel["subject_id"] not in entity_ids or rel["object_id"] not in entity_ids or not set(rel["basis_event_ids"]) <= event_ids:
            raise ValueError("Invalid membership proposal reference or predicate")
    return {"status": "pass", "schema_valid_records": count, "internal_references": "pass", "duplicate_ids": 0, "canonical_database_connected": False}


def review_markdown(package: dict) -> str:
    counts = package["counts"]
    lines = ["# Commonwealth appointments — row-by-row review", "", f"Prepared: {package['generated_at'][:10]}", "",
        f"{counts['occupied_rows']} occupied rows; {counts['vacancy_rows']} vacancies; {counts['distinct_normalized_name_strings']} distinct name strings; {counts['cross_body_repeated_name_candidates']} cross-body identity candidates.", "",
        "All records are proposed. Person IDs in the companion JSON are row-scoped placeholders: no identity has been merged or marked verified. Review the person and body identity, source role and exact dates for each row, then record a decision and rationale in a successor copy of the companion JSON row_review entry. Approve/match, hold or reject each row explicitly; preserve this original locked package.", "",
        "## Capture and limitations", "",
        "Sources are rendered DOM table extracts, captured in the browser after direct HTTP downloads failed. They preserve trimmed cell strings, row order and source hyperlinks; they are not raw HTML responses. HTTP headers are unavailable. The browser-to-file transfer checksum was checked before archival. Each extracted page and row is now SHA-256 anchored.", "",
        "The 27 September packet stated 37 distinct name strings and four cross-body candidates. The captured population yields 38 and three. The earlier packet contained no archived rows, so a complete historical row diff cannot be reconstructed; only the recorded counts and labels can be compared. The old packet remains unchanged.", "",
        "## Page reconciliation", "", "| Body | Occupied | Vacancies | Occupied delta |", "| --- | ---: | ---: | ---: |"]
    for page in package["pages"]:
        lines.append(f"| [{page['title']}]({page['url']}) | {page['occupied_rows']} | {page['vacancy_rows']} | {page['occupied_delta_from_audit']} |")
    lines += ["", "## Identity candidates", "", "Shared names and profile URLs support a recommendation for human review. They do not resolve canonical identity. Reported-date overlaps are diagnostic only.", ""]
    row_by_id = {r["row_id"]: r for r in package["rows"]}
    for group in package["identity_candidates"]:
        names = "; ".join(f"{row_by_id[r]['page_id']} row {row_by_id[r]['row_number']}" for r in group["row_ids"])
        interval = group["reported_term_overlap_candidate"]
        term = f"reported overlap {interval['from']} to {interval['to']}" if interval else "overlap calculation held for unresolved dates"
        lines.append(f"- {group['name_candidate_key']}: {names}; {term}. Same Directory profile: {group['same_source_person_url']}.")
    lines += ["", "## Occupied rows", "", "Flags: `Other` requires role interpretation; `2099` requires evidence of the end-date meaning. Every row requires human identity and term review, including those with no extra flags.", ""]
    for page in package["pages"]:
        lines += [f"### {page['title']}", "", "| Row | Source appointee | Source role | Start | End | Additional review flags |", "| ---: | --- | --- | --- | --- | --- |"]
        for row in package["rows"]:
            if row["page_id"] != page["page_id"] or row["vacant"]:
                continue
            position, person, start, end = row["source_row"]["cells"]
            person_url = row["source_row"]["person_link"]
            display = f"[{person}]({person_url})" if person_url else person
            flags = "; ".join(row["flags"]) or "None beyond required identity/term review"
            lines.append(f"| {row['row_number']} | {display} | {position} | {start} | {end} | {flags} |")
        lines.append("")
    lines += ["## Vacancy ledger", ""]
    for row in package["rows"]:
        if row["vacant"]:
            lines.append(f"- {row['body_title']}, row {row['row_number']}: {row['source_row']['cells'][0]} — VACANT. No person, event or membership proposal created.")
    lines += ["", "## Body decisions and next implementation", "",
        "The five board/body proposals provisionally use arrangement. Review each against its governing documents and existing canonical entities. APRA and ACCC board pages must not be automatically merged with the parent regulator merely because an ABN is shared. The two RBA boards remain separate from each other and from the RBA.", "",
        "After row and body decisions, rebuild the candidate IDs around approved canonical identities, produce an exact application manifest, and run a separate dry-run validation. This package has no apply command. The source-defined population cannot establish attendance, influence, ideology, coordination or control. MCP deployment remains paused.", ""]
    return "\n".join(lines)


def write_once(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f"Refusing to overwrite a different artifact: {path}")
    else:
        path.write_bytes(payload)


def verify_package(lock_path: Path, workspace_root: Path) -> dict:
    """Reparse archived observations and check every proposal's evidence anchor."""
    lock = json.loads(lock_path.read_text())
    for item in lock["files"]:
        path = (workspace_root / item["path"]).resolve()
        if not path.is_relative_to(workspace_root.resolve()) or sha256(path.read_bytes()) != item["sha256"]:
            raise ValueError(f"Package file changed: {item['path']}")
    package = json.loads((lock_path.parent / "appointments-review-package.json").read_text())
    scope_path = next(workspace_root / i["path"] for i in lock["files"] if Path(i["path"]).name.startswith("commonwealth-appointments-pilot-scope."))
    scope = json.loads(scope_path.read_text())
    observations = []
    for snapshot in package["snapshots"].values():
        archived = [workspace_root / i["path"] for i in lock["files"] if i["path"].endswith(snapshot["storage_path"])]
        if len(archived) != 1 or sha256(archived[0].read_bytes()) != snapshot["sha256"]:
            raise ValueError("Missing or changed archived observation")
        observations.append(json.loads(archived[0].read_bytes()))
    rows, pages = validate_population(observations, scope)
    if rows != package["rows"] or pages != package["pages"]:
        raise ValueError("Source rows or reconciliation differ from archived observations")
    expected = make_proposals(rows, package["snapshots"], package["generated_at"])
    if any(package["proposals"][key] != expected[key] for key in ("entities", "events", "relationships")):
        raise ValueError("Proposals differ from deterministic source derivation")
    if package["row_review"] != expected["row_review"] or package["body_review"] != expected["body_review"]:
        raise ValueError("Review decisions changed; prepare a successor package")
    if package["identity_candidates"] != repeated_identity_candidates(rows):
        raise ValueError("Identity candidates differ from source")
    validation = validate_proposals(package["proposals"], POWER_MAP_ROOT / "01-ontology/schemas")
    occupied = [r for r in rows if not r["vacant"]]
    if len(occupied) != package["counts"]["occupied_rows"] or len(expected["events"]) != len(occupied):
        raise ValueError("Occupied rows are not completely accounted for")
    if package["release"] != {"canonical_apply": False, "site_deploy": False, "mcp_deploy": False}:
        raise ValueError("Review package unexpectedly changes release authority")
    return {"status": "pass", "locked_files_verified": len(lock["files"]),
        "archived_pages_reparsed": len(observations), "source_rows_reconciled": len(rows),
        "occupied_rows_with_exact_evidence": len(occupied), **validation}


def build_package(*, observations_path: Path, scope_path: Path, selection_lock_path: Path,
                  authority_path: Path, archive_root: Path, output_dir: Path,
                  generated_at: str, workspace_root: Path) -> dict:
    verify_selection_lock(selection_lock_path, workspace_root)
    authority = json.loads(authority_path.read_text())
    if authority["selection_lock_sha256"] != sha256(selection_lock_path.read_bytes()) or not authority["source_capture_authorized"] or not authority["local_review_package_authorized"]:
        raise ValueError("Continuation authority does not cover the captured review package")
    scope = json.loads(scope_path.read_text())
    selection = json.loads(selection_lock_path.read_text())
    locked_scope = next(item for item in selection["files"] if item["role"] == "proposed_population_and_semantic_contract")
    if sha256(scope_path.read_bytes()) != locked_scope["sha256"]:
        raise ValueError("Scope is not the locked selection scope")
    observations = json.loads(observations_path.read_text())
    rows, pages = validate_population(observations, scope)
    inventory_path = POWER_MAP_ROOT / "02-sources/source-inventory.v0.1.0.json"
    inventory = json.loads(inventory_path.read_text())
    catalog = next(s for s in inventory["sources"] if s["source_id"] == CATALOG_SOURCE_ID)
    if catalog["archive_policy"] != "reference_and_targeted_snapshot":
        raise ValueError("Directory catalogue policy no longer permits targeted capture")
    snapshots = {}
    for observation in sorted(observations, key=lambda o: o["page_id"]):
        snapshots[observation["page_id"]] = capture_bytes(encoded(observation),
            data_root=archive_root, catalog_source_id=CATALOG_SOURCE_ID,
            canonical_url=observation["url"], retrieved_at=observation["captured_at"],
            content_type="application/json", adapter_name="directory_appointments_rendered",
            adapter_version=ADAPTER_VERSION,
            metadata={"capture_method": observation["capture_method"], "raw_http_response": False,
                      "http_headers_available": False, "content_scope": "all rendered appointment-table rows, titles, headings, last-updated label and row hyperlinks"})
    proposals = make_proposals(rows, snapshots, generated_at)
    validation = validate_proposals(proposals, POWER_MAP_ROOT / "01-ontology" / "schemas")
    groups = repeated_identity_candidates(rows)
    occupied = [row for row in rows if not row["vacant"]]
    counts = {"pages": len(pages), "source_rows": len(rows), "occupied_rows": len(occupied),
        "vacancy_rows": len(rows) - len(occupied),
        "distinct_normalized_name_strings": len({r["name_candidate_key"] for r in occupied}),
        "cross_body_repeated_name_candidates": sum(g["cross_body"] for g in groups),
        "within_body_repeated_name_candidates": sum(not g["cross_body"] for g in groups),
        "end_date_2099_rows": sum("end_date_2099_meaning_unresolved" in r["flags"] for r in rows),
        "person_proposals_before_human_resolution": len(occupied), "body_proposals": len(pages),
        "appointment_event_proposals": len(proposals["events"]), "membership_proposals": len(proposals["relationships"]),
        "verified_records": 0, "canonical_writes": 0}
    package = {"version": ADAPTER_VERSION, "scope_id": scope["scope_id"], "generated_at": generated_at,
        "status": "prepared_pending_row_and_body_review", "approval": None,
        "catalog_source_id": CATALOG_SOURCE_ID,
        "counts": counts, "pages": pages, "rows": rows, "snapshots": snapshots,
        "identity_candidates": groups, "proposals": {k: proposals[k] for k in ("entities", "events", "relationships")},
        "row_review": proposals["row_review"], "body_review": proposals["body_review"],
        "selection_count_comparison": [{"field": key, "audit_expected": scope["population"]["expected_totals"][key], "captured": counts[key]}
            for key in ("pages", "occupied_rows", "vacancy_rows", "distinct_normalized_name_strings", "cross_body_repeated_name_candidates")],
        "historical_row_diff_available": False,
        "historical_row_diff_note": "The selection packet archived aggregate observations only. A change in name counts cannot be attributed to source changes from this evidence alone.",
        "capture_limits": ["Rendered DOM extraction, not raw HTML", "HTTP headers unavailable", "Source strings trimmed at cell boundaries; internal spacing retained", "Person links preserved as evidence, not permanent authoritative identifiers"],
        "validation": validation, "authority": authority,
        "release": {"canonical_apply": False, "site_deploy": False, "mcp_deploy": False}}
    json_path = output_dir / "appointments-review-package.json"
    md_path = output_dir / "Appointments_row_by_row_review.md"
    write_once(json_path, encoded(package))
    write_once(md_path, review_markdown(package).encode("utf-8"))
    # Locks include inputs, implementation, every extracted source and its manifest.
    paths = [observations_path, scope_path, selection_lock_path, authority_path, inventory_path, Path(__file__), json_path, md_path,
        POWER_MAP_ROOT / "system/tests/test_appointments_pilot.py",
        POWER_MAP_ROOT / "01-ontology/schemas/entity.schema.v0.2.0.json",
        POWER_MAP_ROOT / "01-ontology/schemas/event.schema.v0.1.0.json",
        POWER_MAP_ROOT / "01-ontology/schemas/relationship.schema.v0.2.0.json"]
    for snapshot in snapshots.values():
        paths += [archive_root / snapshot["storage_path"], archive_root / "manifests" / (snapshot["snapshot_id"] + ".json")]
    lock = {"version": ADAPTER_VERSION, "status": "review_ready_not_applied", "generated_at": generated_at,
        "files": [{"path": str(path.resolve().relative_to(workspace_root.resolve())), "sha256": sha256(path.read_bytes())} for path in paths],
        "counts": counts, "validation": validation}
    write_once(output_dir / "appointments-package-lock.json", encoded(lock))
    verification = verify_package(output_dir / "appointments-package-lock.json", workspace_root)
    return {"counts": counts, "validation": verification, "output_dir": str(output_dir)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("observations", "scope", "selection-lock", "authority", "archive", "output", "workspace-root"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    result = build_package(observations_path=args.observations, scope_path=args.scope,
        selection_lock_path=args.selection_lock, authority_path=args.authority, archive_root=args.archive,
        output_dir=args.output, generated_at=args.generated_at, workspace_root=args.workspace_root)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
