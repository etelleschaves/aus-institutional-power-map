"""Read-only checks for the bounded research packet, not a legal-truth validator."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = ("albury", "nsw-local-court", "nt-integrity", "nsw-assembly")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def pointer(value, path):
    if path == "":
        return value
    if not path.startswith("/"):
        raise ValueError("Not a JSON pointer")
    for part in path.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def validate_study(d):
    errors = []
    required = ("document_type", "recorded_on", "status", "scope", "sources", "findings",
                "position_candidates", "identity_cases", "coverage", "recommendations", "gaps", "boundaries")
    for key in required:
        if key not in d:
            errors.append(f"Missing {key}")
    if errors:
        return errors
    if d["recorded_on"] != "2026-10-14":
        errors.append("Wrong observation packet date")
    source_ids = [s.get("id") for s in d["sources"]]
    if None in source_ids or len(source_ids) != len(set(source_ids)):
        errors.append("Missing/duplicate source ID")
    for source in d["sources"]:
        if not all(source.get(k) for k in ("title", "observed_on", "edition", "limits", "visual_status")):
            errors.append(f"Incomplete source metadata: {source.get('id')}")
        if not (source.get("url") or source.get("path")):
            errors.append("Source has no location")
    for section in ("findings", "position_candidates", "identity_cases", "recommendations", "gaps"):
        ids = [r.get("id", r.get("candidate_id", r.get("case_id", r.get("decision_id")))) for r in d[section]]
        if None in ids or len(ids) != len(set(ids)):
            errors.append(f"Missing/duplicate IDs in {section}")
    for item in walk(d):
        if "source_id" in item and item["source_id"] not in source_ids:
            errors.append(f"Unknown source {item['source_id']}")
        if "evidence" in item:
            if not item["evidence"]:
                errors.append("Empty evidence list")
            for e in item["evidence"]:
                if not e.get("source_id") or not e.get("locator"):
                    errors.append("Evidence lacks source or locator")
        for key in ("source_ids", "source_refs"):
            for sid in item.get(key, []):
                if sid not in source_ids:
                    errors.append(f"Unknown source reference {sid}")
        for key in ("canonical_entity_id", "new_gpo_id", "holder", "approval_actor"):
            if key in item and item[key] is not None:
                errors.append(f"Forbidden non-null {key}")
        for key in ("holder_names", "holder_data", "holds_released", "approval_holds_released", "new_gpo_ids_allocated"):
            if item.get(key):
                errors.append(f"Forbidden populated {key}")
        if item.get("applied") is True or item.get("accepted") is True or item.get("approved") is True:
            errors.append("Research decision incorrectly accepted/applied")
    for f in d["findings"]:
        if not all(f.get(k) for k in ("statement", "claim_kind", "evidence", "limits")):
            errors.append(f"Incomplete finding {f.get('id')}")
    for r in d["recommendations"]:
        if not all(r.get(k) for k in ("decision_id", "outcome", "rationale", "evidence")):
            errors.append("Incomplete recommendation")
        if r.get("applied") is not False or r.get("approval_actor", "missing") is not None:
            errors.append("Recommendation must be pending and unapplied")
    for g in d["gaps"]:
        if not all(g.get(k) for k in ("question", "next_evidence", "reopening_trigger")):
            errors.append("Gap lacks an actionable evidence trigger")
    for key, value in d["boundaries"].items():
        if key.endswith(("_changed", "_retained", "_added", "_created", "_applied")) and value not in (False, 0):
            errors.append(f"Boundary crossed: {key}")
    cov = d["coverage"]
    if "denominator" in cov and cov["denominator"] != len(cov.get("occurrences", [])):
        errors.append("Coverage denominator mismatch")
    for key in ("candidates", "candidate_dispositions"):
        if key in cov:
            actual = {r.get("id", r.get("candidate_id")) for r in d["position_candidates"]}
            covered = [r.get("id", r.get("candidate_id")) for r in cov[key]]
            if len(covered) != len(set(covered)) or set(covered) != actual:
                errors.append("Coverage candidate reconciliation mismatch")
    return errors


def validate():
    errors = []
    baseline = read(HERE / "preservation-baseline.json")
    scope = read(HERE / "scope.json")
    protected = baseline["prior_package_files"] + baseline["canonical_release_components"]
    for row in protected:
        if not (ROOT / row["path"]).is_file() or digest(ROOT / row["path"]) != row["sha256"]:
            errors.append(f"Protected hash mismatch: {row['path']}")
    nav = scope.get("navigation_update", baseline["navigation_before"])
    if digest(ROOT / nav["path"]) != nav.get("after_sha256", nav.get("sha256")):
        errors.append("Navigation hash mismatch")
    bindings = set()
    docs = {}
    for study in STUDIES:
        d = docs[study] = read(HERE / study / "findings.json")
        errors.extend(f"{study}: {e}" for e in validate_study(d))
        for row in walk(d):
            if not ("path" in row and "sha256" in row):
                continue
            p = ROOT / row["path"]
            if not p.is_file() or digest(p) != row["sha256"]:
                errors.append(f"{study}: reference hash mismatch {row['path']}")
                continue
            pairs = [(row.get("pointer", row.get("json_pointer")), row.get("record_id", row.get("expected_id"))),
                     (row.get("position_pointer"), row.get("position_id")),
                     (row.get("body_pointer"), row.get("body_id"))]
            for ptr, ident in pairs:
                if not ptr:
                    continue
                try:
                    target = pointer(read(p), ptr)
                    if ident and target.get("id") != ident:
                        errors.append(f"{study}: reference ID mismatch {ptr}")
                    bindings.add((row["path"], ptr))
                except (KeyError, IndexError, ValueError, TypeError):
                    errors.append(f"{study}: unresolved pointer {ptr}")
    index = read(HERE / "recommendations.json")
    expected = {r["decision_id"] for d in docs.values() for r in d["recommendations"]}
    actual = [r["decision_id"] for r in index["recommendations"]]
    if len(actual) != len(set(actual)) or set(actual) != expected:
        errors.append("Recommendation index mismatch")
    for r in index["recommendations"]:
        target = pointer(read(HERE / r["path"]), r["pointer"])
        if target["decision_id"] != r["decision_id"] or r["applied"] is not False or r["approval_actor"] is not None:
            errors.append("Recommendation index target/status mismatch")
    for md in HERE.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
            if "://" in link or link.startswith("#"):
                continue
            if not (md.parent / link.split("#")[0]).exists():
                errors.append(f"Missing local link: {md.name} -> {link}")
    return {"status": "pass" if not errors else "fail", "errors": errors,
            "prior_package_files_verified": len(baseline["prior_package_files"]),
            "canonical_components_verified": len(baseline["canonical_release_components"]),
            "unique_pointer_bindings_verified": len(bindings),
            "studies": len(docs), "findings": sum(len(d["findings"]) for d in docs.values()),
            "pending_unapplied_recommendations": len(actual),
            "scope": "Structure, joins, pending status, local links and preservation; not source truth, complete powers or visual PDF verification."}


if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))
