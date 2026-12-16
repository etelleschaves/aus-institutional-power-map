# Shared appointees — declared-term overlap specification

**Version:** 0.1.0 proposed  
**Date:** 1 October 2026  
**Status:** Awaiting explicit user approval to implement locally  
**Companion:** [Machine-readable decision record](appointments-overlap-specification.v0.1.0.proposed.json)  
**Review basis:** [Agent-assisted P acceptance review](../09-appointments-interlocks/review/outputs/browser-p-review.2026-10-01/P_browser_acceptance_review.md)

## Decision requested

Approve the eight decisions below for a local analytical view within the existing appointments browser. Approval would authorize implementation, tests and a local preview only. It would not approve new canonical records, identity decisions, hold releases, additional source capture, registry changes, hosted publishing, HTTP service or MCP deployment.

The review and this specification are preparatory work. Neither is approval of its own recommendations. Implementation has not started.

## Research question

Within this frozen five-page appointments pilot, which distinct bodies share the same reviewed canonical person during overlapping reviewed declared terms, on a selected calendar date or within a selected date window?

The result describes the intersection of two recorded term declarations. It does not prove simultaneous actual service, exercised authority, coordination, influence, capture or a corporate directorship. The view must be named **Shared appointees — declared term overlaps**, not a director network or influence ranking.

## Eight proposed decisions

| ID | Recommendation | Reason and boundary |
| --- | --- | --- |
| D1 — Population | Reuse exactly the approved browser's 36 reviewed rows, 33 people and five body arrangements. Keep six holds and two vacancies visible as exclusions. | No silent population expansion or current-officeholder census. This is one institutional mechanism within the broader power-map architecture. |
| D2 — Person identity | Join only identical canonical person IDs; names are search/display fields. | Gina Cass-Gottlieb and John Lonsdale already have reviewed cross-body identities. A repeated name, including a held name, cannot create a match. |
| D3 — Distinct bodies | Compare distinct canonical body-arrangement IDs. Never merge a body into its contextual parent organisation. | Andrea Laing's acting-chair and ordinary-member rows belong to one body and must not create a cross-body result or self-loop. |
| D4 — Time | Intersect closed, day-precision reviewed intervals. Include both endpoints; retain full and query-clipped intervals separately. | Consistent with the accepted browser. Null, conflicted and sentinel dates are excluded, not treated as infinity. Terms remain declarations rather than proof of tenure. |
| D5 — Counting | Separate unique people, distinct unordered body pairs, person–body-pair results and supporting appointment-row pairs. | Multiple roles or several supporting row pairs must not inflate people or institution counts. Every contributing role and term remains inspectable. |
| D6 — Result status | Return a computed, non-canonical analytical result with provenance, not a new graph relationship or verified causal claim. | Do not insert `SHARES_DIRECTOR_WITH`, `APPOINTS` or any other predicate, or promote input confidence. |
| D7 — Presentation | Add a local person-by-body comparison, pair-specific declared-term timeline and evidence inspector. Keep the existing Reviewed/Held views. | All results must lead to both supporting appointments, their role/date caveats and record-specific evidence. No centrality, influence scores or unexplained edge weights. |
| D8 — Delivery | Build locally only after explicit approval; test and conduct a subsequent acceptance review before any further integration. Include the small P-01 warning-copy correction. | No canonical write or deployment authority is bundled into implementation approval. |

## Frozen input and eligibility

The source is `apps/appointments-browser/data/appointments.v0.1.0.json`, SHA-256 `2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38`, derived from canonical snapshot `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483` dated 1 October 2026.

An eligible backing row must be in `reviewed_rows`, have a canonical person/event/membership triple, identify a scoped body, and retain `MEMBER_OF`, `declared`, `verified`, medium input confidence and the existing reviewed-register-date caveat. Both endpoints must be valid calendar dates with start no later than end. An unexpected incomplete row in this approved input is a build/validation error, not a silent exclusion or invented end date.

Held rows and vacancies stay outside computation. Do not use held name recommendations as canonical people. The six holds remain six source-row exclusions, not six proven absent appointments. Keep their names, reasons and links to the existing Held view. The Monetary Policy Board's seven captured occupied rows versus nine members in the reviewed official evidence remains a visible coverage warning.

