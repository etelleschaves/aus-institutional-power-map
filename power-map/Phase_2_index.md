# Phase 2 — pilot subgraph

**Status:** Implementation exit passed with a documented independent-coding validation exception  
**Pilot:** Annual superannuation performance test  
**Updated:** 21 September 2026  
**Parent plan:** [[Australian_institutional_power_map_implementation_plan]]

**Latest checkpoints:** `05-phase2/reform/apra-2021-product-results-report.2026-09-20.md`; `05-phase2/reform/apra-2021-product-continuity-checkpoint.2026-09-17.md`; `05-phase2/reform/submission-ingestion-completion-checkpoint.2026-09-17.md`; `05-phase2/reform/reform-position-explorer-checkpoint.2026-09-17.md`; `04-validation/corpus-qa-and-double-coding-checkpoint.2026-09-17.md`

## Completed: APRA institutional boundary

The current MySuper institutional boundary is now reproducible from APRA’s 7 September 2026 register workbook. An RSE is selected when its registration number appears in the workbook’s `MySuper Products` worksheet. This yields:

- 646 RSEs in the full register universe;
- 50 current MySuper products;
- 37 selected RSEs governed by 35 trustees;
- 609 RSEs outside this pilot boundary.

The selection is recorded in `03-pilots/apra/apra-mysuper-scope.2026-09-07.json`. Both the workbook and the complete RSE ZIP are retained as content-addressed evidence snapshots. Addresses, contacts, employer details and row-level product data are not propagated into the scope or candidate records.

The 37 selected RSEs were ingested into PostgreSQL with adapter version `0.2.0`. The clean canonical store contained no prior fund identities, so the ingest initially placed all 37 candidates in the review queue and created no entity automatically. The ingest detected no duplicate APRA registrations, duplicate ABNs, duplicate normalized fund names or exact normalized-name alias collisions. See `05-phase2/apra/apra-pilot-ingest-report.2026-09-07.md` and its machine-readable JSON companion.

## Completed: APRA RSE identity adjudication

The 37 proposals were approved and applied through the transactional batch-review workflow on 12 September 2026. The decision manifest is `05-phase2/apra/apra-rse-identity-decisions.2026-09-07.json`; the application receipt is `05-phase2/apra/apra-rse-identity-receipt.2026-09-07.json`.

The resulting canonical state contains:

- 37 verified RSE organisation entities;
- 37 unique APRA RSE registration identifiers;
- 37 unique ABNs;
- 37 human-create identity resolutions and evidence links;
- 37 accepted and zero open APRA identity-review items;
- no entity missing either required external identifier and no identifier reused across entities.

The post-adjudication report is `05-phase2/apra/apra-pilot-post-adjudication-report.2026-09-07.md`, with a machine-readable JSON companion. Names remain labels and potential alias evidence, never automatic identity keys.

## Completed: RSE licensee governance

The 35 scoped RSE licensees/trustees and 37 trustee-to-RSE relationships were ingested, reviewed and established canonically on 12 September 2026. The resulting database has 72 APRA institutional entities: 37 RSEs and 35 RSE licensees.

Every scoped RSE has exactly one verified `RESPONSIBLE_FOR` relationship from its licensee, qualified with role `RSE trustee/licensee`. Thirty-three licensees are responsible for one scoped RSE. Avanteos Investments Limited and Commonwealth Superannuation Corporation are each responsible for two. All 37 relationships carry a workbook evidence link and no governance review remains open.

`RESPONSIBLE_FOR` is deliberate. APRA’s workbook establishes trusteeship and licence responsibility, but does not identify any separately contracted day-to-day administrator. Encoding `ADMINISTERS` would overstate the source.

Artifacts:

- `05-phase2/apra/apra-licensee-identity-decisions.2026-09-07.json`
- `05-phase2/apra/apra-licensee-identity-receipt.2026-09-07.json`
- `05-phase2/apra/apra-trustee-responsibility-decisions.2026-09-07.json`
- `05-phase2/apra/apra-trustee-responsibility-receipt.2026-09-07.json`
- `05-phase2/apra/apra-rse-governance-report.2026-09-07.md`

## Completed: MySuper products and offerings

The product boundary is settled in [[MySuper_product_model]]. A MySuper product is a top-level `product` entity with subtype `mysuper_product`, identified by the APRA Product Unique Identifier. An RSE makes a product available through a verified `OFFERS` relationship.

The 50 products and 50 RSE-to-product relationships were ingested, reviewed and established canonically on 12 September 2026. All Product Unique Identifiers are present and unique. Every product has exactly one offering RSE in the current snapshot, all 37 scoped RSEs are represented, all 100 canonical records have workbook evidence links, and no product review remains open.

The source distribution is 37 Generic, 11 Large Employer and 2 Material Goodwill products. Thirty RSEs offer one product, five offer two, one offers three and one offers seven.

The source date is stored as an `as_of` qualifier. No authorisation start date is invented. The workbook's trustee columns do not by themselves create a direct trustee-to-product `RESPONSIBLE_FOR` relationship, and employer name and ABN fields are not persisted.

