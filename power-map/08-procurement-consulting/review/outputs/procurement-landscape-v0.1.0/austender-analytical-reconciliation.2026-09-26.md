# AusTender analytical reconciliation

**Dataset:** `commonwealth-mas-panel-contract-notices-fy2025-26`  
**Generated:** `2026-09-26T16:46:49Z`  
**Status:** `pass`  
**Canonical write performed:** `no`  
**MCP deployment performed:** `no`

## Population accounting

| Measure | Count |
|---|---:|
| Original workbook notices | 1,028 |
| Canonical contract events | 1,023 |
| Excluded held notices | 5 |
| Resolved relationship proposals | 1,023 |
| Canonical relationships | 1,019 |
| Approved consolidations | 4 |

The population reconciles as `1,028 = 1,023 included + 5 excluded`. The relationship population reconciles as `1,023 proposals = 1,019 canonical relationships + 4 approved consolidations`.

## Reported notice value

| Measure | AUD |
|---|---:|
| Original workbook | 361662797.32 |
| Canonical included notices | 359034090.22 |
| Excluded held notices | 2628707.10 |
| Canonical relationship qualifiers | 359034090.22 |

Sum of AusTender notice values; not actual expenditure, payment, supplier revenue, profit, savings, or value for money.

## Checks

| Check | Result |
|---|---|
| The archived workbook still matches the registered source snapshot hash. | `pass` |
| Workbook rows, unique notice IDs and event source records describe the same population. | `pass` |
| Every workbook notice ID is represented by exactly one event source record. | `pass` |
| Included and excluded notices partition the complete workbook population. | `pass` |
| Every included notice has one canonical contract-award event. | `pass` |
| Every source notice has one relationship source record. | `pass` |
| Resolved relationship proposals map to the canonical relationship set. | `pass` |
| The source-to-canonical difference is exactly the four approved consolidations. | `pass` |
| The independently re-parsed workbook value equals its registered capture total. | `pass` |
| Event source-record values reproduce the workbook total. | `pass` |
| Included and excluded notice values sum to the workbook total. | `pass` |
| Relationship contract qualifiers reproduce the included event value total without double-counting consolidations. | `pass` |
| Relationship qualifiers retain every included contract notice ID. | `pass` |

## Exclusions

The five held National Environmental Protection Agency notices remain outside the canonical event and relationship populations: `CN4167571`, `CN4219629`, `CN4227710`, `CN4245807`, `CN4248599`.
