# Government positions population batch ten

5 October 2026 · Offices first · Local research only

This batch adds **31 identifiable leadership descriptions** across health, education, transport and public/social housing in all eight states and territories. The combined catalogue now contains **386 identifiable descriptions plus 30 grouped pools**, or 416 records. All 385 inherited records remain unchanged.

There are 32 sector selections, but only 31 new descriptions and contexts: ACT health and housing share the same departmental head. All selected rows are sampled; this does not mean the sectors, jurisdictions or government position universe are complete.

## What was added

| Jurisdiction | New descriptions | Sector selections |
| --- | ---: | ---: |
| NSW | 4 | 4 |
| VIC | 4 | 4 |
| QLD | 4 | 4 |
| WA | 4 | 4 |
| SA | 4 | 4 |
| TAS | 4 | 4 |
| ACT | 3 | 4 |
| NT | 4 | 4 |
| Total | 31 | 32 |

All 31 additions use the administration family and organisational-job form. Those are analytical classifications, not legal conclusions about statutory office status. Counts measure scoped descriptions, not people, occupied jobs, independently funded posts or certified appointments.

## Read the results

- [Position register](Position_register.md): 31 titles, contexts, templates, evidence and limitations.
- [Institution research ledger](Institution_research_ledger.md): all 32 sector selections and remaining gaps.
- [Sources and gaps](Sources_and_gaps.md): 67 observations—56 HTML-read, two discovery-only and nine unavailable.
- [Combined catalogue](catalog.json), [service-sector selection](service-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria and Queensland](research-east.json), [WA, SA and Tasmania](research-south.json), [ACT and NT](research-territories.json).

## Distinctions that matter

The ACT [Health and Community Services Directorate](https://www.act.gov.au/directorates-and-agencies/health-and-community-services-directorate) describes its Director-General and includes Housing ACT. The [Housing ACT page](https://www.act.gov.au/directorates-and-agencies/health-and-community-services-directorate/housing-act) confirms the public-housing scope. Health and housing therefore share gpo-0410 / gpb-0222 in this sample, with no invented second head.

Housing means public/social housing, not planning alone. NSW is scoped through [Homes NSW within DCJ](https://www.nsw.gov.au/departments-and-agencies/homes-nsw); Victoria through [DFFH housing services](https://www.dffh.vic.gov.au/housing-services). [SA Housing Trust](https://www.dhud.sa.gov.au/news/new-leadership-at-housing-trust) and [Homes Tasmania](https://www.homestasmania.com.au/about-us/About-Homes-Tasmania/Our-organisation/organisational-chart-description) are explicitly selected agency pathways, not departments or synonyms for broader coordinating departments.

The [2 October 2026 Tasmanian announcement](https://www.premier.tas.gov.au/latest-news/2026/october/secretary-of-building-tasmania-appointed) supplies “Secretary” for Building Tasmania. Its [About page](https://www.building.tas.gov.au/about-us) supplies transport context. The old State Growth URL redirects there, but no legal succession or commencement date is inferred.

Published unqualified titles—not removal of “acting” or “interim” from biographies—support NT education and Homes Tasmania. Broader system names, associated capacities and dated announcements remain bounded source descriptions. No minister, deputy, hospital, school or subsidiary-provider head is added merely because it appears on the same page.

## Evidence limits and preservation

All additions remain analyst-proposed, provisional and unreviewed. Internal assistant checks are not P or coworker approval. Page dates are retained in the source register; reading a page does not certify current establishment, occupancy or legal identity. No PDF or chart-image inspection was added. Three inherited PDF observations retain their original physical-page receipt chain.

The 211 templates, ontology v0.3.0 and local schema v0.1.1 are unchanged. The schema and five historical selection indexes are byte-identical to the parent. Only eight public-administration coverage cells receive appended descriptions and role evidence. All 18 service-delivery coverage cells remain unchanged: sector topics do not change a role's analytical family or claim that frontline services have been mapped. National and jurisdiction completeness remain unknown.

The [Commonwealth index](body-universe.json) remains 197 rows: 47 linked and 150 awaiting position research. The [batch-five](jurisdiction-sample.json), [batch-seven](integrity-sample.json), [batch-eight](court-sample.json) and [batch-nine](specialist-sample.json) selections remain historical indexes. No earlier deferral, unresolved label or transition is silently resolved by this batch.

The validator checks the actual unchanged parent-nine bundle and recursive PDF receipts before a private legacy compatibility check. It tests stable IDs, evidence projections, source accounting, one-head budgets, shared-head reuse and additive preservation. Frozen document digests detect snapshot substitution; offline checks cannot certify live-source truth. Actual outcomes are in [verification](verification.json).

No holders, communications, database changes, canonical imports or MCP deployment are included.

## Next population work

The next useful breadth tranche is bounded local-government leadership: a declared sample of metropolitan and regional councils, with elected head, councillor-seat structure and chief executive/general manager kept distinct. Check existing local records first; do not infer all council seats or legal capacities from a generic role label. The ACT needs explicit treatment of its territory/local-government structure, not an invented council.

Frontline service institutions, special territories, remaining court pathways, deputies and geographic role instances still need later tranches. This recommendation does not start that work.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-10.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-10.2026-10-05 -p 'test_*.py'
```

