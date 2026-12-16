# Government positions population batch eight

5 October 2026 · Offices first · Local research only

This batch adds **42 identifiable position descriptions** across courts and civil or administrative tribunals in all eight states and territories: 23 office descriptions and 19 organisational jobs. The combined catalogue now contains **327 identifiable descriptions plus 30 grouped pools**, or 357 records. All 315 inherited records remain unchanged.

The 24 institutional selections cover Supreme Courts, lower courts and the main civil or administrative tribunals. They are a bounded research sample, not a complete court or tribunal universe. Eight existing Supreme Court contexts are reused and 16 lower-court or tribunal contexts added. The eight inherited Chief Justice labels were re-read and corroborated separately, without new head records or replacement of their original evidence.

## What was added

| Jurisdiction | New descriptions | Inherited Chief Justice labels checked | Selected contexts |
| --- | ---: | ---: | ---: |
| NSW | 5 | 1 | 3 |
| VIC | 5 | 1 | 3 |
| QLD | 4 | 1 | 3 |
| WA | 5 | 1 | 3 |
| SA | 6 | 1 | 3 |
| TAS | 6 | 1 | 3 |
| ACT | 5 | 1 | 3 |
| NT | 6 | 1 | 3 |
| Total | 42 | 8 | 24 |

Analytical families comprise 15 new judicial descriptions, 11 court-support jobs and 16 tribunal descriptions. A tribunal is not automatically classified as a court or judicial-branch institution. Counts measure descriptions, not distinct people, filled posts, legal appointments or national completion.

## Read the results

- [Position register](Position_register.md): 42 new titles, their template mappings, source links and limitations.
- [Institution research ledger](Institution_research_ledger.md): all 24 selections, new versus inherited record links and remaining gaps.
- [Inherited label checks](Reconciliation_register.md): eight separate observations; no inherited record edits.
- [Sources and gaps](Sources_and_gaps.md): 56 new source observations, comprising 52 HTML pages read and four unavailable routes.
- [Combined catalogue](catalog.json), [court selection](court-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria and Queensland](research-east.json), [WA, SA and Tasmania](research-south.json), [ACT and NT](research-territories.json).

## Distinctions that matter

Published titles are retained. The [NSW Local Court judiciary page](https://localcourt.nsw.gov.au/about-us/the-judiciary.html) uses Chief Judge; it is not normalised to Chief Magistrate. This records the label, not a legal finding about a historical title transition.

The [Victorian Supreme Court source](https://www.supremecourt.vic.gov.au/forms-fees-and-services/court-orders-general-information) uses Prothonotary. It is mapped to the broad court-support template without renaming it Principal Registrar. Likewise, generic registrar wording in SA, Tasmania and the territories is not upgraded into an unsupported rank. Tasmania's Administrator of Courts is recorded as published, not relabelled as a registry head.

Combined executive–registrar titles in NSW and the NT remain one description each. Court of Appeal leadership is scoped within existing Supreme Court contexts; no new appellate body or committee seat is inferred from a title. Associate Judge/Associate Justice and historical Master wording are treated cautiously rather than counted as separate positions.

Registry and tribunal records retain their own analytical families. Shared court/tribunal administration or a tribunal president's separately described judicial appointment does not create a shared-holder relationship, a duplicate central CEO or a blanket judicial-status classification. No legal powers, appointment routes or reporting lines are imported.

## Gaps and evidence limits

Selected registry leadership remains unsampled in NSW, Victorian and Queensland lower courts, Queensland's Supreme Court, and WA's lower court. Generic or plural registrars do not establish a unique statewide head. The ledger also distinguishes Tasmania's court-administration job from an unverified registry-head identity.

VCAT leadership routes were inaccessible. Its President label uses a dated 2023 official announcement; its Principal Registrar label is supported by public portal wording, not a current establishment chart. Older SA, WA and Tasmanian pages carry their dates and limitations explicitly. The NT tribunal pages contain inconsistent member numbers; no headcount is adopted.

Corroboration means that a published inherited label was re-read. It may use the same URL as earlier research and does not certify current occupancy, independence of sources, legal continuity or identity. All additions and observations remain provisional and unreviewed; assistant checks are not P approval.

## Preservation and checks

The 211 role templates, canonical ontology v0.3.0 and local research schema v0.1.1 are unchanged. The schema and three historical selection indexes are byte-identical copies of the parent. Only the 16 state/territory courts and tribunals coverage cells are extended; every completion denominator remains unknown.

The validator checks strict research and selection contracts, stable IDs, evidence projections, source/record accounting and preservation. Frozen digests prevent coordinated changes from silently substituting uninspected evidence. Before the legacy compatibility check, it validates the actual unchanged parent-seven bundle, which retains the parent-six PDF-receipt gate. No new PDFs were used or visually inspected; stored PDF provenance is never rewritten as HTML.

The [Commonwealth index](body-universe.json) remains 197 rows: 47 linked and 150 unlinked. The [batch-five institutional selection](jurisdiction-sample.json) and [batch-seven integrity selection](integrity-sample.json) are historical copies, not refreshed link indexes. Batch six's SA/NT chart gaps and batch seven's NT integrity-office transition remain open and unchanged.

No holders, communications, imports, database changes or MCP deployment are included.

## Next population work

The next court tranche should cover intermediate and specialist courts: District and County Courts, coroners, children's courts, and land/environment or other specialist jurisdictions. Registry locations, deputies and ordinary judicial/member seats still require their own scoped evidence. Beyond courts, service-delivery departments, local government and special territories remain substantial gaps. National and jurisdiction completeness are unknown.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-08.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-08.2026-10-05 -p 'test_*.py'
```

The verification record reports actual test results and file-preservation checks. Offline validation does not verify live page truth, legal status or exhaustive coverage.
