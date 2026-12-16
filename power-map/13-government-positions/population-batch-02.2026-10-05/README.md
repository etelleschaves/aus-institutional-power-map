# Government positions population batch two

5 October 2026 · Offices first · Local research only

This batch turns the first ontology into a larger, auditable research register. It adds Commonwealth departmental leadership and diverse governance roles, fills the remaining selected stable state/territory offices, and creates a body-by-body queue for the next research passes.

## Results

| Workstream | Result | Boundary |
| --- | --- | --- |
| Commonwealth body index | All 197 labels from one Directory index retained | Not all AGOR bodies, not a legal-status review, and not a position census |
| Departmental secretaries | All 16 source rows reconciled: 15 added, Defence reused | No people, term dates or appointment instruments harvested |
| Commonwealth boards and leadership | 22 additions across RBA, CSIRO, ABC, ARENA, AEC and NHMRC | 17 identifiable positions and five pools; overlapping roles are not headcounts |
| Stable state and territory offices | 13 additions | Six Governors, NT Administrator, four Premiers, NT Chief Minister and Queensland Speaker |
| Combined local catalogue | 96 records: 87 identifiable positions and nine pools | 211 role templates remain unchanged; every record is still unreviewed |

The Directory queue currently has **24 rows linked to sampled institutional contexts and 173 awaiting position-level work**. Neither number establishes how many offices exist. Every one of the 197 rows has a visible disposition in the ledger.

The initial 46 position records, their IDs, source observations and institutional contexts are preserved unchanged in the expanded snapshot. The original [first-version package](../spine.v0.1.0/README.md) remains intact. No canonical graph/database records were changed and no MCP was deployed.

## Read the results

- [New position register](Position_register.md): 50 additions with evidence locators and limitations, plus the 16-row secretary reconciliation.
- [Stable office comparison](Stable_office_comparison.md): the selected state/territory offices in one table.
- [Commonwealth body research ledger](Body_research_ledger.md): every directory row and its research disposition.
- [Sources and remaining gaps](Sources_and_gaps.md): new observations and unresolved coverage.
- [Combined machine catalogue](catalog.json), [body universe](body-universe.json) and [batch manifest](batch-manifest.json).
- [Validation code](validate_batch.py) and [adversarial tests](test_batch.py).

The readable views deliberately separate the transcribed body list, sourced position descriptions and analyst navigation links. A body label is not an office; a successful source read is not human approval.

## Modelling decisions preserved

The RBA Governor uses the agency-head role type, not the vice-regal Governor type. The AEC Commission and statutory agency have distinct institutional contexts. NHMRC Council records use the advisory function facet. Chair/deputy roles and ordinary-member pools can overlap; none are added up as a person or authorised-seat count.

Sources that describe acting arrangements yield the substantive office only. No extra Acting Secretary or Acting Chief Executive office is manufactured, and no vacancy is inferred. The two source lists used here retain names only for organisations and offices, not people.

State/territory additions complete the selected comparison set with records for all six state Governors, the NT Administrator, all eight heads of government, all eight parliamentary Speakers, the five upper-house Presidents and the eight Chief Justices. This is a **defined research sample**, not exhaustive state government coverage, and the records do not certify present-day occupancy or every legal power. ACT is treated according to its own structure, with no fabricated Governor or municipal council.

## Checks and approval boundary

The original 27 tests and 20 new batch tests are run separately. The batch checks source-row accounting, all directory dispositions, preservation of earlier records, source access, pool boundaries, advisory classification and rejection of national-completeness, holder and canonical-import claims. Canonical ontology hashes and the parent catalogue/schema/validator hashes are checked.

These are assistant checks, not P or coworker approval. All position and context identities remain provisional. A later canonical import still requires identity reconciliation, reviewed mappings and separate exact apply authorization.

## Next research batch

Prioritise the public leadership, governance and statutory-office descriptions in the **173 unlinked Directory entries**, beginning with institutions that expand mechanisms and functions: service-delivery agencies, revenue and statistics, justice, regulators, cultural institutions and government enterprises. Work in bounded groups with a row disposition for every source entry, including inaccessible and unresolved records.

In parallel, reconcile Directory rows against AGOR and PGPA records before claiming a complete Commonwealth body universe. For states and territories, move beyond the stable-office comparison into department and agency heads, boards, tribunals and lower-court offices. Local councils and the special territories remain distinct later inventories.

Before adding holders, the useful next structural improvement is a reviewed relation model for institutional contexts, formal appointments and office continuity. This does not authorize deployment or outreach.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-02.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/spine.v0.1.0 -p 'test_*.py'
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-02.2026-10-05 -p 'test_*.py'
```

The checks run locally without database or network access. They test structural integrity and accounting, not the meaning or continuing validity of source documents. Source references and limited derived facts are retained; original webpage bytes are not.
