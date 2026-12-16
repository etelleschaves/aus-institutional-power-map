# School leadership title distinctions

7 October 2026 · Population batch fourteen · Offices first · Local research only

This batch adds separate analytical templates for Associate Principal and Assistant Principal, then uses them for two unquantified school-scoped categories at Perth Modern School and Darwin High School. It preserves published wording without treating either title as Deputy Principal.

The combined catalogue contains 213 templates and 498 descriptions: 441 identifiable descriptions plus 57 pools. The increase is two grouped categories, not two permanent posts or two people. All 496 inherited descriptions remain unchanged.

## What changed

| Institution | Local template | Added description | Evidence boundary |
| --- | --- | --- | --- |
| Perth Modern School, WA | school_associate_principal | Associate Principal roles — grouped description | Unqualified published label; repeated entries are not counted as seats. |
| Darwin High School, NT | school_assistant_principal | Assistant Principal roles — grouped description | Shared prefix of qualified titles; no bare unqualified post is asserted. |

Perth's [School Leadership Team](https://www.perthmodern.wa.edu.au/school-leadership-team/) publishes Associate Principal. Darwin's [Staff Contacts](https://darwinhigh.nt.edu.au/staff/) publishes Assistant Principal with six distinct qualifier strings. Those strings are retained as observations; repeated wording is deduplicated as text, not people.

This is a local analytical vocabulary extension, not a canonical ontology release or a schema change. The existing school_deputy and school_principal templates are unchanged. No equivalence, hierarchy, reporting relationship, national applicability or legal classification is asserted.

## Read the records

- [Taxonomy review](Taxonomy_review.md): the two local decisions, exact title observations and unresolved relationships.
- [Position register](Position_register.md): both grouped descriptions and their evidence.
- [Sources and gaps](Sources_and_gaps.md): four fresh HTML observations and access limits.
- [Combined catalogue](catalog.json), [taxonomy extension](taxonomy-extension.json), [research detail](research-schools.json), [school follow-up selection](school-leadership-sample.json) and [manifest](batch-manifest.json).
- [Validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- [Previous frontline-institution batch](../population-batch-13.2026-10-07/README.md).

## What remains unresolved

The three Deputy Principal slots deferred in batch thirteen remain deferred. Separately recording Associate Principal at Perth and Assistant Principal at Darwin does not show that Deputy Principal exists, is absent or is equivalent. Hobart College's deputy category remains unestablished. The historical frontline selection is byte-identical, including its partial statuses.

Perth's public-school context refers to a 2023 review. Darwin's official public-school listing is not used to reconcile Darwin Middle School, campus identity or school continuity. Neither fresh access nor a website footer proves current establishment. No holders, contacts, student data, capacities, tenure dates or vacancy findings are retained.

## Preservation and validation

The canonical ontology remains v0.3.0 and the local schema remains v0.1.1. All inherited templates, positions, bodies, sources, metadata and jurisdictions remain unchanged. The two school contexts are reused, not duplicated. Schema and all nine historical selection indexes are byte-identical to batch thirteen.

Only the WA and NT service_delivery coverage cells receive new source and record references. Their status and next action are unchanged; the other 478 cells are exact. Coverage remains 480 cells: 100 sampled, 372 not_surveyed and eight route_only. These are research statuses, not completeness percentages.

Four source observations were freshly read as HTML; their URLs recur from the earlier batch and are not four independent new corroborations. The combined source ledger contains 610 observations. No PDF was newly inspected. The validator checks the actual unchanged parent bundle and inherited PDF provenance before a private compatibility check; projected source states are never saved. Validation and assistant review are not P or coworker approval.

The source-linked Markdown registers distinguish published labels from analytical decisions. All additions remain provisional and unreviewed. No database import, canonical change, MCP deployment or outreach is included.

## Recommended next tranche

A read-only route assessment identified six candidates for the next bounded hospital and emergency-service batch. None is populated by this batch.

| Candidate category | Fixed institutional scope and official route | Main issue to resolve before population |
| --- | --- | --- |
| Hospital-site general management | Canberra Hospital within [Canberra Health Services](https://www.canberrahealthservices.act.gov.au/about-us/Our-structure-and-executive-team) | Establish a site context distinct from the existing provider; do not duplicate its CEO. |
| Hospital-site medical direction | Canberra Hospital section of the same [CHS structure](https://www.canberrahealthservices.act.gov.au/about-us/Our-structure-and-executive-team) | Preserve site scope where the same title occurs elsewhere. |
| Provider-wide medical leadership | [Cairns and Hinterland HHS structure](https://www.cairns-hinterland.health.qld.gov.au/about-us/who-we-are/organisational-structure) | Keep provider and hospital-site scope distinct; do not adopt displayed vacancy as current status. |
| Hospital-institution nursing leadership | [Royal Children's Hospital executive](https://www.rch.org.au/rch/about-us/executive/) | Preserve a compound heading as one description unless evidence supports separate posts. |
| Fire-service operations leadership | ACT Fire & Rescue section of the [ESA text structure](https://data.esa.act.gov.au/about-esa/organisational-structure) | Keep title and portfolio distinct; this is not a station or incident-command role. |
| Ambulance operations leadership | [Queensland Ambulance Service structure](https://www.ambulance.qld.gov.au/about/organisational-structure) | A multi-region portfolio does not create new geographic jurisdictions or authority edges. |

Review template fit first. Hospital-site management and emergency operational leadership must not be forced into chief-executive templates. Clinical leadership can be assessed against the existing health_clinical_director template, retaining institutional level separately. Ambiguous combined SLHD rows, acting-qualified QAS alternatives, station roles and ward roles remain outside this proposed six-slot batch. The plan is not an assertion of current staffing or legal powers.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-14.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-14.2026-10-07 -p 'test_*.py'
```
