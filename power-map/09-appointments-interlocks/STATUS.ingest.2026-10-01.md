# Commonwealth appointments — staging and draft manifest checkpoint

Date: 1 October 2026  
Status: Approved research staged; exact draft manifest technically validated; canonical application gated.

## Outcome

The conversation user's “Approved, continue” was recorded as acceptance of the researched recommendations and permission to implement, test and stage them. It was not recorded as a coworker's signature, a named manifest approval, a change to identity policy or permission to apply canonical changes.

At `2026-10-01T18:27:59Z`, one transaction registered the source evidence and staged 131 source records with 131 open review items in `maw_aus_power_map`. No canonical entity, appointment event, relationship, identity resolution or record-evidence link was created or changed. All 15 protected table fingerprints match the pre-staging audit.

The application manifest is a **draft, not an executable authorization**. Its intended verified records exist only as local proposed future payloads. The new module has no apply API or CLI command. MCP, HTTP and site deployment remain paused; generated Obsidian projections and application read models were not refreshed.

## Deliverables

- [Recorded research acceptance](review/research-acceptance.2026-10-01.json)
- [Proposed reviewed-endpoint exception — decision required](review/Reviewed_endpoint_contract.DRAFT.2026-10-01.md)
- [Source/evidence staging bundle](review/outputs/appointments-ingest.2026-10-01/appointments-staging-bundle.json)
- [Successful staging receipt](review/outputs/appointments-ingest.2026-10-01/appointments-staging-receipt.json)
- [Exact draft change manifest](review/outputs/appointments-ingest.2026-10-01/appointments-change-manifest.draft.json)
- [Technical preflight and remaining gates](review/outputs/appointments-ingest.2026-10-01/appointments-preflight.json)
- [Test and database verification](review/outputs/appointments-ingest.2026-10-01/technical-verification.json)
- [Staging package lock](review/outputs/appointments-ingest.2026-10-01/appointments-ingest-lock.json)
- [Earlier row-by-row research and evidence](review/outputs/appointments-research.2026-10-01/Appointments_researched_decisions.md)

Draft manifest ID: `man-2e2ba04698e957b8ab6496ae3efba1e0`.  
Draft manifest SHA-256: `1825c166ddd65d406323726aeb2dd15bf2287080eaf236863953011e7dcd8dd7`.

This hash identifies the unapproved draft; it is not an application token. A successor must bind the approved endpoint policy and named reviewer before separate exact-hash application confirmation.

## Population accounting

| Population | Count and disposition |
| --- | --- |
| Captured appointment rows | 42 occupied; two vacancies preserved separately |
| Accepted interval recommendations | 35 retained, one corrected, six held |
| Staged source records / open review items | 131 / 131 |
| Eligible source/review items in draft | 113; none resolved yet |
| Held source/review items | 18: person, event and relationship proposals for each of six rows |
| Intended canonical creates | 110: 33 people, five bodies, 36 events, 36 MEMBER_OF relationships |
| Additional source-to-person resolutions | Three same-batch matches; not three additional people |
| Canonical creates actually applied | Zero |

The 131 source records comprise five body proposals and three proposals for each of the 42 occupied rows. The 113 eligible items comprise five body proposals plus three proposals for each of the 36 eligible rows. Consolidating Andrea Laing, Gina Cass-Gottlieb and John Lonsdale yields three same-batch matches, leaving 110 distinct intended creates. Jenny Wilkinson's two rows are both held; her accepted identity consolidation does not create a person in this batch. Five held-only people remain outside the 33-person create set.

The six held appointments are Brad Jones (Payments System Board), Jenny Wilkinson (Board of Taxation and Monetary Policy Board), Meredith Leigh (Board of Taxation), Kate Symons (ACCC) and Lynne Gallagher (ACCC). Four rows have unresolved 2099 end dates and two have conflicting authoritative expiry dates. Held event and relationship candidates are null; original source values and release conditions remain in provenance. No indefinite tenure is inferred.

