# AusTender MAS Panel pilot capture and proposal review

**Scope:** `commonwealth-mas-panel-contract-notices-fy2025-26`  
**Generated:** `2026-09-21T15:35:45Z`  
**Snapshot:** `snap-94f3aa7a57d42b4c8780a3ac04569c25`  
**SHA-256:** `94f3aa7a57d42b4c8780a3ac04569c25429968f9b7a2062533183f7ac6bd86ec`

## Captured population

| Measure | Count or value |
|---|---:|
| Contract rows | 1028 |
| Unique CN IDs | 1028 |
| Agency source names | 104 |
| Supplier ABNs | 217 |
| Supplier source names | 453 |
| Reported notice value total (AUD) | 361662797.32 |

All 1,028 source rows have one draft contract-event proposal and one draft `PROCURES_FROM` relationship proposal. No proposal is canonical.

## Identity review

| Recommendation | Count |
|---|---:|
| create_after_human_review | 217 |
| hold_name_only_create_review | 103 |
| hold_name_only_match_review | 1 |

The source contains 110 ABNs with more than one supplier-name spelling. It also contains 1 normalized supplier name linked to more than one ABN. ABN controls identity; names remain reviewable source aliases.

Agency proposals remain name-only because the export contains no agency identifier. Exact name matches are candidates for review, not automatic matches.

## Physical schema findings

The table begins on row 11 of `Contract Notice by Standing Off` and has 16 populated columns. The report criteria are All Active and Retired Agencies, Publish Date from 1 July 2025 through 30 June 2026, and standing offer `SON3751667`.

The export does not include row-level publish date, consultancy indicator, amendment state, agency identifier, UNSPSC code, cancellation status, confidentiality fields, options, or maximum end date. The adapter leaves those values unavailable instead of inferring them.

## Interpretation boundary

`PROCURES_FROM` will mean only that the official report states a contractual relationship. Reported value is notice value, not actual spending. Neither the event nor the relationship establishes lobbying, influence, endorsement, value for money, or institutional capture.

## Next approval gate

Review and approve or revise the 321 organisation identity decisions first. Contract events and relationships remain held until both endpoints have canonical identity decisions.
