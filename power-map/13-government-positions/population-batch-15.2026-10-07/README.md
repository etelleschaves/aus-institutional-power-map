# Clinical and operational leadership

7 October 2026 · Population batch fifteen · Offices first · Local research only

This batch adds six bounded descriptions across five institutional contexts: two Canberra Hospital site roles, provider-wide medical leadership at Cairns and Hinterland HHS, a compound nursing-leadership role at The Royal Children's Hospital, and two emergency-service operational roles.

The combined catalogue contains 504 descriptions—447 identifiable descriptions and 57 pools—and 214 analytical templates. These are not counts of people or guaranteed permanent seats. All 498 inherited descriptions remain unchanged.

## What was added

| Institutional context | Exact published title | Context retained separately |
| --- | --- | --- |
| Canberra Hospital | General Manager Canberra Hospital | hospital site |
| Canberra Hospital | Director Medical Services | hospital site |
| Cairns and Hinterland Hospital and Health Service | Chief Medical Officer | health service provider |
| The Royal Children's Hospital | Executive Director Nursing and Chief Nursing Officer | hospital institution |
| ACT Fire & Rescue | Superintendent | Operations portfolio; not part of the title |
| Queensland Ambulance Service | Deputy Commissioner Operations, North, Rural and Remote | service operational portfolio |

All six selected research slots are evidenced. This means the chosen budget is met, not that any institution, jurisdiction or sector is complete. The sample covers ACT, Queensland and Victoria only.

## Read the results

- [Position register](Position_register.md): six descriptions with evidence and limits.
- [Institutional scope and taxonomy review](Scope_and_taxonomy_review.md): five contexts, six title/scope observations and template decisions.
- [Sources and gaps](Sources_and_gaps.md): 12 observations—10 readable HTML and two unavailable routes.
- [Combined catalogue](catalog.json), [research detail](research-leadership.json), [clinical and operational sample](clinical-operational-sample.json), [taxonomy extension](taxonomy-extension.json) and [manifest](batch-manifest.json).
- [Validator](validate_batch.py), [tests](test_batch.py) and [verification](verification.json).
- [Previous school-title batch](../population-batch-14.2026-10-07/README.md).

## Why the distinctions matter

Canberra Hospital is a new provisional service-site context, not a second name for Canberra Health Services. The [About Us](https://www.canberrahealthservices.act.gov.au/about-us) distinguishes the named hospitals; [Governance](https://www.canberrahealthservices.act.gov.au/about-us/governance) adds public-provider context. The [Our structure and executive team](https://www.canberrahealthservices.act.gov.au/about-us/Our-structure-and-executive-team) identifies the site general manager and places the selected medical-services title within that hospital's block. North Canberra Hospital's same short title and the provider-wide medical executive remain separate. Chart nesting supports disambiguation, not imported reporting or delegation edges.

The existing service_institution_manager template fits the hospital general manager, so no new hospital-manager synonym is needed. Three clinical descriptions reuse health_clinical_director as a broad analytical grouping. This does not make medical and nursing titles, scope or legal powers equivalent.

One new template, emergency_operational_leader, covers the two selected operational roles without treating them as organisation heads. The defence_security family analytically includes civilian emergency services; it does not imply military status or command powers.

ACT Fire & Rescue's [Organisational Structure](https://data.esa.act.gov.au/about-esa/organisational-structure) publishes Superintendent and Operations separately. The catalogue title remains Superintendent; its key, evidence locator and role observation preserve the Operations portfolio. It is not a station or incident-command role. QAS's [Organisational structure](https://www.ambulance.qld.gov.au/about/organisational-structure) embeds its northern portfolio in the full title. The neighbouring southern role's acting qualifier is not transferred; portfolio regions do not become new jurisdictions.

The RCH [RCH Executive](https://www.rch.org.au/rch/about-us/executive/) supplies one compound nursing heading, not evidence to split two posts. Historical biography wording containing Allied Health is not substituted. The Cairns [Organisational structure](https://www.cairns-hinterland.health.qld.gov.au/about-us/who-we-are/organisational-structure) supplies the medical-leadership title; its displayed vacancy marker is not adopted as a present vacancy finding.

## Preservation and limitations

The new catalogue contains 265 provisional institutional contexts: one added Canberra Hospital context and four reused contexts for this batch. All 264 inherited contexts remain unchanged. All 41 geographic scopes, metadata, earlier positions/sources and 213 inherited templates remain unchanged.

The canonical ontology remains v0.3.0 and local schema v0.1.1. Schema and ten historical selection indexes are byte-identical to parent fourteen. Five existing coverage cells receive source/record references only: ACT, QLD and VIC service_delivery; ACT and QLD defence_security. Status and next actions stay unchanged, as do the other 475 cells. Coverage remains 480 cells, with 100 sampled, 372 not_surveyed and eight route_only. National and jurisdiction completeness remain unknown.

The source ledger now contains 622 observations. Fresh readings of recurring URLs are not independent corroborations. Two failed CHS location routes remain unavailable; readable About and Governance pages supply bounded site context. No PDF or source-byte archive was newly inspected or created. Page dates, chart dates, biographies and vacancy markers do not establish role-validity dates or current establishment.

All additions remain analyst-proposed, provisional and unreviewed. Assistant validation is not P or coworker approval. No holders, contacts, patient/student records, numerical capacities, current occupancy, canonical/database imports, authority edges, outreach or MCP deployment are added.

Earlier Deputy Principal gaps, SA/NT identity investigations, NT integrity transition, specialist-court deferrals, Buloke's executive gap and historical Coober Pedy limitations remain open. These six entries do not resolve those questions.

## Recommended next step

Run a coverage checkpoint across the entire government spine before choosing the next bounded population batch. Compare branches, jurisdictions and role families, keeping sampled, deferred and not_surveyed distinct. Special-territory arrangements and unresolved specialist-court categories are candidates for the next research plan; neither is researched or populated by this recommendation.

The checkpoint should also identify where scope or identity needs review before adding more roles. This is especially important for repeated titles across hospital sites and operational portfolios. Source-linked scope distinctions now exist for this batch, but no reporting graph or holder layer has been authorised.

## Reproduce the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-15.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-15.2026-10-07 -p 'test_*.py'
```
