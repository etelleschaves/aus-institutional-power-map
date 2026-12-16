# Commonwealth appointments — application implementation checkpoint

Date: 1 October 2026  
Status: Endpoint exception adopted; P designated; application implemented and successor ready for exact-manifest review. No live application or migration.

## Outcome

The conversation user approved the bounded reviewed-endpoint exception and designated **P** as the reviewer codename. This acceptance is recorded separately from the earlier research approval. Neither record is approval of the newly prepared successor manifest or permission to apply it.

When specifically tasked to perform P's research/review work, the assistant will label it **agent-assisted review for P**. P's codename is not evidence of completed human review. Actual user authorization, agent preparation and any independent human review must remain distinguishable. No claim that P personally inspected or signed this packet is made.

The new `power_map.appointments_apply` module implements policy-bound preparation, explicit named approval, read-only preflight, transactional application and receipt verification/recovery. The original capture, research and staging modules/packages remain unchanged and their locks still validate. The original identity workflow remains intact; an additive governance record adopts the scoped exception.

## Review packet

- [Exact manifest review: every identity, appointment, membership and hold](review/outputs/appointments-application.2026-10-01/Appointments_exact_manifest_review.md)
- [Review-ready successor manifest](review/outputs/appointments-application.2026-10-01/appointments-application-manifest.review-ready.json)
- [Live read-only preflight](review/outputs/appointments-application.2026-10-01/appointments-application-preflight.json)
- [Endpoint-policy acceptance and P designation](review/endpoint-policy-acceptance.2026-10-01.json)
- [Adopted governance exception and attribution rule](../00-governance/Appointments_reviewed_endpoint_exception.2026-10-01.md)
- [Technical verification and before/after audit](review/outputs/appointments-application.2026-10-01/technical-verification.json)
- [Application package lock](review/outputs/appointments-application.2026-10-01/appointments-application-lock.json)
- [Previous staging checkpoint](STATUS.ingest.2026-10-01.md)

Review-ready manifest ID: `man-7ce393b064855ad498c2c8eee619bbf7`.  
SHA-256: `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`.

This identifies the exact review artifact, not an APPLY token. Approval will produce a separate immutable approved successor; actual application then requires confirmation of that approved successor's exact ID and hash.

## Planned transaction — not yet performed

| Operation | Planned count |
| --- | ---: |
| Create people / distinct bodies | 33 / 5 |
| Create appointment events / memberships | 36 / 36 |
| Event-participant / relationship-event links | 72 / 36 |
| Exact record-evidence links | 298 |
| Durable identity decisions | 41: 38 creates plus three same-batch matches |
| Resolve source records / review items | 113 / 113 |
| Keep held source records / review items open | 18 / 18 |
| Add aliases / external identifiers | 0 / 0 |
| Add application receipt | 1 |

The 18 held items cover all six held appointments. Both vacancies remain in the source ledger. Evidence-source registrations, their review status, original source/queue payloads and initial ingest-run counts are preserved. Current disposition counts come from source records; initial machine counts are not rewritten to appear human-reviewed.

The receipt migration `0007_canonical_manifest_receipts` is implemented for both database backends and tested only in isolated verification schemas. It is **not installed in the canonical database**. If still missing when separately authorized application occurs, its locked SQL and version registration execute inside the same transaction as the records and receipt. A failure rolls back the schema change too. No general database initialization or unrelated migration is invoked by this path.

Creation/update timestamps and relationship recording time use the actual application time. Domain appointment dates and original date provenance remain unchanged from the accepted recommendations. The Fry-McKibbin correction retains the original 2028 expiry beside the reviewed 2030 expiry. No confidence escalation, permanent identifier fabrication, parent merger or influence/interlock inference is introduced.

## Application safeguards

1. The exception, reviewer designation, implementation, tests, migrations and frozen staging basis are hash-bound. Names and profile URLs are not automatic identity keys.
2. Policy approval and P's role assignment do not unlock writes. Named approval must bind the exact review-ready artifact, a timestamp, an authorization note and the actual authorization source. Agent assistance cannot be supplied as the approval origin.
3. Application additionally requires the exact approved-manifest token. All canonical baseline, predicate, source, queue, evidence and held-population checks run again under transaction locks.
4. PostgreSQL application uses a dedicated serializable transaction and locks the relevant tables. A competing writer causes a fail-closed lock error instead of an indefinite wait. A caller's already-open transaction is neither committed nor rolled back.
5. The transaction inserts rather than upserts; it checks the exact resulting canonical rows, evidence and identity decisions, all expected source/queue transitions and unchanged out-of-scope rows before committing.
6. The receipt is inserted once in the same database transaction. A successful retry verifies that receipt and the applied/held state without duplicating writes. If filesystem export fails after commit, a retry can recover the committed receipt without changing its original timestamp. Existing conflicting files are not overwritten.
7. Receipt hashes and package locks are integrity checks, not cryptographic human signatures or an authentication service. Application code exposes no receipt-update/delete operation; administrative tampering is detectable during verification.

## Verification and live state

Full suite: **184 tests passed**, zero failures, errors or skips, with PostgreSQL enabled. This includes 29 new application tests: 14 scenarios on each backend plus one PostgreSQL concurrency test.

The application tests cover both backends: missing approval/token rejection, P attribution, complete review-report coverage, atomic writes and hold preservation, correction provenance, duplicate-safe retry, mid-write/receipt failure rollback, missing-schema migration rollback, post-commit export recovery, source/queue/canonical/predicate drift, artifact/policy drift, caller-transaction isolation, receipt tampering and timestamp ordering. PostgreSQL adds a concurrent-writer test. Final full-suite results are recorded in the linked technical verification.

The first complete regression run exposed an existing PostgreSQL test's hard-coded six-migration expectation. It was updated to include the new seventh migration; the cross-backend migration contract now explicitly requires the receipt table. This was a test expectation update, not a live migration.

Read-only pre/post audits show all 21 canonical/ingestion data-table fingerprints unchanged. The live database still has 497 entities, 1,126 events, 1,124 relationships and 549 identity resolutions. All 131 appointments source/review items remain unresolved/open. The receipt schema is absent. Obsidian projections and application read models were not refreshed. MCP, HTTP and site deployment remain paused.

## Next authorization sequence

1. Review and explicitly approve or amend the exact successor above, using P as the designated reviewer. If the assistant should perform P's evidence review first, delegate that task explicitly; record its output as agent-assisted, not as an independent human signoff.
2. After actual named authorization, create the immutable approved successor and re-run preflight. Present its separate exact-hash application confirmation, including the receipt migration.
3. Only after that confirmation, apply atomically, verify/recover the receipt and confirm all six holds remain open. Refresh Obsidian/local read models only after successful post-application verification. Deployment remains separately gated.

## Reproduce read-only checks

From `power-map/system`:

```sh
.venv/bin/python -m power_map.appointments_apply preflight \
  --output ../09-appointments-interlocks/review/outputs/appointments-application.2026-10-01 \
  --manifest ../09-appointments-interlocks/review/outputs/appointments-application.2026-10-01/appointments-application-manifest.review-ready.json \
  --database postgresql:///maw_aus_power_map

POWER_MAP_TEST_DATABASE_URL=postgresql:///maw_aus_phase1_verify \
  .venv/bin/python -m unittest discover -s tests
```

The first command opens a repeatable-read, read-only transaction. The second targets disposable SQLite databases and isolated verification-database schemas, not the canonical corpus.
