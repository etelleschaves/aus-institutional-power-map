# P — shared-appointee local acceptance review

**Completed:** 3 October 2026  
**Reviewer codename:** P  
**Actual actor:** Assistant, agent-assisted review; not an independent human reviewer  
**Verdict:** Accept the bounded local version 0.2.0; no blocking findings  
**Authority:** User's explicit “All approved D1-D8”, recorded separately in the [approval artifact](../../../../06-phase3/appointments-overlap-approval.2026-10-01.json)

## Outcome

The approved local analytical view is implemented. Its matrix, pair-specific timelines and evidence inspection answer the bounded question in D1–D8 without adding a canonical relationship. Results carry `computed_declared_term_overlap` and `canonical_record: false`. Existing Reviewed/Held workflows remain available, and P-01 is closed. No additional user authorization or independent human signature is asserted by this review.

The exact pinned input remains SHA-256 `2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38`. The original proposal and all 26 prior review-packet files remain unchanged; a successor approval and this release record document what happened next.

## D1–D8 acceptance

| Decision | Implementation and evidence checked | Result |
| --- | --- | --- |
| D1 — Population | Builder pins the original model. All 36 reviewed rows, 33 people and five bodies remain; six holds, 18 queue items and two vacancies are preserved outside computation. All 42 occupied source rows were revisited in browser regression. | Pass |
| D2 — Exact person | The Python builder pairs only identical canonical person IDs. Search does not create identity. Synthetic same-name/different-ID records create no pair; Gina and John reconcile to their existing backing records. | Pass |
| D3 — Distinct bodies | Canonical body-arrangement IDs, not names or contextual parent organisations, determine pair endpoints. Same-body multiple-role fixtures and Andrea Laing produce no self-loop. | Pass |
| D4 — Declared time | Inclusive intersections preserve original terms, full intersections and clipped query intervals. Positive examples and before/start/end/after boundaries pass. One-day, disjoint, leap-day, invalid, reversed, unknown and sentinel cases are covered. | Pass |
| D5 — Counting | Four counts are separately labelled. Multiple roles preserve witnesses while unioning coverage; adjacency joins no missing day. Fixtures distinguish two people on one body pair and non-simultaneous three-body windows. | Pass |
| D6 — Derived status | Strict inventory/response schemas reject unexpected fields, duplicate body IDs and canonical-status promotion. Model/provenance/witness drift is rejected by the Python query validator. UI labels input verification/confidence separately; no score or graph predicate is added. | Pass |
| D7 — Presentation | Matrix and exact-date text accompany timelines. Both result pairs expose the correct person/event/membership/body evidence groups and both backing rows. Body/date/person controls, honest empty/error states, keyboard focus and 375px/320px layout pass. | Pass |
| D8 — Local delivery | Explicit approval is recorded against the preserved proposal. Offline tests, row regression and this review are complete. The build/browser have no database or network query path; no deployment or canonical mutation occurred. P-01 is corrected. | Pass |

## Independently checked examples

Gina Cass-Gottlieb's reviewed ACCC term (21 March 2022–20 March 2027) intersects the PSB term (1 August 2023–31 July 2028) over **1 August 2023–20 March 2027**. John Lonsdale's APRA term (31 October 2022–30 October 2027) intersects his PSB term (1 November 2022–30 October 2027) over **1 November 2022–30 October 2027**. These are recorded declarations, not proof of actual service for the entire interval.

At 1 October 2026, each of the four count categories is two; three distinct bodies are represented in those results. A 2026 calendar-year query clips each effective interval to 1 January–31 December without changing full terms. Andrea's same-body roles and Jenny Wilkinson's held dates contribute no cross-body witnesses.

## Verification record

- [Test verification](test-verification.json): 216 Python tests, PostgreSQL enabled only against `maw_aus_phase1_verify`, zero skips; 13 JavaScript tests, zero skips. The parity test compares 19 production and six synthetic cases across the two query implementations. [Python output](python-tests.txt) · [JavaScript output](javascript-tests.txt).
- [Analytical browser acceptance](overlap-browser.2026-10-03/overlap-browser-acceptance.json): seven scenario groups covering both results and all their displayed record-specific evidence; zero JavaScript errors and zero automatic HTTP(S) requests.
- [Baseline browser workflows](baseline-browser.2026-10-03/browser-verification.json): seven workflow checks passed offline.
- [Expanded row-by-row regression](record-browser-regression/browser-acceptance.json): eight scenario groups, 42 rows, 144 term-boundary checks, 130 row-evidence cards and 110 unique canonical-note targets. This reuses the preserved prior review harness; it does not rewrite the prior review.
- [Frozen evidence audit](frozen-data-audit.2026-10-03/data-acceptance.json): 95 input files, all seven archived-source hashes, 111 evidence anchors, 3,193 generated notes plus their manifest and protected research notes verified. All 17 reference-only sources remain reference-only. This reused audit's `application_changed: false` describes its read-only audit operation, not the whole implementation.
- Final visual acceptance: [desktop comparison](overlap-browser.2026-10-03/shared-panel.png) and [mobile inspector](overlap-browser.2026-10-03/shared-mobile.png). An initial resized screenshot showed a repeated paint fragment; DOM inspection found only one inspector and the correct two backing records. A fresh 375px render and final keyboard-driven captures were clean. The test now reloads at each target size before final captures. Earlier diagnostic captures remain preserved, not designated accepted release screenshots.

P-01 regression specifically checks Kate Symons and Lynne Pezzullo: ordinary date conflicts do not show the 2099-specific message. Jenny Wilkinson retains the sentinel warning, and Held date controls remain disabled. No held row was promoted or released.

## Limits and next gate

This is an implementation/evidence-wiring review against a frozen corpus. No fresh substantive research, live source availability check, whole-of-government coverage audit or claim of independently verified actual concurrent service is made. Evidence registration remains distinct from the canonical input records' review status. The Python schema and integrity checks validate generated inventory at build/query time; the browser consumes that embedded generated inventory, not arbitrary uploads.

No canonical database connection or write, source acquisition, population extension, identity resolution, hold release, hosted registry change, HTTP service or MCP deployment occurred. Regression tests used a separate verification database, not the canonical store. Approval was for this local delivery only. The next substantive extension needs its own scope; MCP and HTTP deployment remain paused.

[Release verification](release-verification.json) and the [release lock](overlap-release-lock.json) preserve exact code, data, documentation and acceptance artifacts as a successor packet. Mutable working files are archived under `reviewed-release/`; future authorized work must not rewrite this historical acceptance.
