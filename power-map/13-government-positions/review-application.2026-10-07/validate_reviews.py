#!/usr/bin/env python3
"""Validate the append-only P1-P8 decision overlay against frozen target rows.

The ledger applies only the enumerated claims. It is not a replacement catalogue,
an identity adjudication, or evidence that a human named P performed the review.
"""
import copy
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUOTE = "I think these all make sense. Let's approve P1-P9"
APPROVAL_HASH = "4a9198cc3b57766922a0b3b415df638cb812364f4876e6452a34f7519ea79309"
ADDITIONS_HASH = "1031c47213ae11fc28e18b9bc5d3912b8740940e8432e39bc76b72d60110f45a"
FROZEN = {
    "../population-batch-17.2026-10-07/shadow-overlay.json": "54701f033087ed2f10caa9a48f26c927bb28ee6cd848d5b58ceb09d9ebc18035",
    "../population-batch-17.2026-10-07/shadow-research.json": "fc45151ddcc80282cbea75bced94364a44ebbbf7fe2a5c92ac7544a03a193f3a",
    "../population-batch-17.2026-10-07/house-contexts.json": "16660a2e6d9012d0f1cbc51e26663aeca8c8a139b2a01ed90d19610fc4576538",
    "../identity-implementation.2026-10-07/retrieval-clarifications.json": "6c77d89eec7d26a6ea305c547b379ba6446964fe2e58b4e58c5d966f6cf0cb3b",
    "../identity-implementation.2026-10-07/temporal-claims.json": "5f37470e81c7c6cca17403c5d1d98c4e39a553555b2644482e1789b9560e6801",
}
SHADOW, RESEARCH, HOUSE, RETRIEVAL, TEMPORAL = FROZEN
COUNTS = {"P1": 42, "P2": 39, "P3": 4, "P4": 4, "P5": 150, "P6": 151, "P7": 9, "P8": 6}
RELEASE = dict(zip(["b17-st-012", "b17-st-064", "b17-st-076", "b17-st-077"], ["gpo-0630", "gpo-0631", "gpo-0632", "gpo-0633"]))
HOLD = {"b17-st-035", "b17-st-058", "b17-st-059", "b17-st-081"}
SCOPES = {
    "P1": "Accept exact published shadow-role description and bounded parliamentary classification only; not current establishment, statutory status, executive authority, permanent identity or an occupied position.",
    "P2-excluded_category": "Accept exclusion from the narrow shadow_minister template only; retain the observation and do not infer nonexistence.",
    "P2-duplicate_of": "Accept repetition disposition only; repeated title wording does not establish an additional position.",
    "P3": "Accept this exact table title as a provisional source-described parliamentary shadow role; wording variants remain unresolved observations, not approved aliases, permanent identities or currentness claims.",
    "P4": "Approve continued research hold only; do not approve the label for catalogue admission, classification, alias equivalence or permanent identity.",
    "P5": "Accept historical 2025 division label and AEC reporting group only; not geographical containment, boundary geometry, persistent identity or current electoral arrangement.",
    "P6-membership": "Accept analyst-generated historical House membership description and its chamber, geographic and election context links only; not source-exact title, occupied place, permanent office, capacity or currentness.",
    "P6-decomposition": "Accept historical non-additive descriptive decomposition of gpo-0005 only; components and aggregate must not be added, and capacity and combined seat count remain unassessed.",
    "P7": "Accept this append-only interpretation of a failed retrieval as an access attempt, with null substantive read date; not a successful source reading or a rewrite of the frozen observation.",
}
LIMITS = {
    "historical_files_rewritten": False,
    "canonical_import_authorized": False,
    "identity_cases_adjudicated": 0,
    "holder_data_included": False,
    "aliases_approved": False,
    "currentness_inferred": False,
    "position_validity_changed": False,
    "outreach_authorized": False,
    "mcp_deployment_authorized": False,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def pointer(document, value):
    require(value.startswith("/"), "Target pointer must be an absolute JSON pointer")
    node = document
    for part in value.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def targets(documents):
    """Independently select the closed, approved target universe from frozen data."""
    expected = {}
    def add(decision, file, location, scope, effect, **extra):
        target = pointer(documents[file], location)
        key = (decision, file, location)
        require(key not in expected, "Duplicate expected target")
        label = target.get("title", target.get("exact_division_label", target.get("description", target.get("id"))))
        expected[key] = dict(target_id=target["id"], target_label=label,
                             accepted_claim_scope=scope, effect=effect, **extra)
    for index, item in enumerate(documents[SHADOW]["positions"]):
        add("P1", SHADOW, f"/positions/{index}", SCOPES["P1"], "accept_bounded_description")
    for index, item in enumerate(documents[RESEARCH]["table_occurrences"]):
        if item["disposition"] in {"excluded_category", "duplicate_of"}:
            add("P2", RESEARCH, f"/table_occurrences/{index}", SCOPES["P2-" + item["disposition"]], "accept_existing_disposition", accepted_disposition=item["disposition"])
        elif item["id"] in RELEASE:
            add("P3", RESEARCH, f"/table_occurrences/{index}", SCOPES["P3"], "admit_exact_description", subdecision_id="P3" + "abcd"[list(RELEASE).index(item["id"])], new_position_id=RELEASE[item["id"]])
        elif item["id"] in HOLD:
            add("P4", RESEARCH, f"/table_occurrences/{index}", SCOPES["P4"], "retain_pending", accepted_disposition="hold_pending_research")
    for index, item in enumerate(documents[HOUSE]["contexts"]):
        add("P5", HOUSE, f"/contexts/{index}", SCOPES["P5"], "accept_bounded_context")
    for index, item in enumerate(documents[HOUSE]["membership_descriptions"]):
        add("P6", HOUSE, f"/membership_descriptions/{index}", SCOPES["P6-membership"], "accept_bounded_derivation")
    add("P6", HOUSE, "/decomposition_mapping", SCOPES["P6-decomposition"], "accept_non_additive_mapping")
    for index, item in enumerate(documents[RETRIEVAL]["clarifications"]):
        add("P7", RETRIEVAL, f"/clarifications/{index}", SCOPES["P7"], "accept_retrieval_interpretation")
    for index, item in enumerate(documents[TEMPORAL]["claims"]):
        add("P8", TEMPORAL, f"/claims/{index}", item["claim_scope"], "accept_existing_scoped_claim", propagation_authorized=False)
    require(Counter(key[0] for key in expected) == COUNTS, "Unexpected frozen target universe")
    return expected


def validate(ledger=None, approval=None, check_files=True):
    ledger = copy.deepcopy(ledger if ledger is not None else read(HERE / "review-ledger.json"))
    approval = copy.deepcopy(approval if approval is not None else read(HERE / "approval.json"))
    require(set(ledger) == {"schema_version", "recorded_on", "record_type", "recommendation_actor", "approval_actor", "approval_ref", "limitations", "rows", "counts", "p9_scope"}, "Unknown or missing ledger fields")
    require(ledger["schema_version"] == "0.1.0" and ledger["recorded_on"] == "2026-10-07", "Ledger version/date changed")
    require(ledger["record_type"] == "append_only_scoped_review_application", "Not an append-only overlay")
    require(ledger["recommendation_actor"] == {"kind": "assistant", "review_role": "P", "human_review_claimed": False}, "Do not attribute assistant recommendations to human P")
    require(ledger["approval_actor"] == {"kind": "user"}, "Approval actor must be user")
    require(ledger["limitations"] == LIMITS, "Approval scope broadened")
    require(ledger["p9_scope"] == "Purpose-specific continuity safeguard is implemented separately; this ledger does not approve any individual continuity case.", "P9 scope changed")
    require(approval.get("actor") == {"kind": "user"}, "Approval actor mismatch")
    require(approval.get("user_statement") == QUOTE and approval.get("approved_on") == "2026-10-07", "Approval quote/date mismatch")
    require(approval.get("decisions") == [{"id": f"P{i}", "decision": "approved"} for i in range(1, 10)], "All nine scoped decisions require explicit approval")
    require(approval.get("approved_p3_subdecisions") == ["P3a", "P3b", "P3c", "P3d"], "P3 subdecisions changed")
    require(approval.get("boundaries") == {"holders": False, "canonical_import": False, "identity_merges": False, "individual_identity_cases_approved": 0, "outreach": "prohibited", "mcp_deployment": False, "existing_snapshots_rewritten": False}, "Approval boundaries broadened")
    require(approval.get("recommendation_actor") == {"kind": "assistant", "role": "P", "human_reviewer_impersonated": False}, "Recommendation actor changed")
    aref = ledger["approval_ref"]
    require(set(aref) == {"file", "sha256", "pointer"} and aref["file"] == "approval.json" and aref["pointer"] == "/decisions", "Wrong approval reference")
    require(aref["sha256"] == APPROVAL_HASH, "Unapproved approval reference hash")
    if check_files:
        require(digest(HERE / "approval.json") == aref["sha256"], "Approval file hash mismatch")
        require(approval == read(HERE / "approval.json"), "Loaded approval differs from referenced file")
    documents = {}
    for filename, pinned_hash in FROZEN.items():
        require(digest(HERE / filename) == pinned_hash, f"Frozen target changed: {filename}")
        documents[filename] = read(HERE / filename)
    expected = targets(documents)
    seen = set()
    require(isinstance(ledger["rows"], list) and len(ledger["rows"]) == 405, "Expected all 405 scoped targets")
    for index, row in enumerate(ledger["rows"]):
        require(row.get("id") == f"pra-{index + 1:03}", "Stable review row ID/order changed")
        ref = row.get("target_ref", {})
        require(set(ref) == {"file", "sha256", "pointer"}, "Malformed target reference")
        require(ref["file"] in FROZEN and ref["sha256"] == FROZEN[ref["file"]], "Target reference not a pinned frozen input")
        key = (row.get("decision_id"), ref["file"], ref["pointer"])
        require(key in expected and key not in seen, "Unapproved, duplicate or incorrectly classified target")
        seen.add(key)
        wanted = expected[key]
        special_keys = {"application_ref"} if row["decision_id"] == "P3" else set()
        require(set(row) == {"id", "decision_id", "target_ref"} | set(wanted) | special_keys, "Unknown or missing review row fields")
        for name, value in wanted.items():
            require(row[name] == value, f"Review effect/claim mismatch for {row['id']}: {name}")
        if row["decision_id"] == "P3":
            applied = row["application_ref"]
            wanted_pointer = f"/positions/{list(RELEASE.values()).index(row['new_position_id'])}"
            require(set(applied) == {"file", "sha256", "pointer"} and applied["file"] == "../population-batch-18.2026-10-07/shadow-additions.json" and applied["pointer"] == wanted_pointer, "Wrong admitted-position reference")
            require(applied["sha256"] == ADDITIONS_HASH, "Unapproved additions reference hash")
            if check_files:
                path = HERE / applied["file"]
                require(digest(path) == applied["sha256"], "Admitted-position file hash mismatch")
                position = pointer(read(path), applied["pointer"])
                require(position["id"] == row["new_position_id"] and position["title"] == row["target_label"], "Applied description differs from approved exact label")
    require(seen == set(expected), "Missing approved target")
    require(ledger["counts"] == {"targets": 405, "by_decision": COUNTS, "source_files": 5, "held_labels": 4, "released_descriptions": 4}, "Review counts changed")
    return {"status": "passed", "valid": True, "target_count": 405, "by_decision": COUNTS, "frozen_inputs_verified": 5, "pending_labels": 4, "individual_identity_cases_adjudicated": 0}


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
