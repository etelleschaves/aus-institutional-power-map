# P — local appointments browser acceptance review

**Date:** 1 October 2026  
**Reviewer role:** P  
**Actual reviewer:** Assistant acting in the P role; agent-assisted review  
**Independent human signoff:** Not asserted  
**Disposition:** Recommend acceptance for the bounded local browser, with one non-blocking copy finding

## Outcome

No blocking defect was found in this acceptance review. All 42 occupied source rows were inspected in the rendered browser: 36 reviewed rows and six held rows. Canonical names, body endpoints, roles and reviewed terms reconciled with the frozen entity/event/membership records. Original register values, review reasoning, identity qualifications and the held release conditions remained visible.

This is an acceptance review of the local application's faithful presentation and behaviour, not a fresh substantive review of appointment facts or a current-officeholder audit. The official websites were not revisited. Seven archived source files were hash-verified; the 17 reference-only sources remain explicitly reference-only. Link targets were checked against the frozen evidence, not asserted to be currently reachable. The earlier source-research review and actual user authorization remain separate records.

## Exact review basis

- Browser HTML SHA-256: `d493fff17e88502e690c7bed02affb5c40e8c93d5e3d5b822a76a9f4135353c0`.
- Browser read-model SHA-256: `2924127e92ecef08ddcc388d271a945a5988631af610f71f6d8b365734d40d38`.
- Canonical snapshot SHA-256: `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`.
- Approved application: `man-8df9e805ba6759c88eba0bf05fdf35a4`, SHA-256 `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`.
- The browser-run report fingerprints all seven inspected working artifacts. An archived copy of those artifacts is preserved in this review packet, so subsequent app development need not alter the reviewed baseline.

## Acceptance coverage

| Check | Evidence and result |
| --- | --- |
| Complete row inspection | **42/42 pass.** Name, original source cells/hash, review reasoning, identity explanation and row-specific evidence inspected for every occupied row. [Row-by-row results](browser-run/browser-acceptance.json). |
| Canonical reconciliation | **36/36 pass.** Person/body IDs, names, role qualifiers and event/membership intervals agree with the frozen canonical tables. The builder also reconciles all 110 targets and 298 canonical evidence links. |
| Evidence fidelity | **130 displayed row-evidence cards pass.** Exact source/anchor IDs, locators, URLs, source statuses and hash availability agree with the frozen model. All 111 distinct model anchors reconcile with canonical evidence; all seven available archive hashes pass. |
| Local note navigation | **110 distinct targets exist.** Held rows have only the existing body-context note, not a fabricated canonical person/event/membership triple. |
| Date boundaries | **144 pure-filter endpoint checks pass** across all 36 reviewed rows. Browser controls additionally pass Andrea Laing's four boundary dates, continued ordinary membership and the empty-date error. |
| Identity reuse | Gina Cass-Gottlieb's related-row navigation selects the other reviewed row using the exact canonical person ID. Andrea Laing retains two same-body role records. Held identities do not acquire related canonical rows. |
| Corrections | Renée Fry-McKibbin's reviewed spelling and 2030 endpoint remain alongside the original source spelling and 2028 endpoint. Accent-insensitive/source-spelling search passes. |
| Held data | All six holds remain distinct, with no usable interval. All 18 queue identifiers are open in the frozen audit. Kate Symons' conflicting expiry dates and explicit PDF page 165 are preserved; both Jenny Wilkinson rows retain their unresolved 2099 values without date calculation. |
| Controls and accessibility checks | All five body filters, keyboard row activation, inspector focus and 375/320px no-horizontal-overflow checks pass. Desktop correction and mobile hold screenshots were visually inspected. This is not a complete assistive-technology/WCAG certification. |
| Offline and authority | Zero JavaScript errors and zero HTTP requests in an offline temporary browser context. No database connection, application-file change, canonical write, hold release or deployment. |

## Finding P-01 — generic sentinel wording on non-sentinel holds

**Priority:** P3, non-blocking presentation issue.  
**Location:** `apps/appointments-browser/browser.js`, Original register row disclosure.  
**Reproduction:** Held → Kate Symons → Original register row. The page correctly shows the 25/26 September 2029 conflict, but also displays the generic warning “A 2099 endpoint is not a validated appointment end date.” Kate's row contains no 2099 endpoint. The same generic text appears on Lynne Gallagher's ordinary-date conflict.

**Impact:** The statement is true as a general rule, but may distract a coworker into looking for a sentinel value in the wrong row. It does not affect canonical facts, calculations or hold separation.

**Recommendation:** In the next authorized local build, retain the general unresolved-date warning for all held rows and add the 2099-specific sentence only where the original source row actually contains that sentinel. Add a browser regression for both a sentinel hold and a non-sentinel conflict. Do not change the source values or resolve either hold.

**Disposition:** Open, non-blocking; included in proposed decision D8. The reviewed browser was deliberately left unchanged so this report describes the exact inspected version.

## Verification and unchanged-state evidence

- Deterministic build check passed; 95 frozen basis files verified.
- Reran 11 Python browser-model tests and seven JavaScript unit tests: all pass, zero skips.
- New browser acceptance run: eight scenario groups, 42 row checks, 144 pure-filter endpoint checks, zero browser errors or HTTP requests.
- New frozen-data audit: 24 sources comprising seven archived and 17 reference-only; 111 anchors preserved; 3,193 existing generated notes plus their manifest unchanged; protected research note unchanged.
- The preceding implementation checkpoint's full 200-test PostgreSQL-enabled suite remains the most recent full-suite run. It was not rerun in this review because production code and data were not changed; the focused and expanded acceptance checks above were run afresh.

Reports: [Browser checks](browser-run/browser-acceptance.json), [frozen evidence audit](data-run/data-acceptance.json), [desktop correction view](browser-run/correction-desktop.png), [mobile hold view](browser-run/hold-mobile.png).

## Recommendation and next authority gate

Proceed to approval of the [proposed overlap specification](../../../../06-phase3/appointments-overlap-specification.v0.1.0.proposed.md). Its worked examples yield Gina Cass-Gottlieb and John Lonsdale as two cross-body declared-term intersections; Andrea Laing is a same-body exclusion and both Jenny Wilkinson rows remain held. These examples are a calculation to clarify the proposed rule, not an implemented analytical application or new canonical facts.

The user authorized this review and preparation of the specification. That authorization does not approve the new specification, permit its implementation, release held evidence or resume deployment. Actual user approval is still required before the next local build. MCP, HTTP and hosted publication remain paused.
