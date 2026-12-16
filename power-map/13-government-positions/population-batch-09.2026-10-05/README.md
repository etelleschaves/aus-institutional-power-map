# Government positions population batch nine

5 October 2026 · Offices first · Local research only

This batch adds **28 identifiable position descriptions** across intermediate and specialist court contexts in all eight states and territories: 22 office descriptions and six organisational jobs. The combined catalogue now contains **355 identifiable descriptions plus 30 grouped pools**, or 385 records. All 357 inherited records remain unchanged.

The sample covers four categories per jurisdiction: District/County courts, coronial leadership, children's/youth jurisdictions and one land/environment pathway. Of 32 selections, 22 support new descriptions and 10 are deferred. The 22 new contexts are analytical scopes, not a census or certification of autonomous legal entities.

## What was added

| Jurisdiction | New descriptions | Sampled categories | Deferred categories |
| --- | ---: | ---: | ---: |
| NSW | 6 | 4 | 0 |
| VIC | 3 | 3 | 1 |
| QLD | 4 | 4 | 0 |
| WA | 5 | 3 | 1 |
| SA | 5 | 4 | 0 |
| TAS | 1 | 1 | 3 |
| ACT | 2 | 1 | 3 |
| NT | 2 | 2 | 2 |
| Total | 28 | 22 | 10 |

The analytical families comprise 22 judicial descriptions and six court-support jobs. No new tribunal role is inferred from the land/environment review routes. Counts measure descriptions, not distinct people, independently staffed posts, filled jobs, legal appointments or completion.

## Read the results

- [Position register](Position_register.md): all 28 new titles, templates, sources and limitations.
- [Institution research ledger](Institution_research_ledger.md): all 32 selections, including the 10 explicit deferrals.
- [Sources and gaps](Sources_and_gaps.md): 57 new source observations, comprising 50 HTML pages read and seven unavailable routes.
- [Combined catalogue](catalog.json), [specialist selection](specialist-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria and Queensland](research-east.json), [WA, SA and Tasmania](research-south.json), [ACT and NT](research-territories.json).

## Distinctions that matter

The [ACT court page](https://www.courts.act.gov.au/magistrates/about-the-courts/coroners-court) explicitly associates Chief Coroner and Registrar of the Coroner's Court with the existing Chief Magistrate and Magistrates Court Registrar capacities. The two new descriptions do not mean two extra staff posts or independently established appointments; no holder relationship is created.

The [Tasmanian coronial page](https://www.magistratescourt.tas.gov.au/coronerscourt/about) describes a division within the Magistrates Court. The NT coronial record similarly uses a functional context. Neither is a new assertion of a separate employer or autonomous institution.

Exact titles are retained. South Australia's [Judge of the Youth Court and Senior Judge of the ERD Court](https://www.courts.sa.gov.au/our-judiciary/) and the NT's [Managing Judge Youth Justice Court](https://localcourt.nt.gov.au/about-us/judges) use a broad judicial template, not an invented President or Chief Judge rank. Generic Registrar titles are not upgraded to Principal Registrar. The NSW District Court Principal Registrar evidence retains its Sydney qualifier.

## Deferrals and remaining court gaps

The 10 deferred selections are Victoria's land/environment pathway; WA's land/environment pathway; Tasmania's intermediate, youth and land/environment selections; the ACT's intermediate, children's and land/environment selections; and the NT's intermediate and land/environment selections.

Some are specialist routes within existing tribunals; others do not establish a separately titled head in the inspected pages. These are research deferrals, not findings of absence, abolition or vacancy. Existing tribunal Presidents and Registrars are not duplicated into every list or stream.

Queensland's Land Court is one bounded pathway, not coverage of its Planning and Environment Court or Land Appeal Court. Ordinary judicial seats, deputies, specialist allocations, local registries and complete establishment sizes remain unsampled. The NT's Darwin Children's Court registry label is not equated with the territory-wide Youth Justice Court. Shared and acting registry arrangements remain open where identity is unresolved.

Page dates and access failures are recorded in the source register. A readable page or a 2026 update does not certify current establishment or occupancy. All additions remain provisional and unreviewed; internal assistant checks are not P approval.

## Preservation and checks

The 211 role templates, canonical ontology v0.3.0 and local research schema v0.1.1 are unchanged. The schema and four historical selection indexes are byte-identical copies of the parent. Only eight state/territory courts coverage cells receive appended records and evidence; tribunal cells are unchanged. National and jurisdiction completion remain unknown.

The validator checks strict contracts, stable IDs, source-to-record projections, category budgets, explicit deferrals, coverage and preservation. Frozen data digests guard against coordinated evidence substitution. It validates the actual unchanged batch-eight bundle, recursively retaining the earlier PDF-receipt gate, before performing the private legacy compatibility check. No new PDF inspection is claimed.

The [Commonwealth index](body-universe.json) remains 197 rows: 47 linked and 150 unlinked. The [batch-five](jurisdiction-sample.json), [batch-seven](integrity-sample.json) and [batch-eight](court-sample.json) selections remain historical indexes, not refreshed link directories. Earlier SA/NT chart gaps, unresolved inherited labels and the NT integrity-office transition remain unchanged.

No holder records, communications, imports, database changes, canonical edits or MCP deployment are included. See the verification record for actual check results; offline validation does not certify source truth or legal status.

## Next population work

For balance beyond courts, the next bounded tranche should sample service-delivery department leadership in health, education, transport and housing across the states and territories, beginning with an overlap check against existing central departments. Local government, special territories and the remaining court roles still need later tranches. No national completion claim is made.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-09.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-09.2026-10-05 -p 'test_*.py'
```
