#!/usr/bin/env python3
"""Validate Lens 0.2 and build/check deterministic local reader data and reports.

No networking, hosting, source acquisition, database calls or canonical writes.
Only the explicit --write option updates the dedicated generated output paths.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).absolute().parent.parent
spec = importlib.util.spec_from_file_location("lens_v02_build_contract", HERE / "tools/lens_v02.py")
lens = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lens)
reading_spec = importlib.util.spec_from_file_location("lens_institutional_reading", HERE / "tools/institutional_reading.py")
reading = importlib.util.module_from_spec(reading_spec)
reading_spec.loader.exec_module(reading)
ROOT = lens.ROOT
APP = "power-map/apps/article-lens"


def check_preservation(root=ROOT):
    manifest = lens.read_json(HERE / "preservation.json")
    errors = []
    for item in manifest["files"]:
        try:
            path = lens.legacy.safe_path(root, item["path"])
            if lens.legacy.digest(path.read_bytes()) != item["sha256"]:
                errors.append("Preserved input changed: " + item["path"])
        except (OSError, ValueError) as exc:
            errors.append(str(exc))
    return errors


def report(packet, root=ROOT):
    """Use the same case claims as the UI, not an independent summary."""
    md = lens.legacy.md
    lines = [
        "# Lens 0.2 — " + md(packet["case"]["title"]), "",
        ("Local, noncanonical research derivative. Original case bytes remain preserved."
         if packet["parent"] else "Local, noncanonical research case. No parent packet is claimed."), "",
        "This report renders saved claims and annotations directly. The local reader uses the same fields for cases included in its built bundle. "
        "Annotations are bounded interpretations, not a complete legal/factual audit.", "",
        "## Situation", "", md(packet["case"]["scope"]["summary"]), "",
        "Analysis cutoff: " + md(packet["case"]["article"]["cutoff"]) +
        " · Research as of: " + md(packet["case"]["scope"]["research_as_of"]), "",
    ]
    first_ids = packet["case"]["report"][0]["claim_ids"][:4]
    claims = {c["id"]: c for c in packet["case"]["claims"]}
    for cid in first_ids:
        claim = claims[cid]
        lines += ["### " + md(cid), "", md(claim["text"]),
                  "Evidence anchors: " + md(", ".join(claim["evidence_refs"]) or "None"), ""]
        lines += ["- Limit: " + md(x) for x in claim["limits"]]
        lines.append("")
    lines += [
        "The full evidence register, typed dates, attribution and remaining claims follow below.", "",
        "## Lens 0.2 review", "",
        "Status: " + md(packet["review"]["status"]),
        "Reviewer: " + md(packet["review"]["reviewer"] or "Not yet independently reviewed"),
        "Content SHA-256: `" + lens.content_digest(packet) + "`", "",
        *["- " + md(x) for x in packet["review"]["scope"]],
        *["- Limit: " + md(x) for x in packet["review"]["limitations"]],
        "", "Human approval: false. Canonical writes, publication and MCP activation: false.", "",
        "## Meaning, conditions and time", "",
    ]
    for item in packet["claim_details"]:
        lines += ["### " + md(item["claim_id"]) + " — " + md(item["mode"]), "",
                  "Jurisdiction: " + md("; ".join(item["jurisdictions"]) or "Not separately assessed"),
                  "Assessment: " + md(item["assessment_note"]), ""]
        lines += ["- Condition: " + md(x) for x in item["conditions"]]
        lines += ["- Qualifier: " + md(x) for x in item["qualifiers"]]
        for event in item["dates"]:
            lines.append("- " + md(event["kind"]) + ": " +
                         md(lens.legacy.show_date(event["date"])) + ". " + md(event["note"]) +
                         " Evidence: " + md(", ".join(event["evidence_refs"])))
        if not item["dates"]:
            lines.append("- No separate dates assessed.")
        lines.append("")
    lines += ["## Typed connections", "", "Original predicates are retained; modes below distinguish proposals and announcements from action.", ""]
    byid = {e["id"]: e for e in packet["case"]["connections"]}
    for row in packet["connection_details"]:
        edge = byid[row["connection_id"]]
        lines.append("- " + md(row["mode"]) + " · " + md(edge["from"] + " → " + edge["to"] + ": " + edge["predicate"]) +
                     " · Claims: " + md(", ".join(edge["claim_ids"])))
    cov = packet["coverage"]
    lines += ["", "## Recommendation coverage", "", md(cov["status"]) + " — " + md(cov["basis"]), ""]
    for row in cov["rows"]:
        lines += ["### " + md(row["id"]) + " — " + md(row["disposition"]), "",
                  "Locator: " + md(row["locator"]),
                  "Proposal claim: " + md(row["claim_id"] or "Deferred"),
                  "Bounded mechanism checks, not proof of adoption: " + md(", ".join(row["check_claim_ids"]) or "None"),
                  md(row["reason"]), ""]
        lines.extend("- " + md(q) for q in row["qualifiers"])
        lines.append("")
    lines += ["## Quantities and arithmetic", "", "Not a replicated model. Printed values remain separate from calculated results.", ""]
    for q in packet["quantities"]:
        lines += ["### " + md(q["id"]), "",
                  md(f'{q["value"]} {q["unit"]} — {q["subject"]}'),
                  "Period/basis: " + md(q["period"]), "Scenario: " + md(q["scenario"]),
                  "Edition: " + md(q["edition"]), md(q["note"]),
                  "Claim: " + md(q["claim_id"]) + " · Evidence: " + md(", ".join(q["evidence_refs"])), ""]
    for result in lens.quantity_results(packet):
        lines += ["### " + md(result["id"]), "",
                  "```json", json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False), "```", ""]
    if not packet["quantities"]:
        lines += ["No structured quantity checks recorded for this case.", ""]
    lines += ["## Source provenance and local evidence", "",
              "A publication date does not prove when a mutable page contained the inspected text. "
              "Only explicitly listed local artifacts are content-pinned.", ""]
    for source in packet["source_details"]:
        lines += ["### " + md(source["source_id"]), "", md(source["edition"]),
                  "Content-date boundary: " + md(lens.legacy.show_date(source["content_date"])),
                  md(source["inspection_note"]), ""]
        if source["artifact"]:
            lines += ["```json", json.dumps(source["artifact"], indent=2, ensure_ascii=False), "```", ""]
        else:
            lines += ["No archived copy in this run.", ""]
    for e in packet["local_evidence"]:
        lines += ["### " + md(e["id"]), "", md(e["description"]), md(e["locator"]), md(e["limits"]),
                  "```json", json.dumps({k: e[k] for k in ["path", "sha256"]}, indent=2, ensure_ascii=False), "```", ""]
    if packet["parent"]:
        lines += ["## Preserved parent", "", "```json", json.dumps(packet["parent"], indent=2, ensure_ascii=False), "```", ""]
    lines += [
        "## Frozen 0.1 case and historical review" if packet["parent"] else "## Compatible case and case-level review", "",
        ("The following original case is reproduced without semantic edits. Its historical review does NOT review the new 0.2 annotations."
         if packet["parent"] else
         "The following newly authored compatible case provides all claims, sources, gaps and its own case-level review status. No inherited review is claimed."),
        "In the local reader, 0.2 connection modes take precedence over the compatible case's broad edge categories.", ""]
    lines.append(lens.legacy.render_packet(packet["case"], root))
    return "\n".join(lines)


def outputs(root=ROOT):
    problems = check_preservation(root)
    if problems:
        raise ValueError("\n".join(problems))
    packets = [lens.read_json(p) for p in sorted((HERE / "packets").glob("*.json"))]
    if not packets:
        raise ValueError("No Lens 0.2 packets.")
    ids = set()
    for p in packets:
        if p["packet_id"] in ids:
            raise ValueError("Duplicate packet ID")
        ids.add(p["packet_id"])
        errors = lens.validate_packet(p, root)
        if errors:
            raise ValueError(p["packet_id"] + ":\n" + "\n".join(errors))
    enriched = [{**p, "quantity_results": lens.quantity_results(p),
                 "institutional_reading": reading.project(p, root, lens.legacy)} for p in packets]
    bundle = dict(version="0.2.0", generated_on=max(p["created_on"] for p in packets), cases=enriched)
    # JSON is data, not user-provided JS. Escape HTML delimiters and JS separators
    # even though data is loaded through a separate local script, never innerHTML.
    encoded = json.dumps(bundle, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    for before, after in [("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                          ("\u2028", "\\u2028"), ("\u2029", "\\u2029")]:
        encoded = encoded.replace(before, after)
    result = {f"{APP}/data.js": ("// Generated from validated Lens 0.2 packets. Do not edit.\n"
                                "window.ARTICLE_LENS_DATA = " + encoded + ";\n").encode()}
    for p in packets:
        result[f'power-map/14-article-lens/v0.2/reports/{p["packet_id"]}.md'] = report(p, root).encode()
    return result


def build(write=False, root=ROOT):
    planned = outputs(root)  # Validate every input before writing any output.
    targets = [(lens.legacy.safe_path(root, path), raw) for path, raw in planned.items()]
    for target, raw in targets:
        if not write:
            if not target.is_file() or target.read_bytes() != raw:
                raise ValueError("Generated output missing or stale: " + str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        lens.legacy.safe_path(root, str(target.relative_to(root)))
        fd, temp = tempfile.mkstemp(prefix=".lens02-", dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(raw)
            os.replace(temp, target)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    return list(planned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--preservation", action="store_true")
    args = parser.parse_args()
    try:
        if args.preservation:
            errors = check_preservation()
            print(json.dumps({"ok": not errors, "errors": errors,
                              "files": len(lens.read_json(HERE / "preservation.json")["files"])}))
            return int(bool(errors))
        paths = build(args.write)
        print(json.dumps({"ok": True, "wrote": args.write, "outputs": paths}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
