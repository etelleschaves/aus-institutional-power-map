#!/usr/bin/env python3
"""Bounded, read-only X12/X14 metadata investigation; never retains HTML bytes.

--self-test is offline. --fetch issues exactly two sequential public GET requests
per approved URL, refuses redirects, and caps each response at 8 MiB. It prints
metadata JSON to stdout, never writes files, fetches attachments, or runs scripts.
Current-pair stability cannot establish why unretained historical bytes changed.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / "scope-review.2026-10-03"
TRIAL = ROOT / "capture-model-trial.2026-10-03"
LIMIT = 8 * 1024 * 1024
TARGETS = ("X12", "X14")
IGNORED = {"script", "style", "noscript", "nav", "header", "footer"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


def digest(value: bytes | str) -> str:
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def compact(value: str) -> str:
    return " ".join(value.split())


def json_digest(value: object) -> str:
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


class MetadataParser(HTMLParser):
    """Text normalization is deliberately conservative, not a semantic-equivalence proof."""

    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.stack: list[dict] = []
        self.text: list[str] = []
        self.links: list[dict] = []
        self.fields: list[dict] = []
        self.title: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ignored = tag in IGNORED or any(node["ignored"] for node in self.stack)
        node = {"tag": tag, "attrs": attrs, "text": [], "ignored": ignored}
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID:
            self.handle_starttag(tag, attrs)
            self.handle_endtag(tag)

    def handle_data(self, data):
        for node in self.stack:
            node["text"].append(data)
        if not any(node["ignored"] for node in self.stack):
            self.text.append(data)
        if any(node["tag"] == "title" for node in self.stack):
            self.title.append(data)

    def handle_endtag(self, tag):
        matching = next((i for i in range(len(self.stack) - 1, -1, -1)
                         if self.stack[i]["tag"] == tag), None)
        if matching is None:
            return
        for node in self.stack[matching:]:
            value = compact(" ".join(node["text"]))
            attrs = node["attrs"]
            if node["tag"] == "a" and not node["ignored"] and attrs.get("href"):
                url = urljoin(self.base_url, attrs["href"])
                if urlsplit(url).scheme == "https":
                    self.links.append({"url": url, "label": value})
            identifiers = " ".join((attrs.get("class", ""), attrs.get("id", "")))
            if (not node["ignored"] and len(value) <= 1000
                    and re.search(r"exhibition|exhibit", identifiers, re.I)):
                self.fields.append({"tag": node["tag"], "class_or_id": compact(identifiers), "text": value})
        del self.stack[matching:]


def parse_html(data: bytes, url: str) -> dict:
    text = data.decode("utf-8", errors="strict")
    parser = MetadataParser(url)
    parser.feed(text)
    parser.close()
    normalized = compact(" ".join(parser.text))
    links = sorted({(v["url"], v["label"]) for v in parser.links})
    snippets = []
    for pattern in (r"exhibition", r"\b2026\b", r"PP-2021-3265"):
        for match in re.finditer(pattern, normalized, re.I):
            start = max(0, match.start() - 90)
            end = min(len(normalized), match.end() + 140)
            value = normalized[start:end]
            if value not in snippets:
                snippets.append(value)
    return {"_decoded": text, "normalized_text_sha256": digest(normalized),
            "normalized_text_characters": len(normalized),
            "normalized_links_sha256": json_digest(links),
            "title": compact(" ".join(parser.title)),
            "target_text_segments": snippets[:30],
            "structured_exhibition_fields": parser.fields,
            "_links": [{"url": url, "label": label} for url, label in links]}


def difference_metadata(first: str, second: str) -> dict:
    def ignored_spans(text):
        pattern = r"<!--.*?-->|<(script|style|noscript|nav|header|footer)\b[^>]*>.*?</\1\s*>"
        return [(m.start(), m.end()) for m in re.finditer(pattern, text, re.I | re.S)]

    spans_a, spans_b = ignored_spans(first), ignored_spans(second)
    changes = []
    for action, a0, a1, b0, b1 in difflib.SequenceMatcher(None, first, second, autojunk=False).get_opcodes():
        if action == "equal":
            continue
        changes.append({"kind": action, "first_characters": a1 - a0,
                        "second_characters": b1 - b0,
                        "inside_ignored_region_in_both": (
                            any(start <= a0 and a1 <= end for start, end in spans_a)
                            and any(start <= b0 and b1 <= end for start, end in spans_b))})
    return {"differing_spans": len(changes),
            "all_changes_within_ignored_regions": bool(changes) and all(c["inside_ignored_region_in_both"] for c in changes),
            "changes": changes[:40], "changes_truncated": len(changes) > 40,
            "changed_source_values_retained": False}


class RefuseRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        raise HTTPError(request.full_url, code, "Redirect refused", headers, fp)


def fetch(url: str) -> tuple[bytes | None, dict]:
    result = {"checked_at": datetime.now(timezone.utc).isoformat(), "method": "GET"}
    try:
        request = Request(url, headers={"User-Agent": "MAW-AUS-bounded-source-metadata-check/0.1", "Accept": "text/html", "Accept-Encoding": "identity"})
        with build_opener(RefuseRedirects).open(request, timeout=30) as response:
            result.update({"http_status": response.status, "content_type": response.headers.get_content_type(),
                           "etag": response.headers.get("ETag"), "last_modified": response.headers.get("Last-Modified")})
            if response.status != 200 or result["content_type"] != "text/html":
                raise ValueError("Expected 200 text/html")
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT:
                raise ValueError("Response exceeded 8 MiB cap")
            result.update({"byte_length": len(data), "sha256": digest(data), "status": "inspected_in_memory"})
            return data, result
    except Exception as error:
        result.update({"status": "failed", "error": str(error)})
        return None, result


def sealed_json(folder: Path, filename: str) -> tuple[dict, dict]:
    lock = json.loads((folder / "packet-lock.json").read_text())
    entry = next(item for item in lock["files"] if item["path"] == filename)
    data = (folder / filename).read_bytes()
    if digest(data) != entry["sha256"]:
        raise ValueError(f"Sealed input changed: {filename}")
    return json.loads(data), {"path": str((folder / filename).relative_to(ROOT)), "sha256": digest(data)}


def investigate() -> dict:
    inventory, inv_basis = sealed_json(SCOPE, "source-inventory.proposed.json")
    preflight, pre_basis = sealed_json(TRIAL, "rights-preflight.json")
    capture, cap_basis = sealed_json(TRIAL, "capture-receipt.json")
    entries = {row["id"]: row for row in inventory["records"]}
    portal = {row["url"]: row for row in inventory["records"] if row["id"].startswith("W")}
    out = {"schema_version": "0.1.0", "investigated_at": datetime.now(timezone.utc).isoformat(),
           "kind": "in_memory_metadata_investigation_not_archived_evidence_or_hold_release",
           "sealed_input_basis": [inv_basis, pre_basis, cap_basis],
           "method": {"get_requests_per_url": 2, "sequential": True, "redirects": "refused", "response_byte_cap": LIMIT,
                      "source_bytes_retained": False, "embedded_resources_fetched": False, "scripts_executed": False,
                      "normalization": "UTF-8 strict; HTMLParser text with whitespace collapsed; comments and script/style/noscript/nav/header/footer omitted; all other text retained; links exact after HTML decoding and URL joining, without percent/plus rewriting"},
           "records": [], "canonical_writes": 0, "private_archive_writes": 0,
           "historical_limit": "Old preflight and drift bytes were not retained. No historical content diff or non-substantive-drift conclusion is possible from hashes alone."}
    for identifier in TARGETS:
        row = entries[identifier]
        old = next(v for v in preflight["records"] if v["inventory_id"] == identifier)
        held = next(v for v in capture["records"] if v["inventory_id"] == identifier)
        if old["url"] != row["url"] or held["url"] != row["url"]:
            raise ValueError("URL changed across sealed inputs")
        current = []
        for attempt in range(2):
            data, result = fetch(row["url"])
            result["attempt"] = attempt + 1
            if data is not None:
                parsed = parse_html(data, row["url"])
                result.update(parsed)
                result["equals_historical_preflight_sha256"] = result["sha256"] == old["sha256"]
            current.append(result)
        record = {"inventory_id": identifier, "url": row["url"], "scope_role": row["scope_role"],
                  "historical_preflight": old, "prior_capture_status": held["status"], "prior_capture_error": held["error"],
                  "current_fetches": current, "hold_released": False,
                  "manual_rebaseline_required": True,
                  "manual_rebaseline_reason": "Review and explicitly accept a new exact snapshot under existing privacy/rights gates; current pair cannot reconstruct unretained historical drift."}
        if all("_decoded" in v for v in current):
            a, b = current
            record["current_pair"] = {"byte_identical": a["sha256"] == b["sha256"],
                                      "normalized_text_identical": a["normalized_text_sha256"] == b["normalized_text_sha256"],
                                      "normalized_link_metadata_identical": a["normalized_links_sha256"] == b["normalized_links_sha256"],
                                      "difference_metadata": difference_metadata(a["_decoded"], b["_decoded"])}
            if identifier == "X14":
                comparisons = []
                for result in current:
                    urls = {link["url"] for link in result["_links"]}
                    docs = {url for url in urls if url in portal or re.search(r"\.pdf(?:[?#]|$)|/PublicDocuments/", url, re.I)}
                    matched = set(portal) & docs
                    selected = {url for url in matched if portal[url]["scope_role"] == "primary_proposed"}
                    comparisons.append({"attempt": result["attempt"], "current_distinct_document_urls": len(docs),
                                        "sealed_portal_distinct_urls": len(portal), "matched_sealed_urls": len(matched),
                                        "matched_approved_primary_count": len(selected), "matched_unselected_count": len(matched - selected),
                                        "missing_sealed_ids": sorted(portal[url]["id"] for url in set(portal) - docs),
                                        "unapproved_new_document_urls": sorted(docs - set(portal)),
                                        "matched_approved_link_metadata": [{"inventory_id": portal[link["url"]]["id"], "url": link["url"], "label": link["label"]} for link in result["_links"] if link["url"] in selected]})
                record["document_url_reconciliation"] = comparisons
                record["exhibition_date_disposition"] = "Retain structured and narrative assertions separately; date-field normalization is not adjudication. Original exhibition notice remains required; no closing date corrected here."
            else:
                record["later_2026_material"] = "Excluded from historical case except distinguishing cases; no 2026 links followed or facts added."
        for result in current:
            result.pop("_decoded", None)
            result.pop("_links", None)
        out["records"].append(record)
    return out


def self_test() -> dict:
    base = "https://example.invalid/page"
    one = b'<title>Trial</title><main><p>A &amp; B</p><a href="/doc+one.pdf">Doc</a></main><script>token=1</script>'
    two = one.replace(b'token=1', b'token=2')
    a, b = parse_html(one, base), parse_html(two, base)
    assert a["normalized_text_sha256"] == b["normalized_text_sha256"]
    assert a["normalized_links_sha256"] == b["normalized_links_sha256"]
    assert a["_links"][0]["url"] == "https://example.invalid/doc+one.pdf"
    assert difference_metadata(a["_decoded"], b["_decoded"])["all_changes_within_ignored_regions"]
    assert parse_html(one.replace(b'A &amp; B', b'A &amp; C'), base)["normalized_text_sha256"] != a["normalized_text_sha256"]
    assert parse_html(one + b'<!-- hidden -->', base)["normalized_text_sha256"] == a["normalized_text_sha256"]
    assert parse_html(b'<nav>Ignore</nav><p>Keep</p>', base)["normalized_text_characters"] == 4
    assert parse_html(b'<div class="field-exhibition-end">30/04/2022</div>', base)["structured_exhibition_fields"][0]["text"] == "30/04/2022"
    try:
        RefuseRedirects().redirect_request(Request(base), None, 302, "Found", {}, base + "/next")
    except HTTPError:
        pass
    else:
        raise AssertionError("Redirect was not refused")
    return {"offline_checks_passed": 9, "network_requests": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--fetch", action="store_true")
    arguments = parser.parse_args()
    print(json.dumps(self_test() if arguments.self_test else investigate(), ensure_ascii=False, indent=2))