Artifacts:

- `00-governance/MySuper_product_model.md`
- `05-phase2/apra/apra-mysuper-product-identity-decisions.2026-09-07.json`
- `05-phase2/apra/apra-mysuper-product-identity-receipt.2026-09-07.json`
- `05-phase2/apra/apra-mysuper-product-offer-decisions.2026-09-07.json`
- `05-phase2/apra/apra-mysuper-product-offer-receipt.2026-09-07.json`
- `05-phase2/apra/apra-mysuper-product-report.2026-09-07.md`

## Completed: reform, event and document-evidence spine

The authoritative source-package workflow is implemented and the first 2021/2026 reform spine was applied to PostgreSQL on 14 September 2026. Every package is hash-locked, validates page-specific terms, archives the source content-addressably and stores the extracted anchor text used by the assertion.

The canonical additions are:

- two reform entities: the 2021 enacted performance-test measure and the still-proposed 2026 strengthening process;
- one reusable scheme entity: the Annual Superannuation Performance Test;
- Australian Treasury and APRA as source-identified organisations;
- nine events: Royal Assent, initial MySuper application, regulation-making, whole-instrument commencement, methodology commencement, consequence-rule commencement, APRA's first test results, and the 2026 consultation opening and closing;
- five reform-spine relationships: `ESTABLISHES`, `ADMINISTERS`, `IMPLEMENTS`, `RESPONSIBLE_FOR` and `PROPOSES_CHANGE_TO`;
- 27 searchable, extracted-text evidence anchors across the reform source snapshots.

The 2026 consultation remains `proposed`. Its event attributes explicitly state that no final policy outcome has been observed, and the consultation paper's own warning that its proposals were not government-approved or law is preserved in the archived page evidence.

APRA's 2021 dashboard supports the aggregate outcome metrics. The companion workbook independently supports the 80 row-level outcomes (67 pass, including four short-history passes; 13 fail). The result workbook contains names but no Product Unique Identifier or RSE registration number, so it has not been automatically attached to products.

The official 30 August 2021 APRA register supplies the missing contemporaneous Product Unique Identifiers. The workspace owner approved all 80 mappings on 20 September 2026: 74 unique exact normalized fund-and-product-name mappings and six explicitly reviewed same-fund, same-product-type label variants.

Application reused 41 existing PUI-identified products, created 39 historical product entities and created 80 verified `test_result` events. The events retain 67 passes, 13 failures and four short-history `Pass*` outcomes. Every event has exactly one tested-product link, one 2021 reform link and one row-level evidence link. The six label variants retain medium confidence; the 74 exact-name mappings retain high confidence. Current-register absence remains uninterpreted, and no closure, merger, transfer, successor or historical offering relationship was inferred.

The registered 2021 regulations and explanatory statement now provide the operational consequence layer. Structured event attributes record the 31 August assessment deadline, the core `-0.005` threshold, the short-history condition, the prescribed fail notice and APRA's reopening condition. Legal attribution is deliberately split: the Act creates the prohibition on accepting new beneficiaries after two consecutive failures; regulations 9AB.19–9AB.20 prescribe the notice and reopening rules. APRA has a dated `IMPLEMENTS` relationship to the 2021 reform with the regulations' commencement event as its basis.

Artifacts:

- `05-phase2/reform/source-packages/*.package.json`
- `05-phase2/reform/*-decisions.json` and `*-receipt.json`
- `05-phase2/reform/apra-2021-to-current-product-crosswalk.md`
- `05-phase2/reform/apra-2021-identifier-continuity.json`
- `05-phase2/reform/apra-2021-identifier-continuity.md`
- `05-phase2/reform/apra-2021-product-continuity-checkpoint.2026-09-17.md`
- `05-phase2/reform/apra-2021-result-product-identity-decisions.2026-09-20.json`
- `05-phase2/reform/apra-2021-historical-product-entity-{decisions,receipt}.2026-09-20.json`
- `05-phase2/reform/apra-2021-product-result-event-{decisions,receipt}.2026-09-20.json`
- `05-phase2/reform/apra-2021-product-results-report.2026-09-20.md`
- `05-phase2/reform/reform-subgraph-report.2026-09-14.md`
- `05-phase2/reform/regulations-consequence-report.2026-09-14.md`

## Completed: 2026 actor-position pilot

The component-level position architecture is implemented and live in PostgreSQL. The 2026 reform has four canonical components, and five public institutional submissions contribute 18 verified, page-anchored claims. The pilot spans an industry/member peak body, a professional actuarial body, an investment-and-climate advocacy network, a consumer organisation and one joint accounting-profession position.

Claims retain `supports`, `opposes` and `conditional` stances, their stated reasons and the submission event that carried them. Two unaddressed National Seniors components remain absent rather than being encoded as neutral or opposed. The jointly authored CPA Australia/CA ANZ position is one time-bounded arrangement, avoiding false double-counting.

All five source PDFs are hash-locked and archived. Each entity, event, submission relationship and claim was applied through an approved transactional review batch; 18 claim-evidence links exist and the review queue is closed.

