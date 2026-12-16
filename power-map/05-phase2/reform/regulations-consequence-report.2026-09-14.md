# 2021 regulations and consequence-layer report — 14 September 2026

## Outcome

The as-made 2021 underperformance regulations and their registered explanatory statement are now archived and represented in the canonical PostgreSQL graph. The store contains 127 entities, nine events and 92 relationships. All 228 review items are accepted and none remain open.

The two official PDF snapshots contribute 13 page-anchored evidence records: six from the legal instrument and seven from the explanatory statement. Every source package is pinned to its expected SHA-256 and its declared page terms were validated against the archived bytes before ingestion.

## Event layer

| Event | Date | Stage | Structured effect |
|---|---|---|---|
| Underperformance regulations made | 5 August 2021 | rulemaking | Instrument `F2021L01077` made by the Governor-General and registered |
| Whole instrument commenced | 6 August 2021 | rulemaking | Entire amending instrument commenced under the SIS Act |
| Test methodology took legal effect | 6 August 2021 | implementation | Assessment by 31 August; core pass threshold `>= -0.005`; short-history condition below five whole financial years |
| Consequence rules took legal effect | 6 August 2021 | enforcement | Schedule 2A fail notice; specified electronic subject line; APRA reopening threshold `>= -0.005` for the most recent financial year |

Each event has one resolved participant, one link to the 2021 reform and at least one evidence link. The consequence event has four evidence links spanning the instrument and explanatory statement.

## Institutional relationship

Australian Prudential Regulation Authority `IMPLEMENTS` the Your Future, Your Super annual performance-test reform from 6 August 2021. The relationship is qualified by APRA's annual-assessment, trustee-notification, reopening and combined-product determination functions. Its basis is the verified whole-instrument commencement event; no relationship-basis link points to a missing event.

## Legal attribution boundary

The graph makes two distinct claims:

- The two-consecutive-failure prohibition on accepting new beneficiaries is statutory and comes from subsection 60F(2) of the SIS Act, inserted by the 2021 Act.
- Regulations 9AB.19 and 9AB.20 specify the failed-assessment notice requirements and the performance condition for an APRA reopening determination.

The consequence event therefore stores `new_beneficiary_prohibition_created_by_regulations: false`. This avoids collapsing the Act's coercive consequence and the regulations' operational mechanics into one unsupported assertion.

## Product-continuity boundary

These regulatory records do not resolve the separate identity problem in APRA's historical results workbook. Product-level 2021 outcomes remain unlinked to current products unless an identifier-bearing historical source is acquired.

## Artifacts

- `source-packages/yfys-underperformance-regulations-2021.package.json`
- `source-packages/yfys-underperformance-regulations-explanatory-statement-2021.package.json`
- `yfys-underperformance-regulations-2021.event-decisions.json`
- `yfys-underperformance-regulations-2021.event-receipt.json`
- `yfys-underperformance-regulations-explanatory-statement-2021.relationship-decisions.json`
- `yfys-underperformance-regulations-explanatory-statement-2021.relationship-receipt.json`
