# Decision Case Workbench

5 October 2026 · Local reader 0.1.0

Open [the workbench](index.html) to explore the two bounded institutional cases through the same interface: the 2021 superannuation performance test and the 2024 NDIS non-psychology therapy pricing decision. The reader connects each explanation to its records, source locators and unresolved gaps. It does not turn a documented request or announced decision into proof of implementation or influence.

The application is self-contained and works from a local file without a server, installation or database connection. Both case payloads are embedded unchanged from the [shared case format](../../11-institutional-explanations/case-format.2026-10-05/README.md). No canonical or staging records, source archives, existing applications or MCP configuration were changed.

## Read a case

1. Choose a case at the top. The six-question overview shows the bounded answer, its status, supporting records and gaps.
2. Select a record, source, actor or gap to open the evidence inspector. Evidence links now show the statement, record kind and ID so you can choose a relevant record before opening it. The inspector shows exact wording and qualifications, date meanings and source locators. Source inspection includes the original metadata, available through an expandable section.
3. Use the timeline to distinguish document dates, deadlines, legal application, announced effect and reported action. The kind filter changes only the timeline. Records without established dates remain available in the undated group and the complete record index.
4. Read the request comparisons as separate stages. Each request names its recorded case-local author, with a link to that actor's evidence. Missing recommendations or individual responses say so. The performance-test comparisons reach enacted provisions; the NDIS comparison reaches an announcement, not the unread original July instrument or observed delivery.
5. Use **Print full case and evidence appendix** for the complete selected case. The note beside the button explains that printing ignores the timeline filter and inspector selection. It includes all six answers, comparisons, records and qualifications, actors, mechanisms, gaps and source details; it is not a short summary.

Back retraces inspector navigation. **Return to reading** empties it and restores focus and the visible position of the control that opened it, even after following sources, actors or gaps inside the inspector. If that original control has genuinely been removed, it returns to the case selector. Changing cases resets the inspector, navigation history and timeline filter; it does not merge actors or evidence across cases. Standard keyboard activation works for the case selector, record buttons and metadata disclosure.

The default case is the performance test. Direct entry links may use `?case=yfys-2021` or `?case=ndis-therapy-2024`. Unsupported selections display an error with no case, and can be recovered through the selector. In-page changes are session-local; reloading returns to the URL selection. No preference or research data is saved in browser storage.

## What the presentation preserves

“Supported” is limited to the answer's stated scope. It is not a canonical review state or a score. The original research status remains accessible. Partial dates retain their precision; a partial interval spanning a decision-window boundary is labelled as overlapping rather than forced into an exact day.

ASIC's later report remains retrospective evidence. Its publication date and the notice deadline do not replace the unknown individual action dates. Earlier NDIS rules and later contextual analysis remain distinct from the missing original July document. Source availability at the historical cutoff is conservative and is not a complete historical knowledge replay.

Agency, Board and CEO roles remain separate. Statutory trustee obligors are distinct from the trustees in ASIC's review sample. Source-labelled collectives are not lists of named people or complete populations. Existing canonical IDs are reference-only; no new identity assignments are created by this reader.

The interface and printout keep findings, analyst comparisons and unresolved gaps separate. Source access, inspection and visual-verification limits stay attached to the evidence. Full source metadata and original reported numeric fields retain their nulls and boolean qualifications. Readability does not grant reuse clearance, and an archive hash does not establish current law or source interpretation.

## Offline use and printing

The page makes no automatic HTTP requests. It uses no remote fonts, scripts, analytics, browser storage, live API or MCP connection. A restrictive content security policy permits only the embedded scripts and styles with their recorded hashes; connections and form submission are disabled. Research strings are rendered as text, not interpreted as HTML.

External HTTPS source links open only when deliberately followed and need internet access. Existing archive and input links need the app's current location within the MAW-AUS vault. If `index.html` is copied elsewhere, the reader still works but those local links may no longer resolve. No external source is automatically downloaded or newly archived.

Print styling is black and white, with a 12-point Times New Roman or Times body and smaller source annotations. It prints the full case plus evidence appendix, so it is longer than a summary handout. Browser print settings control destination, headers, page numbers and final pagination. “Save as PDF” is available through the browser's print dialog; the application itself does not save a PDF or write any research data.

## Build and verify

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python -B power-map/apps/decision-case-workbench/tools/build_workbench.py --check
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/apps/decision-case-workbench/tests -p 'test_*.py' -v
node --test power-map/apps/decision-case-workbench/tests/core.test.cjs
```

The builder checks the two fixed case-file hashes, validates their shared schema and checks byte parity with the existing case adapters. It then combines `template.html`, `style.css`, `core.js` and `browser.js` into the standalone page. `--check` is the read-only default. `--write` explicitly regenerates only `index.html` and [build-verification.json](build-verification.json), refusing symlink targets. Each individual output replacement is atomic; the pair is not a database transaction.

The [browser acceptance test](tests/browser.cjs) needs Playwright and installed Chrome. Supply an existing, empty, absolute output directory. It runs with network access blocked and a temporary browser profile, checks every case row, exercises keyboard and mobile layouts, verifies full print content despite filtering, and records any network, console or storage activity. On this host the bundled Playwright modules are available with:

```sh
NODE_PATH=<node-modules> node power-map/apps/decision-case-workbench/tests/browser.cjs /absolute/path/to/fresh-review-directory
```

Set `DECISION_CASE_CHROMIUM_PATH` only if Chrome is installed elsewhere. The default executable is the installed Google Chrome application on macOS. [Print-layout QA](tests/print_review.cjs) uses the same runtime and a fresh directory to produce temporary print PDFs and screenshots. These tests do not use the user's browsing profile, acquire research sources or grant human approval.

## Verification and remaining work

The [usability update record](verification/usability-fixes.2026-10-05/README.md) records the four fixes, their checks and remaining limits. The [initial verification summary](verification/review-results.json) and [original row-by-row browser report](verification/browser/browser-acceptance.json) remain historical records of the earlier build. The source case files and earlier sealed research packet remain unchanged.

This is an implemented local reader, not MCP deployment or a new evidence-gathering phase. The [assistant-conducted P review](../../11-institutional-explanations/p-usability-review.2026-10-05/P_usability_review.md) identified the issues addressed in this update. A coworker usability trial should still test whether a reader can trace an answer to its source, distinguish an announcement from implementation, and identify missing evidence without coaching. Assistant verification does not replace that trial, genuinely independent research coding or Phase 4 exit.

Substantive evidence work remains separate: historical official responses in the performance-test case, final NDIS approval, the original July instrument, actual NDIS implementation and incomplete visual source checks. No enquiries have been sent and no unresolved source has been substituted.
