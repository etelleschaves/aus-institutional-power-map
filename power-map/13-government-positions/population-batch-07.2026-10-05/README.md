# Government positions population batch seven

5 October 2026 · Offices first · Local research only

This batch adds **39 identifiable office descriptions** across audit, ombudsman, electoral and anti-corruption institutions in all eight states and territories. The combined catalogue now contains **285 identifiable descriptions plus 30 grouped pools**: 315 records, with all 276 inherited records unchanged.

The selection comprises 32 category rows, not 32 independent agencies or an exhaustive institutional universe. Thirty-one rows have sampled office descriptions. The NT ombudsman row remains deferred while public sources describe a combined Integrity and Ethics Commissioner alongside older role labels.

## What was added

| Jurisdiction | New descriptions | Sampled category rows | Deferred category rows |
| --- | ---: | ---: | ---: |
| NSW | 4 | 4 | 0 |
| VIC | 5 | 4 | 0 |
| QLD | 4 | 4 | 0 |
| WA | 7 | 4 | 0 |
| SA | 7 | 4 | 0 |
| TAS | 5 | 4 | 0 |
| ACT | 4 | 4 | 0 |
| NT | 3 | 3 | 1 |
| Total | 39 | 31 | 1 |

These counts measure published descriptions, not people, filled jobs, distinct legal appointments or completion. The 31 new institutional contexts are provisional navigation labels. A shared office can span jurisdictions or functions without implying a separate person or employer.

## Read the results

- [New position register](Position_register.md): all 39 titles, template mappings, evidence locators and limits.
- [Institution research ledger](Institution_research_ledger.md): all 32 category selections, record links and gaps.
- [Sources and gaps](Sources_and_gaps.md): all 65 new source observations and the principal unresolved questions.
- [Combined catalogue](catalog.json), [selection index](integrity-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [NSW, Victoria and Queensland](research-east.json), [WA, SA and Tasmania](research-south.json), [ACT and NT](research-territories.json).

## Identity distinctions retained

The [NT commissioner's page](https://icac.nt.gov.au/about/about-the-commissioner) and [agency overview](https://icac.nt.gov.au/about) describe an Integrity and Ethics Commissioner encompassing several integrity functions. The [NT Ombudsman people page](https://ombudsman.nt.gov.au/about-us/our-people) still shows older office labels. One combined published description has been added; no separate NT ombudsman description is added in this batch. This does not establish abolition, statutory merger, staffing numbers or commencement dates. Legal identity reconciliation remains open.

The [ACT Ombudsman's role page](https://www.ombudsman.act.gov.au/about-us/our-role) says the Commonwealth Ombudsman is also the ACT Ombudsman. The ACT description therefore marks a jurisdictional function, not a claim of another officeholder or employer.

Published Commissioner, Chief Commissioner, Chairperson and deputy titles are retained rather than standardised into a fictitious uniform rank. Existing role templates are analytical categories, not findings of equivalent powers, employment status or legal office creation. For example, Queensland's CCC Chairperson maps to the anti-corruption template without changing the published title. The ACT electoral deputy appears as permanent staff and was excluded from this office-focused batch. Selected deputy descriptions elsewhere remain subject to their individual source and office-form limits.

Dated announcements support some labels where direct agency pages could not be read. Their dates are neither office creation dates nor evidence of present occupancy. Acting-holder annotations are not separate offices, and no holder names were transferred.

## Continuity and validation

The 211 role templates and canonical ontology v0.3.0 are unchanged. Local schema v0.1.1 is a byte-identical copy of batch six. The three inherited PDF observations retain their original receipts in that batch; no new PDF evidence is claimed here. New observations comprise 46 readable HTML sources and 19 unavailable routes.

Only the eight state/territory oversight coverage cells are extended. They say `sampled`, never complete. The [historical Commonwealth index](body-universe.json) and [batch-five institution selection](jurisdiction-sample.json) are byte-identical parent copies, not updated link indexes. The Commonwealth queue remains 197 rows: 47 linked and 150 unlinked.

Validation checks the unchanged parent-six bundle and PDF receipts before allowing the legacy compatibility check. The combined catalogue is checked against the local schema and the unchanged legacy validator through a temporary, in-memory compatibility projection. Stored PDF provenance is never relabelled as HTML. Semantic checks and frozen research/selection/manifest digests catch altered evidence, IDs, scope and cross-file accounting; they do not certify live source truth.

## What remains

All additions are provisional and unreviewed. Assistant research and tests are not P or coworker approval. This work includes no holders, contacts, outreach, imports, database changes or MCP deployment.

Next, reconcile the NT combined-office transition with authoritative legal and organisational evidence before expanding its separate functional offices. The four deferred SA/NT organisational-chart investigations and six unresolved SA descriptions from [batch six](../population-batch-06.2026-10-05/README.md) remain separate and unchanged.

The next broad population tranche should cover state and territory courts and tribunals, beginning with published judicial leadership and court/tribunal registries. Service-delivery departments, local governments and special territories still require substantial work. Remaining integrity deputies, commissioners, boards, inspectors and administrative staff are not exhaustively enumerated. National and jurisdiction completeness remain unknown.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-07.2026-10-05/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-07.2026-10-05 -p 'test_*.py'
```

The verification record reports actual results, prior-snapshot hashes and review limits. All validation is offline and read-only.
