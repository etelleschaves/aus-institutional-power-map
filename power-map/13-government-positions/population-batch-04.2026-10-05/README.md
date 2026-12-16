# Government positions population batch four

5 October 2026 · Offices first · Local research only

This batch adds **66 source-backed role descriptions across 12 Commonwealth institutions**: environmental and transport regulators, national cultural institutions and public enterprises. All 149 earlier records are retained unchanged; no officeholders are added.

The combined catalogue now contains **185 identifiable position descriptions and 30 grouped pools**. These remain provisional and unreviewed, not an exhaustive roster, a count of people or a certified statement of legal powers.

## Additions by institution

| Institution | Identifiable positions | Pools |
| --- | ---: | ---: |
| Clean Energy Regulator | 1 | 1 |
| Great Barrier Reef Marine Park Authority | 2 | 1 |
| Civil Aviation Safety Authority | 9 | 1 |
| Australian Maritime Safety Authority | 7 | 1 |
| National Library of Australia | 3 | 1 |
| National Museum of Australia | 8 | 1 |
| National Gallery of Australia | 3 | 0 |
| National Archives of Australia | 3 | 1 |
| Australian Postal Corporation | 4 | 1 |
| NBN Co Limited | 6 | 1 |
| Australian Rail Track Corporation Limited | 3 | 1 |
| Snowy Hydro Ltd | 6 | 1 |
| Total added | 55 | 11 |

All 12 institutions remain sampled, not complete. The inherited Directory queue now has **47 organisations linked to sampled positions and 150 awaiting position-level research**. That measures progress through one 197-label body index, not national office coverage.

## Read the results

- [New position register](Position_register.md): all 66 additions, with evidence locators and interpretation limits.
- [Sources and remaining gaps](Sources_and_gaps.md): 33 new source observations and a disposition for every selected institution.
- [Commonwealth body research ledger](Body_research_ledger.md): all 197 inherited labels and their research status.
- [Combined catalogue](catalog.json), [body index](body-universe.json) and [batch manifest](batch-manifest.json): machine-readable records and lineage.
- [Validator](validate_batch.py), [tests](test_batch.py) and [verification record](verification.json): local integrity checks, not substantive human approval.

The [previous population batch](../population-batch-03.2026-10-05/README.md) and [original ontology guide](../spine.v0.1.0/README.md) remain intact. The 211 role templates and canonical ontology v0.3.0 are unchanged.

## Evidence and modelling decisions

Published titles are separated from analyst classifications. Multiple descriptions of a combined role do not create extra seats: this applies to the CER Chair/CEO, CASA aviation-safety director/CEO and finance executive/CFO, NMA and NAA deputy/operating officers, and the four enterprise chief executive/managing director roles. Continuing identity across restructures and the legal relationship between multiple appointments remain unreviewed.

The National Archives Advisory Council stays advisory, not a governing board. Its Deputy Chair is held in the research gaps pending an advisory-deputy type decision; the ordinary-member pool excludes that role. No taxonomy change is silently introduced.

Australia Post's statutory-board member pool is distinguished from company-director pools at NBN, ARTC and Snowy Hydro. These are provisional classifications supported by context sources, not canonical legal-status or ownership assertions. The inherited broad boards family includes advisory and executive types: use the specific role type and function facet, not the family name, to interpret a record. Cultural agency heads remain agency-head templates, not a newly asserted service-delivery coverage cell.

## Limits that need attention

National Gallery direct staff and Council pages could not be inspected. Three executive labels use readable official Directory evidence with explicit 2023/2024 parent or detail dates and a 2026 COO detail date; they do not certify a current structure. Council and Foundation positions remain unenumerated.

ARTC's Board page retains a Deputy Chair heading alongside text describing a June 2026 resignation. That role is deferred pending source reconciliation, without inferring vacancy or nonexistence. CASA's introductory Board composition and listed profiles also need reconciliation; no capacity is imported. AMSA's unnamed portfolio-department Board office remains unresolved and is excluded from the ordinary-member pool.

Of the 33 new source observations, 27 substantive HTML pages were read and six candidate routes were unavailable. Some readable pages supply context or chart discovery only, not office evidence. Linked charts, charters and source webpage bytes were not archived. An access date is not a legal effective date.

## Approval and scope boundary

No holders, contact details, outreach, database imports or MCP deployment are included. New records remain provisional and unreviewed. Passing checks and assistant reviews are not P or coworker approval.

A later canonical import requires identity reconciliation, reviewed mappings and separate exact apply authorization. This batch does not provide that authorization.

## Remaining work

The next useful expansion is state and territory administration and public-service bodies, so the national spine does not grow only at Commonwealth level. Start with a dated official body universe and a bounded leadership sample across all eight jurisdictions, preserving their differing structures.

The Commonwealth queue still has 150 unlinked entries, and every sampled institution needs deeper enumeration. Local councils, lower courts, health and education institutions, special territories, committees and public organisational jobs remain substantial gaps. Reconcile AGOR and PGPA scope before claiming a complete Commonwealth body universe.

## Reproduce the checks

Run from the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-04.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/spine.v0.1.0 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-02.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-03.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-04.2026-10-05 -p 'test_*.py'
```

These checks run without network access or database writes. They verify structure, evidence references, seed-to-record accounting and preservation of earlier snapshots—not legal currency, source truth or exhaustive coverage.
