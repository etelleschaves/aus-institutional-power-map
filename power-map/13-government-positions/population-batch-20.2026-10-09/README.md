# Approved SA and NT position descriptions

9 October 2026

Your **C1-C10 approval is applied**. The [combined catalogue](catalog.json) contains **661 descriptions: 604 identifiable descriptions and 57 pools**. This batch adds 19 bounded source descriptions and records three corroborating observations in the [application ledger](application-ledger.json). It preserves all 642 inherited descriptions unchanged.

The [approval record](approval.json) records your instruction separately from the assistant's recommendations in P's review role. The [chart supplement](../sa-nt-chart-supplement.2026-10-09/README.md) remains frozen, including its historical pending-approval wording. This application supersedes only the approved dispositions, not its source observations or remaining limits.

## What was applied

The 19 additional descriptions have IDs gpo-0643 through gpo-0661. These IDs identify research descriptions, not newly created or necessarily distinct enduring offices. The repeated C7/C8 references to C1-C6 candidates are applied once, not counted as a second set of admissions.

| Position ID | Source description | Analytical template |
|---|---|---|
| gpo-0643 | Director, Office of the Chief Executive | unit_director |
| gpo-0644 | Deputy Chief Executive, Economic and Infrastructure | deputy_agency_head |
| gpo-0645 | A/Deputy Chief Executive, Social and Intergovernmental Relations | deputy_agency_head |
| gpo-0646 | Deputy Under Treasurer | deputy_agency_head |
| gpo-0647 | Chief Operating Officer | chief_operating_officer |
| gpo-0648 | Chief Services Officer / Chief Data Officer | unclassified_public_position |
| gpo-0649 | Executive Director, Revenue, Economics & Policy | branch_head |
| gpo-0650 | Territory Coordinator | unclassified_public_position |
| gpo-0651 | General Manager Strategic Projects | unclassified_public_position |
| gpo-0652 | General Manager Office of the Territory Coordinator | unclassified_public_position |
| gpo-0653 | Deputy CEO, Strategic and Corporate Services | deputy_agency_head |
| gpo-0654 | Deputy CEO, Policy, Reform and Regions | deputy_agency_head |
| gpo-0655 | Chief Parliamentary Counsel | parliamentary_counsel |
| gpo-0656 | Deputy Under Treasurer (Economic and Revenue) | deputy_agency_head |
| gpo-0657 | Deputy Under Treasurer (Finance and Performance) | deputy_agency_head |
| gpo-0658 | Executive Director (Economic) | unit_director |
| gpo-0659 | Executive Director (Finance) | unit_director |
| gpo-0660 | Executive Director (Budget and Strategy) | unit_director |
| gpo-0661 | Director Executive Services | unit_director |

The institutional context for each row, exact source references and printed dates are retained in the catalogue and ledger. Existing departmental head descriptions are not duplicated.

### Three corroborations without rewriting history

| Decision | Existing description | Accepted observation |
|---|---|---|
| C2 | gpo-0244 Chief Operating Officer | The later SA Premier and Cabinet chart publishes the full label. |
| C5 | gpo-0248 Director, Accounting and Financial Services | The SA Treasury chart pairs Director with Accounting & Financial Services. |
| C6 | gpo-0249 Executive Director, Budget and Performance | The SA Treasury chart pairs Executive Director with Budget & Performance. |

These are the three `accept_corroborating_observation` entries in the application ledger. They do not create positions, append evidence to frozen rows, silently normalize ampersands or certify continuity. Historical broad `review_status` remains unchanged; acceptance is claim-specific.

## Questions that remain open

**C3 retains its hold.** The historical policy Executive Director description, gpo-0245, remains intact. A policy-unit label does not establish the newer chart's Executive Director post, its abolition or a successor.

