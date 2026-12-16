#!/usr/bin/env python3
"""Bounded Article Lens lookup, validation and deterministic Markdown rendering.

No networking, database or canonical-import path. JSON/path/pointer/date helpers
adapt the existing local case validator's conventions; this module does not
import or modify that frozen package.
"""
import argparse
import calendar
from datetime import date
import hashlib
import html
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import unicodedata
from urllib.parse import urlsplit, urlunsplit, quote, unquote

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).absolute().parent.parent
ROOT = HERE.parents[1]
MANIFEST = "power-map/14-article-lens/inventory.json"
SCHEMA = HERE / "schema.json"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_json(path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError("duplicate JSON key: " + key)
            out[key] = value
        return out

    def invalid(value):
        raise ValueError("non-JSON numeric constant: " + value)
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs,
                      parse_constant=invalid)


def safe_path(root, relative):
    part = PurePosixPath(relative)
    if (not relative or part.is_absolute() or ".." in part.parts or
            "\\" in relative or re.match(r"^[A-Za-z]:", relative)):
        raise ValueError("unsafe repository-relative path: " + relative)
    root = Path(os.path.abspath(root))
    target = root.joinpath(*part.parts)
    if any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError("symlink path rejected: " + relative)
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError("path escapes repository: " + relative)
    return target


def pointer(document, value):
    if not value.startswith("/"):
        raise ValueError("JSON pointer must begin with /")
    for token in value[1:].split("/"):
        if re.search(r"~(?![01])", token):
            raise ValueError("invalid JSON pointer escape")
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(document, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", token):
                raise ValueError("invalid JSON pointer array index")
            document = document[int(token)]
        elif isinstance(document, dict):
            document = document[token]
        else:
            raise ValueError("JSON pointer descends into scalar")
    return document


def date_interval(item):
    value, precision = item["value"], item["precision"]
    if precision == "unknown":
        if value is not None:
            raise ValueError("unknown date requires null")
        return None
    patterns = {"day": r"\d{4}-\d{2}-\d{2}", "month": r"\d{4}-\d{2}", "year": r"\d{4}"}
    if precision not in patterns or not isinstance(value, str) or not re.fullmatch(patterns[precision], value):
        raise ValueError("date precision/value mismatch")
    if precision == "day":
        result = date.fromisoformat(value)
        return result, result
    if precision == "month":
        y, m = map(int, value.split("-"))
        return date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])
    y = int(value)
    return date(y, 1, 1), date(y, 12, 31)


def safe_url(value):
    """Only deliberate, non-credentialed HTTPS links; never fetch them."""
    if not isinstance(value, str) or any(ord(c) < 33 or ord(c) == 127 for c in value) or "\\" in value:
        raise ValueError("unsafe source URL")
    if any(ord(c) < 32 or ord(c) == 127 for c in unquote(value)):
        raise ValueError("encoded control character in source URL")
    p = urlsplit(value)
    if p.scheme != "https" or not p.hostname or p.username is not None or p.password is not None:
        raise ValueError("source URL must be non-credentialed HTTPS")
    try:
        p.port
        host = p.hostname.encode("idna").decode("ascii")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("invalid source URL host/port") from exc
    if ":" in host:
        try:
            ipaddress.IPv6Address(host)
        except ValueError as exc:
            raise ValueError("invalid source URL IPv6 host") from exc
    elif not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9.])?", host):
        raise ValueError("unsafe source URL host")
    # Percent-encode Markdown delimiters and HTML-significant characters.
    return urlunsplit((p.scheme, p.netloc,
                       quote(p.path, safe="/%:@-._~!$&'*+,;="),
                       quote(p.query, safe="=&%:@/?-._~!$'*+,;"),
                       quote(p.fragment, safe="%:@/?-._~!$&'*+,;=")))