An updated snapshot or enlarged population requires a separately scoped successor. The local view must never automatically refresh from the web or live database.

## Query behaviour

- Default: **On date**, explicitly set to snapshot date `2026-10-01`, never silently to today.
- Alternative: **Within window**, with two inclusive ISO calendar dates. A reversed, empty or invalid date range produces an explicit error, not zero results.
- Dates are calendar dates, not instants; no timezone conversion. Use unambiguous human-readable dates in summaries even if the native date field follows the user's locale.
- Person search may match canonical and original source spellings, as the browser does, but never changes identity grouping.
- Body selection: none means all five; one means either endpoint must be that body; two means exactly that unordered body pair. Reject an unknown body or more than two selections. Body selection must not change the underlying cohort totals.
- No new role filter in this first analytical view: role qualifiers are shown in the witnesses, and the existing browser already offers role filtering. This avoids ambiguity about whether one or both endpoints must match a role.
- Preserve separate filter state for the analytical and Reviewed/Held views. An **Open backing appointment** action identifies a particular row, clears incompatible browser filters with an explicit indication and selects that row.
- Zero results must say **No qualifying reviewed declared-term overlap in this selected scope**, not that no institutional overlap exists.

## Interval and aggregation rules

For eligible rows A and B belonging to the same canonical person and different bodies:

`full_start = max(A.start, B.start)`  
`full_end = min(A.end, B.end)`

There is a full declared-term overlap if `full_start <= full_end`. Canonically order body IDs and their corresponding row IDs so A/B and B/A are not duplicate results. Preserve each distinct supporting appointment-row pair once.

For an on-date query D, include the witness only if `full_start <= D <= full_end`; its effective query interval is `[D, D]`. For a window `[Qstart, Qend]`, use `effective_start = max(full_start, Qstart)` and `effective_end = min(full_end, Qend)` and include it only if the effective interval is nonempty. The full interval and both original backing terms remain available in every case. Clipping is a view operation and must not rewrite canonical dates.

Group witnesses by `(person_id, unordered_body_pair)`. Compute the union of effective intervals within that group so overlapping roles cannot double-count coverage. Adjacent day intervals may be joined for calendar coverage only: no unobserved day may be bridged, and all original witnesses and role changes must remain inspectable. Do not merge or replace appointment records. Sort deterministically by canonical IDs and dates.

Headline counts are separately labelled:

1. Distinct reviewed people with at least one qualifying result.
2. Distinct unordered body pairs represented, regardless of how many people support them.
3. Person–body-pair results.
4. Supporting appointment-row pairs.

Do not add an overlap-days score, strength score or influence ranking in version 0.1.0. A future window may contain different pairwise overlaps at different times; it must not be presented as proof that all displayed bodies shared the person simultaneously.

## Proposed result contract

Create a strict, versioned `appointments-declared-overlap` contract during implementation. Each response must carry:

- Schema/version, normalized query, snapshot date/hash, input-model hash and applied-manifest ID/hash.
- Full cohort counts, scoped result counts, six excluded held rows and two vacancies, and the interpretation/coverage warnings.
- Each person's canonical ID; ordered distinct body IDs; grouping key; full and query-clipped witness intervals; union coverage intervals; and contributing row, event and membership IDs.
- Both backing roles, original and reviewed dates, identity reasoning and review caveats.
- Evidence links bound to their actual records through `record_evidence`, preserving source IDs, anchor IDs, locators, source registration status, archive/hash availability and corrected PDF pagination.
- `result_kind = computed_declared_term_overlap` and `canonical_record = false`. Input record verification/confidence stays labelled as input metadata, not as approval or confidence in a new derived claim.

Person-identity evidence, appointment/event evidence, membership evidence and body-context evidence must remain distinguishable. The browser currently unions several kinds of anchors for inspection; that union must not be treated as if every anchor independently establishes both appointments.

## Application layout and local architecture

