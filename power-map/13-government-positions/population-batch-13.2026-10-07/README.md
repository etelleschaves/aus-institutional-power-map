# Government positions population batch thirteen

7 October 2026 · Offices first · Local research only

This batch adds 13 descriptions across 12 public-service institutions: four health-provider or hospital executives, four school principals, one grouped school Deputy Principal category and four emergency-service heads. The combined catalogue now contains 441 identifiable descriptions plus 55 pools, or 496 records. All 483 inherited position records remain unchanged.

This is an institution-leadership entry point into frontline services, not a complete frontline workforce or site census. The sample spans all eight states and territories, but does not cover every sector in every jurisdiction. Public-government context is evidenced separately from role labels; public funding or a public-sounding name is not sufficient.

## What was added

| Sector | Selected institutions | New descriptions |
| --- | --- | --- |
| Health | Sydney Local Health District; The Royal Children's Hospital; Cairns and Hinterland Hospital and Health Service; Canberra Health Services | 4 |
| Education | Perth Modern School; Adelaide High School; Hobart College; Darwin High School | 5 |
| Emergency services | Fire and Rescue NSW; Queensland Ambulance Service; South Australian Metropolitan Fire Service; ACT Fire & Rescue | 4 |
| Total | 12 institutions across eight states and territories | 13 |

Nine selections meet their chosen role budget; three school selections are partial. Thirteen of 16 planned research slots are evidenced. This is not a national completeness denominator. A full sample means the selected categories are supported, not that the institution is complete or currently established.

## Read the results

- [Position register](Position_register.md): all 13 descriptions, evidence and limitations.
- [Institution research ledger](Institution_research_ledger.md): all 12 selections, public-scope evidence and unresolved slots.
- [Sources and gaps](Sources_and_gaps.md): 45 observations—36 readable HTML and nine unavailable routes.
- [Combined catalogue](catalog.json), [frontline selection](frontline-sample.json), [manifest](batch-manifest.json), [validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- Research detail: [health institutions](research-health.json), [government schools](research-schools.json) and [emergency services](research-emergency.json).

## Distinctions that matter

Health-service providers are not individual hospital sites. Sydney Local Health District, Cairns and Hinterland Hospital and Health Service, and Canberra Health Services receive provider-level descriptions; no CEO is invented for each hospital they serve. They are also distinct from the departmental heads recorded in batch ten.

The Royal Children's Hospital is the selected public hospital institution. Its [About page](https://www.rch.org.au/rch/about/) explicitly distinguishes the public-sector hospital operator from its private building partner. The foundation, university and research partners are not merged into that institution or presumed governmental.

Perth Modern's [leadership page](https://www.perthmodern.wa.edu.au/school-leadership-team/) uses Associate Principal; Darwin High's [staff page](https://darwinhigh.nt.edu.au/staff/) uses Assistant Principal variants. These are retained as contextual observations for a later taxonomy review, not renamed Deputy Principal. Hobart College's selected deputy category was not established by the readable HTML. All three deputy slots remain deferred, not declared absent.

Adelaide High's [team page](https://adelaidehs.sa.edu.au/about/our-team) explicitly publishes Deputy Principal. This supports one unquantified category description, not a permanent single seat or a headcount. Principal and deputy descriptions cannot be added to infer distinct people or posts.

Emergency-service heads are mapped analytically to the existing emergency_commissioner template. Its defence_security family and defence facet include civilian emergency services; this is not a military-status finding. QAS is distinct from the Queensland Health departmental head. ACT Fire & Rescue is a named service within ESA, not ESA itself or a certified separate legal entity. Its repeated head entry in the [text-only structure](https://data.esa.act.gov.au/about-esa/organisational-structure) is counted once; the PDF was not inspected.

The SA MFS Chief Officer label comes from a [government directory updated 19 August 2025](https://www.sa.gov.au/topics/about-sa/government/departments/metropolitan-fire-service). It is a dated published description, not present occupancy or continued establishment. Unread annual-report and recruitment previews do not add a Chief Executive capacity or a second role.

## Evidence limits and preservation

All additions remain analyst-proposed, provisional and unreviewed. Internal assistant checks are not P or coworker approval. Role forms and templates are analytical, not determinations of statutory office, legal personality, powers, ownership or reporting authority. No holders, contacts, student data, capacities, role-validity dates, current-establishment findings, appointment edges or outreach are added.

Public-sector evidence supports bounded inclusion, not a comprehensive legal-currentness audit. Perth Modern's public-school context refers to a 2023 review. Hobart's departmental page discusses future 2027 arrangements, used only for institutional operating context. Canberra Health Services pages differ in personnel labels; none is retained or resolved. Source dates, biographies and footer timestamps are not position-validity dates.

The 211 templates, ontology v0.3.0, local schema v0.1.1 and all 41 geographic scopes remain unchanged. Schema and eight historical selection indexes are byte-identical to parent twelve. Twelve existing coverage cells receive additive references, move from not_surveyed to sampled and receive revised next actions: eight service_delivery cells for health/schools and four defence_security cells for emergency services. The other 468 cells are unchanged; the matrix remains 480 cells. National and jurisdiction completeness are unknown.

All inherited positions, contexts, sources, metadata and row dates remain unchanged. Earlier SA/NT identity investigations, the NT integrity transition, ten specialist-court deferrals, Buloke's executive gap and Coober Pedy's historical evidence remain open. Commonwealth selections remain 197 labels, 47 linked and 150 awaiting position-level research.

The validator checks the actual unchanged parent-twelve bundle and inherited PDF receipt chain before a private legacy compatibility check. Tests cover fixed selections, public-scope evidence references, title/template projections, separate institutional identities, non-counted deputy pools, additive coverage and preservation. Frozen document digests detect substitution, not live-source truth. [Verification](verification.json) records actual checks. No new PDF inspection is claimed.

No database changes, canonical imports, MCP deployment or communications are included.

## Recommended next population work

Review the observed Associate Principal and Assistant Principal title variants in a separate, explicit taxonomy extension before instantiating them. Their relationship to Deputy Principal should not be assumed from similar duties.

Then extend the sampled institutions below their top leaders: named hospital-site management, published clinical leadership and operational-unit roles, each with institution-specific evidence. Broader special-territory arrangements, remaining courts and local-governance structures remain gaps. This recommendation does not start further work or authorise a canonical change.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-13.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-13.2026-10-07 -p 'test_*.py'
```
