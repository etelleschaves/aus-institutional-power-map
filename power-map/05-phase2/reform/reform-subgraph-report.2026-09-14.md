# Performance-test reform subgraph report — 14 September 2026

## Outcome

The first source-derived reform spine is live in the canonical PostgreSQL store. The database now contains 127 entities, five events and 91 relationships. All 223 review items are accepted; none remain open. Fourteen newly ingested anchors contain searchable extracted page or table text, and no `relationship_events` row points to a missing event.

## Canonical reform spine

| Subject | Predicate/event | Object or outcome | Date/status |
|---|---|---|---|
| Your Future, Your Super — annual performance-test reform | Royal Assent | enacted measure | 22 June 2021 |
| Your Future, Your Super — annual performance-test reform | `ESTABLISHES` | Annual Superannuation Performance Test | from 1 July 2021 |
| Australian Prudential Regulation Authority | `ADMINISTERS` | Annual Superannuation Performance Test | from 1 July 2021 |
| APRA | first published test result | 80 products; 67 pass; 13 fail | 31 August 2021 |
| Australian Treasury | `RESPONSIBLE_FOR` | 2026 strengthening process | from 7 May 2026 |
| 2026 strengthening process | `PROPOSES_CHANGE_TO` | Annual Superannuation Performance Test | proposed, not adopted |
| Treasury consultation | opened / closed | consultation window | 7 May–19 June 2026 |

## Evidence controls

- Every PDF package is pinned to an expected SHA-256 and fails if it changes.
- Every PDF proposal is tied to one page locator and required page terms.
- The rendered Treasury page is preserved as a structured semantic capture with capture method and timestamp.
- Events retain structured attributes, participants, reform links and record-evidence links.
- Relationships retain reform context and, where applicable, a verified basis event.
- Search for `risk-adjusted returns` returns the consultation paper's introduction and Box 1 anchor.

## Product continuity boundary

The 2021 APRA workbook provides RSE and product names but no Product Unique Identifier or RSE registration. Exact normalized comparison with the 2026 MySuper register produces 34 candidate pairs: 33 historical passes and one historical failure. Forty-six historical rows are unmatched or ambiguous. These are review leads only; zero canonical product links were created.

## Remaining gap

The next defensible extension is an identifier-bearing historical product source. Without that, the graph can report the 2021 aggregate outcome and expose the name candidates, but it should not claim that a 2021 product is identical to a current product. The next event layer should then add the 2021 regulations and statutory consequences before encoding submissions and actor claims.
