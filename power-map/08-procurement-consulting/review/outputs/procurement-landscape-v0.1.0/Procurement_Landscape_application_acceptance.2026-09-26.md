# Procurement Landscape application acceptance

**Prepared:** 26 September 2026  
**Application revision:** `0.1.1`  
**Read-model contract:** `0.1.0`  
**Deployment:** [Owner-private Procurement Landscape Explorer](https://example.invalid/procurement)  
**Technical acceptance:** Pass  
**Coworker acceptance:** Pending review of this exact revision  
**MCP status:** Paused; no MCP process or registration was deployed

## Decision requested

Approve application revision `0.1.1` as a faithful, read-only presentation of the frozen Procurement Landscape `0.1.0` payload. Approval covers the displayed totals, filters, rankings, profiles, contract and relationship drilldowns, evidence presentation, exclusion language and interpretation boundaries. It does not approve the unresolved National Environmental Protection Agency identity, change canonical data or authorise MCP deployment.

## Locked basis

| Item | Locked value |
| --- | --- |
| Frozen read-model SHA-256 | `de3e405d054424d70497c3f93fcbd0e0dfb58844e3a23b6403b9f07e9930ec3e` |
| Site source commit | `b3d374bf129d4bcad5a132af2109c6c419aba2bb` |
| Snapshot date | 26 September 2026 |
| Included notices | 1,023 |
| Canonical relationships | 1,019 |
| Agencies | 103 |
| Suppliers | 217 |
| Categories | 33 |
| Included reported notice value | AUD 359,034,090.22 |
| Held-out notices | 5 |
| Held-out reported notice value | AUD 2,628,707.10 |

## Technical verification results

All 18 deterministic application-data checks passed.

| Check | Expected result | Status |
| --- | --- | --- |
| Frozen payload binding | Projection records the exact frozen payload hash above | Pass |
| Population reconciliation | 1,028 source notices = 1,023 included + 5 held out | Pass |
| Reported-value reconciliation | AUD 361,662,797.32 = AUD 359,034,090.22 included + AUD 2,628,707.10 held out | Pass |
| Highest-value notice | `CN4165863`, AUD 14,620,055.45 | Pass |
| Lowest-value notice | `CN4179004`, AUD 10,000.00 | Pass |
| Highest-value agency | Department of Health, Disability and Ageing; 167 notices; AUD 76,522,394.53 | Pass |
| Highest-value supplier | KPMG; 84 notices; AUD 34,196,690.14 | Pass |
| Active on 30 June 2026 | 707 notices; AUD 284,097,610.67 | Pass |
| Minimum value AUD 1 million | 62 notices; AUD 153,039,621.56 | Pass |
| Start date from 1 July 2025 to 30 June 2026 | 946 notices; AUD 318,982,839.46 | Pass |
| Relationship consolidation | Four relationships each preserve two underlying Contract Notice IDs | Pass |
| Exclusion ledger | Five expected Contract Notice IDs are absent from canonical contracts and present in the open review queue | Pass |
| Contract evidence coverage | All 1,023 included notices have one direct source anchor in the application projection | Pass |

The full Python system suite also passed: 108 tests, with three PostgreSQL-dependent tests skipped under the current test environment. Phase 0 validation passed.

## Performance hardening

The original application embedded the complete procurement projection in the client bundle and produced a large-chunk warning. Revision `0.1.1` now loads the versioned projection from `/data/procurement-landscape.v0.1.0.json` and guards its schema version and reconciliation status before rendering.

| Measure | Result |
| --- | --- |
| Procurement page application chunk | 23,444 bytes |
| Static procurement projection | 2,419,436 bytes |
| Large-chunk build warning | Eliminated |
| Production build | Pass |
| Owner-private deployment | Succeeded |

## Coworker interface review

Sign in to the private explorer and complete these checks in order. Displayed money is rounded to the nearest dollar; locked exact values appear above.

1. Confirm the headline shows 1,023 notices, 103 agencies, 217 suppliers and AUD 359,034,090 reported notice value.
2. Confirm the supplier ranking starts with KPMG: 84 notices and AUD 34,196,690 displayed.
3. Select **Agencies** and confirm Department of Health, Disability and Ageing ranks first: 167 notices and AUD 76,522,395 displayed.
4. Set **Active on** to `2026-06-30`; confirm 707 notices and AUD 284,097,611 displayed.
5. Reset. Set **Minimum value** to `1000000`; confirm 62 notices and AUD 153,039,622 displayed.
6. Reset. Set **Start from** to `2025-07-01` and **Start to** to `2026-06-30`; confirm 946 notices and AUD 318,982,839 displayed.
7. Reset. Search `CN4165863`, open **Contract notices**, select the row and confirm the Department of Industry, Science and Resources, NGAMURU ADVISORY PTY LTD, AUD 14,620,055 and an official source anchor appear.
8. Reset. Search `CN4230040`, open **Agency–supplier network**, select the only edge and confirm its profile preserves both `CN4230040` and `CN4232341`.
9. Open **Method & cautions** and confirm the 1,028 = 1,023 + 5 population equation, all eleven open source records and the reported-value, relationship and influence warnings.
10. Confirm the footer states that a reported contract does not establish lobbying, influence, performance, endorsement or capture.

## Coworker decision

| Field | Entry |
| --- | --- |
| Reviewer |  |
| Reviewed at |  |
| Decision (`approve` or `request_changes`) |  |
| Notes |  |

Approval must refer to site source commit `b3d374bf129d4bcad5a132af2109c6c419aba2bb` and frozen read-model SHA-256 `de3e405d054424d70497c3f93fcbd0e0dfb58844e3a23b6403b9f07e9930ec3e`.
