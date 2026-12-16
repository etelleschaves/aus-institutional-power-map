# Government positions population batch eleven

7 October 2026 · Offices first · Local research only

This batch adds **42 descriptions across 14 councils**: 14 elected heads, 14 grouped councillor categories and 14 administrative heads. The combined catalogue now contains **414 identifiable descriptions plus 44 pools**, or 458 records. All 416 inherited records remain unchanged.

The selection is one capital-city and one regional-city council in each state and the Northern Territory. ACT receives a separate combined-function context row, not invented council positions. This is a bounded sample, not a national council census.

## What was added

| Parent jurisdiction | Selected council contexts | New descriptions |
| --- | --- | ---: |
| NSW | Sydney; Newcastle | 6 |
| VIC | Melbourne; Greater Geelong | 6 |
| QLD | Brisbane; Toowoomba | 6 |
| WA | Perth; Greater Geraldton | 6 |
| SA | Adelaide; Mount Gambier | 6 |
| TAS | Hobart; Launceston | 6 |
| NT | Darwin; Alice Springs | 6 |
| ACT | Combined territory/local-government context only | 0 |
| Total | 14 councils plus one context route | 42 |

Capital/regional labels are analytical selection choices, not ABS classifications. A council scope must not be equated with a wider metropolitan region. Each council has a distinct geographic research scope and institutional context; state/territory containment is not authority or a legal-boundary finding.

## Read the results

- [Position register](Position_register.md): all 42 descriptions, templates, evidence and limits.
- [Institution research ledger](Institution_research_ledger.md): all 15 selection rows and unresolved gaps.
- [Sources and gaps](Sources_and_gaps.md): 67 observations—47 readable HTML and 20 unavailable routes.
- [Combined catalogue](catalog.json), [local selection](local-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria and Queensland](research-east.json), [WA, SA and Tasmania](research-south.json), [NT and ACT](research-territories.json).

## Distinctions that matter

The 14 councillor pools are unquantified category descriptions, not permanent numbered seats. Mayoral and councillor descriptions can overlap, so record counts are not people or additive seats. All new administrative heads use the organisational-job form; elected heads use office. These are provisional analytical mappings, not legal status findings. The older Albury General Manager record is preserved, not silently reclassified.

Melbourne's [Victorian Government directory](https://www.vic.gov.au/know-your-council-melbourne-city-council) literally uses CEO; that title is retained. [Toowoomba's engagement zones](https://www.tr.qld.gov.au/Council/Councillors-and-meetings/Introducing-Councillors/Councillor-engagement-zones) are not treated as electoral wards.

Mount Gambier's head descriptions rely on the [7 April 2025 Governor's program](https://www.governor.sa.gov.au/vice-regal/daily-program/monday-7-april-2025); its Area Councillor evidence is from 2023. They establish dated published labels, not continued existence or current occupancy. Hobart's [elections page](https://www.hobartcity.com.au/Council/About-Council/Governance-and-transparency/Elections?lang_update=639161683431334773) is election/reform context, not a present seat census. Alice Springs' underlying CEO label is supported separately from its acting-person page. Detailed locators and limits are in the registers.

The [ACT Assembly explanation](https://www.parliament.act.gov.au/visit-and-learn/learn/resources/tx/three-levels) describes combined territory/local functions. No new ACT council, mayor, councillor pool, executive job or local scope is created.

## Evidence limits and preservation

All additions remain analyst-proposed, provisional and unreviewed. Internal assistant checks are not P or coworker approval. There are no holders, capacities, current-establishment findings, legal powers, appointment edges, reporting edges or role-validity dates. No new PDF inspection is claimed; three inherited PDF observations retain their original receipt chain.

The 211 role templates, ontology v0.3.0 and local schema v0.1.1 are unchanged. Schema and six historical selection indexes are byte-identical to parent ten. All 216 inherited coverage cells remain unchanged. Fourteen new local scopes add 168 cells: 14 local-government cells are sampled, and 154 other-domain cells are not surveyed. Coverage status is research tracking, not a claim that every domain applies to each council. National and jurisdiction completeness remain unknown.

The snapshot creation date advances to 2026-10-07, while all inherited row dates remain unchanged; this does not reverify earlier evidence. Commonwealth selections remain 197 labels, 47 linked and 150 awaiting position research. Earlier specialist-court deferrals and identity investigations remain open.

The validator checks the actual unchanged parent-ten bundle and recursive inherited PDF receipts before a private legacy compatibility check. Tests cover stable IDs, source accounting, title/template projections, local containment, councillor pools, ACT no-minting and additive preservation. Frozen document digests detect substitution, not live-source truth. Actual test and preservation results are in [verification](verification.json).

No communications, database changes, canonical imports or MCP deployment are included.

## Recommended next population work

Broaden beyond city councils with a bounded rural, remote and Indigenous local-governance sample. Start from official council/arrangement registers and public role pages, distinguishing shire presidents or mayors, councillor categories, executives and local-authority/community arrangements without assuming one uniform model. Check existing contexts first and record inaccessible or ambiguous routes as gaps.

This recommendation does not start that work. Frontline service institutions, special territories, deputies, ward-seat structures and unresolved court pathways also remain substantial gaps.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-11.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-11.2026-10-07 -p 'test_*.py'
```
