# Government positions population batch five

5 October 2026 · Offices first · Local research only

This batch adds **44 identifiable position descriptions across 16 central administrative institutions in all six states and the ACT and Northern Territory**. It extends the earlier parliamentary, political and court leadership samples into central coordinating departments and treasury/finance administration. All 215 earlier records are preserved unchanged.

The combined catalogue now contains **229 identifiable position descriptions and 30 grouped pools**. New records remain provisional and unreviewed. These figures are not counts of people, a current establishment list or a national completeness measure.

## Population by jurisdiction

| Jurisdiction | Institutions sampled | Positions added |
| --- | ---: | ---: |
| New South Wales | 3 | 8 |
| Victoria | 2 | 8 |
| Queensland | 2 | 2 |
| Western Australia | 2 | 8 |
| South Australia | 2 | 8 |
| Tasmania | 2 | 5 |
| Australian Capital Territory | 1 | 3 |
| Northern Territory | 2 | 2 |
| Total | 16 | 44 |

Depth varies with the readable evidence. Queensland and Northern Territory departments are head-only samples; Tasmania's Treasury is Secretary-only. A smaller sample does not imply a smaller institution or fewer real offices.

The [selected institution ledger](Jurisdiction_research_ledger.md) identifies the 16 bodies. They are an analyst-selected set grounded in official pages, **not a fully enumerated state or territory agency universe**. Each jurisdiction's public-administration coverage cell moves to sampled; no jurisdiction or branch is marked complete.

## Read the results

- [New position register](Position_register.md): all 44 additions, with sources, locators and interpretation limits.
- [Sources and remaining gaps](Sources_and_gaps.md): 46 source observations and the gaps for every selected institution.
- [Selected institution ledger](Jurisdiction_research_ledger.md) and [machine-readable selection](jurisdiction-sample.json): jurisdiction-aware institutional contexts and links.
- [Combined catalogue](catalog.json) and [batch manifest](batch-manifest.json): complete combined data and additive lineage.
- [Validator](validate_batch.py), [regression tests](test_batch.py) and [verification record](verification.json): local integrity checks, not P or coworker approval.

The [previous batch](../population-batch-04.2026-10-05/README.md), 211 role templates and canonical ontology v0.3.0 remain unchanged. The inherited [Commonwealth index](body-universe.json) is also unchanged: 197 rows, with 47 linked to sampled positions and 150 unlinked. This state/territory batch does not count against that Commonwealth queue.

## Structural distinctions preserved

NSW's Premier's Department and The Cabinet Office are separate published institutional contexts. No legacy Department of Premier and Cabinet identity is silently carried across their split. WA's published Treasury and Finance name is retained without asserting continuity with historical structures.

The ACT's Treasury roles sit inside the combined Chief Minister, Treasury and Economic Development Directorate. No second standalone Treasury department or municipal government layer is invented. ACT and NT positions retain territory-level classification rather than state or Commonwealth classification.

Identical department names across jurisdictions receive distinct contexts. Five Treasury and Finance departments are not one entity. Administrative Under Treasurer titles are not political Treasurer offices; the ACT stream-head mapping also does not imply the same formal rank as state departmental heads.

Combined descriptions remain single records: ACT Head of Service and Director-General; Tasmania Secretary and Head of the State Service; Tasmania Associate Secretary and Chief Operating Officer; and SA Deputy Under Treasurer and Chief Operating Officer. This preserves the published wording without declaring that their legal appointments are permanently identical.

## Source quality and uncertainty

Of the 46 source observations, 41 were readable HTML and five were unavailable routes. Some readable pages provide institutional context or chart routes only, not role evidence. Every adopted position cites readable role-label evidence.

South Australian deputy, operating and selected director descriptions are explicitly from a 30 June 2025 annual-report snapshot. Queensland DPC's key-people page has a 2024 date. Several NSW, ACT and Tasmania labels appear on official circular, program, advisory-council, disclosure or policy pages rather than current organisational charts. Those provenance and freshness limits remain visible beside the affected records.

Linked PDF, PPTX, DOCX and image charts were not inspected in this bounded HTML pass. Unit headings alone did not create head-of-unit positions. Names, appointment dates and acting arrangements were not converted into holder or vacancy records. Original page bytes were not archived.

## Approval and scope boundary

No holder records, contact details, outreach, database imports or MCP deployment are included. Role types and function facets are analyst proposals, not legal powers, formal grades or cross-jurisdiction rank equivalences. Passing tests and assistant reviews do not constitute P or coworker approval.

Canonical import remains a separate gated process requiring identity reconciliation, reviewed mappings and exact apply authorization. This batch grants no such authorization.

## Remaining work

First deepen the thin central-administration samples using the linked official charts, then reconcile older and incidental role descriptions against dated current structures. Complete official body universes for each jurisdiction are still a separate research task; the selected-body set here must not be used as their denominator.

Next broaden state and territory coverage into integrity and electoral offices, courts and tribunals, health and education institutions, service departments and local government. Parliamentary and political roles also need deeper enumeration. The Commonwealth backlog, special territories, ordinary public organisational jobs, committees and legal appointment relationships remain unfinished.

## Reproduce the checks

Run from the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-05.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/spine.v0.1.0 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-02.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-03.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-04.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-05.2026-10-05 -p 'test_*.py'
```

Checks run without network access or database writes. They test evidence references, jurisdiction scoping, source-to-record accounting and additive preservation—not source truth, legal currency or complete coverage.
