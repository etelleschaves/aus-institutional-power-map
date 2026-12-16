# Government positions population batch three

5 October 2026 · Offices first · Local research only

This batch adds **53 source-backed role descriptions across 11 Commonwealth institutions**, broadening the register into public services, taxation, statistics, financial regulation, prosecution, legislative drafting, administrative review and law reform. It retains all earlier records unchanged and adds no officeholders.

The combined catalogue now contains **130 identifiable positions and 19 grouped position pools**. These are provisional, unreviewed descriptions, not an exhaustive roster, a count of people or a certified statement of legal powers.

## Additions by institution

| Institution | Identifiable positions | Pools |
| --- | ---: | ---: |
| Services Australia | 9 | 0 |
| Australian Bureau of Statistics | 4 | 0 |
| Australian Taxation Office | 6 | 0 |
| National Disability Insurance Agency | 2 | 1 |
| Australian Securities and Investments Commission | 2 | 1 |
| Australian Prudential Regulation Authority | 7 | 2 |
| Australian Transaction Reports and Analysis Centre (AUSTRAC) | 1 | 0 |
| Office of the Director of Public Prosecutions | 8 | 0 |
| Office of Parliamentary Counsel | 1 | 1 |
| Administrative Review Tribunal | 2 | 4 |
| Australian Law Reform Commission | 1 | 1 |
| Total added | 43 | 10 |

Each institution is still sampled, not complete. The inherited Directory queue now has **35 organisations linked to sampled positions and 162 awaiting position-level research**. Those figures measure progress through one 197-label body index, not national office coverage.

## Read the results

- [New position register](Position_register.md): all 53 additions, with evidence locators and interpretation limits.
- [Sources and remaining gaps](Sources_and_gaps.md): 19 new source observations and a research disposition for every selected institution.
- [Commonwealth body research ledger](Body_research_ledger.md): all 197 inherited labels and their updated research status.
- [Combined catalogue](catalog.json), [body index](body-universe.json) and [batch manifest](batch-manifest.json): machine-readable records and lineage.
- [Validator](validate_batch.py), [tests](test_batch.py) and [verification record](verification.json): local integrity checks, not substantive human approval.

The [previous population batch](../population-batch-02.2026-10-05/README.md) and [original ontology guide](../spine.v0.1.0/README.md) remain intact. The 211 role templates and canonical ontology v0.3.0 are unchanged.

## Decisions that matter

The readable register separates published role descriptions from analyst classifications and organisation coverage. Group-scoped executive jobs are distinguishable within the observed structure, but their continuing identity across reorganisations remains to be reviewed.

ATO Directory labels are included with a prominent freshness limitation: the parent and detail pages display inconsistent update dates. They do not certify the current ATO structure. ABS and Services Australia HTML describe September 2026 structures; APRA describes an October 2026 structure. None establishes present-day occupancy.

The Administrative Review Tribunal is not represented as a court. Its combined CEO and Principal Registrar role is one record with two role types. The ALRC President and Commissioner pool retain advisory classification. APRA Deputy Chairs remain a pool; its divisional Executive Directors are not mistaken for board directorships. Pool boundaries can exclude functions without claiming legally disjoint membership classes.

The inherited regulatory/legal taxonomy groups drafting and prosecution under the broad oversight research category. That label is not evidence that OPC or CDPP offices possess an oversight power; the specific role types and source limits take precedence when interpreting them.

## Approval and scope boundary

No holders, contact details, outreach, database imports or MCP deployment are included. Evidence is reference-only; original webpage bytes and linked charts were not archived. New records remain provisional and unreviewed. Passing tests and an assistant integration review are not P or coworker approval.

A later canonical import still requires identity reconciliation, reviewed mappings and separate exact apply authorization. This batch does not provide it.

## Remaining work

The next useful expansion is non-financial regulation and public institutions: environmental and safety regulators, cultural bodies and public enterprises. The 162 unlinked Directory entries remain the Commonwealth research queue; none is silently marked complete.

Deeper work is also needed within these 11 institutions: lower-level leadership, advisory and audit committees, ART jurisdictional-area roles, ATO statutory registrar functions and AUSTRAC's downloadable executive chart. Separately, state and territory agencies, lower courts, local councils and special territories still need systematic population. Reconcile AGOR and PGPA scope before claiming a complete Commonwealth body universe.

## Reproduce the checks

Run from the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-03.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/spine.v0.1.0 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-02.2026-10-05 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-03.2026-10-05 -p 'test_*.py'
```

These checks run without network access or database writes. They verify structure, evidence references, source-to-record accounting and preservation of earlier records—not source meaning, legal currency or exhaustive coverage.