Extend the existing local browser with a separate **Shared appointees** analytical view, reusing its frozen input, visual language, accessible controls and source-link handling. Keep Reviewed and Held unchanged except for P-01: show the specific 2099 warning only on rows that actually carry that source value; use a general unresolved-date warning otherwise.

The person-by-body comparison shows matching role/term fragments with links to the pair-specific witnesses. Unpopulated cells mean **no eligible reviewed row in this selected scope**, not proven non-membership. On a date, cells share that date; over a window, explicitly explain that displayed fragments need not be simultaneous. The timeline preserves separate role-bearing appointment lanes and highlights only the relevant computed intersections. All meaning must also be available in a keyboard-accessible text/table view; colour alone cannot encode review state.

A deterministic offline builder may produce the full bounded witness inventory. A pure query layer filters and clips that inventory for the UI. Both layers need independent fixtures and agreement checks. Keep generated artifacts versioned, safe to load from `file://`, free of remote dependencies and clearly separated from canonical storage. No MCP tool, server route, hosted domain registration or new canonical predicate is needed.

## Concrete specification examples

These are calculations for approving the proposed rules, not a newly released application or claims of actual concurrent service. [Machine-readable examples and exact backing IDs](../09-appointments-interlocks/review/outputs/browser-p-review.2026-10-01/data-run/overlap-examples.proposed.json).

| Case | Expected under the proposed rule |
| --- | --- |
| Gina Cass-Gottlieb: ACCC Commission / RBA Payments System Board | Full declared-term intersection: 1 August 2023–20 March 2027, inclusive. |
| John Lonsdale: APRA Executive Board / RBA Payments System Board | Full declared-term intersection: 1 November 2022–30 October 2027, inclusive. His APRA start of 31 October does not move the PSB start back a day. |
| Snapshot date: 1 October 2026 | Two distinct people, two body pairs, two person–body-pair results, two supporting row pairs, and three bodies represented in those results. |
| Andrea Laing: Board of Taxation acting chair + member | Two preserved role records; no cross-body result or self-loop. |
| Jenny Wilkinson: Tax Board + Monetary Policy Board | Both held rows excluded; no person match or overlap computed from 2099 source values. |
| Window: 1 January–31 December 2026 | Both positive examples remain, each with an effective interval clipped to the selected year; full terms remain unchanged. |

## Acceptance requirements before handoff

1. Verify the pinned model/snapshot/manifest and unchanged exclusion population. Prove no canonical database connection or write.
2. Independently reproduce both positive examples and snapshot counts above.
3. Exercise exact start/end dates and the day before/after, a one-day shared endpoint, disjoint intervals, reversed/invalid query ranges and an empty-result query.
4. Use synthetic fixtures for identical names with different IDs, same-body multiple roles, multiple witnesses for one person/body pair, two people on one body pair, role changes, adjacent intervals, a real gap and three-body pairwise overlaps that are not jointly simultaneous. Synthetic records must never enter the production cohort.
5. Prove six held rows, two vacancies, unknown endpoints and 2099 sentinels cannot enter computed witnesses; reject unexpected invalid reviewed inputs.
6. Reconcile every witness to both backing record triples and record-specific evidence. Preserve proposed source-registration statuses and missing archive hashes; never upgrade them.
7. Verify person/body filters, unambiguous date summaries, keyboard/text alternatives, mobile layout, zero-result wording, preserved Reviewed/Held behaviour, zero automatic HTTP requests and no unsafe HTML/URL interpolation.
8. Run the existing regression suites and new Python/JavaScript/contract/browser tests. Conduct an explicitly agent-assisted P review of the resulting local application; keep actual user approval separate.

## Implementation sequence after approval

1. Record the user's approval against this exact proposed package; preserve this proposal and the P review as history.
2. Implement the strict derived contract, deterministic witness builder/query layer and fixtures.
3. Add the local matrix, pair timeline, backing-row navigation and P-01 copy correction.
4. Reconcile counts/evidence, run regression and browser tests, and complete the subsequent local acceptance review.
5. Hand off the local result. Stop again before any population expansion, hold release, canonical application, hosted integration or MCP/HTTP deployment.
