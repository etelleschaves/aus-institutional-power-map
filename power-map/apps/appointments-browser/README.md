# Local appointments browser · 0.2.0

Open [index.html](index.html) in a web browser. No server, package installation or network connection is needed to use the page. Data, styles and scripts are embedded in that file. Official-source links use the network only when you choose to open them. Canonical-note links require the app to remain in its vault location.

This is a read-only, frozen research application, not a live register. The 1 October 2026 snapshot contains 36 reviewed appointment rows, 33 people and five distinct body arrangements. Six unresolved rows are shown separately, with their research reasoning, release conditions and 18 open queue identifiers. The two captured vacancies are in the scope section.

## Use it

1. Search a person; accents and original source spellings are supported. Narrow by body or exact reviewed role.
2. Choose **Includes date** to match a reviewed declared term, including both endpoints. The default is **All declared terms**, not a claim about today's officeholders.
3. Select a row to inspect its reviewed term, original register values, identity reasoning, evidence anchors, source registration status and canonical-note links.
4. Switch to **Held** to see unresolved source rows. Person, body and role filters are retained; clear them if needed. Date controls are disabled and held dates are never calculated as valid intervals.
5. Expand **Person identity & other reviewed rows** to navigate records for the same canonical person. These links span all terms and reset filters; they do not calculate overlaps or infer coordination.
6. Choose **Shared appointees** for the approved person-by-body comparison and pair-specific declared-term timelines. Its filters are separate from Reviewed/Held. **Open backing appointment** selects the exact supporting row and explicitly clears incompatible record filters.

## Shared appointees

This view implements the user's [D1–D8 approval](../../06-phase3/appointments-overlap-approval.2026-10-01.json). It joins exact canonical person IDs across distinct body arrangements, using inclusive reviewed declared terms. It never joins by name or uses a held date. The result is computed and non-canonical, not proof of actual concurrent service, coordination or influence.

The default date is explicitly **1 October 2026**, the frozen snapshot date, not today. Choose **Within window** to inspect a range; full intersections and query-clipped intervals remain separate. Select no body for all five, one body for either endpoint, or two for that exact unordered pair. Repeated bodies and invalid dates produce errors rather than zero-result claims.

Four labelled counts distinguish people, body pairs, person–body-pair results and supporting row pairs. At the snapshot date each count is two:

- Gina Cass-Gottlieb: ACCC Commission / RBA Payments System Board; full declared-term intersection **1 August 2023–20 March 2027**.
- John Lonsdale: APRA Executive Board / RBA Payments System Board; full declared-term intersection **1 November 2022–30 October 2027**. His APRA term starts one day earlier; the PSB date is not shifted.

Andrea Laing's two same-body roles do not create a cross-body result. Jenny Wilkinson's held rows do not enter computation. An empty matrix cell means no eligible backing row in the selected pair scope, not proven non-membership. Window results may cover different dates and do not establish joint simultaneity. Evidence is separated into person identity, appointment event, membership and body context; source registration statuses and archive gaps remain visible.

Good walkthrough cases:

- Search `renee fry`: the reviewed name and 2030 end date remain alongside the original spelling and 2028 end date.
- Search `Andrea`, select `Acting Chair`, and compare 30 November with 1 December 2026. Only the first date includes the acting-chair record; ordinary membership is a separate record.
- In Held, search `Kate`: the Directory and annual-report expiry conflict is shown, with a link to explicit PDF page 165.
- In Held, search `Jenny`: both source rows remain unresolved; their 2099 values never enter term calculations.

## Evidence and authority

- Canonical facts are joined from the locked snapshot, not inferred from review prose. All 110 applied target IDs and 298 canonical evidence links reconcile with the application projection.
- The builder verifies 95 files in the transitive frozen basis and rejects canonical projection drift, a changed population or a released/missing held queue item.
- Source registration status remains distinct from verified canonical record status. Reference-only evidence retains its missing content hash; printed PDF pagination is never converted by guess.
- P's review is labelled agent-assisted. Actual user approval and exact-hash application confirmation are recorded separately. The browser does not create a new review decision or signature.
- The population is bounded by five captured Directory pages; it is not a complete current/historical board census. `MEMBER_OF` means declared membership, not directorship, appointment authority, coordination or influence. Reported terms do not guarantee tenure.

