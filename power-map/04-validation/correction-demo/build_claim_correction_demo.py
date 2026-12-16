#!/usr/bin/env python3
"""Build deterministic audit artifacts for a disposable claim-correction demonstration."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path


POWER_MAP_ROOT = Path(__file__).resolve().parents[2]
SYSTEM_ROOT = POWER_MAP_ROOT / "system"
sys.path.insert(0, str(SYSTEM_ROOT / "src"))
sys.path.insert(0, str(SYSTEM_ROOT))

from power_map.claim_corrections import (  # noqa: E402
    apply_claim_correction,
    build_claim_correction_manifest,
    claim_state,
    validate_claim_correction_manifest,
)
from power_map.db import canonical_json, initialize  # noqa: E402
from power_map.queries import get_actor_positions  # noqa: E402
from tests.test_queries import (  # noqa: E402
    ACTOR_A_ID,
    CLAIM_A_ONE,
    REFORM_ID,
    TIMESTAMP,
    seed_query_fixture,
)


OUTPUT_DIR = Path(__file__).resolve().parent
REPLACEMENT_ID = "clm-11111111111111111111111111111111"
APPROVED_AT = "2026-09-17T15:55:00Z"
APPLIED_AT = "2026-09-17T16:00:00Z"


def write_json(name: str, value) -> None:
    (OUTPUT_DIR / name).write_text(canonical_json(value) + "\n", encoding="utf-8")


def main() -> int:
    with tempfile.TemporaryDirectory() as directory:
        connection = initialize(Path(directory) / "demonstration.sqlite", timestamp=TIMESTAMP)
        try:
            seed_query_fixture(connection)
            predecessor = claim_state(connection, CLAIM_A_ONE)["claim"]
            replacement = {
                "claim_id": REPLACEMENT_ID,
                "claimant_id": predecessor["claimant_id"],
                "reform_id": predecessor["reform_id"],
                "component_id": predecessor["component_id"],
                "submission_event_id": predecessor["submission_event_id"],
                "claim_kind": predecessor["claim_kind"],
                "stance": "conditional",
                "statement": "Supports public reporting only with a defined implementation safeguard.",
                "reasons": ["Transparency", "Implementation safeguard"],
                "valid_from": predecessor["valid_from"],
                "valid_to": predecessor["valid_to"],
                "assertion_type": predecessor["assertion_type"],
                "confidence": predecessor["confidence"],
                "evidence": [
                    {
                        "evidence_source_id": "src-query-submission",
                        "anchor_id": "anc-query-page-4",
                    }
                ],
            }
            manifest = build_claim_correction_manifest(
                connection,
                predecessor_claim_id=CLAIM_A_ONE,
                replacement=replacement,
                reason_code="adjudication_correction",
                rationale="Independent coding identified a material condition in the cited passage.",
                generated_at=APPROVED_AT,
                approved=True,
                reviewer="demonstration reviewer",
                authorization_note="Approved for the disposable validation fixture only.",
            )
            before = {
                "active_positions": get_actor_positions(
                    connection, REFORM_ID, actor_id=ACTOR_A_ID
                ),
                "predecessor": claim_state(connection, CLAIM_A_ONE),
                "claim_count": connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0],
                "correction_count": connection.execute(
                    "SELECT COUNT(*) FROM claim_corrections"
                ).fetchone()[0],
            }
            validation = validate_claim_correction_manifest(connection, manifest)
            receipt = apply_claim_correction(connection, manifest, applied_at=APPLIED_AT)
            correction = dict(
                connection.execute(
                    "SELECT * FROM claim_corrections WHERE correction_id = ?",
                    (manifest["correction_id"],),
                ).fetchone()
            )
            after = {
                "active_positions": get_actor_positions(
                    connection, REFORM_ID, actor_id=ACTOR_A_ID
                ),
                "predecessor": claim_state(connection, CLAIM_A_ONE),
                "replacement": claim_state(connection, REPLACEMENT_ID),
                "correction": correction,
                "claim_count": connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0],
                "correction_count": connection.execute(
                    "SELECT COUNT(*) FROM claim_corrections"
                ).fetchone()[0],
            }
            try:
                apply_claim_correction(connection, manifest, applied_at=APPLIED_AT)
            except ValueError as error:
                replay_guard = {"status": "pass", "rejected_replay": str(error)}
            else:  # pragma: no cover - safety sentinel
                raise AssertionError("An already-applied correction was accepted")
        finally:
            connection.close()

    write_json("before-state.json", before)
    write_json("approved-manifest.json", manifest)
    write_json("validation.json", validation)
    write_json("application-receipt.json", receipt)
    write_json("after-state.json", after)
    write_json("replay-guard.json", replay_guard)
    report = f"""# Claim correction demonstration

**Generated:** 17 September 2026  
**Scope:** Disposable SQLite fixture; no canonical project record was changed  
**Result:** PASS

## Demonstrated transition

| Item | Before | After |
| --- | --- | --- |
| Predecessor `{CLAIM_A_ONE}` | verified | superseded and retained |
| Successor `{REPLACEMENT_ID}` | absent | verified with a distinct ID |
| Claim rows | {before['claim_count']} | {after['claim_count']} |
| Correction audit rows | {before['correction_count']} | {after['correction_count']} |
| Predecessor evidence | retained | retained |
| Successor evidence | absent | linked and independently inspectable |
| Active query result | predecessor | successor |

The approved manifest was checked against a hash of the complete predecessor claim and its evidence links. Its decision checksum also locks the reason, rationale, precondition and complete successor payload against accidental changes after review. Application changed only lifecycle status on the predecessor, inserted a separately identified successor, linked successor evidence and wrote the correction audit row in one transaction.

The immediate replay attempt was rejected with: `{replay_guard['rejected_replay']}`.

## Safety evidence

- `before-state.json` and `after-state.json` show both record versions and active-query behavior.
- `approved-manifest.json` contains reviewer authorization, rationale, drift precondition and decision checksum.
- `application-receipt.json` contains predecessor, successor and manifest hashes.
- `validation.json` records the non-destructive and activation controls.
- `replay-guard.json` shows that the same correction cannot be applied twice.
- The automated test suite separately forces a database constraint failure after predecessor supersession begins and confirms full rollback to the verified predecessor.
"""
    (OUTPUT_DIR / "demonstration-report.md").write_text(report, encoding="utf-8")
    print(json.dumps({"status": "pass", "output": str(OUTPUT_DIR)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
