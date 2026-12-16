# Whole government spine coverage checkpoint

7 October 2026

The government-position spine now has a substantial evidence-linked register, but it is not yet balanced across the original remit. Administrative leadership is comparatively well sampled; parliamentary machinery, political staff, ordinary professional roles, diplomacy, military justice and joint or temporary arrangements remain thin or entirely unpopulated. The next phase should address these differences deliberately, not treat another long leadership list as evidence of whole-system completeness.

This checkpoint audits the preserved first snapshot and population batches two through fifteen. It does not add offices, certify current establishment, re-read every external source, approve identities or change the canonical ontology. The user's office-first choice and prohibition on outreach remain in force. All findings describe the local research collection as recorded, not an independently certified account of Australian government today.

## Read the checkpoint

- [Coverage tables](Coverage_tables.md): every jurisdiction and research scope, all 12 domains, all 20 families, all 214 templates, function facets and growth across 15 snapshots.
- [Deferred research register](Deferred_research.md): exact unresolved selections, nested title reconciliations, historical caveats and notes superseded by later research.
- [Recomputable coverage data](coverage-audit.json) and [independent calculations](independent-metrics.json): counts and record-level template memberships, with explicit measurement rules.
- [Machine-readable deferred audit](deferred-audit.json): selection-level provenance and preserved research gaps.
- [Verification record](verification.json): fresh checks, preservation hashes and what was not verified.

The underlying evidence is in the [latest catalogue](../population-batch-15.2026-10-07/catalog.json) and historical ledgers. This report interprets those records; the original observations and their limitations remain authoritative for what was actually inspected.

## What exists now

| Measure | Recorded result | Interpretation |
| --- | --- | --- |
| Position descriptions | 504 | 447 identifiable descriptions and 57 bounded pools, not 504 people or permanent seats |
| Description forms | 229 offices, 218 organisational jobs, 57 aggregates | Organisational jobs and formal legal appointments are not interchangeable |
| Analytical templates | 214 in 20 families | 84 instantiated and 130 unused; template presence does not establish an office |
| Institutional contexts | 265 | All have at least one description; 146 have only one, so context coverage is often shallow |
| Geographic and research scopes | 41 | One national container, Commonwealth, six states, ACT and NT, eight additional territories, and 23 local scopes |
| Research cells | 480 | 100 sampled, 8 route only and 372 not surveyed; applicability and completeness remain unassessed |
| Source observations | 622 | 578 distinct exact-string URLs; repeated URLs are not independent corroboration |
| Direct role evidence | 536 links to 306 source observations | All links point to recorded HTML or PDF reads; all claim scopes are existence and label only |
| Substantive status | All 504 provisional and unreviewed | Currentness, vacancy, validity dates and capacity are not assessed or populated |

These totals reconcile independently. Eight compound descriptions have two template tags, so template-row totals sum to 512 rather than 504. Eleven descriptions have two function facets, giving 515 facet assignments. Family and domain totals happen to sum to 504 because no current description spans families; that should not become an assumption about future data. [Computed tables](Coverage_tables.md) and [independent accounting](independent-metrics.json).

## What coverage means

Five different questions must remain separate:

1. **Does the taxonomy recognise a role category?** There are 214 categories, including categories with no examples.
2. **Has a scope or institution been selected for research?** A sampled webpage or institution is not an institutional census.
3. **Is a particular description supported?** The catalogue records evidence for scoped titles or bounded pools.
4. **Have identity, government inclusion and time been reviewed?** No current position has passed substantive identity review in this local extension.
5. **Can we say every eligible office was enumerated?** Not without a dated universe, inclusion rule and reconciled denominator.

Consequently, a sampled domain may conceal an entirely empty constituent family. An unused specialist template may coexist with relevant descriptions under a broader template. For example, the National Library, National Museum and National Gallery have director descriptions under agency leadership even though the library-head and museum-head templates are uninstantiated. Similarly, the service_delivery domain contains 17 descriptions and the corresponding facet tags 27, but neither measures service-sector research: batch ten separately sampled 31 new health, education, transport and housing leadership descriptions under public administration. [Service-sector cohort](../population-batch-10.2026-10-05/Institution_research_ledger.md), [latest catalogue](../population-batch-15.2026-10-07/catalog.json).

