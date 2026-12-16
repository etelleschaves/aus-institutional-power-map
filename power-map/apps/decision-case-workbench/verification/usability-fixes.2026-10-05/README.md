# Decision Case Workbench usability update

5 October 2026

All four findings from the [assistant-conducted P review](../../../../11-institutional-explanations/p-usability-review.2026-10-05/P_usability_review.md) are implemented and pass the bounded software checks. The [updated workbench](../../index.html) is ready for a coworker usability trial. This is assistant verification, not independent human approval or completion of research coding.

## Changes verified

| Review finding | Implemented change | Verification |
| --- | --- | --- |
| P-UX01 Reading position | Return to reading preserves the external opener across nested sources, actors, gaps and Back. It restores focus and visible context. Only a genuinely removed opener falls back to the case selector. | Both cases at 1440, 375 and 320 pixels; pointer and keyboard journeys; removed timeline opener; case-switch and error resets |
| P-UX02 Evidence labels | Record links show the full statement, human-readable evidence kind and exact ID. Request labels add recorded authors where needed. Source links use their titles. | All 29 record labels; all six request-author associations; labels and accessible names in questions, timeline, mechanisms and the record index; no payload mutation |
| P-UX03 Request attribution | Each comparison names the recorded request author with a case-local actor link. Print comparisons retain these names. | All six comparisons; exact actor associations and links; no author blocks invented for other stages; missing-response and causal-limit wording retained |
| P-UX04 Print expectations | The button says Print full case and evidence appendix. Its adjacent note explains that printing includes every record and ignores filters and inspector selection. | Narrow layouts, accessible description, print activation and full-content checks |

The record labels retain complete statements instead of shortened paraphrases so qualifications are not silently dropped. The reader guide now explains the changed navigation and print behaviour. Research text still enters the interface as text, not executable markup.

## Test evidence

The [current machine-readable record](review-results.json) identifies this build. The [new browser report](browser/browser-acceptance.json) contains 13 passing scenario groups, covering all 29 records, 18 sources, 17 gaps, 15 actors and 39 record-to-source transitions. It reports zero browser errors, automatic HTTP requests or browser-storage API calls. The tests used isolated offline headless Chrome with a temporary profile, not the user's browser profile. They are software acceptance tests, not a hands-on participant study or an in-app browser trial.

All **72 automated tests** passed: 17 JavaScript helper tests, nine builder tests, 31 predecessor case-format tests and 15 predecessor research-packet tests. The deterministic build check passed. Four new helper tests cover descriptive labels, request attribution, preservation of qualifications and nonmutation.

Print QA produced temporary A4 PDFs of 18 YFYS pages and 15 NDIS pages. All 33 pages were visually checked through contact sheets, with the changed comparison pages also inspected individually. [Text and bounds checks](print/print-content-check.json) found all 154 checked passages, no out-of-page characters and no nonblack text. Browser print checks additionally retained every record, limit, date basis, locator, raw metric, question, gap and source appendix despite a request-only timeline filter. Pagination can vary with browser, fonts and printer settings.

The initial text check needed to normalise printed hyphen line breaks before comparing extracted passages; the original wording was present. This was a QA-extraction adjustment, not a change to research text. The reusable check is [check_print.py](../../tests/check_print.py); it consumes the temporary PDFs from [print_review.cjs](../../tests/print_review.cjs) and their Poppler page renders. Temporary PDFs are not new research archives or delivered documents.

## Preservation and remaining work

Both pinned cases are byte-for-byte unchanged. The earlier sealed packet, original P review and prior verification reports remain historical records and are not overwritten to imply they tested this build. No database connection, canonical or staging write, identity merge, source acquisition, external enquiry, reuse clearance, hosted deployment or MCP activation occurred. Phase 4 exit remains open.

Next, a coworker should attempt the eight tasks in the P review without the answer column or coaching. Record their answers and difficulties before discussing improvements. That usability trial is distinct from genuinely independent blind research coding. Underlying evidence gaps, including final NDIS approval, the original July instrument and observed implementation, remain unresolved.
