# Approved identity and date safeguards

7 October 2026 · Local implementation

All five revised recommendations are approved and implemented as bounded local controls. The [approval record](approval.json) preserves the user's instruction and links to the exact frozen review. That review still records its earlier pending state; approval is appended here, not written back into historical files.

| Approved recommendation | Implementation |
| --- | --- |
| Shadow roles remain parliamentary opposition roles | Separate opposition arrangement, parliamentary classification and explicit exclusions in [batch seventeen](../population-batch-17.2026-10-07/README.md) |
| Narrow shadow minister template | One new template and 42 provisional source-described roles; no executive powers or current-roster assertion |
| House membership differs from geography | 150 historical geographic contexts and 150 derived membership descriptions in a typed sidecar; the House aggregate remains unchanged and non-additive |
| Continuity requires a scoped decision | [Proposal schema](continuity-schema.json) and semantic validator separate change type, target layer, recommendation and reviewer outcome; no individual case is approved |
| Dates belong to particular claims | [Temporal schema](temporal-schema.json), six bounded claims and nine append-only failed-retrieval clarifications |

## Retrievals and dates

The [nine clarifications](retrieval-clarifications.json) identify the exact unavailable-source rows in batch sixteen by file hash, source ID and JSON pointer. Their original observation dates are interpreted as access-attempt dates. Substantive read dates are null. The frozen source and temporal rows are unchanged.

The [temporal pilot](temporal-claims.json) reuses three explicitly identified frozen source observations. Its six claims distinguish page update, linked-data edition, planned determination, event-based electoral effect and unknown completion. Each carries a subject, scope, purpose, precision, value state, evidence locator and review state. Reuse is not claimed as a fresh retrieval.

A planned event does not become completed because its date passes. An occurrence claim needs evidence that it occurred; a future effective rule may be recorded without asserting completion. Conflicting claims must remain visible in an unresolved conflict group. Dates do not propagate into office validity, currentness, capacity or tenure.

## Continuity review

The [actual proposal queue](continuity-proposals.json) is empty. Schema approval is not approval of any before-and-after identity comparison. Test fixtures exercise continuation, distinctness, related succession and unresolved outcomes without becoming research records.

Proposals separate their target layer from rename, scope change, transfer, split, merge, abolition, creation and recreation. They retain before-and-after evidence, editions, temporal purpose and alternatives. Legacy relation wording is preserved. Concurrent capacity is a separate hypothesis, not succession or identity. Boundary editions retain distinct identifiers even when a future membership review concludes continuity.

These controls have no merge, import or clock-driven apply operation. Reviewer outcomes remain null in this release. Extending the bounded temporal source adapters requires additional evidence and validation; this is not a migration of every historical date field.

## Verification and preservation

The [verification receipt](verification.json) records fresh checks and their limits. Approval, schema, source-reference, date-meaning, conflict, continuity and preservation tests check the local implementation. Passing tests is not P's review or proof of a current legal establishment.

The preservation gate checks 19 frozen receipts, 299 recorded package files and five canonical files. Mutable area navigation is tracked separately. Old catalogues, foundation ledgers and the five canonical ontology files remain unchanged. No holder layer, outreach, database import or MCP deployment is included.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/identity-implementation.2026-10-07/validate_implementation.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/identity-implementation.2026-10-07 -p 'test_*.py'
```
