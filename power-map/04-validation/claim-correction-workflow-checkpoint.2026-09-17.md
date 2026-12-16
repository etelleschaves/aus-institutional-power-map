# Claim correction workflow checkpoint

**Checkpoint date:** 17 September 2026  
**Status:** Implemented, migrated and verified  
**Canonical claims changed:** 0  
**MCP deployment:** Paused

## Outcome

The system can now correct a verified canonical claim without overwriting or deleting its prior state. The workflow creates a new successor claim, preserves the predecessor and all of its evidence, marks the predecessor `superseded`, and writes a durable correction row containing reviewer authorization and hashes of the predecessor, successor and approved manifest.

This capability is intentionally scoped to claims. That is the record class most likely to require adjustment after the pending independent stance/component coding exercise. Entity, event and relationship corrections remain governed case-by-case and are not silently routed through this claim workflow.

## Contract

An application requires:

- an approved correction manifest using schema `claim_correction_manifest.schema.v0.1.0.json`;
- a new replacement claim ID and a full successor payload;
- at least one verified evidence source/anchor pair;
- a reason code and substantive rationale;
- reviewer, approval time and authorization note;
- a SHA-256 precondition over the complete predecessor claim and its evidence links; and
- a decision checksum over the reason, rationale, precondition and complete successor payload, so accidental changes after review are rejected; and
- explicit confirmation at application time.

The operation is atomic. A failed successor insert or evidence link rolls the predecessor back to `verified`. Replaying an applied manifest is rejected.

## Database and query behavior

Migration `0006_claim_corrections` is applied to PostgreSQL and SQLite. It:

- adds the `claim_corrections` ledger;
- permits a superseded predecessor and one active successor to share a semantic actor/component/event/kind key;
- still prevents two active claims from sharing that key; and
- adds the correction table to canonical exports.

Normal actor-position, comparison, explorer and MCP queries continue to return only `verified` claims. `trace_claim_evidence` exposes correction lineage for successors and accepts a superseded predecessor only when `include_superseded=true` is explicitly requested. Generated Obsidian claim notes show predecessor/successor links, while entity and component summaries include only active verified claims.

## Demonstration

The disposable demonstration at `04-validation/correction-demo/` performs a verified → superseded/verified transition on a test claim:

| Measure | Before | After |
| --- | ---: | ---: |
| Claim rows | 4 | 5 |
| Correction rows | 0 | 1 |
| Active semantic claims for the corrected cell | 1 predecessor | 1 successor |
| Predecessor evidence links | 1 | 1 retained |
| Successor evidence links | 0 | 1 |

The canonical PostgreSQL database received only the schema migration. Readback after migration showed 51 claims, zero correction rows and zero superseded claims. The corpus then passed all 15 checks, including the new correction-lineage check.

## Verification

- 81 tests pass with PostgreSQL enabled.
- SQLite tests cover approved application, predecessor and decision drift rejection, draft rejection, forced constraint failure and full rollback.
- PostgreSQL isolated-schema testing verifies the same predecessor/successor behavior.
- Canonical export and SQLite/PostgreSQL byte-parity tests include the empty correction table.
- The Phase 0 validator now also exercises four canonical reform components, all 51 canonical claims and the approved correction-manifest fixture; it passes.

## Artifacts

- `01-ontology/schemas/claim_correction_manifest.schema.v0.1.0.json`
- `system/migrations/{postgresql,sqlite}/0006_claim_corrections.sql`
- `system/src/power_map/claim_corrections.py`
- `system/tests/test_claim_corrections.py`
- `04-validation/correction-demo/approved-manifest.json`
- `04-validation/correction-demo/application-receipt.json`
- `04-validation/correction-demo/before-state.json`
- `04-validation/correction-demo/after-state.json`
- `04-validation/correction-demo/demonstration-report.md`

No MCP configuration was registered, no MCP process was started and no hosted application was changed or deployed.