Renée Fry-McKibbin's recommended expiry of 28 February 2030 is retained with the original Directory expiry of 28 February 2028 and the corroborating RBA/Treasury anchors. The five governing/advisory bodies remain distinct from their parent agencies. No parent merge, SHARES_DIRECTOR_WITH, APPOINTS, HOLDS_OFFICE, influence or coordination assertion is introduced.

## Live database changes

| Allowed staging table | Before | After | Added |
| --- | ---: | ---: | ---: |
| evidence_sources | 247 | 271 | 24 |
| evidence_anchors | 1,782 | 1,895 | 113 |
| source_snapshots | 27 | 32 | 5 |
| ingest_runs | 30 | 35 | 5 |
| source_records | 2,882 | 3,013 | 131 |
| review_queue | 462 | 593 | 131 |

The 24 evidence sources comprise five archived Directory rendered-table extracts and 19 used supplementary research sources. Reference-only webpages remain reference-only. Where the research recorded an inspection day but not an exact fetch time, registration explicitly distinguishes the local acceptance timestamp from an unknown original retrieval timestamp. No synthetic archive or permanent identifier is fabricated.

## Verification

- Full suite: 155 tests passed, zero failures, errors or skips, with PostgreSQL enabled.
- The new staging tests exercise the same 11 scenarios on SQLite and isolated PostgreSQL schemas: atomic rollback, idempotency, full population accounting, held-row exclusion, correction provenance, blocked generic entity acceptance, tampering, missing/extra review rows and source/queue/evidence/canonical/predicate drift.
- PostgreSQL testing exposed a subsecond snapshot-time normalization mismatch before live staging. The new module preserves that precision; a one-millisecond drift regression now passes on both backends. Earlier locked modules were not changed.
- All 110 intended canonical payloads validate against the entity, event and relationship schemas. Dependencies resolve within the draft; actual source IDs, queue IDs, evidence anchors and record fingerprints are bound.
- Read-only before/after audits cover 21 tables. Only the six authorized staging tables changed; all 15 protected tables remain fingerprint-identical.
- The previous research and capture locks remain valid. The new package lock binds this checkpoint, code, tests, acceptance, proposed contract, receipts, manifest and verification artifacts without modifying the earlier packages.

## Decision and next sequence

The current relationship-batch policy requires trustworthy external identifiers for endpoint resolution. These reviewed people and bodies do not have approved permanent external identifiers. A Directory profile URL is source evidence, not a substitute identifier.

1. Approve or reject the [bounded reviewed-canonical-ID exception](review/Reviewed_endpoint_contract.DRAFT.2026-10-01.md). The recommendation is to permit explicit human-reviewed identity mappings for this batch only, without weakening automatic matching or other batches.
2. If approved, implement and test transactional canonical application, durable identity decisions, evidence linking, idempotency and an immutable receipt. Prepare a successor manifest that binds the adopted policy and identify the named reviewer; do not edit the frozen draft in place.
3. Obtain named approval of that exact successor manifest, revalidate live state and request separate exact-hash application confirmation. The present user approval does not satisfy these gates.
4. Only after a successful application receipt, refresh and verify Obsidian projections and local read models. Keep the six held rows open. Any hosted release or MCP/HTTP deployment remains separately gated.

## Reproduce read-only verification

From `power-map/system`:

```sh
.venv/bin/python -m power_map.appointments_ingest verify \
  --output ../09-appointments-interlocks/review/outputs/appointments-ingest.2026-10-01 \
  --database postgresql:///maw_aus_power_map

POWER_MAP_TEST_DATABASE_URL=postgresql:///maw_aus_phase1_verify \
  .venv/bin/python -m unittest discover -s tests
```

Manifest verification uses a repeatable-read, read-only database transaction. Tests use disposable SQLite databases and isolated verification-database schemas. Tests do not target the canonical database. A successful preflight still reports `application_ready: false` until the policy, implementation and approval gates are satisfied.
