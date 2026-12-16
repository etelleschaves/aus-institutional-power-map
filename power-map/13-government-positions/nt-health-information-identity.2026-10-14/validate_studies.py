"""Read-only recording and preservation checks, not a legal-truth validator."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED = {"NTH1": "health", "NTI1": "information"}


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


def checked_ref(ref, errors):
    path = ROOT / ref["path"]
    if not path.is_file() or digest(path) != ref["sha256"]:
        errors.append(f"Reference hash mismatch: {ref['path']}")
        return None
    return path


def validate_study(doc, decision_id, framework):
    errors = []
    if doc.get("recorded_on") != "2026-10-14" or doc.get("reviewer") != "assistant_as_P":
        errors.append("Study reviewer/date mismatch")
    decision = doc.get("recommendation", {})
    if decision.get("decision_id") != decision_id:
        errors.append("Study decision ID mismatch")
    if decision.get("user_decision", "missing") is not None or decision.get("applied") is not False:
        errors.append("Decision is not pending/unapplied")
    for field in ("proposed_scope", "rationale", "evidence", "unresolved"):
        if not decision.get(field):
            errors.append(f"Missing decision content: {field}")
    for field in ("comparisons", "alternatives", "gaps", "boundaries"):
        if not doc.get(field):
            errors.append(f"Missing study content: {field}")
    choices = {a.get("choice", a.get("classification")) for a in doc.get("alternatives", [])}
    if None in choices or len(choices) < 2:
        errors.append("Contrasting identity alternatives required")
    refs = doc.get("sources", []) + [r for r in doc.get("source_references", []) if "id" in r]
    ids = [s.get("id") for s in refs]
    if None in ids or len(ids) != len(set(ids)):
        errors.append("Missing/duplicate source IDs")
    allowed = set(ids) | {s["id"] for s in framework["sources"]}
    for source in doc.get("sources", []):
        if not all(source.get(k) for k in ("id", "url", "title", "observed_on", "edition", "visual_status", "limits")):
            errors.append("Incomplete source metadata")
    errors.extend(validate_evidence_and_boundaries(doc, allowed))
    return errors


def validate_evidence_and_boundaries(doc, allowed):
    errors = []
    for item in walk(doc):
        if "source_id" in item and item["source_id"] not in allowed:
            errors.append("Unknown source reference")
        for evidence in item.get("evidence", []):
            if not evidence.get("source_id") or not evidence.get("locator"):
                errors.append("Incomplete evidence locator")
        for field in ("applied", "approved", "accepted", "user_approval_inferred", "catalogue_changed",
                      "canonical_identity_changed", "continuity_queue_changed", "database_writes", "outreach", "mcp_deployed"):
            if item.get(field) is True:
                errors.append("Unexpected approval/application")
        if item.get("holder_names") or item.get("holds_released") or item.get("canonical_entity_id"):
            errors.append("Forbidden holder/hold/identity mutation")
    bounds = doc.get("boundaries", {})
    for field in ("catalogue_changed", "canonical_identity_changed", "continuity_queue_changed",
                  "database_writes", "outreach", "mcp_deployed"):
        if bounds.get(field) is not False:
            errors.append("Boundary must explicitly remain false")
    if bounds.get("holds_released") != [] or bounds.get("holder_names") != []:
        errors.append("Empty hold/holder boundary required")
    return errors


def validate_index(index, docs):
    errors = []
    ids = [r.get("decision_id") for r in index.get("rows", [])]
    if len(ids) != len(set(ids)) or set(ids) != set(EXPECTED):
        errors.append("Index decision coverage mismatch")
    for row in index.get("rows", []):
        if row.get("user_decision", "missing") is not None or row.get("applied") is not False:
            errors.append("Index is not pending/unapplied")
        try:
            study = EXPECTED[row["decision_id"]]
            ref = row["study_ref"]
            if ref["path"] != str((HERE / study / "study.json").relative_to(ROOT)) or ref["pointer"] != "/recommendation":
                errors.append("Study binding mismatch")
            target = pointer(docs[study], ref["pointer"])
            if target["decision_id"] != row["decision_id"] or target["proposed_scope"] != row["proposed_scope"]:
                errors.append("Proposed scope mismatch")
        except (KeyError, IndexError, TypeError, ValueError):
            errors.append("Unresolved study binding")
    if index.get("transition_date") != "2026-06-01":
        errors.append("Transition date mismatch")
    if index.get("holds_released") != []:
        errors.append("Hold release not permitted")
    if set(index.get("retained_nt4_identity_questions", [])) != {"health_commissioner_cross_time_identity", "information_commissioner_cross_time_identity"}:
        errors.append("NT4 question coverage mismatch")
    return errors


def validate():
    errors, bindings = [], set()
    baseline = read(HERE / "preservation-baseline.json")
    index = read(HERE / "recommendations.json")
    framework = read(HERE / "legal-framework.json")
    docs = {study: read(HERE / study / "study.json") for study in EXPECTED.values()}
    for ref in baseline["prior_package_files"] + baseline["canonical_release_components"]:
        checked_ref(ref, errors)
    nav = index["preservation"]
    if nav["navigation_before"] != baseline["navigation_before"]:
        errors.append("Navigation before-state mismatch")
    if digest(ROOT / nav["navigation_before"]["path"]) != nav["navigation_after_sha256"]:
        errors.append("Navigation after-state mismatch")
    checked_ref(nav["baseline_ref"], errors)
    checked_ref(index["framework_ref"], errors)
    for row in index["rows"]:
        checked_ref(row["study_ref"], errors)
    for decision_id, study in EXPECTED.items():
        errors.extend(f"{study}: {e}" for e in validate_study(docs[study], decision_id, framework))
    errors.extend(f"framework: {e}" for e in validate_evidence_and_boundaries(framework, {s["id"] for s in framework["sources"]}))
    errors.extend(validate_index(index, docs))
    for doc in [framework, *docs.values()]:
        for ref in doc.get("source_references", []):
            path = checked_ref(ref, errors)
            if path is None:
                continue
            ptrs = list(ref.get("json_pointers", []))
            if ref.get("pointer") is not None:
                ptrs.append(ref["pointer"])
            for ptr in ptrs:
                try:
                    pointer(read(path), ptr)
                    bindings.add((ref["path"], ptr))
                except (KeyError, IndexError, TypeError, ValueError):
                    errors.append(f"Unresolved reference: {ref['path']}#{ptr}")
    accepted = read(ROOT / "power-map/13-government-positions/authority-identity-acceptance.2026-10-14/acceptance-ledger.json")
    if index["retained_global_holds"] != accepted["retained_global_holds"]:
        errors.append("Global holds changed")
    for md in HERE.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
            if "://" not in link and not link.startswith("#") and not (md.parent / link.split("#")[0]).exists():
                errors.append(f"Missing local link: {md.name} -> {link}")
    return {"status": "pass" if not errors else "fail", "errors": errors,
            "protected_prior_files_verified": len(baseline["prior_package_files"]),
            "canonical_components_verified": len(baseline["canonical_release_components"]),
            "unique_pointer_bindings_verified": len(bindings),
            "pending_unapplied_recommendations": len(index["rows"]),
            "retained_global_holds": len(index["retained_global_holds"]),
            "retained_nt4_identity_questions": len(index["retained_nt4_identity_questions"]),
            "navigation_update": "separately hash-bound", "catalogue_or_canonical_applications": 0,
            "scope": "Structure, references, pending status and preservation only; not legal truth, completeness or universal visual verification."}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))