Artifacts:

- `01-ontology/schemas/reform_component.schema.v0.1.0.json`
- `01-ontology/schemas/claim.schema.v0.1.0.json`
- `05-phase2/reform/performance-test-components-2026.json`
- `05-phase2/reform/submission-position-pilot.v0.1.0.json`
- `05-phase2/reform/source-packages/*performance-test-submission-2026.package.json`
- `05-phase2/reform/pilot-2026-submissions/*-decisions.json` and `*-receipt.json`
- `05-phase2/reform/submission-position-pilot-report.2026-09-14.md`

## Completed: public-submission coverage register

The dated coverage layer separates discovery, staging and canonical ingestion. As of 16 September 2026 it records five canonically ingested submissions, nine additional acquired and hash-locked submissions awaiting human review, one officially confirmed submission without a located public copy and three selected `not_located` search leads. The two earlier access exceptions were resolved through user-supplied browser downloads. The register does not claim to be Treasury's submission universe.

The register validator cross-checks both canonical `ingested` entries and staged `review_proposals` entries against their linked batch packages, including package ID, canonical document URL and SHA-256. A deterministic import queue exposes review, access-resolution and follow-up actions but cannot create or approve claims.

Artifacts:

- `01-ontology/schemas/submission_coverage_register.schema.v0.1.0.json`
- `05-phase2/reform/submission-coverage-register.2026-09-16.json`
- `05-phase2/reform/submission-import-queue.2026-09-16.json`
- `05-phase2/reform/submission-coverage-report.2026-09-16.md`

## Completed: nine-source position expansion

Nine additional official institutional PDFs were acquired, hash-locked, visually reviewed and resolved through the full entity → event → relationship → claim workflow. The expansion added seven entities, nine submission events, nine `SUBMITS_TO` relationships, 33 component-position claims and 39 claim-evidence links. Rest was matched to its existing identity and AustralianSuper reused its APRA-backed RSE identity, avoiding duplicate organisations.

At completion of the submission expansion, PostgreSQL contained 139 entities, 23 events, 105 relationships and 51 claims. The subsequently applied historical product results bring the current totals to 178 entities and 103 events while relationships and claims remain 105 and 51. The full 14-submission claim set has 17 `supports`, 24 `conditional` and 10 `opposes` positions. All 59 expansion decisions were applied; the canonical review queue has no open item.

The access-completion packages were reprocessed with policy-document adapter `0.3.0` so claims can retain every supporting page when their reasons span multiple pages. The 13 replaced `0.2.0` queue items and source records remain in the audit trail with `superseded` status; the corrected 13 proposals account for the current open items.

ASFA and AustralianSuper were excluded from the initial seven-source manifest because their hosts blocked automated acquisition. The user's browser-downloaded copies are represented in the separate, linked access-completion batch.

Artifacts:

- `05-phase2/reform/submission-position-expansion.v0.1.0.json`
- `05-phase2/reform/submission-position-expansion-report.2026-09-16.md`
- `05-phase2/reform/submission-position-access-completion.v0.1.0.json`
- `05-phase2/reform/submission-position-access-completion-report.2026-09-16.md`
- `05-phase2/reform/build_submission_expansion_packages.py`
- `05-phase2/reform/build_submission_access_completion_packages.py`
- `05-phase2/reform/source-packages/{aic,asfi,ceig,cfa-australia,conexus,rest,riaa}-performance-test-submission-2026.package.json`
- `05-phase2/reform/expansion-2026-submissions/*-decisions.json` and `*-receipt.json`
- `05-phase2/reform/submission-ingestion-completion-checkpoint.2026-09-17.md`

## Exit audit

The repeatable Phase 2 exit audit passed all 10 implementation checks on 21 September 2026. It verifies the frozen ontology hashes, explicit validation exception, closed review queue, source-snapshot metadata, 51-claim evidence coverage, the 80-outcome corpus, PUI uniqueness and approved historical-identity receipts. The result is `pass_with_documented_validation_exception`, not an inter-coder agreement claim.

The historical outcome/continuity read model is now implemented for CLI, the dormant local MCP contract and Obsidian. Its checked payload contains 80 products, 67 passes, 13 failures, four `Pass*` outcomes, 41 PUIs present in the current snapshot and 39 not present. The latter remain uninterpreted. A separate 39-item lineage research register requires official dated evidence before any closure, merger, transfer, rename or successor event can be proposed.

Artifacts:

- `04-validation/phase-2-exit-audit.2026-09-21.{json,md}`
- `05-phase2/reform/apra-2021-historical-product-lineage-research.2026-09-21.json`
- `06-phase3/contracts/historical-product-outcomes.v0.1.0.schema.json`
- `06-phase3/contracts/examples/historical-product-outcomes.2026-09-20.json`
- `07-obsidian/generated/applications/`

Follow-on work has moved to the Commonwealth procurement/consulting adapter scope and the still-paused deployment gates. Agreement and procurement patterns must remain descriptive until alternative explanations and coverage limits have been assessed.
