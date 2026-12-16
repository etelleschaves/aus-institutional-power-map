# Population batch 23 approved inquiry descriptions

12 October 2026

The user's **JI1–JI7 approval** is applied as **four continuing admission holds and three historical inquiry descriptions**. The catalogue now contains **675 descriptions: 617 identifiable descriptions and 58 pools, across 279 contexts**. These are source descriptions, not counts of enduring or independently occupied offices.

The [approval record](approval.json) preserves the user's instruction. The [application ledger](application-ledger.json) separates that approval from the assistant's original P recommendations and records what each decision changed. The [original review](../joint-inquiry-review.2026-10-12/README.md) remains frozen, including its historical pending-review statements.

## Applied decisions

| Decision | Outcome | Catalogue record and context |
| --- | --- | --- |
| JI1–JI4 | Retain the National Cabinet and Basin Ministerial Council chair/member admission holds. | No positions, contexts, jurisdiction nodes or catalogue source observations created for these four outcomes. |
| JI5 | Admit the historical Royal Commissioner description using `royal_commissioner`. | `gpo-0673`, Royal Commission into the Robodebt Scheme, `gpb-0278`. |
| JI6 | Admit the historical Chair description using `inquiry_chair`. | `gpo-0674`, Commonwealth Government COVID-19 Response Inquiry, `gpb-0279`. |
| JI7 | Admit one bounded Member pool using `inquiry_member`. | `gpo-0675`, the same COVID inquiry context. Two Member-label occurrences resolve to this one pool. |

The Member pool covers only the selected table's Member-labelled rows, excluding its Chair-labelled row from the transcription pool. That is **not a legal or ordinary-membership exclusion of the chair**, and it does not establish two permanent seats or a capacity of two. Capacity remains null.

No new templates are needed. Mechanical use rises to **107 of 217 templates across 19 families**. The `joint_inquiry` family gains historical inquiry examples; this does not mean that joint arrangements have been populated. `boards` remains an analytical coverage domain, not a legal board-status finding.

## Evidence and temporal boundaries

Four frozen inquiry observations are projected through the [source adapters](source-adapters.json): `ji-s04`–`ji-s07` become `b23-ji-s04`–`b23-ji-s07`. Only the Royal Commissions index and PM&C panel table support position-existence evidence. The report and terms-of-reference pages provide context and lifecycle controls, not extra positions. Four joint-arrangement observations and all failed retrieval routes remain reference-only in the frozen research. This application makes no new retrieval or source-reading claim.

The eight selected occurrences still reconcile once each: **four held, three admitted and one repeated Member-class occurrence**. The four original source universes retain their separate editions, selections and counting units. Complete reconciliation of those fragments is not a complete institution, workforce or national census.

The [ledger](application-ledger.json) and adapters preserve establishment, report presentation, delivery, receipt, publication, planned completion and extended deadline claims with their original meanings. The Robodebt conclusion statement is not an office-abolition date. The COVID work-completion plan is not interchangeable with report delivery or receipt. All new `valid_from` and `valid_to` values remain null.

The inquiry contexts are Commonwealth settings. National subject matter and consultation with other governments do not make the COVID panel a jointly constituted council. Royal-commission powers are not assigned to the non-royal inquiry. All three descriptions retain provisional identity, unknown function facets, unassessed currentness and vacancy, and no holders or canonical identity. Broad `review_status` remains unreviewed; acceptance is limited to the claims in the ledger.

## Catalogue and preservation checks

The [combined catalogue](catalog.json) preserves all **672 inherited descriptions, 277 contexts, 682 source observations, 217 templates and 41 jurisdiction/scope nodes**. It adds three descriptions, two contexts and four sources, taking source observations to **686: 551 HTML, seven PDF, 112 unavailable and 16 discovery-only**.

Only the AU/boards cell's record and primary-source membership lists expand. Its status was already sampled. The other 479 cells remain unchanged, and coverage stays **101 sampled, 371 not-surveyed and eight route-only cells**. These are research-status counts, not completeness percentages; no national denominator is inferred.

The [preservation baseline](preservation-baseline.json) covers **485 prior package files, 33 receipts and five canonical files**, with 452 earlier receipt artifact references checked. Only the area's mutable navigation note changes outside this new batch. The [manifest](batch-manifest.json) binds the dependencies; the stdout-only [assembler](assemble_batch.py) reproduces the additions, adapters and catalogue without writing files or contacting sources.

All **60 regression tests pass**, including the full release gate, parent batch twenty-two and frozen research checks. The independent mapping, preservation and coverage audit found no actionable issues. The [verification receipt](verification.json) records the checks and local artifact hashes; repeated test runs are not additional tests.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-23.2026-10-12/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-23.2026-10-12 -p 'test_*.py'
```

## Remaining work

The seven earlier holds—C3, R10–R11 and gpo-0648/0650/0651/0652—remain unchanged. The four approved joint-admission holds are additional and distinct; none is an approved identity or continuity outcome.

The next recommended step is a separate design review for joint arrangements: distinguish the arrangement, participating government, underlying office and chair/member capacity before proposing any schema change or releasing JI1–JI4. The [frozen gap register](../joint-inquiry-review.2026-10-12/gaps.json) also retains source discrepancies, individual appointment evidence, lifecycle questions, secretariat roles and wider jurisdictions. Military justice remains a separate future pilot; professional and operational coverage is still incomplete.

No canonical release, database write, holder layer, permanent alias, authority/appointment/employment edge, outreach or MCP deployment is part of this application.
