"""Read-only review joins and preservation checks; not a legal-truth validator."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = {"albury": ("AL", 4), "nsw-local-court": ("LC", 5),
           "nt-integrity": ("NT", 7), "nsw-assembly": ("PA", 4)}


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pointer(value, path):
    if path == "":
        return value
    if not path.startswith("/"):
        raise ValueError("Invalid JSON pointer")
    for part in path.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def validate_study(doc, prefix, count):
    errors = []
    if doc.get("reviewer") != "assistant_as_P" or doc.get("recorded_on") != "2026-10-14":
        errors.append("Incorrect reviewer/date")
    ids = [r.get("decision_id") for r in doc.get("rows", [])]
    if len(ids) != len(set(ids)) or set(ids) != {f"{prefix}{i}" for i in range(1, count + 1)}:
        errors.append("Decision coverage mismatch")
    refs = doc.get("sources", []) + doc.get("source_references", [])
    source_ids = [s.get("id") for s in refs]
    if None in source_ids or len(source_ids) != len(set(source_ids)):
        errors.append("Missing/duplicate source IDs")
    for s in doc.get("sources", []):
        if not all(s.get(k) for k in ("id", "url", "title", "observed_on", "edition", "visual_status", "limits")):
            errors.append("Incomplete source metadata")
    for row in doc.get("rows", []):
        if not all(row.get(k) for k in ("decision_id", "p_recommendation", "proposed_scope", "rationale", "evidence", "unresolved")):
            errors.append("Incomplete review row")
        if row.get("user_decision", "missing") is not None or row.get("applied") is not False:
            errors.append("Decision is not pending/unapplied")
    for item in walk(doc):
        if "source_id" in item and item["source_id"] not in source_ids:
            errors.append("Unknown source reference")
        for evidence in item.get("evidence", []):
            if not evidence.get("source_id") or not evidence.get("locator"):
                errors.append("Incomplete evidence locator")
        if any(item.get(k) is True for k in ("applied", "approved", "accepted", "user_approval_inferred")):
            errors.append("Unexpected approval/application")
        if item.get("holder_names") or item.get("holds_released") or item.get("canonical_entity_id"):
            errors.append("Forbidden holder/hold/identity mutation")
    return errors


def validate_index(index, docs):
    errors = []
    actual = [r.get("decision_id") for r in index.get("rows", [])]
    expected = {r["decision_id"] for d in docs.values() for r in d["rows"]}
    if len(actual) != len(set(actual)) or set(actual) != expected:
        errors.append("Index coverage mismatch")
    for row in index.get("rows", []):
        if row.get("user_decision", "missing") is not None or row.get("applied") is not False:
            errors.append("Index is not pending/unapplied")
        try:
            target = pointer(docs[row["path"].split("/")[0]], row["pointer"])
            if target["decision_id"] != row["decision_id"]:
                errors.append("Review index target mismatch")
            original = pointer(read(HERE / row["original_path"]), row["original_pointer"])
            if original["decision_id"] != row["decision_id"]:
                errors.append("Original index target mismatch")
        except (KeyError, IndexError, ValueError, TypeError, OSError):
            errors.append("Unresolved index target")
    if set(index.get("revision_decision_ids", [])) != {"AL2", "NT4", "PA3", "PA4"}:
        errors.append("Revision set mismatch")
    return errors


def validate():
    errors, bindings, docs = [], set(), {}
    baseline = read(HERE / "preservation-baseline.json")
    protected = baseline["prior_package_files"] + baseline["canonical_release_components"] + [baseline["navigation_before"]]
    for row in protected:
        path = ROOT / row["path"]
        if not path.is_file() or digest(path) != row["sha256"]:
            errors.append(f"Protected file mismatch: {row['path']}")
    for study, (prefix, count) in STUDIES.items():
        doc = docs[study] = read(HERE / study / "review.json")
        errors.extend(f"{study}: {e}" for e in validate_study(doc, prefix, count))
        for ref in doc["source_references"]:
            path = ROOT / ref["path"]
            if not path.is_file() or digest(path) != ref["sha256"]:
                errors.append(f"{study}: reference hash mismatch {ref['path']}")
                continue
            ptrs = list(ref.get("json_pointers", []))
            if ref.get("pointer") is not None:
                ptrs.append(ref["pointer"])
            for key in ("recommendation_pointers", "source_pointers", "decision_pointers"):
                ptrs.extend(ref.get(key, {}).values())
            if ref.get("associated_finding_pointer"):
                ptrs.append(ref["associated_finding_pointer"])
            for ptr in ptrs:
                if not ptr and path.suffix != ".json":
                    continue
                try:
                    target = pointer(read(path), ptr)
                    if ptr == ref.get("pointer") and ref.get("record_id") and target.get("id") != ref["record_id"]:
                        errors.append(f"{study}: reference ID mismatch {ptr}")
                    bindings.add((ref["path"], ptr))
                except (KeyError, IndexError, ValueError, TypeError):
                    errors.append(f"{study}: unresolved reference {ptr}")
    index = read(HERE / "review-index.json")
    errors.extend(validate_index(index, docs))
    for md in HERE.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
            if "://" not in link and not link.startswith("#") and not (md.parent / link.split("#")[0]).exists():
                errors.append(f"Missing local link: {md.name} -> {link}")
    return {"status": "pass" if not errors else "fail", "errors": errors,
            "prior_files_verified": len(baseline["prior_package_files"]),
            "canonical_components_verified": len(baseline["canonical_release_components"]),
            "navigation_unchanged": not any("13-government-positions/README.md" in e for e in errors),
            "unique_pointer_bindings_verified": len(bindings), "studies": len(docs),
            "pending_unapplied_rows": sum(len(d["rows"]) for d in docs.values()),
            "new_source_observations": sum(len(d["sources"]) for d in docs.values()),
            "revised_rows": index["revision_decision_ids"],
            "scope": "Structure, joins and protected-file preservation only; not legal truth, completeness or universal PDF visual verification."}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))