C1 does not allocate the historical unscoped deputy to either later scoped deputy description. C4 does not convert separate later deputy and COO boxes into a historical split. The original combined description and its **Acting qualification on the deputy component** are preserved; the DPC **A/** prefix is retained literally and unexpanded.

C9's six CMC descriptions remain **undated**. C10's 2022-to-2025 comparisons remain comparisons, not rename, succession or creation findings. No individual identity outcome or permanent alias is approved.

The **R10 and R11 holds remain unchanged**: the shadow Assistant Treasurer classification and shared committee-secretariat allocation still require separate evidence or a reviewed rule. The four SA/NT visual-access holds are closed for the supplied bytes and inspected pages, not for every possible chart edition or source.

## Classification and coverage

No new role template, institutional context or schema is introduced. Four descriptions use the existing **unclassified_public_position** placeholder:

- gpo-0648 Chief Services Officer / Chief Data Officer, retained as one compound source description.
- gpo-0650 Territory Coordinator.
- gpo-0651 General Manager Strategic Projects.
- gpo-0652 General Manager Office of the Territory Coordinator.

Their descriptions are accepted while classification remains pending. Territory Coordinator retains an unknown function facet; its department link is chart context, not an employment or statutory-status finding. Its `office` form, and other rows' `organisational_job` form, are descriptive bookkeeping only.

The explicit scoped Director descriptions use the existing `unit_director` template where a branch or division rank is not established. All classifications remain analytical proposals, not certified grades, powers or hierarchy.

There are **217 templates, 96 mechanically used**, and **270 institutional contexts**. First use of the unclassified placeholder places four rows in the existing professional family, but does not amount to substantive professional/operational workforce research. Political staff, military justice, diplomacy and joint/inquiry arrangements remain wholly unpopulated families; professional/operational coverage remains substantively unfinished.

Only the SA public-administration, NT public-administration and NT oversight cells receive additional position/source references. Parliamentary Counsel's inherited template places it in the oversight domain for indexing; this is not a finding of oversight powers. Coverage stays **100 sampled, 372 not surveyed and eight route-only cells**, with no completeness denominator.

## Evidence and dates

Four [source adapters](source-adapters.json) bring previously inspected PDF observations into the catalogue: SA Premier and Cabinet, SA Treasury, NT CMC and the selected NT Treasury report pages. They preserve source and render hashes, page scope and dates. The 2022 NT Treasury PDF stays historical comparison evidence, not a fifth catalogue addition or a second admissions batch.

The earlier inspection date is 9 October 2026. The same day's application does not claim another read. Printed chart dates remain 10 September 2026, 14 September 2026 and 30 June 2025; CMC remains undated. The NT annual report was inspected only at its cover and chart page, not in full. No printed date becomes a position-validity date or certifies current establishment.

The catalogue has **667 source observations**: 532 HTML reads, seven PDF reads, 112 unavailable routes and 16 discovery-only observations. These are observation counts, not unique publications. The source files remain in the frozen supplement; normalized catalogue records contain no holder names or contact values.

## Verification and boundaries

The [manifest](batch-manifest.json) binds dependencies and counts, including all nested PDF and image evidence. The [verification receipt](verification.json) records the completed checks. The [assembler](assemble_batch.py) reproduces additions, adapters and catalogue on standard output, without file, network or database writes. The [validator](validate_batch.py) and [tests](test_batch.py) check exact approved targets, inherited data, source scopes, mappings, dates, evidence hashes and continuing holds.

The [preservation baseline](preservation-baseline.json) covers **27 earlier receipts, 392 recorded package files and five canonical files**, including the supplement's 11 nested source/render files. Only the mutable government-positions navigation README changes outside this new package.

Canonical ontology v0.3.0 and local catalogue schema v0.1.1 remain unchanged. There are no holders, authority edges, aliases, identity decisions, database writes, canonical import, outreach or MCP deployment. Further classification research, broader jurisdictions and mechanisms, and the remaining coverage gaps are separate next steps, not automatic consequences of this approval.
