# Local appointments browser · 0.1.0

Open [index.html](index.html) in a web browser. No server, package installation or network connection is needed to use the page. Data, styles and scripts are embedded in that file. Official-source links use the network only when you choose to open them. Canonical-note links require the app to remain in its vault location.

This is a read-only, frozen research application, not a live register. The 1 October 2026 snapshot contains 36 reviewed appointment rows, 33 people and five distinct body arrangements. Six unresolved rows are shown separately, with their research reasoning, release conditions and 18 open queue identifiers. The two captured vacancies are in the scope section.

## Use it

1. Search a person; accents and original source spellings are supported. Narrow by body or exact reviewed role.
2. Choose **Includes date** to match a reviewed declared term, including both endpoints. The default is **All declared terms**, not a claim about today's officeholders.
3. Select a row to inspect its reviewed term, original register values, identity reasoning, evidence anchors, source registration status and canonical-note links.
4. Switch to **Held** to see unresolved source rows. Person, body and role filters are retained; clear them if needed. Date controls are disabled and held dates are never calculated as valid intervals.
5. Expand **Person identity & other reviewed rows** to navigate records for the same canonical person. These links span all terms and reset filters; they do not calculate overlaps or infer coordination.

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
```

The build writes only this application's JSON, HTML and build-verification report. `--check` writes nothing and verifies deterministic output. Do not hand-edit generated files. An updated population/snapshot requires a separately scoped successor, not changing the frozen inputs.

`tests/browser.cjs` uses Playwright and a locally available Chromium browser, with networking disabled and a temporary browser profile. `APPOINTMENTS_CHROMIUM_PATH` can select the executable when Playwright's own browser is not installed. In this workspace, Playwright is supplied by the bundled dependency runtime; the QA run used the installed Google Chrome executable. No browser download is required.

Verification on 1 October 2026: **200 Python tests passed with PostgreSQL enabled, seven JavaScript unit tests passed, and seven offline browser workflow checks passed**. There were no skips, browser JavaScript errors or HTTP requests. Desktop and mobile layouts were visually inspected. [Detailed report](verification/test-verification.json).

For the full Python regression suite, run `POWER_MAP_TEST_DATABASE_URL=postgresql:///maw_aus_phase1_verify .venv/bin/python -m unittest discover -s tests` from `power-map/system`, as in the established project checkpoints. Do not point tests at the canonical database.

## Files

- `index.html` — generated, self-contained offline application.
- `data/appointments.v0.1.0.json` — dedicated versioned read model, separate from the three existing applications.
- `template.html`, `style.css`, `core.js`, `browser.js` — source files.
- `../../system/src/power_map/appointments_browser.py` — offline builder and fail-closed reconciliation.
- `../../06-phase3/contracts/appointments-browser.v0.1.0.schema.json` — strict, bounded contract.
- `build-verification.json` — input/output hashes, frozen file verification and implementation fingerprints.
- `verification/` — test results and desktop/mobile screenshots.

The implementation is deliberately local. Adding this domain to the hosted registry, a live service or an MCP interface remains a separate decision.
