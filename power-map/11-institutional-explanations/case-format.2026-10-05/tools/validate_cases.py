"""Read-only structural and provenance validation for local decision cases."""

import argparse
import calendar
from datetime import date
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker


REPO = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parents[1]
SCHEMA = PACKET / "schema.json"


def _json(path):
    """Reject duplicate keys rather than silently selecting a different record."""
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key: " + key)
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError("non-JSON numeric constant: " + value)

    return json.loads(path.read_bytes(), object_pairs_hook=unique_pairs,
                      parse_constant=reject_constant)


def _repo_path(root, relative):
    """Repository-relative paths only; never follow symlink components."""
    part = PurePosixPath(relative)
    if (not relative or part.is_absolute() or ".." in part.parts
            or "\\" in relative or re.match(r"^[A-Za-z]:", relative)):
        raise ValueError("unsafe repository-relative path: " + relative)
    root = Path(root).resolve()
    target = root.joinpath(*part.parts)
    if any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError("symlink path: " + relative)
    if not target.resolve().is_relative_to(root):
        raise ValueError("path escapes repository: " + relative)
    return target


def _pointer(document, pointer):
    """Resolve RFC 6901 JSON pointers, rejecting invalid escapes and array indices."""
    if pointer == "":
        return document
    if not pointer.startswith("/"):
        raise ValueError("JSON pointer must be empty or begin with /")
    value = document
    for token in pointer[1:].split("/"):
        if re.search(r"~(?![01])", token):
            raise ValueError("invalid JSON pointer escape")
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", token):
                raise ValueError("invalid JSON pointer array index")
            value = value[int(token)]
        elif isinstance(value, dict):
            value = value[token]
        else:
            raise ValueError("JSON pointer descends into a scalar")
    return value


def _date_interval(item):
    """Keep partial dates as intervals; do not invent an exact date."""
    value, precision = item["value"], item["precision"]
    if precision == "unknown":
        if value is not None:
            raise ValueError("unknown date must have a null value")
        return None
    patterns = {"day": r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
                "month": r"[0-9]{4}-[0-9]{2}", "year": r"[0-9]{4}"}
    if not isinstance(value, str) or not re.fullmatch(patterns[precision], value):
        raise ValueError("date value does not match precision")
    if precision == "day":
        result = date.fromisoformat(value)
        return result, result
    if precision == "month":
        year, month = map(int, value.split("-"))
        return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])
    year = int(value)
    return date(year, 1, 1), date(year, 12, 31)


def _same_json(left, right):
    return json.dumps(left, sort_keys=True, ensure_ascii=False) == json.dumps(
        right, sort_keys=True, ensure_ascii=False)