def normalize(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join("".join(c if c.isalnum() else " " for c in value).split())


def load_inventory(path=MANIFEST, expected_sha=None, root=ROOT):
    target = safe_path(root, path)
    raw = target.read_bytes()
    if expected_sha is not None and digest(raw) != expected_sha:
        raise ValueError("inventory manifest SHA-256 mismatch")
    manifest = read_json(target)
    if set(manifest) != {"schema_version", "created_on", "lookup_scope", "inventories"} or manifest["schema_version"] != "0.1.0":
        raise ValueError("invalid inventory manifest fields/version")
    date.fromisoformat(manifest["created_on"])
    if not isinstance(manifest["lookup_scope"], str) or not manifest["lookup_scope"].strip():
        raise ValueError("inventory scope is required")
    if not isinstance(manifest["inventories"], list) or not manifest["inventories"]:
        raise ValueError("inventory list is required")
    loaded, rows = {}, []
    for item in manifest["inventories"]:
        if set(item) != {"id", "kind", "path", "sha256", "snapshot_date", "counts"}:
            raise ValueError("invalid inventory item fields")
        if item["id"] in loaded or not re.fullmatch(r"[a-z][a-z0-9_-]{0,99}", item["id"]):
            raise ValueError("duplicate/invalid inventory ID")
        p = safe_path(root, item["path"])
        if digest(p.read_bytes()) != item["sha256"]:
            raise ValueError("inventory file SHA-256 mismatch: " + item["id"])
        doc = read_json(p)
        if item["kind"] == "canonical_snapshot":
            tables = doc["tables"]
            expected = {k: len(tables[k]) for k in ["entities", "entity_aliases"]}
            if doc["snapshot_date"] != item["snapshot_date"]:
                raise ValueError("canonical snapshot date mismatch")
            entities = {e["entity_id"]: e for e in tables["entities"]}
            if len(entities) != len(tables["entities"]):
                raise ValueError("duplicate canonical entity ID")
            aliases = {eid: [] for eid in entities}
            for a in tables["entity_aliases"]:
                if a["entity_id"] not in entities:
                    raise ValueError("alias targets unknown entity")
                aliases[a["entity_id"]].append(a["name"])
            for i, e in enumerate(tables["entities"]):
                rows.append({"inventory_id": item["id"], "inventory_kind": item["kind"],
                             "pointer": f"/tables/entities/{i}", "record_id": e["entity_id"],
                             "label": e["canonical_name"], "record_kind": e["entity_type"],
                             "jurisdictions": e["jurisdictions"], "names": [e["canonical_name"], *aliases[e["entity_id"]]]})
        elif item["kind"] == "research_spine":
            expected = {k: len(doc[k]) for k in ["bodies", "positions", "jurisdictions"]}
            if doc["created_on"] != item["snapshot_date"]:
                raise ValueError("spine snapshot date mismatch")
            for collection in expected:
                ids = set()
                for i, e in enumerate(doc[collection]):
                    if e["id"] in ids:
                        raise ValueError("duplicate research inventory ID")
                    ids.add(e["id"])
                    label = e.get("label", e.get("title"))
                    rows.append({"inventory_id": item["id"], "inventory_kind": item["kind"],
                                 "pointer": f"/{collection}/{i}", "record_id": e["id"],
                                 "label": label, "record_kind": collection,
                                 "jurisdictions": [e.get("jurisdiction_id", e["id"])], "names": [label]})
                    if collection == "positions":
                        if e["record_kind"] not in {"identifiable_position", "position_pool"}:
                            raise ValueError("unknown research position record kind")
                        rows[-1]["record_subtype"] = e["record_kind"]
        else:
            raise ValueError("unknown inventory kind")
        if item["counts"] != expected:
            raise ValueError("inventory count mismatch: " + item["id"])
        loaded[item["id"]] = {"manifest": item, "document": doc}
    if not any(x["manifest"]["kind"] == "canonical_snapshot" for x in loaded.values()):
        raise ValueError("canonical lookup universe is required")
    return {"manifest": manifest, "manifest_sha256": digest(raw), "loaded": loaded, "rows": rows}


def lookup(query, inventory, canonical_only=False):
    q = normalize(query)
    if not q:
        raise ValueError("lookup query needs letters or digits")
    found = []
    for row in inventory["rows"]:
        if canonical_only and row["inventory_kind"] != "canonical_snapshot":
            continue
        names = [name for name in row["names"] if q in normalize(name)]
        if names:
            out = {k: v for k, v in row.items() if k != "names"}
            out.update(match_kind="exact" if any(q == normalize(n) for n in names) else "substring",
                       matched_names=names)
            found.append(out)
    return sorted(found, key=lambda x: (x["match_kind"] != "exact", x["inventory_id"], x["record_id"]))


def validate_packet(packet, root=ROOT):
    errors = []
    try:
        validator = Draft202012Validator(read_json(SCHEMA), format_checker=FormatChecker())
        errors = ["schema /" + "/".join(map(str, e.path)) + ": " + e.message
                  for e in sorted(validator.iter_errors(packet), key=lambda x: str(list(x.path)))]
    except (OSError, ValueError) as exc:
        return ["schema: " + str(exc)]
    if errors:
        return errors
    check = lambda ok, msg: errors.append(msg) if not ok else None
    try:
        inventory = load_inventory(packet["inventory_manifest"], packet["inventory_sha256"], root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return ["inventory: " + str(exc)]
    index, all_ids = {}, set()
    for collection in ["sources", "evidence", "entities", "claims", "connections", "gaps"]:
        index[collection] = {r["id"]: r for r in packet[collection]}
        check(len(index[collection]) == len(packet[collection]), collection + ": duplicate IDs")
        check(not all_ids.intersection(index[collection]), collection + ": cross-collection ID collision")
        all_ids.update(index[collection])

    def refs(values, collection, where):
        for value in values:
            check(value in index[collection], where + ": unknown " + collection + " reference " + value)

    cutoff = date.fromisoformat(packet["article"]["cutoff"])
    research_day = date.fromisoformat(packet["scope"]["research_as_of"])
    check(packet["created_on"] >= packet["scope"]["research_as_of"], "created_on precedes research_as_of")
    check(cutoff <= research_day, "article cutoff is after research_as_of")
    refs([packet["article"]["source_id"]], "sources", "article")
    for source in packet["sources"]:
        where = "source " + source["id"]
        try:
            safe_url(source["url"])
            interval = date_interval(source["publication_date"])
            availability = ("before_or_on" if interval[1] <= cutoff else
                            "after" if interval[0] > cutoff else "unknown") if interval else "unknown"
            check(source["availability_at_cutoff"] == availability, where + ": availability/date mismatch")
            check(source["retrieved_on"] <= packet["scope"]["research_as_of"], where + ": retrieval after research_as_of")
        except (ValueError, OverflowError) as exc:
            errors.append(where + ": " + str(exc))
    for anchor in packet["evidence"]:
        refs([anchor["source_id"]], "sources", "evidence " + anchor["id"])
        source = index["sources"].get(anchor["source_id"])
        if source and source["access"] == "blocked":
            check(anchor["role"] in {"context", "metadata"}, "blocked source cannot supply support/counter evidence")
    inventory_rows = {(r["inventory_id"], r["pointer"]): r for r in inventory["rows"]}
    assigned = {}
    for entity in packet["entities"]:
        where = "entity " + entity["id"]
        refs(entity["evidence_refs"], "evidence", where)
        check(bool(entity["evidence_refs"]), where + ": every discovery disposition requires a cited reason")
        inv = entity["inventory"]
        queries, matches = inv["queries"], inv["matches"]
        if inv["status"] != "not_checked":
            check(bool(queries), where + ": inventory query required")
        results = []
        try:
            for q in queries:
                results.extend(lookup(q, inventory))
        except ValueError as exc:
            errors.append(where + ": " + str(exc))
        possible = {(r["inventory_id"], r["pointer"]) for r in results}
        canonical_matches = []
        for match in matches:
            key = (match["inventory_id"], match["pointer"])
            row = inventory_rows.get(key)
            check(row is not None, where + ": match must point to an inventory entity/body/position/jurisdiction row")
            if row is None:
                continue
            check(row["record_id"] == match["record_id"] and row["label"] == match["label"], where + ": exact match ID/label mismatch")
            check(key in possible, where + ": match not returned by recorded lookup queries")
            if row["inventory_kind"] == "canonical_snapshot":
                canonical_matches.append(row)
        status = inv["status"]
        if status in {"no_match", "not_checked"}:
            check(not matches, where + ": no-match/not-checked cannot assign records")
        if status == "no_match":
            check(not any(r["inventory_kind"] == "canonical_snapshot" for r in results), where + ": no-match contradicted by canonical lookup candidates")
        if status == "not_checked":
            check(not queries, where + ": not_checked must not imply executed lookup")
        if status == "canonical_match":
            check(len(canonical_matches) == 1, where + ": canonical_match requires exactly one canonical entity")
            for row in canonical_matches:
                expected_kind = {"organisation": "organisation", "person": "person", "office": "office",
                                 "arrangement": "arrangement", "product": "product", "asset": "asset",
                                 "place": "place", "reform": "reform", "scheme": "programme"}.get(row["record_kind"])
                check(expected_kind is not None and entity["kind"] == expected_kind, where + ": canonical entity kind mismatch")
                key = (row["inventory_id"], row["record_id"])
                check(key not in assigned, where + ": canonical identity collision with " + assigned.get(key, ""))
                assigned[key] = entity["id"]
        elif status == "research_only":
            check(bool(matches) and not canonical_matches, where + ": research_only requires research rows and no canonical assignment")
            for match in matches:
                row = inventory_rows.get((match["inventory_id"], match["pointer"]))
                if row and row["inventory_kind"] == "research_spine":
                    allowed = {"positions": {"collective"} if row.get("record_subtype") == "position_pool" else {"office"},
                               "jurisdictions": {"place"},
                               "bodies": {"organisation", "body", "collective"}}[row["record_kind"]]
                    check(entity["kind"] in allowed, where + ": research row category mismatch; distinguish position pools, offices and holders")
        elif status == "ambiguous":
            check(bool(matches), where + ": ambiguous status requires recorded candidates")
    for claim in packet["claims"]:
        where = "claim " + claim["id"]
        refs(claim["entity_ids"], "entities", where)
        refs(claim["evidence_refs"], "evidence", where)
        try:
            date_interval(claim["event_date"])
        except (ValueError, OverflowError) as exc:
            errors.append(where + ": " + str(exc))
        if claim["kind"] == "unknown":
            check(claim["status"] == "unresolved", where + ": unknown must remain unresolved")
        else:
            check(bool(claim["evidence_refs"]), where + ": substantive claim requires evidence")
        anchors = [index["evidence"][e] for e in claim["evidence_refs"] if e in index["evidence"]]
        substantive = [(a, index["sources"].get(a["source_id"])) for a in anchors if a["role"] in {"support", "context", "counter"}]
        available = [(a, s) for a, s in substantive if s and s["access"] != "blocked"]
        support = [(a, s) for a, s in available if a["role"] == "support"]
        if claim["status"] != "unresolved":
            check(bool(available), where + ": no accessible substantive evidence")
            check(bool(support) or claim["kind"] == "analysis", where + ": supported/reported finding needs supporting evidence")
        if claim["status"] == "supported":
            basis = available if claim["kind"] == "analysis" else support
            check(any(s["access"] in {"full_text", "partial"} for _, s in basis), where + ": search-only support cannot be rescued by unrelated inspected context")
        if claim["kind"] == "reported_action":
            check(claim["status"] == "source_reported", where + ": reported_action must be source_reported")
        if claim["status"] == "source_reported":
            check(bool(claim["attribution"]), where + ": source-reported claim needs attribution")
        if claim["kind"] in {"reported_action", "documented_action", "announcement"} and any(s["kind"] in {"news", "company"} for _, s in support):
            check(bool(claim["attribution"]), where + ": news/company action needs attribution")
        if claim["kind"] == "documented_action":
            check(claim["status"] == "supported" and any(s["kind"] in {"official", "research"} and s["access"] in {"full_text", "partial"} for _, s in support),
                  where + ": documented action needs accessible primary/research support, not only news/company reporting")
        if claim["kind"] == "authority" and claim["status"] != "unresolved":
            check(any(s["kind"] == "official" and s["access"] in {"full_text", "partial"} for _, s in support),
                  where + ": authority requires inspected official support; legal interpretation still needs review")
        if claim["kind"] == "negative_finding":
            check(claim["status"] != "unresolved" and bool(support), where + ": absence claim requires affirmative supporting evidence; use unknown for missing evidence")
    for edge in packet["connections"]:
        where = "connection " + edge["id"]
        refs([edge["from"], edge["to"]], "entities", where)
        refs(edge["claim_ids"], "claims", where)
        claims = [index["claims"][c] for c in edge["claim_ids"] if c in index["claims"]]
        for claim in claims:
            check({edge["from"], edge["to"]}.issubset(claim["entity_ids"]), where + ": each claim must name both endpoints")
            if claim["status"] == "unresolved":
                check(edge["kind"] == "hypothesis", where + ": unresolved claims allow hypothesis edges only")
        if edge["kind"] in {"action", "authority"}:
            for eid in [edge["from"], edge["to"]]:
                ent = index["entities"].get(eid)
                if ent:
                    check(ent["discovery"] not in {"jurisdictional_lead", "context_only"} and ent["kind"] != "unresolved",
                          where + ": contextual/unresolved entity cannot receive action/authority edge")
            kinds = {"reported_action", "documented_action", "announcement"} if edge["kind"] == "action" else {"authority"}
            check(bool(claims) and all(c["kind"] in kinds for c in claims), where + ": inappropriate claim kind for action/authority edge")
        elif edge["kind"] == "context":
            check(all(c["kind"] in {"jurisdiction", "identity", "analysis"} for c in claims), where + ": context edge cannot substitute for action")
    report_ids = []
    for section in packet["report"]:
        refs(section["claim_ids"], "claims", "report")
        report_ids.extend(section["claim_ids"])
    check(set(report_ids) == set(index["claims"]), "report must expose all claims")
    for gap in packet["gaps"]:
        refs(gap["entity_ids"], "entities", "gap " + gap["id"])
        refs(gap["evidence_refs"], "evidence", "gap " + gap["id"])
    review = packet["review"]
    if review["status"] == "assistant_reviewed":
        check(bool(review["reviewer"]) and review["reviewed_on"] is not None, "assistant review requires reviewer and date")
    else:
        check(review["reviewer"] is None and review["reviewed_on"] is None, "draft must not imply completed review")
    if review["reviewed_on"]:
        check(packet["created_on"] <= review["reviewed_on"], "review date precedes packet creation")
    return errors


def md(value):
    """Render supplied text literally, never as raw Markdown or HTML."""
    # Quotes are plain Markdown text, not HTML attributes. Escaping them to
    # numeric entities before escaping '#' would corrupt displayed apostrophes.
    text = html.escape(str(value), quote=False)
    text = text.replace("\r", " ").replace("\n", " ")
    return re.sub(r"([\\`*_\[\]{}()#+.!|>~-])", r"\\\1", text)


def show_date(item):
    return "Not established" if item["precision"] == "unknown" else f'{item["value"]} ({item["precision"]})'


def render_packet(packet, root=ROOT):
    errors = validate_packet(packet, root)
    if errors:
        raise ValueError("\n".join(errors))
    inventory = load_inventory(packet["inventory_manifest"], packet["inventory_sha256"], root)
    sources = {s["id"]: s for s in packet["sources"]}
    evidence = {e["id"]: e for e in packet["evidence"]}
    claims = {c["id"]: c for c in packet["claims"]}
    article = sources[packet["article"]["source_id"]]
    lines = ["# " + md(packet["title"]), "", "Noncanonical Article Lens research packet.", "",
             "Packet: " + md(packet["packet_id"]) + " · Created: " + md(packet["created_on"]),
             "Research as of: " + md(packet["scope"]["research_as_of"]) + " · Analysis cutoff: " + md(packet["article"]["cutoff"]), "",
             "Primary article: [" + md(article["title"]) + "](" + safe_url(article["url"]) + ")",
             "Cutoff basis: " + md(packet["article"]["cutoff_basis"]), "",
             "## Scope", "", md(packet["scope"]["summary"]), "",
             "Jurisdictions: " + md(", ".join(packet["scope"]["jurisdictions"])), ""]
    lines.extend("- " + md(x) for x in packet["scope"]["limitations"])
    lines += ["", "Each citation shows access and cutoff availability. Full inspection caveats and evidence paraphrases "
              "appear once in the source register. Publication before the cutoff does not prove historical knowledge."]
    for section in packet["report"]:
        lines += ["", "## " + md(section["heading"]), ""]
        for cid in section["claim_ids"]:
            c = claims[cid]
            lines += ["", "### " + md(c["id"]) + " — " + md(c["kind"]) + " / " + md(c["status"]), "",
                      md(c["text"]), "",
                      "Attribution: " + md(c["attribution"] or "Not assigned"),
                      "Action/event date: " + md(show_date(c["event_date"])),
                      "Entities: " + md(", ".join(c["entity_ids"]) or "None"), ""]
            for eid in c["evidence_refs"]:
                e, s = evidence[eid], sources[evidence[eid]["source_id"]]
                flag = ("LATE: published after the analysis cutoff" if s["availability_at_cutoff"] == "after" else
                        "Availability at cutoff not established" if s["availability_at_cutoff"] == "unknown" else
                        "Published before/on cutoff")
                lines += ["- Evidence " + md(eid) + " (" + md(e["role"]) + "): [" + md(s["title"]) +
                          "](" + safe_url(s["url"]) + "). Locator: " + md(e["locator"]) +
                          ". Access: " + md(s["access"]) + ". " + md(flag)]
            lines += ["", "Limits:", ""]
            lines.extend("- " + md(x) for x in c["limits"])
    lines += ["", "## Actors and other entities", ""]
    for e in packet["entities"]:
        inv = e["inventory"]
        lines += ["", "### " + md(e["id"]) + " — " + md(e["label"]), "",
                  "Kind: " + md(e["kind"]) + " · Discovery: " + md(e["discovery"]),
                  md(e["rationale"]), "Evidence: " + md(", ".join(e["evidence_refs"]) or "No direct evidence; lead/question only"),
                  "Inventory status: " + md(inv["status"]) + ". Queries: " + md("; ".join(inv["queries"]) or "Not checked"),
                  md(inv["note"]), ""]
        for match in inv["matches"]:
            lines.append("- " + md(match["inventory_id"] + " " + match["record_id"] + " — " + match["label"] + " · " + match["pointer"]))
    lines += ["", "## Case-specific connections", "",
              "These are local claim references, not canonical graph assertions.", ""]
    for e in packet["connections"]:
        lines += ["- " + md(e["id"] + " [" + e["kind"] + "] " + e["from"] + " → " + e["to"] + ": " +
                           e["predicate"] + " · Claims: " + ", ".join(e["claim_ids"]))]
    if not packet["connections"]:
        lines.append("No connections recorded.")
    lines += ["", "## Unresolved questions", ""]
    for g in packet["gaps"]:
        lines += ["", "### " + md(g["id"]) + " — " + md(g["question"]), "", md(g["reason"]),
                  "Next evidence: " + md(g["next_evidence"]), "Entities: " + md(", ".join(g["entity_ids"]) or "None"),
                  "Evidence: " + md(", ".join(g["evidence_refs"]) or "None"), ""]
    if not packet["gaps"]:
        lines.append("No gaps recorded; this is not a completeness claim.")
    lines += ["", "## Inventory boundary appendix", "", md(inventory["manifest"]["lookup_scope"]), "",
              "Manifest: " + md(packet["inventory_manifest"]) + " · SHA-256: " + md(packet["inventory_sha256"]), ""]
    for item in inventory["manifest"]["inventories"]:
        lines += ["- " + md(item["id"] + ": " + item["path"] + " · " + item["snapshot_date"] +
                           " · " + json.dumps(item["counts"], sort_keys=True) + " · SHA-256 " + item["sha256"])]
    lines += ["", "## Source and evidence register", ""]
    for s in packet["sources"]:
        lines += ["", "### " + md(s["id"]) + " — " + md(s["title"]), "",
                  "[" + md("Source route") + "](" + safe_url(s["url"]) + ")",
                  "Kind: " + md(s["kind"]) + " · Publication: " + md(show_date(s["publication_date"])) +
                  " · Retrieved: " + md(s["retrieved_on"]),
                  "Access: " + md(s["access"]) + " · Cutoff availability: " + md(s["availability_at_cutoff"]),
                  md(s["inspection_note"]), ""]
        for e in packet["evidence"]:
            if e["source_id"] == s["id"]:
                lines += ["- " + md(e["id"] + " [" + e["role"] + "] " + e["locator"] + ": " + e["paraphrase"])]
    r = packet["review"]
    lines += ["", "## Review and controls", "", "Status: " + md(r["status"]) + " · Reviewer: " +
              md(r["reviewer"] or "Not recorded") + " · Reviewed: " + md(r["reviewed_on"] or "Not recorded"),
              md(r["note"]), "", "Human approval: false. Canonical record/writes, publication and MCP activation: false.",
              "Validation checks consistency, not legal truth, identity adjudication or research completeness.", ""]
    return "\n".join(lines)


def packet_paths(values, root=ROOT):
    base = safe_path(root, "power-map/14-article-lens/packets")
    paths = []
    for value in values or sorted(str(p.relative_to(root)) for p in base.glob("*.json")):
        p = Path(value)
        if p.is_absolute():
            try:
                value = str(p.relative_to(root))
            except ValueError as exc:
                raise ValueError("packet path is outside repository") from exc
        paths.append(safe_path(root, value))
    if not paths:
        raise ValueError("no packet files selected")
    if len(set(paths)) != len(paths):
        raise ValueError("duplicate packet paths")
    return paths


def render_reports(packets, write=False, root=ROOT):
    outputs = {}
    for packet in packets:
        target = safe_path(root, "power-map/14-article-lens/reports/" + packet["packet_id"] + ".md")
        if target in outputs:
            raise ValueError("duplicate packet ID/report target")
        outputs[target] = render_packet(packet, root).encode("utf-8")
    # Validate all packets before any output write. Individual files are atomic;
    # the group is not a multi-file transaction.
    for target, raw in outputs.items():
        if write:
            target.parent.mkdir(parents=True, exist_ok=True)
            safe_path(root, str(target.relative_to(root)))
            fd, temporary = tempfile.mkstemp(prefix=".article-lens-", dir=target.parent)
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(raw)
                os.replace(temporary, target)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
        elif not target.is_file() or target.read_bytes() != raw:
            raise ValueError("report missing or drifted: " + str(target))
    return [str(p.relative_to(root)) for p in outputs]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    look = sub.add_parser("lookup")
    look.add_argument("query")
    look.add_argument("--inventory", default=MANIFEST)
    for name in ["validate", "render"]:
        p = sub.add_parser(name)
        p.add_argument("paths", nargs="*")
        if name == "render":
            group = p.add_mutually_exclusive_group()
            group.add_argument("--check", action="store_true")
            group.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "lookup":
            inv = load_inventory(args.inventory)
            result = {"query": args.query, "normalized_query": normalize(args.query),
                      "inventory_manifest": args.inventory, "inventory_sha256": inv["manifest_sha256"],
                      "scope": inv["manifest"]["lookup_scope"], "candidates": lookup(args.query, inv)}
        else:
            paths = packet_paths(args.paths)
            packets = [read_json(p) for p in paths]
            problems = {str(p.relative_to(ROOT)): validate_packet(obj) for p, obj in zip(paths, packets)}
            if any(problems.values()):
                print(json.dumps({"ok": False, "errors": problems}, indent=2))
                return 1
            if len({p["packet_id"] for p in packets}) != len(packets):
                raise ValueError("duplicate packet ID")
            result = {"ok": True, "packets": len(packets), "mode": args.command}
            if args.command == "render":
                result["reports"] = render_reports(packets, args.write)
                result["wrote"] = args.write
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