### The matrix needs an applicability layer

The grid is mechanically 40 non-country scopes multiplied by 12 domains. Its 372 not-surveyed cells comprise:

| Scope group | Not-surveyed cells | What this does and does not mean |
| --- | --- | --- |
| Commonwealth and eight states and territories | 23 | Research gaps within the nine principal government scopes, not proof that every domain applies identically |
| Jervis Bay and seven external-territory placeholders | 96 | All twelve domains unexamined in each scope; arrangements must be established first |
| Twenty-three local research scopes | 253 | Eleven non-local-government domains per scope; not 253 proven missing municipal institutions |

All eight route-only cells are the local_government domain at NSW, VIC, QLD, WA, SA, TAS, ACT and NT scope. Local council descriptions reside in separate local research scopes; ACT's combined territory/local functions must not generate a fictitious council. The country container AUS has no matrix cells and is not an additional office-bearing government.

**Proposal:** add a separate, evidenced applicability review before using this matrix as a research backlog. Initially mark applicability as unassessed; later distinguish applicable, functions represented elsewhere, structurally inapplicable with evidence, and unresolved. Keep this separate from evidence status and population progress. This checkpoint does not mark any cell inapplicable or alter historical statuses. There is no national completion percentage.

## Coverage across branches and institutional functions

The spine correctly avoids forcing every record into an exclusive legislative, executive or judicial tree. Parliamentary membership and ministerial office are different identities; a future person could hold both. Tribunal membership is not automatically a judicial office, court administration is not adjudication, oversight is not a universal fourth branch, and local government is a level rather than another branch. Jurisdiction parent links express scope containment, not control. [Original model and boundaries](../spine.v0.1.0/README.md).

| Area | What is populated | What still needs attention |
| --- | --- | --- |
| Constitutional and vice-regal | Eight descriptions, using three of seven templates | Sovereign, lieutenant-governor and vice-regal support categories uninstantiated; review jurisdiction-specific applicability rather than copying offices between governments |
| Parliamentary membership and leadership | Nine Speakers, six Presidents, two Commonwealth membership pools | No state or territory membership descriptions, constituency inventory, deputy presiding offices, opposition leadership or whips |
| Parliamentary committees and support | No committee descriptions; three Commonwealth support descriptions | Committee chairs, deputies, membership bases and secretariats; state and territory parliamentary administration; broader support roles |
| Political executive and staff | PM, six premiers, two chief ministers and conditional Cabinet Secretary | No minister, assistant minister, parliamentary secretary, deputy head or executive-councillor instances; no political-staff descriptions |
| Public administration | 177 descriptions using 11 of 16 leadership templates | Regional, unit and team management; ordinary professional/operational family has zero descriptions across 21 templates |
| Courts and registry | 47 judicial and 18 court-support descriptions | Specialist deferrals, individual membership/appointment identity and registry depth; sources do not establish every court's current complement or powers |
| Tribunals | 22 descriptions, including four pools, using six of seven templates | Membership classes, full versus part-time bases, legal functions and continuity; not automatic judicial-branch classification |
| Integrity and public legal authority | 43 integrity and 11 regulatory/legal descriptions | All 11 regulatory/legal descriptions are Commonwealth; state/territory legal and regulatory depth is missing despite broad oversight cells being sampled |
| Boards and public corporations | 52 descriptions, including 20 pools | Permanent place identity, membership basis, ex officio participation, nominations versus appointments, complete board universes |
| Defence, policing and emergency services | Chief of Defence Force, four emergency chiefs, two emergency operational leaders | No populated service-chief, police-leadership, security-head, corrections or military-justice templates; civilian emergency examples do not establish military coverage |
| Diplomacy | Nine templates, no descriptions | Mission and consular-post identity, accredited functions and honorary boundaries, based only on public evidence |
| Local government | 72 descriptions in 23 local scopes | No complete council universe, local committee or regional-joint roles; planning, licensing and other subordinate jobs remain priority candidates |
| Public institutions | 17 specifically typed descriptions, plus relevant heads in other families | Teaching and clinical workforce roles, university/TAFE governance, and provider/site distinctions; sector inclusion must be evidenced separately |
| Joint and temporary arrangements | Ten templates, no descriptions | Intergovernmental councils and secretariats, joint bodies, inquiries, royal commissions and territorial arrangements with dated lifecycles |

