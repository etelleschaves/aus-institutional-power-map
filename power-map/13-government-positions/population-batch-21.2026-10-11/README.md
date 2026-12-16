# Approved Commonwealth political staff descriptions

11 October 2026

Your **PS1–PS4 approval is applied**. The [combined catalogue](catalog.json) contains **665 descriptions: 608 identifiable descriptions and 57 pools**. This batch adds four source descriptions and three source-scoped office contexts, preserving all 661 inherited descriptions unchanged.

The [approval record](approval.json) retains your instruction separately from the assistant's recommendations in P's review role. The [political-staff review](../political-staff-review.2026-10-11/README.md) stays frozen, including its historical pending-approval statements. The [application ledger](application-ledger.json) records the four approved admissions once each, with evidence references, qualifications and context dependencies.

## Applied descriptions

| Decision | Position ID | Source description | Context and analytical template |
| --- | --- | --- | --- |
| PS1 | gpo-0662 | Media and Digital Adviser - Adviser 3 | Melbourne ministerial office, PWSS node 539; political_media_adviser |
| PS2 | gpo-0663 | Chief of Staff and Principal Adviser | Historical Leader of the Opposition office in transcript 16175; political_chief_of_staff |
| PS3 | gpo-0664 | Electorate Officer - Policy and Engagement Support | Selected senator's electorate office in Paddington; electorate_officer |
| PS4 | gpo-0665 | Executive Assistant | Same source-identified Paddington office; electorate_officer |

PS1 retains the role-and-classification excerpt from the published field without its personal-name suffix. Adviser 3 is a qualifier, not a second position. PS2 remains one compound description; Principal Adviser is not split into another post. PS3 and PS4 preserve their exact role titles, with EOA and EOB kept separately in the ledger as classification qualifiers. None is converted into a salary-band-generated job.

The contexts are gpb-0271 for the selected ministerial office, gpb-0272 for the historical opposition office and gpb-0273 for the shared electorate-office sample. These labels distinguish the evidence settings; they do not certify enduring office identity, departmental employment, electoral boundaries or legal entities. The historical opposition setting is not the Prime Minister's Office or the separate Coalition Shadow Ministry arrangement.

## Date and evidence limits

Three records are advertised descriptions. Their source deadlines remain **26 July 2026** for PS1, **4 October 2026** for PS3 and **22 October 2026** for PS4. The advertisements do not establish recruitment outcomes or vacancy on the observation date. Advertised ongoing, full-time terms are not proof of permanent establishment or continuous occupancy.

PS2 is retrospective. **10 October 2008** is the publication date of the statement recalling an earlier opposition period, not the position's start, end or as-at date. It is not a current opposition staffing entry.

All four descriptions retain provisional identity, unassessed current/vacancy status and null validity dates and capacity. Their organisational_job form is descriptive, not an employment instrument or statutory-office finding. Detailed duties remain unresearched, so function facets stay unknown. This does not mean the jobs lack functions. Broad review_status stays unreviewed under the inherited schema; the ledger records the approved, narrowly scoped acceptance.

Four [source adapters](source-adapters.json) project previously read primary HTML observations. The six other review sources remain supporting or boundary material, not additional catalogue sources or evidence that particular positions exist. Job-description attachments remain unread. No new web retrieval or document inspection is claimed by this application.

The catalogue now holds **671 source observations**: 536 HTML reads, seven PDF reads, 112 unavailable routes and 16 discovery-only observations. These are observations, not a count of unique publications. Local hashes bind the frozen research records, not unarchived remote HTML bytes. Holder names and contact values are not retained.

## Coverage and open questions

The four source-specific universes remain separate even where two advertisements concern the same office. Their seven selected title occurrences reconcile to **four admissions and three repeated mentions**. The three grade observations are non-additive. This is neither a whole-office establishment nor a simultaneous staffing count.

There are **217 templates, 99 mechanically used**, and **273 contexts**. Political staff is now represented by a bounded sample using three existing templates. Four staff templates still lack standalone examples: policy/ministerial adviser, private secretary, office manager and parliamentary liaison officer. Military justice, diplomacy and joint/inquiry arrangements remain wholly unpopulated families. Professional/operational coverage remains substantively unfinished.

The inherited political_staff family uses the political_executive coverage bucket. Adding opposition and electorate staff there is mechanical indexing, **not a finding of executive authority or executive employment**. Only that Commonwealth cell's position/source memberships expand. Coverage statuses remain **100 sampled, 372 not surveyed and eight route-only cells**; no applicability verdict, completeness denominator or national percentage is introduced.

C3, R10–R11 and the four SA/NT classification-pending descriptions remain held. All individual identity questions remain undecided. The contemporary opposition inventory, detailed duties, generic staffing-count discrepancy and broader jurisdictions remain in the frozen [gap register](../political-staff-review.2026-10-11/gaps.json). This approval does not resolve them.

## Verification and preservation

The [manifest](batch-manifest.json) binds inputs and counts. The [verification receipt](verification.json) records checks of the catalogue, approval, application ledger, schema, frozen research, parent release and historical-file preservation. The [assembler](assemble_batch.py) reproduces the data on standard output without network, database or file writes. The [validator](validate_batch.py) and [tests](test_batch.py) check preservation, exact mappings, qualified titles, dates, source separation and retained holds.

The [preservation baseline](preservation-baseline.json) covers **441 earlier package files, 29 receipts and five canonical files**, including the frozen political-staff review and nested historical evidence. The 412 artifact references recorded in earlier receipts are checked against their original hashes. Only the mutable government-positions navigation changes outside this new package.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-21.2026-10-11/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-21.2026-10-11 -p 'test_*.py'
```

Canonical ontology v0.3.0 and local schema v0.1.1 remain unchanged. No holders, aliases, individual identity outcomes, authority edges, canonical import, database writes, email or other outreach, or MCP deployment are included.
