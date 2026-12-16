#!/usr/bin/env python3
"""Read-only Lens 0.2 checks. No networking, imports into the ontology or writes.

The original case and validator remain unchanged. An envelope adds structured
interpretation; it cannot silently revise the earlier case or inherit its review.
Passing these checks is not a factual, legal or exhaustive-search certification.
"""
import argparse
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).absolute().parent.parent
spec = importlib.util.spec_from_file_location("article_lens_v01_preserved", HERE.parent / "tools/lens.py")
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
ROOT = legacy.ROOT
SCHEMA = HERE / "schema.json"
read_json = legacy.read_json
safe_path = legacy.safe_path
digest = legacy.digest


def content_digest(packet):
    """Hash a canonical serialization of content, excluding only review metadata.

    This is a change detector, not a digital signature or proof of who reviewed.
    Artifact byte hashes and the exact parent hash are included in the content.
    """
    content = {key: value for key, value in packet.items() if key != "review"}
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def decimal(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("quantity value must be numeric")
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("non-finite quantity value")
    return result


def _same_context(rows, fields):
    for field in fields:
        if len({r[field] for r in rows}) != 1:
            raise ValueError("incompatible " + field + "; this comparison needs a separate scenario or unresolved note")


def _conversion(unit, result_unit):
    factors = {
        "TJ": ("energy", Decimal(1)), "PJ": ("energy", Decimal(1000)),
        "TJ/year": ("annual_energy", Decimal(1)), "PJ/year": ("annual_energy", Decimal(1000)),
        "TJ/day": ("daily_energy", Decimal(1)), "PJ/day": ("daily_energy", Decimal(1000))
    }
    if unit not in factors or result_unit not in factors:
        raise ValueError("unsupported unit conversion; only TJ/PJ and matching /year or /day rates are supported")
    before, after = factors[unit], factors[result_unit]
    if before[0] != after[0]:
        raise ValueError("incompatible unit dimensions; totals and rates cannot be interchanged")
    return before[1] / after[1]


def _calculate(calculation, quantities):
    rows = [quantities[q] for q in calculation["input_ids"]]
    reported = quantities.get(calculation["reported_quantity_id"])
    tolerance = decimal(calculation["tolerance"])
    if tolerance < 0:
        raise ValueError("calculation tolerance must be nonnegative")
    with localcontext() as context:
        context.prec = 28
        if calculation["kind"] == "percent_decrease":
            if len(rows) != 2:
                raise ValueError("percent_decrease requires two ordered inputs: baseline, comparison")
            _same_context(rows, ("subject", "unit", "period", "scenario", "edition"))
            if calculation["result_unit"] != "%":
                raise ValueError("percent_decrease result unit must be %")
            baseline, comparison = [decimal(r["value"]) for r in rows]
            if baseline <= 0:
                raise ValueError("percent_decrease baseline must be positive")
            result = (baseline - comparison) / baseline * 100
        elif calculation["kind"] == "unit_conversion":
            if len(rows) != 1:
                raise ValueError("unit_conversion requires one input")
            result = decimal(rows[0]["value"]) * _conversion(rows[0]["unit"], calculation["result_unit"])
        else:
            raise ValueError("unknown calculation kind")
        if reported:
            _same_context([rows[0], reported], ("subject", "period", "scenario", "edition"))
            if reported["unit"] != calculation["result_unit"]:
                raise ValueError("reported quantity unit must equal result unit")
            reported_value = decimal(reported["value"])
            difference = result - reported_value
            status = "consistent" if abs(difference) <= tolerance else "discrepancy"
        else:
            reported_value, difference, status = None, None, "derived_only"
    # Decimal strings preserve deterministic audit precision; consumers must
    # not turn this into a silent correction of the source's printed number.
    return {"id": calculation["id"], "calculated": str(result),
            "reported": str(reported_value) if reported_value is not None else None,
            "discrepancy": str(difference) if difference is not None else None,
            "status": status, "result_unit": calculation["result_unit"],
            "note": calculation["note"]}


def quantity_results(packet):
    quantities = {q["id"]: q for q in packet["quantities"]}
    return [_calculate(c, quantities) for c in packet["calculations"]]


def validate_packet(packet, root=ROOT):
    """Return errors without mutating packet or any file."""
    try:
        validator = Draft202012Validator(read_json(SCHEMA), format_checker=FormatChecker())
        errors = ["schema /" + "/".join(map(str, e.path)) + ": " + e.message
                  for e in sorted(validator.iter_errors(packet), key=lambda e: str(list(e.path)))]
    except (OSError, ValueError, TypeError) as exc:
        return ["schema: " + str(exc)]
    if errors:
        return errors
    try:
        case_errors = legacy.validate_packet(packet["case"], root)
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        return ["case: " + str(exc)]
    if case_errors:
        return ["case: " + e for e in case_errors]
    check = lambda ok, msg: errors.append(msg) if not ok else None
    case = packet["case"]
    check(packet["packet_id"] == case["packet_id"] + "-lens02", "packet_id must identify the embedded case plus -lens02")
    check(packet["created_on"] >= case["created_on"], "envelope predates embedded case")
    check(packet["controls"] == case["controls"], "envelope and embedded case controls differ")
    claims = {c["id"]: c for c in case["claims"]}
    evidence = {e["id"]: e for e in case["evidence"]}
    sources = {s["id"]: s for s in case["sources"]}
    connections = {c["id"]: c for c in case["connections"]}

    def artifact(item, where):
        try:
            target = safe_path(root, item["path"])
            if not target.is_file():
                errors.append(where + ": artifact must be an existing regular file")
                return None
            raw = target.read_bytes()
            check(digest(raw) == item["sha256"], where + ": artifact SHA-256 mismatch")
            return target
        except (OSError, ValueError) as exc:
            errors.append(where + ": " + str(exc))
            return None

    if packet["parent"] is not None:
        target = artifact(packet["parent"], "parent")
        if target is not None:
            try:
                check(read_json(target) == case, "embedded case differs from pinned parent; create a new case instead of rewriting a reviewed derivative")
            except (OSError, ValueError) as exc:
                errors.append("parent: " + str(exc))

    def unique(items, key, where):
        index = {item[key]: item for item in items}
        check(len(index) == len(items), where + ": duplicate IDs")
        return index

    details = unique(packet["claim_details"], "claim_id", "claim_details")
    source_details = unique(packet["source_details"], "source_id", "source_details")
    edge_details = unique(packet["connection_details"], "connection_id", "connection_details")
    check(set(details) == set(claims), "claim_details must cover every claim exactly once")
    check(set(source_details) == set(sources), "source_details must cover every source exactly once")
    check(set(edge_details) == set(connections), "connection_details must cover every connection exactly once")

    def refs(values, index, where):
        for ref in values:
            check(ref in index, where + ": unknown reference " + ref)

    def checked_date(item, where):
        try:
            return legacy.date_interval(item)
        except (ValueError, OverflowError) as exc:
            errors.append(where + ": " + str(exc))
            return None

    for detail in packet["claim_details"]:
        cid = detail["claim_id"]
        claim = claims.get(cid)
        if claim is None:
            continue
        where = "claim detail " + cid
        mode = detail["mode"]
        permitted = {claim["kind"]}
        if claim["kind"] in {"announcement", "analysis"}:
            permitted.add("proposal")
        check(mode in permitted, where + ": mode cannot promote or recast embedded claim kind")
        if mode == "authority":
            check(bool(detail["jurisdictions"]), where + ": authority requires explicit jurisdictions")
            check(bool(detail["conditions"]), where + ": authority requires explicit conditions or assessment limits")
        for event in detail["dates"]:
            interval = checked_date(event["date"], where + " date")
            refs(event["evidence_refs"], evidence, where + " date")
            check(set(event["evidence_refs"]).issubset(claim["evidence_refs"]), where + ": event-date evidence must also support or qualify this claim")
            if interval:
                check(bool(event["evidence_refs"]), where + ": known event date requires evidence")
            if event["kind"] == "exercise" and interval:
                check(mode in {"reported_action", "documented_action"}, where + ": exercise date requires an action, not a proposal, announcement or authority")
                check(claim["status"] != "unresolved", where + ": unresolved action cannot have an asserted exercise date")
                check(interval[0] <= date.fromisoformat(case["scope"]["research_as_of"]),
                      where + ": future exercise cannot be asserted as a performed action")

    for detail in packet["source_details"]:
        where = "source detail " + detail["source_id"]
        interval = checked_date(detail["content_date"], where)
        if interval:
            check(interval[0] <= date.fromisoformat(case["scope"]["research_as_of"]), where + ": content date after research date")
        if detail["artifact"] is not None:
            artifact(detail["artifact"], where)
        # An archive hash pins bytes, not a publication date or access level.
        # Access upgrades remain changes to a newly authored case, never implied here.

    local_items = unique(packet["local_evidence"], "id", "local_evidence")
    case_ids = {r["id"] for coll in ("sources", "evidence", "entities", "claims", "connections", "gaps") for r in case[coll]}
    check(not set(local_items).intersection(case_ids), "local evidence IDs must not collide with case IDs")
    for item in packet["local_evidence"]:
        artifact(item, "local evidence " + item["id"])
        refs(item["claim_ids"], claims, "local evidence " + item["id"])

    for detail in packet["connection_details"]:
        connection = connections.get(detail["connection_id"])
        if connection is None:
            continue
        where = "connection detail " + detail["connection_id"]
        modes = {details[cid]["mode"] for cid in connection["claim_ids"] if cid in details}
        if len(modes) == 1:
            check(detail["mode"] in modes, where + ": connection mode must preserve its supporting claim mode")
        elif modes:
            check(connection["kind"] in {"context", "hypothesis"} and detail["mode"] == "analysis",
                  where + ": mixed claim modes require a context/hypothesis analysis, not a performed-action edge")
        if connection["kind"] == "authority":
            check(detail["mode"] == "authority", where + ": authority edge cannot become an exercised action")
        if detail["mode"] in {"reported_action", "documented_action"}:
            check(connection["kind"] == "action", where + ": performed-action mode requires an action connection")

    coverage = packet["coverage"]
    check(coverage["source_id"] in sources, "coverage: unknown source")
    sections = unique(coverage["expected_sections"], "id", "coverage sections")
    rows = unique(coverage["rows"], "id", "coverage rows")
    if coverage["status"] == "not_applicable":
        check(not sections and not rows, "not_applicable coverage must not contain sections or rows")
    else:
        check(bool(sections) and bool(rows), "enumerated coverage requires expected sections and rows")
        counts = Counter(row["section_id"] for row in coverage["rows"])
        check(set(counts).issubset(sections), "coverage row references unknown section")
        for sid, section in sections.items():
            check(counts[sid] == section["expected_count"], "coverage section " + sid + ": row count differs from declared expected count")
    represented_claims = []
    for row in coverage["rows"]:
        where = "coverage row " + row["id"]
        refs(row["check_claim_ids"], claims, where)
        if row["disposition"] == "represented":
            check(row["claim_id"] in claims, where + ": represented recommendation needs a claim")
            detail = details.get(row["claim_id"])
            check(detail is not None and detail["mode"] == "proposal", where + ": recommendation must remain a proposal, not adoption")
            if row["claim_id"] in claims:
                represented_claims.append(row["claim_id"])
                proposal_evidence = [evidence[eid] for eid in claims[row["claim_id"]]["evidence_refs"]]
                check(any(e["source_id"] == coverage["source_id"] for e in proposal_evidence),
                      where + ": recommendation must reference the enumerated source")
        else:
            check(row["claim_id"] is None, where + ": deferred row has no asserted recommendation claim")
            check(not row["check_claim_ids"], where + ": deferred row must not imply completed mechanism checks")
    check(len(represented_claims) == len(set(represented_claims)),
          "coverage: each represented recommendation needs a distinct claim")

    quantities = unique(packet["quantities"], "id", "quantities")
    calculations = unique(packet["calculations"], "id", "calculations")
    check(not set(quantities).intersection(calculations), "quantity and calculation IDs must be distinct")
    for quantity in packet["quantities"]:
        where = "quantity " + quantity["id"]
        refs([quantity["claim_id"]], claims, where)
        refs(quantity["evidence_refs"], evidence, where)
        if quantity["claim_id"] in claims:
            check(set(quantity["evidence_refs"]).issubset(claims[quantity["claim_id"]]["evidence_refs"]),
                  where + ": quantity evidence must also support or qualify its claim")
        try:
            decimal(quantity["value"])
        except (ValueError, InvalidOperation) as exc:
            errors.append(where + ": " + str(exc))
    for calculation in packet["calculations"]:
        where = "calculation " + calculation["id"]
        refs(calculation["input_ids"], quantities, where)
        if calculation["reported_quantity_id"] is not None:
            refs([calculation["reported_quantity_id"]], quantities, where)
            check(calculation["reported_quantity_id"] not in calculation["input_ids"],
                  where + ": reported comparison must be separate from inputs")
        try:
            _calculate(calculation, quantities)
        except (ValueError, KeyError, InvalidOperation, OverflowError, ZeroDivisionError) as exc:
            errors.append(where + ": " + str(exc))

    review = packet["review"]
    if review["status"] == "unreviewed":
        check(all(review[key] is None for key in ("reviewer", "reviewed_on", "content_sha256")),
              "unreviewed envelope cannot imply a reviewer, date or completed content review")
    else:
        check(bool(review["reviewer"]) and review["reviewed_on"] is not None and review["content_sha256"] is not None,
              "assistant review requires reviewer, date and content digest")
        if review["reviewed_on"]:
            check(review["reviewed_on"] >= packet["created_on"], "review date precedes envelope creation")
        try:
            check(review["content_sha256"] == content_digest(packet), "review content SHA-256 is stale")
        except (ValueError, TypeError) as exc:
            errors.append("review digest: " + str(exc))
    return errors


def packet_paths(values, root=ROOT):
    base = safe_path(root, "power-map/14-article-lens/v0.2/packets")
    values = values or sorted(str(p.relative_to(root)) for p in base.glob("*.json"))
    paths = []
    for value in values:
        p = Path(value)
        if p.is_absolute():
            try:
                value = str(p.relative_to(root))
            except ValueError as exc:
                raise ValueError("packet path is outside repository") from exc
        paths.append(safe_path(root, value))
    if not paths:
        raise ValueError("no Lens 0.2 packets selected")
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate packet paths")
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate").add_argument("paths", nargs="*")
    sub.add_parser("review-digest").add_argument("path")
    sub.add_parser("quantities").add_argument("path")
    args = parser.parse_args(argv)
    try:
        paths = packet_paths(args.paths if args.command == "validate" else [args.path])
        packets = [read_json(p) for p in paths]
        problems = {str(p.relative_to(ROOT)): validate_packet(obj) for p, obj in zip(paths, packets)}
        if any(problems.values()):
            print(json.dumps({"ok": False, "errors": problems}, indent=2))
            return 1
        if len({p["packet_id"] for p in packets}) != len(packets):
            raise ValueError("duplicate packet ID")
        result = {"ok": True, "packets": len(packets), "mode": args.command}
        if args.command == "review-digest":
            result["content_sha256"] = content_digest(packets[0])
        elif args.command == "quantities":
            result["results"] = quantity_results(packets[0])
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
