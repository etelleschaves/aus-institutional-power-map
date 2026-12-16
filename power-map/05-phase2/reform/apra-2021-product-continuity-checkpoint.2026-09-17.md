# APRA 2021 product-continuity checkpoint

**Checkpoint date:** 17 September 2026  
**Status:** Identifier-bearing source captured; 80 non-canonical candidates ready for identity review  
**Canonical links created:** 0  
**MCP activation and deployment:** Paused

> **Subsequent disposition — 20 September 2026:** The workspace owner approved all 80 mappings. The governed application reused 41 existing products, created 39 historical products and created 80 verified product-level `test_result` events. See `apra-2021-product-results-report.2026-09-20.md`. This checkpoint retains the pre-approval state for audit history.

## Outcome

APRA's official 30 August 2021 register supplies Product Unique Identifiers for the MySuper products listed immediately before the first performance-test results were published on 31 August 2021. The source is hash-locked, registered in the canonical evidence store and joined to the results workbook for review.

The join produces a candidate for every one of the 80 result rows:

| Candidate basis | Rows | Review status |
| --- | ---: | --- |
| Exact normalized fund and product name resolves to one deduplicated PUI | 74 | Human review required |
| Exact normalized fund plus unique APRA product type, with a different product label | 6 | Closer human adjudication required |
| Unresolved | 0 | — |

Names remain evidence, not identifiers. The workflow therefore creates no canonical result-to-product link before review, even for the 74 exact-name candidates.

## Source controls

- Historical register: 93 rows, 87 unique Product Unique Identifiers and 71 RSE registrations.
- Six excess register rows are repeated employer rows for one Large Employer product; deduplication is by PUI and conflicting identity fields cause a hard failure.
- Historical results: 80 product rows, comprising 67 passes and 13 failures.
- Current register: 50 rows and 50 unique Product Unique Identifiers.
- Candidate PUIs still present in the current register: 41.
- Candidate PUIs absent from the current register: 39.

Absence from the current register is not treated as evidence of closure, merger, transfer or succession. Those are separate temporal claims requiring event evidence.

## Evidence

- Historical register SHA-256: `ddc017281d1785fd2ff3dded6383aae621db1bab83afa03f90c94ba1b619de48`
- Historical results SHA-256: `19d93509ac962bbda8ea499add073c44512f9894a1d99dc8eeefbdfa7f555a27`
- Current register SHA-256: `f6370e6781be9b8d1e9c31feb77d0aaf31af2f28242f7efa06ae5067609e5740`
- Evidence source: `src-snapshot-ddc017281d1785fd2ff3dded6383aae6`
- Snapshot: `snap-ddc017281d1785fd2ff3dded6383aae6`
- Full candidate report: `apra-2021-identifier-continuity.json` and `apra-2021-identifier-continuity.md`

## Next controlled action

Review the 80 candidate mappings as a bounded batch, paying particular attention to the six label variants. Only after explicit approval should the system create the historical `test_result` events and link each event to its accepted product PUI. The 39 current-register absences should remain uninterpreted until separate succession evidence is acquired.
