# ACT source policy and local archival

3 November 2026. **Seven previously reviewed PDFs are now archived locally, unaltered.** No file was uploaded or published; no catalogue, canonical database, vocabulary or hold changed.

## Source-specific policy basis

The [Register’s own copyright page](https://www.legislation.act.gov.au/Static/Footerlinks/Copyright/copyright.html) explicitly refers Register use to the [JACS copyright policy](https://www.justice.act.gov.au/copyright). This resolves the missing applicability link in the earlier assessment. The JACS policy supplies a CC BY 4.0 default with exceptions; the [licence legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en) was read. The Courts policy and general ACT website policy were not substituted for this route.

[Policy sources](policy-sources.json) and the [scoped decision](policy-decision.json) preserve that evidence and its limits. The decision applies only to the seven enumerated hashes: three Coroners Act editions, Magistrates Court Act R105, Legislation Act R126, NI2024-323 and NI2019-766. Text screening and the prior selected-page visual review identified no specific copying restriction or third-party attachment; this is not an exhaustive rights certification. Files, notices and official symbols remain intact. Attribution is **© Australian Capital Territory**, with the licence link and an explicit no-change/no-endorsement statement in each manifest.

The assistant made the bounded policy disposition under the user's delegated research authority. The current task separately authorized local archival when policy and project rules permit it. No individual user review, independent review, negotiated agreement or permission to disseminate is claimed.

## What was captured

[The receipt](capture-receipt.json) links seven content-addressed PDF files and seven immutable manifests under `archive/`. [Local evidence records](evidence-records.json) provide schema-shaped source metadata and the existing research locators; they were not ingested into canonical data. [The local source inventory](source-inventory.json) is a bounded research addendum, not a modification of the frozen global inventory or government-position catalogue.

The adapter hashes each input before storage and copies exactly those bytes through the existing snapshot implementation. It preserves all seven original temporary files. Total source bytes: **10,796,613**. Prior visual review covered 42 selected pages, not every page of these publications.

`retrieved_at` records the actual UTC moment the adapter received the existing local copy for this capture. The metadata explicitly identifies `existing_local_review_copy`, retains original observation dates and edition labels, and sets `original_remote_retrieved_at` to null. There was no new PDF network retrieval and no invented historical time. Mutable source URLs retain their original form; the archived hash fixes which reviewed edition was preserved.

[The plan](capture-plan.json) is pinned by the receipt, alongside the exact adapter, policy decision, source inventory and predecessor matrix. Source bytes and manifests must not be edited in place. The capture entry point refuses to rerun once a receipt exists; use the read-only validator instead.

## Verification and remaining limits

[Verification](verification.json) checks inherited preservation, all raw and manifest hashes, content-address paths, attribution/provenance, evidence-schema validity and capture boundaries. Run `power-map/system/.venv/bin/python -B power-map/13-government-positions/act-local-archive.2026-11-03/validate_archive.py` from the project root.

This closes the durable-byte gap for these seven PDFs only. The six previously reviewed HTML/index references and the new policy-page observations remain reference-only. Original network retrieval times remain unknown. No backup/restore exercise, full legal-currentness audit, historical policy audit, holder review or actual-exercise finding is supplied by archival. The NI2019-766 legal notification-status qualification remains in the research record.

The next useful bounded task is to capture the specific Register metadata pages supporting edition and notification-status claims, using a truthful new retrieval and semantic-content check under this policy. Revisit the separate Courts policy only for its own page. Preserve the difference between a new observation and earlier unarchived page state; do not restart exercise searches. All eleven spine holds and separate procurement/appointments queues remain.
