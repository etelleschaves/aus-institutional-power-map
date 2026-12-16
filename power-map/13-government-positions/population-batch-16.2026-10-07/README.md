# Commonwealth executive and parliamentary committee positions

7 October 2026 · Population batch sixteen · Local research, unreviewed

This batch applies the new [coverage and identity foundations](../coverage-foundations.2026-10-07/README.md) to two gaps identified in the whole-spine checkpoint: Commonwealth political-executive titles and parliamentary committee roles. It adds 83 provisional descriptions, preserves all prior records and explicitly retains the labels that need further identity or taxonomy work.

The ministry evidence is **as at 1 July 2025**, although PM&C's index linked it as latest when inspected on 7 October 2026. This is a dated title register, not a certification of the October 2026 ministry or staffing establishment. No holder names, other-chamber representatives, contacts, appointments, powers or reporting edges were imported.

## Read this batch

- [Position register](Position_register.md): all 83 new descriptions with source locators.
- [Ministry title universe](Ministry_title_universe.md): all 83 observed source labels, including reuses and deferrals.
- [Identity and time review](Identity_and_time_review.md): five pending modelling proposals and their evidence.
- [Sources and remaining gaps](Sources_and_gaps.md): fresh reads, failed routes, scope boundaries and unresolved selections.
- [Catalogue](catalog.json), [manifest](batch-manifest.json) and [verification](verification.json): machine-readable data, dependencies and verification limits.

## What was added

| Workstream | Result | Counting boundary |
| --- | --- | --- |
| Dated ministry list | 75 new descriptions: 49 minister, 25 assistant-minister and one Deputy Prime Minister | Published role labels, not people, permanent seats or exclusive legal powers |
| Inherited executive labels | Prime Minister and Cabinet Secretary linked to existing descriptions | No duplicate, changed evidence or removal of Cabinet Secretary's conditional limitation |
| Deferred ministry labels | Six explicit parenthetical labels retained for later review | Five chamber leadership/business roles and the Executive Council vice-presidency |
| House Standing Committee on Economics | Chair, Deputy Chair, Committee Secretary | Three role descriptions within the chosen committee/chamber scope |
| Senate Economics References Committee | Chair and Deputy Chair | Secretary deferred: the inspected page identifies a generic shared secretariat, not an explicit secretary title |
| Joint Committee of Public Accounts and Audit | Chair, Deputy Chair, Committee Secretary | Joint context kept separate from either chamber and from executive audit bodies |

The ministry source contains 76 main Title-column rows and seven separately parenthesised labels across 15 portfolio sections: 83 occurrences, all dispositioned as 75 additions, two inherited-label links and six deferrals. Exact-title duplicates were not found. Compound titles remain whole. The responsibilities guide's repeated offices across department tables are not counted again. [PM&C dated list](https://www.pmc.gov.au/resources/ministry-list-1-july-2025) and [ministry index](https://www.pmc.gov.au/government/administration/ministry-lists).