No database connection, canonical write, hold release, registry change, hosted route, HTTP service or MCP deployment is part of this addition. The existing hosted explorer and its release artifacts are unchanged.

## Build and verify

From the MAW-AUS vault root, using the existing project environment with the `validation` extra:

```sh
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.appointments_browser
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m power_map.appointments_browser --check
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m unittest discover -s power-map/system/tests -p 'test_appointments_browser.py' -v
node --test power-map/apps/appointments-browser/tests/core.test.cjs
PYTHONPATH=power-map/system/src power-map/system/.venv/bin/python -m unittest discover -s power-map/system/tests -p 'test_appointments_overlap.py' -v
node --test power-map/apps/appointments-browser/tests/overlap.test.cjs
```

The build writes only this application's JSON, HTML and build-verification report. `--check` writes nothing and verifies deterministic output. Do not hand-edit generated files. An updated population/snapshot requires a separately scoped successor, not changing the frozen inputs.

`tests/browser.cjs` and `tests/overlap-browser.cjs` use Playwright and a locally available Chromium browser, with networking disabled and a temporary browser profile. Pass a new output directory as their first argument to preserve previous verification artifacts. `APPOINTMENTS_CHROMIUM_PATH` can select the executable when Playwright's own browser is not installed. In this workspace, Playwright is supplied by the bundled dependency runtime; the QA run used the installed Google Chrome executable. No browser download is required.

Version 0.2.0 acceptance completed on 3 October 2026: **216 Python tests passed with PostgreSQL enabled and zero skips, and 13 JavaScript unit tests passed**, including 25 Python/JavaScript agreement cases. Seven new analytical browser scenario groups, seven baseline workflow checks and the expanded all-42-row/eight-scenario acceptance run passed. No browser JavaScript errors or automatic HTTP requests occurred. Desktop and mobile layouts were inspected; P-01's sentinel-specific warning is now conditional. [Latest checkpoint](../../09-appointments-interlocks/STATUS.overlap.2026-10-03.md) and [agent-assisted P acceptance](../../09-appointments-interlocks/review/outputs/overlap-implemented.2026-10-01/P_overlap_acceptance_review.md). The earlier 200-test [version 0.1.0 report](verification/test-verification.json) remains historical.

For the full Python regression suite, run `POWER_MAP_TEST_DATABASE_URL=postgresql:///maw_aus_phase1_verify .venv/bin/python -m unittest discover -s tests` from `power-map/system`, as in the established project checkpoints. Do not point tests at the canonical database.

## Files

- `index.html` — generated, self-contained offline application.
- `data/appointments.v0.1.0.json` — dedicated versioned read model, separate from the three existing applications.
- `data/appointments-declared-overlap.v0.1.0.json` — approved frozen witness inventory, including its unchanged input basis and exclusions.
- `data/appointments-declared-overlap.snapshot-response.v0.1.0.json` — schema-validated default query response.
- `template.html`, `style.css`, `core.js`, `browser.js` — source files.
- `overlap-core.js`, `overlap-browser.js` — pure analytical queries and local matrix/timeline interface.
- `../../system/src/power_map/appointments_browser.py` — offline builder and fail-closed reconciliation.
- `../../system/src/power_map/appointments_overlap.py` — deterministic witness derivation, query reference and approval checks.
- `../../06-phase3/contracts/appointments-browser.v0.1.0.schema.json` — strict, bounded contract.
- `../../06-phase3/contracts/appointments-declared-overlap.v0.1.0.schema.json` — strict derived inventory/response contract.
- `build-verification.json` — input/output hashes, frozen file verification and implementation fingerprints.
- `verification/` — test results and desktop/mobile screenshots.

The implementation is deliberately local. Adding this domain to the hosted registry, a live service or an MCP interface remains a separate decision.
