"""Read-only integrity checks for bounded research; not a legal-truth validator."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED = {
    "LCF1": ("nsw-local-court", 0),
    "ALF1": ("albury", 0),
    "ALF2": ("albury", 1),
    "LGL1": ("local-government-law", 0),
}
HOLD_IDS = ["C3", "R10", "R11", "gpo-0648", "gpo-0650", "gpo-0651",
            "gpo-0652", "JI1", "JI2", "JI3", "JI4"]
BOUNDARY_GROUPS = {
    "catalogue": ("catalogue_modified", "catalogue_changes", "catalogue_changed"),
    "canonical": ("canonical_modified", "canonical_changes", "canonical_identity_changed"),
    "queue": ("continuity_queue_modified", "continuity_queue_changes", "continuity_queue_changed"),
    "database": ("database_modified", "database_changes", "database_writes"),
    "outreach": ("outreach_performed", "outreach_or_email", "outreach", "emails_or_outreach"),
    "holders": ("holder_names_retained", "holders_collected", "holder_names", "holders"),
    "archive": ("source_bytes_archived", "project_source_archives_created", "source_archived"),
    "holds": ("holds_released", "global_holds_released"),
    "deployment": ("mcp_deployed",),
}
FORBIDDEN_TRUE = set(sum((list(v) for v in BOUNDARY_GROUPS.values()), [])) | {
    "applied", "approved", "accepted", "user_approval_inferred", "canonical_applied",
    "catalogue_applied", "continuity_queue_applied", "emails_sent", "access_bypass",
    "existing_accepted_hold_released", "accepted_LC2_hold_released",
}


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pointer(value, path):
    if path == "":
        return value
    if not isinstance(path, str) or not path.startswith("/") or re.search(r"~(?![01])", path):
        raise ValueError("Invalid JSON pointer")
    for token in path.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", token):
                raise ValueError("Invalid array pointer")
            value = value[int(token)]
        else:
            value = value[token]
    return value


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def checked_ref(ref, errors, root=ROOT):
    try:
        relative = Path(ref["path"])
        path = (root / relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(root.resolve()):
            raise ValueError("Reference escapes workspace")
        if not re.fullmatch(r"[a-f0-9]{64}", ref["sha256"]):
            raise ValueError("Invalid SHA-256")
        if not path.is_file() or digest(path) != ref["sha256"]:
            errors.append(f"Reference hash mismatch: {ref['path']}")
            return None
        return path
    except (KeyError, TypeError, ValueError):
        errors.append("Malformed reference")
        return None


def validate_boundaries(doc):
    errors = []
    bounds = doc.get("boundaries", {})
    for label, aliases in BOUNDARY_GROUPS.items():
        present = [bounds[k] for k in aliases if k in bounds]
        if not present or any(v is not False and v != [] for v in present):
            errors.append(f"Explicit unchanged boundary required: {label}")
    for key, value in bounds.items():
        if value is True:
            errors.append(f"Unexpected boundary mutation: {key}")
    for item in walk(doc):
        for key in FORBIDDEN_TRUE:
            if item.get(key) is True:
                errors.append(f"Unexpected approval/application: {key}")
        if item.get("holds_released") or item.get("holder_names") or item.get("canonical_entity_id"):
            errors.append("Forbidden hold/holder/identity mutation")
    return errors


def validate_document(doc, name):
    errors = []
    if doc.get("recorded_on", doc.get("date")) != "2026-10-14" or doc.get("reviewer") != "assistant_as_P":
        errors.append("Study date/reviewer mismatch")
    if not doc.get("document_type") or "pending" not in doc.get("status", ""):
        errors.append("Study pending status required")
    for field in ("source_references", "sources", "findings", "recommendations", "gaps", "boundaries"):
        if not doc.get(field):
            errors.append(f"Missing study content: {field}")
    sources = doc.get("sources", []) + doc.get("source_references", [])
    ids = [s.get("id") for s in sources]
    if None in ids or len(ids) != len(set(ids)):
        errors.append("Missing/duplicate source ID")
    allowed = set(ids)
    for source in doc.get("sources", []):
        for key in ("id", "url", "title", "observed_on", "edition", "access_status",
                    "visual_status", "limits", "inspected_locators"):
            if not source.get(key):
                errors.append(f"Incomplete source metadata: {key}")
    for item in walk(doc):
        if "source_id" in item and item["source_id"] not in allowed:
            errors.append("Unknown evidence source")
        if isinstance(item.get("source_ref"), str) and item["source_ref"] not in allowed:
            errors.append("Unknown source reference")
        for ev in item.get("evidence", []):
            if not ev.get("source_id") or not ev.get("locator"):
                errors.append("Incomplete evidence locator")
    for finding in doc.get("findings", []):
        if not finding.get("id") or not finding.get("claim") or not finding.get("evidence"):
            errors.append("Incomplete finding")
    decisions = doc.get("recommendations", [])
    expected = {key for key, (study, _) in EXPECTED.items() if study == name}
    if {r.get("decision_id") for r in decisions} != expected or len(decisions) != len(expected):
        errors.append("Study decision coverage mismatch")
    for decision in decisions:
        if decision.get("user_decision", "missing") is not None or decision.get("applied") is not False:
            errors.append("Decision is not pending/unapplied")
        for key in ("proposed_scope", "rationale", "evidence", "unresolved", "reconsideration_trigger"):
            if not decision.get(key):
                errors.append(f"Missing decision content: {key}")
    errors.extend(validate_boundaries(doc))
    return errors


def validate_index(index, docs):
    errors = []
    rows = index.get("rows", [])
    if {r.get("decision_id") for r in rows} != set(EXPECTED) or len(rows) != len(EXPECTED):
        errors.append("Index decision coverage mismatch")
    for row in rows:
        if row.get("user_decision", "missing") is not None or row.get("applied") is not False:
            errors.append("Index is not pending/unapplied")
        try:
            name, ordinal = EXPECTED[row["decision_id"]]
            ref = row["study_ref"]
            expected_path = str((HERE / name / "findings.json").relative_to(ROOT))
            if ref["path"] != expected_path or ref["pointer"] != f"/recommendations/{ordinal}":
                errors.append("Study binding mismatch")
            target = pointer(docs[name], ref["pointer"])
            if target["decision_id"] != row["decision_id"] or target["proposed_scope"] != row["proposed_scope"]:
                errors.append("Proposed scope mismatch")
        except (KeyError, IndexError, TypeError, ValueError):
            errors.append("Unresolved study binding")
    if index.get("retained_global_holds") != HOLD_IDS:
        errors.append("Global holds changed")
    errors.extend(validate_boundaries(index))
    return errors


def validate_source_refs(doc, errors, bindings):
    refs = {r["id"]: r for r in doc.get("source_references", [])}
    for ref in refs.values():
        path = checked_ref(ref, errors)
        if path is None:
            continue
        ptrs = list(ref.get("json_pointers", [])) + list(ref.get("locators", []))
        if ref.get("pointer") is not None:
            ptrs.append(ref["pointer"])
        for ptr in ptrs:
            try:
                target = pointer(read(path), ptr)
                bindings.add((ref["path"], ptr))
                if ptr == ref.get("pointer") and ref.get("record_id"):
                    if not isinstance(target, dict) or ref["record_id"] not in (target.get("id"), target.get("decision_id")):
                        errors.append("Reference record ID mismatch")
            except (KeyError, IndexError, TypeError, ValueError):
                errors.append(f"Unresolved reference pointer: {ref['path']}#{ptr}")
    for item in walk(doc):
        if isinstance(item.get("source_ref"), str) and item.get("source_pointers"):
            ref = refs.get(item["source_ref"])
            if ref is None:
                errors.append("Unknown pointer source reference")
                continue
            path = checked_ref(ref, errors)
            if path is not None:
                for ptr in item["source_pointers"]:
                    try:
                        pointer(read(path), ptr)
                        bindings.add((ref["path"], ptr))
                    except (KeyError, IndexError, TypeError, ValueError):
                        errors.append("Unresolved carried gap pointer")


def validate():
    errors, bindings = [], set()
    try:
        baseline = read(HERE / "preservation-baseline.json")
        index = read(HERE / "recommendations.json")
        docs = {name: read(HERE / name / "findings.json") for name, _ in EXPECTED.values()}
        prior = baseline["prior_package_files"]
        canonical = baseline["canonical_release_components"]
        if len(prior) != 590 or len({r["path"] for r in prior}) != 590:
            errors.append("Protected prior-file coverage mismatch")
        if len(canonical) != 14 or len({r["path"] for r in canonical}) != 14:
            errors.append("Canonical component coverage mismatch")
        for ref in prior + canonical:
            checked_ref(ref, errors)
        nav = index["preservation"]
        if nav["navigation_before"] != baseline["navigation_before"]:
            errors.append("Navigation before-state mismatch")
        if digest(ROOT / nav["navigation_before"]["path"]) != nav["navigation_after_sha256"]:
            errors.append("Navigation after-state mismatch")
        checked_ref(nav["baseline_ref"], errors)
        if nav["baseline_ref"]["path"] != str((HERE / "preservation-baseline.json").relative_to(ROOT)):
            errors.append("Baseline binding mismatch")
        for row in index["rows"]:
            checked_ref(row["study_ref"], errors)
        for name, doc in docs.items():
            errors.extend(f"{name}: {e}" for e in validate_document(doc, name))
            validate_source_refs(doc, errors, bindings)
        errors.extend(validate_index(index, docs))
        for md in HERE.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if "://" not in link and not link.startswith("#") and not (md.parent / link.split("#")[0]).exists():
                    errors.append(f"Missing local link: {md.name} -> {link}")
        return {
            "status": "pass" if not errors else "fail", "errors": errors,
            "protected_prior_files_verified": len(prior),
            "canonical_components_verified": len(canonical),
            "unique_pointer_bindings_verified": len(bindings),
            "pending_unapplied_recommendations": len(index["rows"]),
            "retained_global_holds": len(index["retained_global_holds"]),
            "navigation_update": "separately hash-bound",
            "catalogue_or_canonical_applications": 0,
            "scope": "Structure, reference hashes/pointers, pending status and preservation only; not legal truth, complete coverage, current-law certification or universal visual verification.",
        }
    except (OSError, KeyError, TypeError, ValueError) as exc:
        return {"status": "fail", "errors": errors + [f"Incomplete or malformed package: {exc}"]}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))