The six wholly empty families contain 56 templates: parliamentary committees (4), political staff (7), professional/operational work (21), military justice (5), diplomacy (9), and joint/inquiry/territorial arrangements (10). The remaining 74 unused templates sit inside families that have at least some examples. The [full template appendix](Coverage_tables.md) exposes both kinds of gap.

### Membership and place identity need their own workstream

The two Commonwealth parliamentary pools are not interchangeable with a seat register. The Senate pool explicitly covers state-representing places, not territory places; the House pool is not an electoral-division inventory. Council, board, judicial and tribunal pools likewise cannot be expanded into invented numbered permanent seats. A source may establish a category or capacity without establishing persistent individual office identities. [Original identity rules](../spine.v0.1.0/README.md), [seed descriptions](../spine.v0.1.0/Position_seed_register.md).

The first electoral-place pilot should therefore choose a dated official division/constituency universe and define what survives renaming or redistribution. Senate term/place identity and local ward membership require separate models. This is a proposed method, not permission to infer tenure, occupancy or current capacity.

## Coverage across jurisdictions and bodies

The register contains 174 Commonwealth descriptions, 210 state-government descriptions, 48 ACT/NT territory descriptions and 72 local descriptions. State totals exclude separately tagged local scopes. More rows do not prove better completeness: the scope selection and depth differ. The [tables](Coverage_tables.md) show every scope individually.

The strongest available bounded universe is still the single inspected Commonwealth Directory index: 197 body labels, 47 linked to sampled descriptions and 150 not started at position level. Linked rows reference 67 contexts and 159 unique descriptions; that is neither all 174 Commonwealth descriptions nor all AGOR bodies. A listed parent context can lead to several scoped subcontexts. An index row is a body label, not a position, a legal-identity approval or a national denominator. [Preserved source index](../population-batch-15.2026-10-07/body-universe.json).

The state/territory, integrity, court and service indexes are bounded selection cohorts, not complete government directories. Batch ten's 32 selection rows and 31 additions are compatible because one selected context was reused. The city/local cohort has 15 selections: 14 council samples and ACT context only. Later rural research adds different local structures, not representative statistical coverage. [Service ledger](../population-batch-10.2026-10-05/Institution_research_ledger.md), [city/local ledger](../population-batch-11.2026-10-07/Institution_research_ledger.md), [rural ledger](../population-batch-12.2026-10-07/Institution_research_ledger.md).

Jervis Bay Territory, Christmas Island, Cocos (Keeling) Islands, Norfolk Island, Ashmore and Cartier Islands, Coral Sea Islands, Heard Island and McDonald Islands, and Australian Antarctic Territory have no descriptions. They need an arrangement-first study, distinguishing administration, applied laws, service provision and any local governance. A scope placeholder does not imply a parallel parliament, court or council. No claim about their present arrangements is added here.

**Proposal:** retain four distinct universe ledgers: principal institutions; internal units/service sites; office or membership classes; and publicly enumerated positions. Record the source edition, observation and effective dates where available, inclusion rule, duplicate candidates, excluded rows and unresolved rows. Keep these denominators local to the precise universe they measure. Continue the existing Commonwealth index rather than replacing it with another undated list.

## Explicit unresolved research

The [detailed deferred register](Deferred_research.md) distinguishes current tasks from historical notes. Its units differ and must not be summed into a single missing-offices count.

