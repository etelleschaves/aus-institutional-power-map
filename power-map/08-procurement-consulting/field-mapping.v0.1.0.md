# AusTender procurement pilot field mapping

**Version:** 0.1.0  
**Status:** Physical schema captured and adapter-locked  
**Date:** 21 September 2026  
**Snapshot:** `snap-94f3aa7a57d42b4c8780a3ac04569c25`  
**SHA-256:** `94f3aa7a57d42b4c8780a3ac04569c25429968f9b7a2062533183f7ac6bd86ec`

## Captured report

- Worksheet: `Contract Notice by Standing Off`
- Title: `Contract Notice by Standing Offer`
- Header row: 11
- Data rows: 1,028
- Unique Contract Notice IDs: 1,028
- Criteria: All Active and Retired Agencies; Publish Date from 1 July 2025 through 30 June 2026; all values and categories; `SON3751667`

## Physical source-to-canonical mapping

| Source column | Canonical destination | Observed type | Rule |
| --- | --- | --- | --- |
| `Agency` | Organisation identity candidate and `contracting_entity` participant | text, required | No agency identifier is exported. Every agency identity remains a name-only human decision. |
| `SON ID` | `attributes.SON_ID` and relationship qualifier | text, required | Must equal `SON3751667`. |
| `SON Title` | Event attribute | text, required | Must equal `Management Advisory Services (MAS Panel)`. |
| `SON Procurement Method` | Event attribute | text, required | Preserve source vocabulary. |
| `CN ID` | Event external key and `attributes.CN_ID` | text, required, unique | Must match `CN` plus digits. Never derive it from a URL or row number. |
| `Supplier Name` | Supplier source name and dated alias candidate | text, required | Preserve every spelling. A name cannot override an ABN. |
| `Supplier ABN` | Supplier organisation identifier | 11-digit text, required in captured file | Validate the Australian ABN checksum. Missing or malformed values remain name-only review candidates in fixtures and future drift. |
| `Description` | Event description | text, required | Preserve source text. Do not classify influence from wording. |
| `Category` | `attributes.category_label` | text, required | The export supplies a category label, not a separate UNSPSC code. |
| `CN Procurement Method` | Event attribute | text, required | Preserve source vocabulary. |
| `Agency Ref. ID` | Event attribute | text, optional | Nine captured rows are blank. This is not treated as an agency identity key. |
| `Start Date` | Event date and relationship `valid_from` | Excel date, required | Serialize as ISO date. |
| `End Date` | Event end date and relationship `valid_to` | Excel date, required | Must not precede the start date. |
| `Value (AUD)` | Event attribute and relationship qualifier | integer or decimal, required | Store as a two-decimal string. It is reported notice value, not actual expenditure, payment, revenue or profit. |
| `Panel Arrangement` | Event attribute | text, required | Must equal `Yes`. |
| `Panel ID` | Event attribute | text, required | Must equal `PNL2429`. |

## Observed controls

| Measure | Result |
| --- | ---: |
| Agency source names | 104 |
| Supplier ABNs | 217 |
| Supplier source-name spellings | 453 |
| Supplier ABNs with more than one name spelling | 110 |
| Normalized supplier names linked to more than one ABN | 1 |
| Missing supplier ABNs | 0 |
| Malformed or checksum-invalid supplier ABNs | 0 |
| Missing agency reference IDs | 9 |
| Reported notice value total | AUD 361,662,797.32 |
| Minimum reported notice value | AUD 10,000.00 |
| Maximum reported notice value | AUD 14,620,055.45 |
| Contract start range | 15 November 2021 to 12 January 2027 |
| Contract end range | 30 June 2023 to 30 August 2031 |

## Fields not exported

The workbook does not contain row-level publish date, consultancy indicator, amendment number or state, agency identifier, UNSPSC code, cancellation status, confidentiality fields, options, or maximum end date.

The report criteria establish that the exported population was filtered by Publish Date, but the row-level date cannot be restated or independently checked from this workbook. A later change in the same `CN ID` can be recorded as a point-in-time snapshot delta. It cannot be labelled an official amendment without another authoritative source exposing amendment identity or sequence.

## Adapter behavior

- Physical headers, sheet name, criteria, panel identifiers, CN syntax, dates and values fail closed on drift.
- Duplicate CN IDs fail closed within one snapshot to prevent double-counting.
- Supplier entities group by checksum-valid ABN; source names remain aliases.
- Agency candidates group only exact normalized source labels and remain human-reviewed because no agency identifier is present.
- Same-name suppliers with different ABNs remain separate.
- Snapshot diffs preserve agency-name changes and both positive and negative value deltas without asserting an official amendment.
- Parsing creates draft review artifacts only. No entity, contract event or `PROCURES_FROM` relationship becomes canonical without an approved review decision.