Assistant Treasurer is classified as minister because the guide explicitly labels its Role as Minister. It is not classified by the first word of its title. The guide does not have legal force, and its responsibility columns are not imported as authority edges. It also does not show Assistant Minister for Immigration in the readable Home Affairs table; that title relies on the primary ministry list alone. [PM&C responsibilities guide](https://www.pmc.gov.au/resources/ministerial-offices-departments-state-and-guide-responsibilities-1-july-2025).

The committee selection was three role categories at each of three institutions: eight descriptions evidenced and one category deferred. It is not a universe of all parliamentary committees or staff. Three provisional committee contexts are added, with chamber descriptions retained in [the scope sidecar](context-scope.json). The two explicit secretary descriptions are organisational jobs; no assertion is made that they correspond to separate people or exclusive staffing assignments.

## Combined catalogue

| Measure | After batch sixteen |
| --- | ---: |
| All descriptions | 587 |
| Identifiable descriptions | 530 |
| Bounded pools | 57 |
| Role templates | 214, of which 90 now have examples |
| Institutional contexts | 268 |
| Jurisdiction and research-scope nodes | 41 |
| Coverage cells | 480 |
| Source observations | 648 |

The 83 additions use existing templates. Parliamentary committees is newly populated; five families remain entirely without descriptions: political staff, professional/operational work, military justice, diplomacy and joint/inquiry arrangements. Filling three ministerial categories and three committee categories increases template use from 84 to 90; it does not establish complete legislative or executive coverage.

Only Commonwealth legislature and political_executive coverage-cell reference lists change. Their statuses and next actions remain unchanged, as do the other 478 cells. The matrix still has 100 sampled, eight route-only and 372 not-surveyed cells. All inherited templates, jurisdictions, metadata, source observations, positions and institutional contexts are preserved.

All 587 descriptions remain provisional and unreviewed. There is still no national completion denominator. All new current/vacancy statuses are not_assessed, with null validity dates and capacity. The catalogue is not a current officeholder directory.

## Foundations now in use

The [foundation package](../coverage-foundations.2026-10-07/README.md) adds a frozen 480-row applicability baseline, four distinct universe-ledger kinds, twelve identity rules and a source-linked triage queue. It separates research effort, applicability, identity and time without changing the existing catalogue schema or canonical ontology.

Two [applicability observations](applicability-observations.json) propose applicable only for the executive-title categories and committee roles actually observed in this batch. Both remain pending review; all baseline verdicts stay unassessed. Neither proposal implies that all roles in its domain exist or have been enumerated.

The [source-time sidecar](source-temporality.json) distinguishes observation date, document as-at, page updates, contextual dates and future events. It does not copy dates into position validity. For example, the AEC's ACT announcement describes a determination planned for 8 October 2026, after this research observation; it is not recorded as completed.

The four foundation ledgers distinguish institutions, units/sites, office/membership classes and publicly enumerated positions. This batch adds a separately versioned office-label universe, not a replacement for the inherited 197-label Commonwealth body index. The selected committee sample is explicitly not an authoritative universe.

## What remains pending

The six ministry deferrals are Vice-President of the Executive Council; Manager of Government Business in the Senate; Leader and Deputy Leader of the Government in the Senate; Leader of the House; and Deputy Leader of the House. Their wording is recorded, but a dedicated context/taxonomy review is needed before instantiation. They were not silently absorbed into adjacent ministerial descriptions.

The Senate References Committee Secretary category needs explicit role evidence and a check of shared-secretariat identity. Failed retrieval is not evidence of absence. Ordinary committee membership, substitute/participating members, complete staffing and cross-term identity remain outside this sample.

Five [identity proposals](Identity_and_time_review.md) remain pending: the shadow-role boundary; a dedicated shadow-minister taxonomy option; House membership versus electoral geography; redistribution continuity; and claim-scoped time. No shadow template, electoral division, individual seat or continuity decision was added. Official naming guidance does not settle ontology identity, and retaining a division name does not establish unchanged boundaries.

All earlier checkpoint deferrals remain open, including SA/NT charts, the NT integrity transition, specialist-court selections, Buloke and school Deputy Principal slots. This batch routes those issues through the foundation queue; it does not claim to have solved them.

## Evidence and verification

Twenty-six source observations were added: 17 HTML reads and nine unavailable attempts. Seven official Parliament pages were readable in the ordinary browser after web-fetch failures. Both outcomes are retained without treating repeated URLs as independent corroboration. No PDF was newly inspected; the inherited three PDF observations retain their original provenance. All new position evidence points to readable HTML.

The ministry's complete title reconciliation and identity/design sources were independently checked against the official pages. The lead researcher also re-read all seven committee pages and confirmed their role/context distinctions. Mechanical validation checks exact inheritance, the real parent bundle, source/title projections, identity mappings, source dates, explicit deferrals, pending-review boundaries and reproduction of the generated registers. [Verification record](verification.json).

The local schema remains v0.1.1 and the canonical ontology v0.3.0. The schema and eleven historical selection indexes are byte-identical to batch fifteen. The builder and validators do not fetch the web, write the catalogue, open PostgreSQL, contact anyone or deploy an MCP. Tests are internal checks, not P or coworker approval. Markdown content and local links were checked; rendered layout was not visually inspected.

The next bounded step is a review of the pending taxonomy and identity proposals, followed by explicit source research for the six parliamentary/executive-role deferrals and the Senate secretary category. The approved research can continue without holders, canonical import or MCP deployment. Broader state/territory and special-territory work remains on the checkpoint roadmap.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-16.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-16.2026-10-07 -p 'test_*.py'
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-16.2026-10-07/render_documents.py --check
```