| Cohort | Still open | Important qualification |
| --- | --- | --- |
| Batch six charts and inherited labels | Four of seven chart investigations deferred; six SA title reconciliations remain unresolved within two of them | SA DPC, SA Treasury/Finance, NT Chief Minister/Cabinet and NT Treasury/Finance investigations; six descriptions are not six additional independent investigations |
| Batch seven integrity | NT Ombudsman transition selection deferred, one of 32 category selections | Do not infer continuity between old and new arrangements from titles or administrative placement |
| Batch nine specialist courts | Ten of 32 selections deferred | Naming, institutional overlap, source access and boundary questions differ by row |
| Batch twelve local roles | Buloke administrative-head slot deferred in a three-slot research budget | Published interim wording must not be stripped to invent a permanent-office observation |
| Batch thirteen school roles | Three Deputy Principal category slots still deferred | Perth Modern Associate Principal and Darwin High Assistant Principal findings are separate categories; batch fourteen did not close the Deputy slots |

Coober Pedy's three-description sample uses historical 2023 parliamentary evidence and still needs freshness/continuity review; its recorded disposition is not deferred. Batch eight corroborated eight Chief Justice labels, but did not certify legal continuity or current establishment. Batch five chart-gap wording for Queensland and Tasmania must be read alongside batch six's later additions, not treated as wholly untouched research. ACT's context-only local row is an intentional boundary decision, not a failed search for a municipal council.

## Evidence quality and identity risks

Of the 622 source observations, 501 are recorded HTML reads, three PDF reads, 16 discovery-only routes and 102 unavailable attempts. Direct position evidence uses 303 HTML-source observations and all three PDF-source observations; 519 HTML links and 17 PDF links total 536. There are no direct position-evidence links to discovery-only or unavailable observations. That mechanical result does not independently establish that every locator supports every label. It also does not make unused source observations defective: many support scope, context, exclusions or failed research. [Source accounting](coverage-audit.json).

All source access dates are 5 or 7 October 2026, but publication/effective dates are not structured source fields. Inherited rows were not reverified merely because a later snapshot exists. Every position still has unknown validity and capacity, unassessed currentness/vacancy and unreviewed identity. The 504 recorded readable source observations also happen to equal the 504 description total; they are different measurements with no one-to-one relationship.

The identity risks to resolve before substantially expanding repeated titles are:

- **Job versus legal capacity:** CEO/Principal Registrar compound titles can carry multiple appointments, without establishing multiple jobs or people.
- **Institution versus provider versus site:** Canberra Hospital is a site context, distinct from Canberra Health Services. A related-provider note is not a legal-parent or reporting edge.
- **Title versus portfolio:** ACT's Superintendent and Operations portfolio are separate observations; neither title alone nor a repeated portfolio establishes cross-agency identity.
- **Category versus permanent post:** qualified school-leadership observations and interim labels do not justify stripping qualifiers or creating stable seat counts.
- **Label versus continuity:** a rename, transfer, abolition, merger or re-creation requires an explicit dated decision, not matching words.
- **Government boundary:** public funding, statutory origin, AGOR inclusion or service delivery alone does not settle whether every post belongs here.

These are demonstrated constraints, not newly discovered reasons to delete existing records. The [batch fourteen taxonomy review](../population-batch-14.2026-10-07/Taxonomy_review.md), [batch fifteen scope review](../population-batch-15.2026-10-07/Scope_and_taxonomy_review.md) and [original model](../spine.v0.1.0/README.md) preserve the relevant distinctions.

## Connection to the original power map

The [original institutional map](../../../Australian_institutional_power_map%20to%20provide.md) asks for more than office lists. Its role-slot section includes ministers, shadows, chiefs of staff, committee secretariats, university governance and council planning roles; several remain absent here. Shadow minister is also a taxonomy-review question because there is no dedicated template in the current 214-template list. It should not silently become a minister or adviser instance.

