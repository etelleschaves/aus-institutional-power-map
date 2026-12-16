# Commonwealth procurement and consulting

**Status:** Approved manifest applied and verified; Procurement Landscape application revision 0.1.1 technically validated, coworker-approved and privately deployed; MCP deployment paused  
**Started:** 21 September 2026  
**Pilot:** FY2025–26 contract notices linked to the Management Advisory Services Panel (`SON3751667`)

## Why this is the second domain

This domain tests whether the same evidence, identity, event and relationship machinery built for superannuation can represent a different institutional mechanism: Commonwealth purchasing. It is an engineering domain, not a claim that procurement is itself a coherent reform.

The bounded population is a census of AusTender contract notices linked to one official standing offer during one completed financial year. Starting from a source-defined population prevents selection by firm reputation, contract value or a prior theory about influence.

## Canonical meaning

Each accepted row can create or match two organisations, create a `contract_awarded` event identified by its AusTender Contract Notice ID, and create an event-backed `PROCURES_FROM` relationship from the contracting entity to the supplier.

That edge means only that an official contract notice reports the contractual relationship. It does not prove lobbying, privileged access, policy authorship, advice quality, value for money, causal influence or institutional capture. Reported contract value is not treated as actual expenditure.

## Implementation sequence

1. Completed: obtained the AusTender report for `SON3751667` and the FY2025–26 Publish Date window.
2. Completed: archived the unmodified export content-addressably under snapshot `snap-94f3aa7a57d42b4c8780a3ac04569c25`.
3. Completed: froze the 16 physical columns and observed data types.
4. Completed: built a deterministic adapter and fixtures for missing or malformed ABNs, shared supplier names, malformed CN IDs and dates, agency-name changes and negative snapshot value deltas.
5. Completed: generated one identity-review package covering 104 agency labels and 217 supplier ABNs; enriched the agency rows with the hash-locked 30 June 2026 AGOR snapshot; produced the controlled adjudication workbook and coworker exception brief; researched all 321 rows; and accepted the reviewed package as the working decision set for manifest preparation.
6. Completed: preserved the one unresolved National Environmental Protection Agency identity on Hold and explicitly excluded its five dependent contract events and five relationship proposals.
7. Completed: generated a hash-locked, canonical-ID-bound manifest for 319 entity creates, one APRA match, 1,023 `contract_awarded` events, 1,019 unique `PROCURES_FROM` relationships and 220 evidence-source records. Four pairs of interval-identical contract notices consolidate to four shared relationships while retaining both notices and both basis events.
8. Completed: passed 26 read-only checks covering schemas, controlled vocabulary, file and record hashes, archived evidence, uniqueness, deterministic IDs, referential integrity, temporal validity, source accounting, canonical-state drift and replay protection. PostgreSQL counts were unchanged before and after validation.
9. Completed: recorded formal approval under stable reviewer identifier `M`, implemented guarded transactional application and receipt generation, and passed a live read-only preflight against canonical PostgreSQL.
10. Completed: received the separate exact-hash application confirmation, created a recoverable PostgreSQL checkpoint, revalidated every drift lock inside the transaction, applied atomically and issued the application receipt.
11. Completed: passed 25 independent post-ingest checks covering the receipt and manifest hashes, exact table counts, every action ID, complete ingest-audit accounting, evidence coverage, exclusions and relationship consolidations; then froze the 26 September canonical export and regenerated the Obsidian views.
12. Completed: independently re-parsed the archived AusTender workbook and passed 13 analytical reconciliation checks; defined the Procurement Landscape `0.1.0` contract; implemented bounded agency, supplier, category, date and value queries; and generated the schema-valid frozen PostgreSQL payload.
13. Completed: prepared the coworker review brief and built a read-only procurement explorer with filterable rankings, agency and supplier profiles, category views, concentration measures, agency–supplier relationships, contract-notice drilldowns, source links, exclusions and methodology cautions.
14. Completed: added the generated Obsidian procurement landscape view, passed exporter tests and the application production build, recorded a separate application hash manifest and privately deployed the explorer. No MCP was deployed.
15. Completed: hardened application data loading so the 2.4 MB versioned projection no longer inflates the client bundle; eliminated the large-chunk build warning; passed 18 deterministic population, row, filter, consolidation, exclusion and evidence checks; redeployed owner-private; and prepared the exact-revision coworker acceptance sheet. Coworker sign-off remained pending at that checkpoint.
16. Completed: reverified every file in the application acceptance lock and recorded the coworker's approval of all ten checklist items against the exact `0.1.1` site commit and frozen read-model hash. MCP activation and all other excluded authorities remain outside this approval.