def validate_case(case, root=REPO):
    """Return validation errors; read only pinned local inputs and archived assets.

    These generic checks cannot establish the truth of authored paraphrases or
    prove knowledge-time completeness. Adapter parity and research review retain
    responsibility for exact semantic preservation of the selected case inputs.
    """
    errors = []
    try:
        schema = _json(SCHEMA)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for error in sorted(validator.iter_errors(case), key=lambda e: str(list(e.path))):
            where = "/" + "/".join(map(str, error.path))
            errors.append("schema " + where + ": " + error.message)
    except (OSError, ValueError) as exc:
        return ["schema could not be loaded: " + str(exc)]
    if errors:
        return errors

    def check(condition, message):
        if not condition:
            errors.append(message)

    indexes = {}
    for collection in ("inputs", "canonical_references", "sources", "actors",
                       "mechanisms", "records", "questions", "comparisons", "gaps"):
        rows = case[collection]
        indexes[collection] = {row["id"]: row for row in rows}
        check(len(indexes[collection]) == len(rows), collection + ": duplicate IDs")
    check(set(indexes["questions"]) == {"Q" + str(n) for n in range(1, 7)},
          "questions must contain exactly Q1 through Q6")
    window = case["scope"]["decision_window"]
    check(window["start"] <= window["end"], "decision window starts after its end")
    cutoff = date.fromisoformat(window["end"])
    loaded, input_paths, non_json_inputs = {}, {}, set()
    for item in case["inputs"]:
        try:
            path = _repo_path(root, item["path"])
            raw = path.read_bytes()
            if sha256(raw).hexdigest() != item["sha256"]:
                raise ValueError("SHA-256 mismatch")
            input_paths[item["id"]] = path
            if path.suffix.lower() == ".json":
                loaded[item["id"]] = _json(path)
            else:
                non_json_inputs.add(item["id"])
        except (OSError, ValueError) as exc:
            errors.append("input " + item["id"] + ": " + str(exc))

    def origin_value(origin, where):
        key = origin["input_id"]
        if key not in indexes["inputs"]:
            errors.append(where + ": unknown input " + key)
            return None
        if key in non_json_inputs:
            errors.append(where + ": origin pointers require JSON input, not " + key)
            return None
        if key not in loaded:
            return None  # The input load failure is already recorded.
        try:
            return _pointer(loaded[key], origin["pointer"])
        except (ValueError, KeyError, IndexError) as exc:
            errors.append(where + ": invalid input pointer " + origin["pointer"] + " (" + str(exc) + ")")
            return None

    def refs(values, collection, where):
        for value in values:
            check(value in indexes[collection], where + ": unknown " + collection + " reference " + value)

    def dates(items, where, source_self=None):
        for item in items:
            refs([item["source_id"]], "sources", where + " date")
            if source_self is not None:
                check(item["source_id"] == source_self, where + ": source date must reference itself")
            try:
                _date_interval(item)
            except (ValueError, OverflowError) as exc:
                errors.append(where + ": invalid calendar date " + str(item["value"]) + " (" + str(exc) + ")")

    def anchors(items, where):
        for item in items:
            refs([item["source_id"]], "sources", where + " evidence")
            source = indexes["sources"].get(item["source_id"])
            if source and item["role"] in {"support", "counter"}:
                check(source["role"] == "primary_evidence",
                      where + ": context/discovery source cannot become substantive " + item["role"] + " evidence")

    for source in case["sources"]:
        where = "source " + source["id"]
        original = origin_value(source["origin"], where)
        if original is not None:
            check(_same_json(source["metadata"], original), where + ": metadata differs from exact input pointer")
        if "id" in source["metadata"]:
            check(source["id"] == source["metadata"]["id"], where + ": source ID differs from preserved metadata.id")
        dates(source["dates"], where, source["id"])
        publications = []
        for item in source["dates"]:
            if item["role"] == "publication_date":
                try:
                    interval = _date_interval(item)
                    if interval:
                        publications.append(interval)
                        raw_publication = source["metadata"].get("publication_date")
                        if raw_publication is None:
                            raw_publication = source["metadata"].get("published_at")
                        if isinstance(raw_publication, str) and re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T", raw_publication):
                            raw_publication = raw_publication[:10]
                        check(item["value"] == raw_publication,
                              where + ": publication_date must match preserved publication metadata, not a document/release date")
                except (ValueError, OverflowError):
                    pass  # Already reported above.
        availability = source["availability_at_decision_end"]
        if availability == "published_by_cutoff":
            check(bool(publications) and all(end <= cutoff for _, end in publications),
                  where + ": published_by_cutoff requires an actual publication date entirely on/before cutoff")
        elif availability == "published_after_cutoff":
            check(bool(publications) and all(start > cutoff for start, _ in publications),
                  where + ": published_after_cutoff requires an actual publication date after cutoff")
        if publications and all(start > cutoff for start, _ in publications):
            check(availability == "published_after_cutoff", where + ": later publication must remain after cutoff")
            check(source["temporal_use"] in {"retrospective", "metadata_only"},
                  where + ": later publication cannot be decision-period evidence")

        metadata = source["metadata"]
        declared_asset = metadata.get("path")
        if source["asset_path"] is None:
            check(not declared_asset, where + ": archived metadata path requires asset_path")
        else:
            try:
                asset = _repo_path(root, source["asset_path"])
                if not isinstance(declared_asset, str) or not declared_asset:
                    raise ValueError("asset_path requires an original metadata path")
                origin_path = input_paths.get(source["origin"]["input_id"])
                if origin_path is not None:
                    # Input paths can intentionally contain ../; resolve them
                    # relative to the original ledger, never the new case file.
                    expected = (origin_path.parent / declared_asset).resolve()
                    if not expected.is_relative_to(Path(root).resolve()) or expected != asset.resolve():
                        raise ValueError("asset_path does not resolve from original input location")
                expected_sha = metadata.get("sha256")
                if not isinstance(expected_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
                    raise ValueError("archived asset requires original sha256")
                if sha256(asset.read_bytes()).hexdigest() != expected_sha:
                    raise ValueError("archived asset SHA-256 mismatch")
            except (OSError, ValueError) as exc:
                errors.append(where + ": " + str(exc))

    for reference in case["canonical_references"]:
        original = origin_value(reference, "canonical reference " + reference["id"])
        check(isinstance(original, dict) and original.get("entity_id") == reference["id"],
              "canonical reference " + reference["id"] + ": pointer must identify the exact entity record")

    for actor in case["actors"]:
        where = "actor " + actor["id"]
        if actor["canonical_ref"] is not None:
            refs([actor["canonical_ref"]], "canonical_references", where)
        anchors(actor["evidence"], where)
    for mechanism in case["mechanisms"]:
        refs(mechanism["record_ids"], "records", "mechanism " + mechanism["id"])
        for key in mechanism["record_ids"]:
            record = indexes["records"].get(key)
            if record:
                check(mechanism["id"] in record["mechanism_ids"],
                      "mechanism " + mechanism["id"] + ": record " + key + " lacks reciprocal mechanism reference")
    for record in case["records"]:
        where = "record " + record["id"]
        origin_value(record["origin"], where)
        refs(record["actor_ids"], "actors", where)
        refs(record["mechanism_ids"], "mechanisms", where)
        refs(record["gap_ids"], "gaps", where)
        anchors(record["evidence"], where)
        dates(record["dates"], where)
        for item in record["dates"]:
            check(item["source_id"] in {anchor["source_id"] for anchor in record["evidence"]},
                  where + ": date source must appear among its evidence anchors")
        for key in record["mechanism_ids"]:
            mechanism = indexes["mechanisms"].get(key)
            if mechanism:
                check(record["id"] in mechanism["record_ids"],
                      where + ": mechanism " + key + " lacks reciprocal record reference")
        if record["kind"] == "reported_action":
            check(any(item["role"] == "action_date" for item in record["dates"]),
                  where + ": reported_action requires an action_date, with unknown/null allowed")
            check(any(anchor["role"] == "support" and indexes["sources"].get(anchor["source_id"], {}).get("role") == "primary_evidence"
                      for anchor in record["evidence"]),
                  where + ": reported_action requires supporting primary evidence")
        if record["kind"] == "announced_decision":
            check(not any(item["role"] == "action_date" for item in record["dates"]),
                  where + ": an announced_decision is not an observed action")
    for question in case["questions"]:
        where = "question " + question["id"]
        original = origin_value(question["origin"], where)
        check(isinstance(original, dict) and original.get("status") == question["original_status"],
              where + ": original_status differs from origin object's status")
        refs(question["record_ids"], "records", where)
        refs(question["source_ids"], "sources", where)
        refs(question["gap_ids"], "gaps", where)
        if not question["record_ids"] and not question["source_ids"]:
            check(question["status"] == "unassessed", where + ": no evidence requires unassessed status")
    for gap in case["gaps"]:
        origin_value(gap["origin"], "gap " + gap["id"])
        refs(gap["lead_source_ids"], "sources", "gap " + gap["id"])

    def kinds(record_ids, allowed, where):
        refs(record_ids, "records", where)
        for key in record_ids:
            record = indexes["records"].get(key)
            if record:
                check(record["kind"] in allowed, where + ": incompatible record kind " + record["kind"] + " for " + key)

    for comparison in case["comparisons"]:
        where = "comparison " + comparison["id"]
        kinds([comparison["comparison_record_id"]], {"analyst_comparison"}, where)
        kinds(comparison["request_record_ids"], {"request"}, where + " requests")
        kinds(comparison["recommendation_record_ids"], {"recommendation"}, where + " recommendations")
        kinds(comparison["outcome_record_ids"], {"enacted_rule", "announced_decision"}, where + " outcomes")
        check(bool(comparison["request_record_ids"] or comparison["recommendation_record_ids"]),
              where + ": needs a request or recommendation")
        check(bool(comparison["outcome_record_ids"]), where + ": needs an explicitly typed outcome")
        response = comparison["documented_response"]
        kinds(response["record_ids"], {"official_response"}, where + " documented response")
        refs(response["gap_ids"], "gaps", where + " documented response")
        if response["state"] == "not_established":
            check(not response["record_ids"] and bool(response["gap_ids"]),
                  where + ": unavailable official response must have no response records and an explicit gap")
        else:
            check(bool(response["record_ids"]), where + ": documented response requires official_response records")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path,
                        help="Case JSON files; defaults to this packet's cases/*.json")
    args = parser.parse_args()
    paths = args.paths or sorted((PACKET / "cases").glob("*.json"))
    if not paths:
        print("No case files found.", file=sys.stderr)
        return 1
    failed = 0
    for path in paths:
        try:
            case = _json(path)
            errors = validate_case(case)
        except (OSError, ValueError) as exc:
            errors = [str(exc)]
        if errors:
            failed += 1
            print(str(path) + ": FAILED")
            for error in errors:
                print("  " + error)
        else:
            print(str(path) + ": OK (" + str(len(case["questions"])) + " questions, "
                  + str(len(case["records"])) + " records, " + str(len(case["sources"])) + " sources)")
    print(str(len(paths)) + " case(s), " + str(failed) + " failed; no files written")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
