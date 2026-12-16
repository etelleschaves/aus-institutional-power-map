"""Lossless two-adapter successor; only offline presentation is shared."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from .accc_institutional_profile import load_basis as verify_frozen_basis
from .institutional_profile import ROOT, POWER_MAP_ROOT, encode, digest, require

APP = POWER_MAP_ROOT / "apps/institutional-profiles"
APPROVAL = POWER_MAP_ROOT / "06-phase3/shared-profile-approval.2026-10-03.json"
SCHEMA = POWER_MAP_ROOT / "06-phase3/contracts/institutional-profiles.v0.1.0.schema.json"
KEYS = ("apra", "accc")
NAVIGATION = {"power-map/Phase_3_index.md", "Australian_institutional_power_map_implementation_plan.md"}


def load(path):
    return json.loads(path.read_bytes())


def verify_file(item):
    path = (ROOT / item["path"]).resolve()
    require(path.is_relative_to(ROOT) and digest(path) == item["sha256"], "Preserved file drift: " + item["path"])


def load_basis():
    verify_frozen_basis()  # Preserved 95-file input basis, audit and APRA release chain.
    approval = load(APPROVAL)
    require(approval["status"] == "approved_local_shared_renderer" and approval["approval_origin"] == "explicit_user_authorization", "Missing shared-renderer authority")
    require(approval["scope"]["adapter_keys"] == list(KEYS), "Adapter scope changed")
    for item in approval["preserved_predecessors"]:
        verify_file(item)
        if item["path"].endswith("-lock.json"):
            packet = ROOT / item["path"]
            for entry in load(packet)["files"]:
                verify_file(entry)
            for entry in load(packet.parent / "release-verification.json")["working_file_fingerprints"]:
                if entry["path"] not in NAVIGATION:
                    verify_file(entry)
    fixtures = {}
    require([r["key"] for r in approval["source_models"]] == list(KEYS), "Fixture scope changed")
    for item in approval["source_models"]:
        verify_file(item)
        fixtures[item["key"]] = load(ROOT / item["path"])
    return fixtures, approval


def validator():
    schemas = [load(POWER_MAP_ROOT / f"06-phase3/contracts/{key}-institutional-profile.v0.1.0.schema.json") for key in KEYS]
    registry = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in schemas)
    # Every external schema is registered locally; no network retrieval is configured.
    return Draft202012Validator(load(SCHEMA), registry=registry, format_checker=FormatChecker())


def validate(model):
    validator().validate(model)
    # Exact fixture hashes catch semantic changes that field-level schemas cannot.
    for key in KEYS:
        profile = model["profiles"][key]
        require(sha256(encode(profile["payload"])).hexdigest() == profile["source_model"]["sha256"], "Semantic fixture drift: " + key)
    require(model["approval_sha256"] == digest(APPROVAL), "Approval drift")


def build_model(fixtures, approval):
    require(set(fixtures) == set(KEYS), "Only APRA and ACCC are authorized")
    adapters = load(APP / "adapters.json")
    model = {"schema_version": "0.1.0", "result_kind": "bounded_profile_collection", "canonical_record": False,
             "snapshot_date": "2026-10-01", "approval_sha256": digest(APPROVAL), "profiles": {}}
    for item in approval["source_models"]:
        key = item["key"]
        model["profiles"][key] = {"adapter": deepcopy(adapters[key]), "source_model": deepcopy(item), "payload": deepcopy(fixtures[key])}
    validate(model)
    return model


def records(value):
    if isinstance(value, dict):
        if set(value) == {"kind", "id", "review_status", "confidence", "note_path", "evidence"}:
            yield value
        else:
            for item in value.values():
                yield from records(item)
    elif isinstance(value, list):
        for item in value:
            yield from records(item)


def parity_report(model, fixtures):
    report = {"status": "pass", "profiles": {}}
    for key in KEYS:
        entry = model["profiles"][key]; p = entry["payload"]
        require(p == fixtures[key], "Structural/semantic diff is not empty: " + key)
        body = p[entry["adapter"]["body_context_key"]]
        record_list = list(records(p))
        report["profiles"][key] = {"structural_diff": [], "semantic_diff": [], "all_payload_fields_equal": True,
            "original_model_sha256": entry["source_model"]["sha256"], "reencoded_payload_sha256": sha256(encode(p)).hexdigest(),
            "historical_relationships": len(p["historical_reform"]["relationships"]), "historical_events": len(p["historical_reform"]["events"]),
            "notice_ids": [n["notice_id"] for n in p["procurement"]["notices"]], "procurement_relationships": p["procurement"]["relationship_count"],
            "appointment_row_ids": [r["row_id"] for r in body["rows"]], "roles": [r["role"] for r in body["rows"]],
            "excluded_held_row_ids": entry["adapter"]["excluded_held_row_ids"], "positions_2026": len(p["positions_2026"]["claims"]),
            "record_occurrences": len(record_list), "unique_record_ids": len({(r["kind"], r["id"]) for r in record_list}),
            "record_evidence_sha256": sha256(encode(record_list)).hexdigest(), "exclusions_unchanged": p["exclusions"] == fixtures[key]["exclusions"]}
    return report


def render(model):
    payload = encode(model).decode().replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = (APP / "template.html").read_text()
    for key, text in (("STYLE", (APP / "style.css").read_text()), ("DATA", payload), ("CORE", (APP / "core.js").read_text()), ("UI", (APP / "browser.js").read_text())):
        html = html.replace("{{" + key + "}}", text)
    return html.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    fixtures, approval = load_basis(); model = build_model(fixtures, approval)
    parity = parity_report(model, fixtures)
    artifacts = {"data/profiles.v0.1.0.json": encode(model), "index.html": render(model), "semantic-parity.json": encode(parity)}
    sources = [Path(__file__), APPROVAL, SCHEMA, *[APP / n for n in ("adapters.json", "template.html", "style.css", "core.js", "browser.js")]]
    counts = {key: {"notices": len(entry["payload"]["procurement"]["notices"]), "appointments": len(entry["payload"][entry["adapter"]["body_context_key"]]["rows"]),
                   "local_holds_excluded": len(entry["adapter"]["excluded_held_row_ids"])} for key, entry in model["profiles"].items()}
    report = {"version": "0.1.0", "counts": counts, "artifacts": [{"path": p, "sha256": sha256(data).hexdigest()} for p, data in artifacts.items()],
              "implementation": [{"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for p in sources],
              "canonical_database_connected": False, "canonical_writes": 0, "deployment_performed": False}
    artifacts["build-verification.json"] = encode(report)
    for relative, content in artifacts.items():
        path = APP / relative
        if args.check:
            require(path.read_bytes() == content, "Artifact drift: " + relative)
        else:
            path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(content)
    print(json.dumps({"status": "verified" if args.check else "built", "counts": counts, "semantic_parity": "pass"}))


if __name__ == "__main__":
    main()