## Scope artifacts

- `procurement-consulting-pilot-scope.v0.1.0.json` — machine-readable population, mappings, controls and exit criteria.
- `field-mapping.v0.1.0.md` — captured physical schema and source-to-canonical rules.
- `../01-ontology/schemas/procurement_pilot_scope.schema.v0.1.0.json` — validation schema.
- `review/austender-identity-review.2026-09-21.json` — draft organisation identity decisions.
- `review/austender-agency-agor-crosswalk.2026-09-21.json` — deterministic, non-authoritative agency crosswalk with exact, alias and unresolved classifications.
- `review/austender-contract-proposals.2026-09-21.json` — held contract-event and relationship proposals.
- `review/austender-identity-adjudication-research.2026-09-25.json` — completed row-by-row research decision set, now accepted for manifest preparation.
- `review/austender-supplier-abr-research.2026-09-25.json` — archived ABR verification for all 217 supplier ABNs.
- `review/austender-pilot-coverage.2026-09-21.md` — source controls, coverage and limitations.
- `review/outputs/austender-identity-adjudication/Austender_identity_adjudication_draft_2026-09-21.xlsx` — five-sheet human adjudication workbook; all reviewer fields are intentionally blank.
- `review/outputs/austender-identity-adjudication-reviewed/Austender_identity_adjudication_research_review_2026-09-25.xlsx` — completed human-readable decision workbook.
- `review/outputs/austender-approved-manifest/austender-procurement-manifest.review-ready.2026-09-25.json` — canonical-ID-bound review manifest; no apply authority.
- `review/outputs/austender-approved-manifest/austender-procurement-exclusions.2026-09-25.json` — explicit ledger for the held identity and its five dependent contracts.
- `review/outputs/austender-approved-manifest/austender-procurement-dry-run-validation.2026-09-25.json` — machine-readable validation results and unchanged database counts.
- `review/outputs/austender-approved-manifest/austender-procurement-manifest-review.2026-09-25.md` — complete human-readable action report.
- `review/outputs/austender-approved-manifest/austender-procurement-package-lock.2026-09-25.json` — package-level file hashes.
- `review/outputs/austender-application-readiness/austender-procurement-manifest.approved.2026-09-26.json` — immutable formally approved manifest.
- `review/outputs/austender-application-readiness/austender-procurement-approval.2026-09-26.json` — approval record and exact apply-confirmation requirement.
- `review/outputs/austender-application-readiness/austender-procurement-application-preflight.2026-09-26.md` — live table-by-table write plan; no write performed.
- `review/outputs/austender-application-readiness/austender-procurement-application-preflight.2026-09-26.json` — machine-readable live preflight and expected post-application counts.
- `review/outputs/austender-application-readiness/austender-procurement-pre-application-checkpoint.2026-09-26.json` — metadata and SHA-256 for the recoverable pre-application PostgreSQL dump.
- `review/outputs/austender-application-readiness/austender-procurement-application-receipt.2026-09-26.json` — immutable receipt for the exact approved manifest and committed table counts.
- `review/outputs/austender-application-readiness/austender-procurement-post-ingest-verification.2026-09-26.json` — machine-readable result of 25 independent read-only post-ingest checks.
- `review/outputs/austender-application-readiness/austender-procurement-post-ingest-verification.2026-09-26.md` — concise human-readable verification report.
- `review/outputs/procurement-landscape-v0.1.0/austender-analytical-reconciliation.2026-09-26.json` — machine-readable workbook, audit-layer and canonical-state reconciliation.
- `review/outputs/procurement-landscape-v0.1.0/austender-analytical-reconciliation.2026-09-26.md` — human-readable population and reported-value reconciliation.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-package-lock.2026-09-26.json` — SHA-256 lock for the snapshot, schema, semantic contract, reconciliation and frozen payload.
- `review/outputs/procurement-landscape-v0.1.0/Procurement_Landscape_v0.1.0_coworker_review_brief.2026-09-26.md` — compact human review and sign-off brief for the first applications.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-applications.2026-09-26.json` — application-level file hashes, private deployment record and explicit MCP boundary; the frozen read-model package lock remains unchanged.
- `review/outputs/procurement-landscape-v0.1.0/Procurement_Landscape_application_acceptance.2026-09-26.md` — exact row, filter, relationship, evidence and interpretation checks for coworker sign-off on application revision `0.1.1`.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-technical-acceptance.2026-09-26.json` — machine-readable technical acceptance and pending coworker decision state.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-application-acceptance-lock.2026-09-26.json` — SHA-256 lock for the exact application revision, static projection, test script and coworker acceptance sheet.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-application-approval.2026-09-27.json` — machine-readable coworker approval of all ten locked checklist items, with explicit authority boundaries.
- `review/outputs/procurement-landscape-v0.1.0/Procurement_Landscape_application_approval_receipt.2026-09-27.md` — human-readable approval receipt for application revision `0.1.1`.
- `review/outputs/procurement-landscape-v0.1.0/procurement-landscape-application-approval-lock.2026-09-27.json` — final SHA-256 lock binding the approval decision and receipt to the unchanged acceptance basis.
- `procurement-landscape-read-model.v0.1.0.md` — application contract, metric definitions, filters and interpretation limits.
- `../06-phase3/contracts/procurement-landscape.v0.1.0.schema.json` — versioned JSON Schema for the application payload.
- `../06-phase3/contracts/examples/procurement-landscape.2026-09-26.json` — frozen schema-valid payload generated from canonical PostgreSQL.
- `../05-phase2/reform/canonical-export.2026-09-26/canonical-snapshot.json` — frozen post-ingest canonical snapshot used to regenerate the Obsidian projections.
- `../07-obsidian/generated/applications/commonwealth-procurement-landscape.md` — compact canonical research view with linked agency, supplier and relationship notes.
- `../apps/reform-position-explorer/app/procurement/` — the private read-only Procurement Landscape explorer route and generated application projection.
- `../../output/pdf/AusTender_identity_review_exception_brief_2026-09-21.pdf` — six-page decision and exception brief.

## Current post-application state

The working decision set resolves 320 of 321 source identities: 319 creates and one match to the existing APRA entity. The National Environmental Protection Agency remains on Hold because its five sampled contracts predate the agency's 1 July 2026 commencement and no transition or novation evidence has been established.

The approved manifest, locked at SHA-256 `3e3aff7f1933353c6e7cb4bca543986256daa2641286c7a39adf0d720abf7f3f`, was applied at 26 September 2026 16:20:49 UTC. The commit added 319 entities, 1,023 contract events, 1,019 relationships, 220 evidence sources, 1,345 evidence anchors and 4,414 record-evidence links. The complete audit layer contains 2,377 source records: 2,361 created, five matched and eleven deliberately unmatched. All 2,362 distinct resolved canonical records have evidence.

The eleven unresolved records are the held National Environmental Protection Agency identity plus its five contract-event and five relationship proposals. All remain without canonical targets and have open review items. The application receipt hash is `e7656a4784b82bced4132065a2c2d23ed6785cde1ffff19b56fef374e32e1a35`; the post-ingest verification hash is `8ddc9bb7a61386ffe2d18106b8d5b9d903bb4f135c28e520b8d900cbf74ae1dc`.

The analytical layer reconciles the original AUD 361,662,797.32 in reported notice value to AUD 359,034,090.22 included and AUD 2,628,707.10 held out. The frozen read model contains 1,023 notices, 1,019 network edges, 103 agencies, 217 suppliers and 33 source categories. Its concentration measures are descriptive only of this bounded notice population.

## Deployment boundary

This implementation adds no MCP registration and starts no MCP process. The owner-private Procurement Landscape explorer is deployed at `https://example.invalid/procurement`, while the MCP remains deliberately paused. Any later MCP activation still requires a separate decision and must consume the versioned query contract without weakening evidence, missingness or review-state semantics.
