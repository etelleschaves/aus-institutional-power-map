# Commonwealth appointments — local projections refreshed

Date: 1 October 2026  
Status: Canonical appointments visible in local Obsidian notes; existing read models refreshed. Deployment remains paused.

The user authorized the next recommended step after application. The local refresh used a repeatable-read, read-only canonical connection; it did not apply new records, release holds, change review decisions or register an export run.

- [Obsidian navigation and five body entry points](../07-obsidian/README.md)
- [Refresh report and read-model files](../06-phase3/local-refresh.2026-10-01/README.md)
- [Final verification](../06-phase3/local-refresh.2026-10-01/refresh-verification.final.json)
- [Regression results](../06-phase3/local-refresh.2026-10-01/test-verification.json)
- [Artifact lock](../06-phase3/local-refresh.2026-10-01/local-refresh-lock.json)
- [Prior immutable application checkpoint](STATUS.applied.2026-10-01.md)

Snapshot SHA-256: `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`.

The refreshed vault contains 3,193 generated Markdown notes, 134 more than before: 110 canonical appointment-related records and 24 evidence-source notes. All 298 appointment evidence links, roles, original/reviewed dates and declaration caveats were checked. All six holds remain excluded from canonical memberships/events, with their 18 open review items retained in the local audit. Protected researcher notes are unchanged; no generated files were deleted.

The reform-position, historical-outcome and procurement read models all validate against their existing schemas. Their domain content is unchanged except snapshot/generation metadata. There is no dedicated appointments read-model contract or application route yet; appointments are available through the generic canonical snapshot, query contract and linked Obsidian notes.

A presentation defect was found and fixed: explicit PDF page numbers now take precedence over printed pagination, and printed-only locators do not generate a guessed PDF page link. Source locator text and canonical application artifacts are unchanged. The full suite passes **189 tests** with PostgreSQL enabled, zero skips; 12 focused presentation/read-model tests also pass.

All 21 tracked canonical/ingestion tables, migration history, receipt table and export-run registry are unchanged. The application receipt and earlier package locks remain valid. MCP, HTTP and site deployment remain paused, and the existing hosted release was not changed.

The next optional implementation is a dedicated local appointments browsing view with role/time filters and clear separation of held evidence. It would need its own scoped contract and must not convert shared memberships into influence or coordination claims.
