# Claim correction demonstration

**Generated:** 17 September 2026  
**Scope:** Disposable SQLite fixture; no canonical project record was changed  
**Result:** PASS

## Demonstrated transition

| Item | Before | After |
| --- | --- | --- |
| Predecessor `clm-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | verified | superseded and retained |
| Successor `clm-11111111111111111111111111111111` | absent | verified with a distinct ID |
| Claim rows | 4 | 5 |
| Correction audit rows | 0 | 1 |
| Predecessor evidence | retained | retained |
| Successor evidence | absent | linked and independently inspectable |
| Active query result | predecessor | successor |

The approved manifest was checked against a hash of the complete predecessor claim and its evidence links. Its decision checksum also locks the reason, rationale, precondition and complete successor payload against accidental changes after review. Application changed only lifecycle status on the predecessor, inserted a separately identified successor, linked successor evidence and wrote the correction audit row in one transaction.

The immediate replay attempt was rejected with: `Predecessor claim review status changed after preparation`.

## Safety evidence

- `before-state.json` and `after-state.json` show both record versions and active-query behavior.
- `approved-manifest.json` contains reviewer authorization, rationale, drift precondition and decision checksum.
- `application-receipt.json` contains predecessor, successor and manifest hashes.
- `validation.json` records the non-destructive and activation controls.
- `replay-guard.json` shows that the same correction cannot be applied twice.
- The automated test suite separately forces a database constraint failure after predecessor supersession begins and confirms full rollback to the verified predecessor.
