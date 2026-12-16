# Government positions population batch twelve

7 October 2026 · Offices first · Local research only

This batch adds 25 descriptions across eight councils and two local authorities: 15 identifiable descriptions and 10 unquantified pools. The combined catalogue now contains 429 identifiable descriptions plus 54 pools, or 483 records. All 458 inherited records remain unchanged.

The sample broadens the city-council work into rural, remote and Indigenous local-governance settings. These are analytical selection rationales, not statistical classifications, cultural boundaries, demographic assignments or a uniform legal model. Council descriptions do not subsume traditional, clan, native-title or community-corporation governance.

## What was added

| Parent jurisdiction | Selected contexts | New descriptions |
| --- | --- | --- |
| NSW | Bourke Shire Council | 3 |
| VIC | Buloke Shire Council | 2 |
| QLD | Aurukun Shire Council | 3 |
| TAS | Central Highlands Council | 3 |
| WA | Shire of Halls Creek | 3 |
| SA | District Council of Coober Pedy | 3 |
| NT | Tiwi Islands Regional Council; Central Desert Regional Council; Milikapiti and Yuendumu Local Authorities | 8 |
| Total | Eight councils and two local authorities | 25 |

Nine selections meet their chosen role budget; Buloke is partial. There are 25 evidenced descriptions across 26 planned research slots, not a national completeness denominator. A full sample means only the selected categories are evidenced, not that an institution is complete or currently established.

## Read the results

- [Position register](Position_register.md): all 25 descriptions, evidence and limits.
- [Institution research ledger](Institution_research_ledger.md): all ten selections and their differing role budgets.
- [Sources and gaps](Sources_and_gaps.md): 44 observations—29 readable HTML, three discovery-only routes and 12 unavailable routes.
- [Combined catalogue](catalog.json), [rural/local-authority selection](rural-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria, Queensland and Tasmania](research-east.json), [WA and SA](research-south.json), [Northern Territory](research-territories.json).

## Distinctions that matter

Buloke's [Victorian Government directory](https://www.vic.gov.au/know-your-council-buloke-shire-council) publishes “CEO - Interim.” The executive slot is deferred: the modifier is not stripped to manufacture an ordinary title, and no separate interim office is invented. The electoral page's Shire/City wording inconsistency remains an identity limitation, not a second council.

Coober Pedy's principal administrator, supporting-administrator pool and chief executive officer descriptions are supported by [5 July 2023 parliamentary Hansard](https://hansardsearch.parliament.sa.gov.au/daily/ecb/2023-07-05/5). All three are historical label observations, not a finding of present administration, a 2026 transition, or continued establishment. No mayor or councillor pool is substituted. Newer meeting-index PDF excerpts remain discovery-only; no new PDF was inspected.

Halls Creek and Central Desert use the published title President. The analytical shire_president template covers council presidents; it does not reclassify Central Desert Regional Council as a shire. Conflicting person-bearing Halls Creek navigation is not reconciled or used to create a duplicate office.

Milikapiti and Yuendumu have separate local-authority institutional contexts and membership pools, not councillor pools. They share the selected Tiwi and Central Desert geographic research scopes respectively. No extra geographic jurisdictions, mayors, CEOs, reporting relationships or ownership edges are inferred. The scope_owner_key field is geographic integration bookkeeping, not legal ownership.

The 10 pools comprise seven councillor categories, one supporting-administrator category and two local-authority membership categories. Overlaps with heads, deputies and other memberships remain unresolved. Counts are descriptions, not people or additive seats. Milikapiti's dated vacancy notice supports a role category, not a vacancy continuing today.

## Evidence limits and preservation

All additions remain analyst-proposed, provisional and unreviewed. Assistant checks are not P or coworker approval. Office, organisational-job and aggregate classifications are analytical, not statutory-status determinations. No holders, capacities, role-validity dates, current-establishment findings, powers, appointments or reporting edges are added.

The 211 role templates, ontology v0.3.0 and local schema v0.1.1 are unchanged. Schema and seven historical selection indexes are byte-identical to parent eleven. All 384 inherited coverage cells remain unchanged; eight new council-area research scopes add 96 cells: eight sampled local-government cells and 88 not-surveyed other-domain cells. There are ten new institutional contexts but only eight new geographic scopes. Coverage tracks research; it does not certify that each domain applies locally.

National and jurisdiction completeness remain unknown. The snapshot date is 7 October 2026; inherited row dates and all other parent metadata are unchanged, and are not reverified by that date. Commonwealth selections remain 197 labels, 47 linked and 150 awaiting position-level research. Earlier SA/NT identity investigations, the NT integrity transition and ten specialist-court deferrals remain open.

The validator checks the actual unchanged parent-eleven bundle and inherited physical-page PDF receipt chain before a private legacy compatibility check. Offline tests check schema, additive preservation, evidence accounting, fixed role budgets, stable IDs, separate local-authority contexts, pool boundaries and geographic containment. Frozen digests detect substitution, not live-source truth. Actual checks are recorded in [verification](verification.json).

No outreach, database changes, canonical imports or MCP deployment are included.

## Recommended next population work

A bounded frontline-service institution sample would now add more structural variety than another council tranche: for example, public hospitals or health-service operators, public schools and emergency-service operational bodies. First check existing records, distinguish the service site from its governing organisation, and populate only explicitly evidenced office/job categories. Select a manageable cross-jurisdiction sample before expanding.

Special territories, remaining local-governance arrangements, deputies, ward/seat structures and unresolved court pathways still need work. This recommendation does not start another batch.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-12.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-12.2026-10-07 -p 'test_*.py'
```

