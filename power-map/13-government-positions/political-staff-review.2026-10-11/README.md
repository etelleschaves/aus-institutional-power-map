# Commonwealth political staff pilot

11 October 2026 · P recommendations awaiting user approval

Four source descriptions are proposed across three narrowly defined office contexts: a Melbourne ministerial office, a historical Leader of the Opposition office, and one senator's electorate office in Paddington. Three descriptions come from vacancy advertisements; the fourth is retrospective. They do not form a current staffing inventory.

The approved catalogue remains at **661 descriptions**. The assistant has made the recommendations below in P's review role; this is not a separate human review or an approval. No catalogue IDs have been allocated and nothing has been applied.

## Decisions for approval

| Decision | Proposed description | Evidence and P recommendation |
| --- | --- | --- |
| PS1 | Media and Digital Adviser - Adviser 3 | Accept one advertised ministerial-office description, using the existing media-adviser template. Preserve the classification suffix without creating another job. [PWSS advertisement](https://www.pwss.gov.au/node/539). |
| PS2 | Chief of Staff and Principal Adviser | Accept one historical compound description in the Opposition Leader office context, using the existing chief-of-staff template. Keep both components together; do not infer a second post or continuity into the Prime Minister's Office. [Official retrospective release](https://pmtranscripts.pmc.gov.au/release/transcript-16175). |
| PS3 | Electorate Officer - Policy and Engagement Support | Accept the advertised title under the existing electorate-officer template. Retain EOA separately as the advertised classification, not another position. [PWSS advertisement](https://www.pwss.gov.au/node/577). |
| PS4 | Executive Assistant | Accept the exact title under the electorate-officer template because the advertisement explicitly places it in the selected electorate office and identifies EOB. Do not recast it as an APS job or private secretary. [PWSS advertisement](https://www.pwss.gov.au/node/594). |

PS1 transcribes the role-and-classification portion of the Position Title field, excluding the employing parliamentarian's name. PS3 and PS4 use their Position Title fields unchanged. Person and contact values are excluded throughout.

### Dates and office contexts

PS1 carries a **26 July 2026 application deadline**. Its context is deliberately labelled by the Melbourne ministerial office and advertisement, without inferring a department, employer, portfolio continuity or legal entity from other pages.

PS2's release was published on **10 October 2008** and recalls an earlier opposition period. That is not the position's commencement, end or as-at date. The selected context is distinct from the later Prime Minister's Office and the catalogue's separate Coalition Shadow Ministry arrangement. The remaining staffing references in the release are outside this selected paragraph and context.

PS3 and PS4 have application deadlines of **4 October 2026** and **22 October 2026** respectively. Both advertisements explicitly identify the same Paddington electorate office. Grouping them does not establish two simultaneously occupied jobs, a permanent seat identity or a complete office establishment.

All three advertisements describe ongoing, full-time employment. That describes the advertised terms, not confirmed occupancy or uninterrupted existence. Publication dates are not displayed. Observation on 11 October does not establish present vacancy, and a passed deadline does not prove that a role was filled or abolished. All proposed validity dates and capacity remain unknown.

## What approval would authorise

Approval of PS1–PS4 would authorise a later local population snapshot with **four additions**, bringing the catalogue to **665 descriptions**, and **three source-scoped institutional contexts**. It would use three existing templates and introduce no new templates. Each approval includes only the context needed for that description; PS3 and PS4 share one proposed context.

These are descriptive organisational jobs, not certified statutory offices, employment instruments or authority relationships. The full proposals and context dependencies are in [recommendations.json](recommendations.json). C3, R10–R11, the four classification-pending SA/NT descriptions and all individual identity questions remain unchanged.

## Coverage and exclusions

The [source-universe reconciliation](source-universes.json) keeps **four source-specific universes** separate, even where two advertisements concern the same office. Together they contain **seven selected title occurrences**: four proposed descriptions and three repeated mentions. Three classification qualifiers are tracked separately and do not add positions. This is complete transcription only of the explicitly selected fields and paragraph phrases, not whole pages, whole offices or a national universe. The sample was chosen for accessible evidence and combines different periods.

General staffing guidance is useful for boundaries, not for manufacturing jobs. [PWSS recruitment guidance](https://www.pwss.gov.au/hr/recruitment/recruiting-staff) distinguishes role-specific advertisements; [its classification guide](https://www.pwss.gov.au/hr/recruitment/employment-type) explains electorate grades. [Finance guidance](https://maps.finance.gov.au/pay-and-employment) distinguishes parliamentary duties from party purposes. Private party employment is outside this pilot.

Departmental liaison staff must also remain distinct. [APSC guidance](https://www.apsc.gov.au/publication/departmental-liaison-officers) identifies continuing departmental employment and public-service obligations despite placement in a ministerial office. No particular liaison post is proposed here.

A material discrepancy remains: the [PEO explanation](https://peo.gov.au/understand-our-parliament/your-questions-on-notice/questions/how-many-staff-work-in-a-senator-or-members-office-and-what-do-they-do) gives four electorate positions, while [PWSS guidance](https://www.pwss.gov.au/hr/office-restructure) says at least five. Neither figure is adopted as this office's headcount or converted into catalogue rows. Resolving the dated allocation rules is separate work.

The contemporary opposition-office inventory remains unverified. Four political-staff templates still lack proposed standalone examples: policy/ministerial adviser, private secretary, office manager and parliamentary liaison officer. States and territories are outside this pilot. Detailed job-description attachments were discovered but not inspected, so detailed duties and influence mechanisms remain unclaimed. See the [gap register](gaps.json).

## Evidence and checks

The [source register](sources.json) records ten selected substantive HTML reads, their locators and date meanings. It does not archive original source bytes, people or contacts; local hashes protect this research record, not remote page versions. Repeated pages from one publisher are not independent corroboration.

The [scope](scope.json) keeps research authorisation separate from approval and application. The [preservation baseline](preservation-baseline.json) records 431 earlier package files, 28 receipts and five canonical files. Only the mutable government-positions navigation is updated outside this review. The [verification receipt](verification.json) records the completed checks; tests cannot certify the substantive truth of a source or substitute for approval.

Run the read-only checks from the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/political-staff-review.2026-10-11/validate_research.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/political-staff-review.2026-10-11 -p 'test_*.py'
```

No holder layer, aliases, individual identity decisions, authority edges, canonical import, database write, email or other outreach, or MCP deployment is authorised by these recommendations.