Its mechanism section asks who appoints, funds, regulates, reviews, nominates and participates. The spine can anchor those claims, but every one of its current 536 evidence links is limited to existence and label. No power should be inferred from a title, portfolio location, chart adjacency or scope-parent link. Specific appointment, removal, delegation, independence, reporting and resource claims require separate dated evidence and, where needed, approved schema/predicate changes.

The wider project's parties, unions, private capital, media, professional bodies, charities, contractors and informal access mechanisms remain separate workstreams unless a specific governmental role qualifies for this spine. Their absence from this government-only register does not show that the wider power map has ignored them. This checkpoint is not a fresh audit of those other applications or datasets.

## Recommended research sequence

These are proposed next tranches, not started population work or approval requests for deployment. The ordering prioritises gaps that improve the original power questions, preserves unresolved evidence, and gives each tranche a bounded exit condition.

| Order | Work package | Bounded deliverable and exit condition |
| --- | --- | --- |
| 1 | Coverage and identity foundations | Introduce a separate applicability-review ledger, define dated institutional universes, triage the exact deferred register and design source-time/continuity fields. Every selected issue ends as evidenced, explicitly deferred or excluded with a reason; unavailable evidence is not forced into closure. |
| 2 | Legislative and political-executive pilot | Start with a dated Commonwealth ministry/assistant-ministry universe and selected standing/joint committee chair, deputy and secretariat roles. Review shadow-office taxonomy and one chamber's membership identity rules. Keep office, membership, portfolio and occupancy distinct. Then extend with explicit state/territory exception checks. |
| 3 | Eight special-territory scope reviews | Produce one arrangement and applicability record per placeholder before choosing positions. Separate administration, applied law and delivery; add only specifically evidenced offices. Do not manufacture eight copies of a state government. |
| 4 | Roles close to actual decisions | Select a small cross-jurisdiction set of published procurement/grant, planning/licensing, registry, regional and service-operational positions. For each, distinguish organisational job, statutory office, delegated capacity and occupational class. This is breadth of mechanisms, not an attempted workforce census. |
| 5 | Remaining empty families and institutional boundaries | Bounded pilots for public political staff, diplomacy, military justice and intergovernmental/inquiry roles; separate university/TAFE, land/joint/delegated-body inclusion reviews. Use only public institutional role information and preserve exclusions. |
| 6 | Authority and lifecycle integration design | Specify dated labels/attachments, external identifiers, membership bases and continuity decisions. Trial claim-specific authority evidence for a small reviewed set. Reconcile canonical identities before proposing an import; do not infer powers from existing existence evidence. |

Work package one need not resolve every inaccessible source before package two begins. Its purpose is to make the unknowns explicit and avoid multiplying unresolved identities. A practical next population tranche is package two: it addresses several genuinely empty or shallow areas without requiring holders, outreach or MCP deployment.

No new user decision is required to accept this checkpoint as an audit. Before the next tranche, confirm its bounded scope. Legal/government boundary choices, taxonomy changes, substantive identity approval, canonical apply authorisation, holders and any MCP deployment remain distinct decisions. Internal review is not P's approval.

## Verification and limits

The fresh batch-fifteen validator passed. All 24 new coverage-audit tests passed, including negative tests for duplicated IDs/cells, missing references, unread evidence, wrong scope assignments, false completeness assertions and changing a frozen checkpoint by discovering future batches. Independent calculations agree for all families, scopes, domains, templates, template-position memberships and historical snapshot totals. [Verification record](verification.json).

Recorded hashes for all 15 historical snapshots and the five protected canonical files were checked. No historical catalogue, selection index, taxonomy or canonical file was changed. The only existing document updated is the government-position area's navigation README. There was no external source reread, holder collection, database import, outreach, approval or MCP deployment in this checkpoint. Markdown content and local links were checked; rendered layout was not visually inspected.

To reproduce from the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/coverage-checkpoint.2026-10-07/audit_coverage.py --check-saved
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/coverage-checkpoint.2026-10-07 -p 'test_*.py'
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-15.2026-10-07/validate_batch.py
```
