# 2026 submission entity identity review

**Status:** Review-ready; not approved or applied  
**Reviewed:** 16 September 2026  
**Scope:** Eight open organisation identity proposals from the 2026 superannuation performance-test submission expansion

## Recommendation

Approve seven new organisation records and one human match, subject to an explicit approval step. Do not create a second Rest organisation.

| Submission actor | Source identity anchor | Canonical-state finding | Recommended action | Canonical target |
|---|---|---|---|---|
| Australian Investment Council (AIC) | PDF p. 2 identifies the Council and describes it as the national peak body for private capital investment | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-eb7c045e72215735a1e4e4734ed254be` |
| Association of Superannuation Funds of Australia (ASFA) | PDF p. 2 gives the full name and describes ASFA as the peak policy, research and advocacy body | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-f6ced489a66456c29d578c0264050143` |
| Australian Sustainable Finance Institute (ASFI) | PDF p. 1 gives the full name and acronym and describes ASFI as the peak body for sustainable finance in Australia | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-adfa8ff7654655668f51c03d24c66100` |
| Clean Energy Investor Group (CEIG) | PDF p. 1 gives the full name and acronym and describes the group's membership and advocacy role | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-8d7ee6e8cf095546adbf1747dc0cab06` |
| CFA Society Australia | PDF p. 1 names CFA Society Australia and explains its relationship to CFA Institute | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-561f3071c3485b49a2f623ee519cb7f8` |
| The Conexus Institute | PDF p. 1 identifies it as an independent, not-for-profit research institution focused on retirement outcomes | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-2ce5f8b697dc55acb688be5a3fe328a2` |
| Rest Super | PDF p. 1 identifies Rest Super as a superannuation fund | The verified APRA RSE `Retail Employees Superannuation Trust` already exists as `ent-2e3ae33250035cd29e06ab418b25b589` (ABN `62653671394`; RSE `R1000016`) and offers the separate product `REST Super` | Match to existing RSE; retain the product as a distinct entity | `ent-2e3ae33250035cd29e06ab418b25b589` |
| Responsible Investment Association Australasia (RIAA) | PDF p. 1 gives the full name and acronym | No canonical name, alias, official-website identifier, proposed target ID, or competing open identity candidate found | Create | `ent-7d3553f2a9a05615b3f98244c42b123d` |

## Rest adjudication

The original draft proposed creating an organisation named `Rest Super`. That would duplicate the institution already represented by the APRA RSE `Retail Employees Superannuation Trust` while also introducing a name collision with the existing `REST Super` product.

The draft Rest manifest has therefore been revised from `create` to `match`. On eventual application, the human match will:

- link the submission's source record and page-level evidence to the existing RSE;
- add `https://rest.com.au` as the RSE's reviewed official-website identifier;
- add `Rest` as a common-name alias; and
- leave the `REST Super` MySuper product as a separate canonical product connected to the RSE by the existing `OFFERS` relationship.

The candidate uses the source-level alias type `short_name`. The review layer now maps that value to the canonical `common_name` vocabulary, preventing a database constraint failure during a future match or creation.

## Live pre-approval checks

- All eight queue items are still `open` identity items, and all eight source records are still `unmatched` entity proposals.
- The eight proposals are the complete current open identity queue; there are no competing open identity candidates.
- None of the eight official-website identifiers currently belongs to a canonical entity.
- All seven proposed create target IDs are absent from the canonical entity table.
- The Rest match target exists, is verified with high confidence, and has authoritative APRA and ABN identifiers.
- No approval metadata has been added and no canonical database record has been written by this review.

## Decision manifests

| Actor | Draft manifest | Queue item | Recommended state |
|---|---|---|---|
| AIC | `expansion-2026-submissions/aic-performance-test-submission-2026.entity-decisions.json` | `rev-44856b2853ef5e7b8aadf059646fb71c` | Draft create |
| ASFA | `expansion-2026-submissions/asfa-performance-test-submission-2026.entity-decisions.json` | `rev-8de5b608556a595f9d98ad9b6a9cbfd5` | Draft create |
| ASFI | `expansion-2026-submissions/asfi-performance-test-submission-2026.entity-decisions.json` | `rev-dd69eb59c15f5b20887d7d19118441d3` | Draft create |
| CEIG | `expansion-2026-submissions/ceig-performance-test-submission-2026.entity-decisions.json` | `rev-9d6c07e096ae53e9bfd4915929752626` | Draft create |
| CFA Society Australia | `expansion-2026-submissions/cfa-australia-performance-test-submission-2026.entity-decisions.json` | `rev-2ee7530b98d65d33ab3944101320f28b` | Draft create |
| The Conexus Institute | `expansion-2026-submissions/conexus-performance-test-submission-2026.entity-decisions.json` | `rev-b5a9dd3db401514fbee481469ef4f169` | Draft create |
| Rest Super | `expansion-2026-submissions/rest-performance-test-submission-2026.entity-decisions.json` | `rev-5ffe38da275e51b6ac87432bbdcc3f22` | Draft match |
| RIAA | `expansion-2026-submissions/riaa-performance-test-submission-2026.entity-decisions.json` | `rev-d89501d24a325a23a6e8f7295655904a` | Draft create |

## Approval gate

The reviewed disposition is **7 create + 1 match**. The next database-changing operation must remain a separate, explicit action: add named reviewer, approval timestamp, and authorization note to the eight manifests; revalidate the live queue and candidate fingerprints; then apply each approved manifest with explicit confirmation and retain its immutable receipt.
