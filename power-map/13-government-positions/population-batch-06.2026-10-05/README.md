# Government positions population batch six

5 October 2026 · Offices first · Local research only

This batch adds **17 identifiable office descriptions** from visually inspected official PDFs: 11 in Queensland and six in Tasmania's Treasury. The combined catalogue contains **246 identifiable position descriptions plus 30 grouped pools**, or 276 records. All 259 inherited records remain unchanged.

A separate reconciliation ledger records fresh checks of **13 inherited positions across seven institutions**: seven labels corroborated and six unresolved. These observations do not add offices, rename inherited positions or certify legal identity. Four institutions remain deferred for chart deepening because visual source verification could not be completed.

## What changed

| Institution | Jurisdiction | New positions | Inherited labels corroborated | Unresolved inherited records | Chart deepening |
| --- | --- | ---: | ---: | ---: | --- |
| Department of the Premier and Cabinet | QLD | 5 | 1 | 0 | Selected roles added |
| Queensland Treasury | QLD | 6 | 1 | 0 | Selected roles added |
| Department of Treasury and Finance | TAS | 6 | 1 | 0 | Selected roles added |
| Department of the Premier and Cabinet | SA | 0 | 1 | 3 | Deferred |
| Department of Treasury and Finance | SA | 0 | 1 | 3 | Deferred |
| Department of the Chief Minister and Cabinet | NT | 0 | 1 | 0 | Deferred |
| Department of Treasury and Finance | NT | 0 | 1 | 0 | Deferred |
| Total | Four jurisdictions | 17 | 7 | 6 | Three deepened; four deferred |

The selection revisits thin or older samples from batch five. It is not a complete government-body universe. Counts measure descriptions in this research catalogue, not people, filled jobs, legal appointments or national coverage. Zero additions do not mean zero offices.

## Read the results

- [New position register](Position_register.md): the 17 additions, existing role-template mappings, source links and page locators.
- [Reconciliation register](Reconciliation_register.md): all 13 inherited records, including six unresolved SA descriptions and explicit no-absence-inference safeguards.
- [Sources and gaps](Sources_and_gaps.md): 25 source observations, three PDF inspection receipts, and remaining work for all seven institutions.
- [Combined catalogue](catalog.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification record](verification.json).
- Research detail: [Queensland](research-qld.json), [Tasmania and South Australia](research-south.json), [Northern Territory](research-nt.json).

## Evidence and interpretation

The [Queensland DPC report](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026/assets/dpc-annual-report-2025-2026.pdf?v3=) provides a chart, an executive-role list and leadership headings. Its chart date is 30 June 2026; selected lower executive labels are supported by the role list and headings, not inferred from unit boxes. Printed pages 41–44 are physical PDF pages 85–88 because financial statements interrupt the pagination.

The [Queensland Treasury report](https://www.treasury.qld.gov.au/files/Queensland-Treasury-Annual-Report-2025-26.pdf) has a two-page chart as at 30 June 2026. The [Tasmanian Treasury chart](https://www.treasury.tas.gov.au/Documents/Department%20of%20Treasury%20and%20Finance%20Organisational%20Chart%20-%20as%20at%2021%20September%202026.pdf) is dated 21 September 2026. These are source snapshots, not office creation dates or proof of the complete October structure.

Only the listed PDF pages were visually checked. Inspection receipts record downloaded-byte hashes, physical page numbers and the date basis. Raw PDFs and rendered images stay in temporary storage outside the vault; no personal names or contact information were transferred into the research JSON. The receipts document assistant checks, not P approval or an enduring archive of the source files.

Role-template mappings remain analytical. Titles such as Associate Director-General, Deputy Under Treasurer and Executive Director are mapped to existing templates without declaring equivalent employment grades, legal powers or ranks across governments. Chart lines were not imported as reporting or control relationships. Acting, former-holder and vacancy annotations do not produce extra office or holder records.

## Unresolved source access and reconciliation

South Australian DPC and DTF PDFs were text-accessible but could not be downloaded or visually inspected. Their extracted wording was therefore not used to add or rename positions. Chief Executive and Under Treasurer labels were corroborated through HTML; the other six inherited records remain unresolved.

The NT Chief Minister and Cabinet chart could not be visually inspected. NT Treasury's live about page links a January 2022 chart; its newer 2024–25 report was also inaccessible for visual checking. Both inherited head labels were re-read in official HTML, but no NT chart-based additions are claimed. Re-reading the same route is not independent-source corroboration.

Unresolved means the attempted evidence did not settle the question. It never means abolished, vacant, missing or legally split. In particular, SA's inherited combined Deputy Under Treasurer and Chief Operating Officer description has not been split into two new jobs.

## Schema and historical continuity

The local research schema is now **0.1.1** solely to support honest `pdf_read` provenance. It adds that access-state value and changes the catalogue schema-version constant; the original schema file and every earlier batch remain untouched. The 211 role templates, 128 institutional contexts and canonical ontology v0.3.0 are unchanged.

The new validator first checks the extended schema, source receipts and cross-file accounting. It then runs the unchanged legacy validator against a transient compatibility copy. That in-memory copy maps PDF access to the old readable-source state for legacy checks only; it is never saved, and the stored catalogue continues to distinguish PDFs from HTML.

The [Commonwealth index](body-universe.json) and [batch-five institutional selection](jurisdiction-sample.json) are exact historical copies. The latter still contains batch-five position links; it is not an updated batch-six index. Use the new register and research dispositions for these additions. The Commonwealth queue remains 197 rows, 47 linked and 150 unlinked.

## Boundaries and next work

All additions and observations are local, provisional and unreviewed. No holders, outreach, canonical imports, database changes or MCP deployment are included. Passing tests does not constitute coworker or P approval.

The next source-reconciliation task is to obtain viewable SA and NT charts, settle the six SA identity questions without silent replacement, and document the dated NT structure. Remaining Queensland and Tasmania branches are also unenumerated. Further population should broaden into integrity and electoral institutions across all jurisdictions; courts, tribunals, service departments, local government and special territories still need substantial work. National and jurisdiction completeness remain unknown.

## Reproduce the local checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-06.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-06.2026-10-05 -p 'test_*.py'
```

The [verification record](verification.json) records the new suite, all five earlier suites, historical-file hashes and the limits of the checks. Validation is offline and read-only. It tests consistency and preservation, not legal currency, source truth or exhaustive coverage.
