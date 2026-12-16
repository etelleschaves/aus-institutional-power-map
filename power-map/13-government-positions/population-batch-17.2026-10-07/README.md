# Shadow roles and House membership contexts

7 October 2026 · Population batch seventeen · Local research, unreviewed

This batch implements the approved parliamentary identity model with 42 shadow-portfolio descriptions and a separate historical House membership-context pilot. The combined catalogue now contains 629 descriptions: 572 identifiable descriptions and 57 bounded pools, using 215 templates and 269 institutional contexts. It is not a current officeholder directory or a count of all Australian government offices.

## Shadow portfolio roles

The new shadow minister template belongs to the parliamentary-membership family and legislature domain. Its parliamentary facet does not confer executive power, employment or statutory status. The Coalition Shadow Ministry is a separate provisional arrangement, not the Australian Government. The [Parliamentary Education Office](https://peo.gov.au/understand-our-parliament/parliament-and-its-people/people-in-parliament/ministers-and-shadow-ministers) explains the distinction between ministers and shadow ministers.

The [shadow register](Shadow_register.md) reconciles all 89 rendered Title-column label occurrences in the [February announcement](https://www.liberal.org.au/2026/02/17/shadow-ministerial-arrangements): 42 admitted descriptions, 36 excluded-category occurrences, seven deferred wording variants, one deferred tier ambiguity and three repetitions. All 59 selected explicit prose-role phrases are separately retained in [the research record](shadow-research.json).

The page carries a February publication date, but its observed HTML is not an authenticated February establishment snapshot. The [later March announcement](https://www.liberal.org.au/2026/03/16/appointments-to-shadow-ministry) prevents reliance on it as a complete October roster. New validity dates and capacity remain null; current and vacancy statuses remain not assessed. Compound titles and Assisting qualifiers are preserved. Shadow Assistant Treasurer, conflicting wording and adjacent assistant, party, secretary and chamber-business categories are not silently folded into the template.

## Historical House context pilot

The [House register](House_register.md) links 150 geographic contexts to 150 analyst-derived membership descriptions within the existing House institutional context. Every State and Division pair in the [2025 certified-list statistics](https://www.aec.gov.au/Enrolling_to_vote/Enrolment_stats/national/2025-fe.htm) was reconciled against the [2025 divisional-results table](https://results.aec.gov.au/31496/Website/HouseDivisionalResults-31496.htm), preserving both spellings. Counts are NSW 46, Victoria 38, Queensland 30, Western Australia 16, South Australia 10, Tasmania five, ACT three and NT two.

These records live in the [typed House sidecar](house-contexts.json), not the catalogue's admitted position count. Member for wording is explicitly analyst-generated. Geographic source rows are not institutional bodies. Immutable local IDs are separate from names; no external division codes are invented. Election scope, geographic context and membership description remain separate, with boundary editions and numbered Parliament context unresolved.

The existing House membership aggregate remains byte-for-byte represented in the inherited catalogue. Its sidecar decomposition is non-additive: aggregate and components must not be added together. Matching labels do not establish cross-election identity, and a new election does not automatically create a new office. The pilot does not infer territory attachments or extend to Senate seats, wards or multi-member constituencies.

## Shared controls and evidence

The [approved identity implementation](../identity-implementation.2026-10-07/README.md) supplies the approval record, date and continuity contracts, and nine append-only clarifications of failed retrieval dates. No individual identity case has been decided. Source-row and position review statuses remain unreviewed despite approval of the model.

The [catalogue](catalog.json) adds four shadow-source observations: three HTML reads and one unsuccessful Parliament retrieval, bringing its total to 652. The three House-source observations are scoped to the sidecar and are not mixed into that catalogue count. The failed Parliament route supports no substantive position claim. No PDF is newly inspected.

All 587 inherited descriptions, 214 inherited templates, institutional contexts, source records and jurisdiction nodes are preserved. Only the Commonwealth legislature cell's record and evidence lists grow. Coverage remains 100 sampled, eight route-only and 372 not-surveyed cells; there is no national completeness denominator. The five entirely unpopulated families remain political staff, professional and operational work, military justice, diplomacy, and joint or inquiry arrangements.

The local catalogue schema remains v0.1.1 and canonical ontology v0.3.0. This batch explicitly references the unchanged parent schema and historical selection indexes instead of copying them. The [manifest](batch-manifest.json) identifies those dependencies, while [verification](verification.json) records fresh tests and preservation checks. The actual parent chain and inherited PDF provenance are validated before an in-memory compatibility check; no source is reclassified in saved data.

## Remaining work

The next bounded research queue is the six executive or parliamentary titles deferred in batch sixteen and the Senate committee secretary category. Shadow wording and tier deferrals remain explicit, and House boundary editions and individual continuity cases need separate evidence and review. Broader state and territory coverage and the five unpopulated families remain on the roadmap.

No holders, outreach, authority edges, canonical import, database writes or MCP deployment are included. Model tests and source reconciliation do not substitute for P's substantive row review. The [human-readable registers](Shadow_register.md) and [House descriptions](House_register.md) are ready for that next review.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-17.2026-10-07/validate_batch.py
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-17.2026-10-07/validate_shadow.py
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-17.2026-10-07/validate_house.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-17.2026-10-07 -p 'test_*.py'
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-17.2026-10-07/render_documents.py --check
```
