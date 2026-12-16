# Commonwealth appointments — applied and verified

Date: 1 October 2026  
Status: Exact confirmed manifest applied atomically and independently verified. Six holds preserved. No projection refresh or deployment.

The user supplied the exact APPLY confirmation for approved manifest `man-8df9e805ba6759c88eba0bf05fdf35a4`, SHA-256 `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`. The batch was committed with application timestamp `2026-10-01T20:35:03Z`.

## Result

- Created 33 people, five distinct bodies, 36 appointment events and 36 declared MEMBER_OF relationships.
- Added 72 event participants, 36 relationship-event links, 298 exact evidence links and 41 identity decisions (38 creates and three same-batch matches).
- Resolved 113 source records and accepted 113 review items. All 18 held source/review pairs covering six appointments remain unchanged and open. Both vacancies remain in the frozen ledger.
- Installed the previously missing receipt migration `0007_canonical_manifest_receipts` and inserted the durable application receipt in the same transaction.
- Added no aliases, external identifiers, parent mergers, shared-director relationships or influence/coordination claims.

## Audit trail

- [Completion report](review/outputs/appointments-applied.2026-10-01/Appointments_application_completion.md)
- [Committed application receipt](review/outputs/appointments-applied.2026-10-01/appointments-application-receipt.json)
- [Exact user confirmation](review/application-confirmation.2026-10-01.json)
- [Before-state audit](review/outputs/appointments-applied.2026-10-01/pre-application-audit.json)
- [Independent read-only post-application verification](review/outputs/appointments-applied.2026-10-01/post-application-verification.json)
- [Applied package lock](review/outputs/appointments-applied.2026-10-01/appointments-applied-lock.json)
- [Earlier approval checkpoint](STATUS.approved.2026-10-01.md)

P remains the designated reviewer codename. The completed evidence review was agent-assisted for P; actual user approval and exact application confirmation are separate records. No independent human signature is asserted.

## Verified live state

The exact canonical projection and receipt post-state match the approved manifest. A separate read-only connection verified that the exported receipt equals the committed database receipt, with exactly one receipt for this manifest. All tracked table-count deltas equal the recorded inserts. All out-of-scope data across the 21 tracked tables and all held source/queue fingerprints remain unchanged. Only the approved seventh migration was added; earlier migration rows and the predicate vocabulary are unchanged.

All six previous package locks still pass. Original source values, corrected-date provenance, evidence registrations, review caveats and original ingest-run counts are preserved. The frozen implementation was not modified; the previous 184-test regression run remains applicable, and this turn verified the actual live transaction and results.

The canonical database now contains 535 entities, 1,162 events, 1,160 relationships, 5,159 record-evidence links and 590 identity resolutions across all domains. This appointments cohort has 110 created source dispositions, three matched dispositions and 18 unmatched; its review queue has 113 accepted and 18 open items.

## Next boundary

The recommended next task is to refresh and check the local Obsidian projection/read models so these appointments are visible with their roles, provenance and date caveats. That refresh was not included in this exact application confirmation and has not been performed. MCP, HTTP and site deployment remain paused.

The six held appointments need separate evidence reconciliation and a successor review before release. Use receipt verification for this committed manifest; its historical preflight/staging checkpoints are immutable records of the earlier unapplied state, not current-state dashboards.
