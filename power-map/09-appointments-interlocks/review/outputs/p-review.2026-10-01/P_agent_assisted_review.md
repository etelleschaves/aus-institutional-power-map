# P’s appointments review — agent-assisted

Date: 1 October 2026

## Verdict

Recommend proceeding to named approval of the exact review-ready manifest below. No new blocking error was found within the reviewed cohort or the tested application path. This is a recommendation, not approval or permission to apply.

All 42 occupied rows and two vacancies were examined: 19 accept, 16 accept with caveats, one accept correction, and six keep held. The 36 eligible rows support 33 people, five distinct bodies, 36 appointment events and 36 declared MEMBER_OF relationships. The six held appointments and their 18 source/review items must remain open.

Actual reviewer: the assistant, performing P’s assigned role under the instruction “Conduct P’s review.” This is agent-assisted review for P. It is not independent human signoff, a claim that P personally inspected the evidence, or independent organizational assurance. The same assistant lineage helped prepare the implementation.

Manifest ID: `man-7ce393b064855ad498c2c8eee619bbf7`.  
SHA-256: `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`.

[Exact manifest](../appointments-application.2026-10-01/appointments-application-manifest.review-ready.json) · [Machine-readable review](p-review.json) · [Technical audit](technical-verification.json) · [Reviewer-side mapping checker](verify_mapping.py)

## Findings and limits

1. **No new blocking discrepancy:** the source interpretations, original values, corrected values, identities, body separation, roles, intervals and source/queue bindings agree with the exact proposed payloads. All four prior package locks pass. No original artifact or implementation file was edited.
2. **Six holds remain necessary:** Kate Symons and Lynne Gallagher have unresolved conflicting expiries; Jenny Wilkinson’s two rows, Meredith Leigh and Brad Jones have unsubstantiated 2099 endpoints. Meredith also has a start-date conflict. Identity evidence alone does not release a held appointment or create a held-only person.
3. **Evidence is not uniformly double-sourced:** the 16 caveated recommendations include exact days/endpoints supplied only by the Directory, historical versus current roster limitations, and ex officio schedules. Ian Kellock is a reasoned preference for explicit renewal evidence over an inconsistent biography, not unanimous agreement across sources. These are disclosed limitations already accommodated by the accepted research, not newly discovered blockers.
4. **This is a declared, bounded cohort:** recorded intervals are register declarations, not guaranteed future tenure. The Directory’s seven Monetary Policy Board entries are not the RBA’s complete nine-member roster. Neither historical annual-report names nor omitted current members are silently added.
5. **No influence claim is warranted:** shared identity and overlapping roles support multiple memberships only. No corporate directorship, exercise of authority, coordination, influence, parent-body merger or shared-director edge is introduced.
6. **Web reproducibility remains limited:** the five Directory extracts and two PDFs are archived and hash-bound; other institutional pages are reference-and-summary evidence, not full archived snapshots. This review retrieved the available official-page text, which can be cached/indexed. It does not attest to origin-server freshness, newly archive those pages, or upgrade their stored evidence status.

## What was checked

Evidence work covered all five Directory tables, the 18 non-PDF institutional reference pages, both archived annual reports, all five body decisions and all four repeated-person decisions. PDF text was cross-checked against rendered pages: ACCC Table 4.1 at printed p.158 / PDF p.165; Tax Board renewals at printed p.7 / PDF p.10 and membership table at printed p.22 / PDF p.25. This visual check matters because the Tax table describes initial service, while the narrative separately dates renewals.

The separate read-only mapping checker recomputed the file/row/candidate hashes, compared every manifest payload with its staged candidate, verified role/date/original-value preservation, checked all endpoints and event dependencies, and partitioned every staged source/queue pair into eligible or held. It used no application or approval function and made no database connection. It checks agreement between artifacts; the row assessments below provide the separate source judgment.

| Check | Result |
| --- | --- |
| Capture / research / staging / application locks | Pass: 22 / 9 / 20 / 14 listed file checks |
| Occupied rows / vacancies | 42 / 2, completely accounted for |
| Create actions | 110: 38 entities, 36 events, 36 memberships |
| Eligible source/queue pairs / held pairs | 113 / 18; disjoint and exhaustive |
| Identity decisions | 38 creates and three same-batch matches |
| Exact canonical evidence links | 298 |
| Full regression suite | 184 passed; no failures, errors or skips; 88.368 seconds |
| Live read-only preflight | Technical checks pass; approval and APPLY remain gated |
| Live database audit | All 21 tracked data-table counts and hashes unchanged |
| Staging state after review | All 131 source records unmatched; all 131 review items open |
| Live receipt migration | Still absent; not installed during review |

Regression tests ran only against disposable SQLite databases and isolated schemas in `maw_aus_phase1_verify`. They exercised approval/token rejection, drift detection, held-row preservation, atomic rollback, schema migration rollback, receipt tampering, export recovery, duplicate-safe retry and concurrent-writer rejection. Passing these tests is bounded assurance, not proof against every possible failure or privileged administrative action.

The canonical audit covers the 21 listed data tables; it is not a fingerprint of every database object. Fresh preflight also checked the MEMBER_OF contract and receipt-schema state. No canonical records, review dispositions, live migrations, Obsidian projections or deployments were changed.

## Five body decisions

### ACCC Commission (decision-making body)

Accept a distinct Commission arrangement, not a duplicate legal regulator or corporate board. The structure page and annual report distinguish the Commission and associate members. Preserve the associate role qualifiers and contextual-only parent.

Target: `ent-a18cc45239c55f06863bd18f441af86c`; type: `arrangement`. Existing parent is context only: `ent-6c4ca66180de59919755e0b34b3c695b`.

[accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Organisation structure; Commission members); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165)

### APRA Executive Board

Accept the explicitly named Executive Board as an arrangement distinct from APRA. All four captured people and roles appear in the official structure. Do not copy the regulator's ABN or powers.

Target: `ent-c8c185f2313b5cc5b6af6c3d5c7d3be1`; type: `arrangement`. Existing parent is context only: `ent-2fce6be6cb3557e0b5e94ebe91d9c61c`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (APRA’s Executive Leadership Team)

### Board of Taxation

Accept the non-statutory advisory arrangement. Keep Treasury and the ATO separate; unresolved Treasury parent identity need not be settled to represent these memberships.

Target: `ent-bbde1b0f027859059ccfb0067ad89da0`; type: `arrangement`. Canonical parent remains unresolved/out of scope.

[tax-home](https://taxboard.gov.au/) (The Board of Taxation); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix A: Charter; Appendix B: Membership)

### RBA Monetary Policy Board

Accept the distinct board formed in March 2025, separate from the former Reserve Bank Board, Payments System Board and Governance Board. Seven Directory rows are a bounded subset of the nine-member RBA roster.

Target: `ent-632ecda81da25a949c1833ef0722497f`; type: `arrangement`. Canonical parent remains unresolved/out of scope.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Members; relationship with the RBA’s other boards); [treasury-rba](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards) (Board commencement; term-conclusion table)

### RBA Payments System Board

Accept the distinct statutory-board arrangement. RBA composition and roles corroborate the identity; no RBA parent organisation or corporate directorship is created.

Target: `ent-59bcf1f3a5ff59d3a3bcfa514f95907d`; type: `arrangement`. Canonical parent remains unresolved/out of scope.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Members; relationship with the RBA’s other boards)

## Four repeated-person decisions

### Andrea Laing

Recommend one person and two role-bearing records in the same body. The shared Directory profile and official biography explicitly distinguish ordinary membership from acting chair service.

[tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (Renewal and acting-chair paragraphs); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7)

### Gina Cass-Gottlieb

Recommend one person across ACCC and PSB. The official institutional biographies cross-identify the roles; retain two distinct intervals without adding any coordination claim.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Gina Cass-Gottlieb); [accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Chair Gina Cass-Gottlieb)

### Jenny Wilkinson

Recommend the same-person research mapping, but no canonical create in this batch: both appointment rows are held. The RBA explicitly identifies the Tax Board role and Treasury Secretary.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson); [tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Treasury Secretary appointment)

### John Lonsdale

Recommend one person across APRA and PSB. RBA explicitly identifies its representative as the APRA Chair; the different board commencement dates are intentional.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (John Lonsdale); [apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board)

## Row-by-row review

“Accept” means suitable for subsequent explicit authorization under the declared-term model, not that this review itself accepts a database queue item. All proposed entities/events/relationships are still unapplied. Original source cells, dates and locators remain available in the machine-readable review and frozen package.

### ACCC Commission (decision-making body)

#### Row 1: Gina Cass-Gottlieb — Accept

Role: Chair. Reviewed interval: 2022-03-21 to 2027-03-20.

Current ACCC biography supports the chair role and five-year term; the RBA independently identifies the same person on its Payments System Board.

Source: [Directory row 1](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[1]`. Original interval: 2022-03-21 to 2027-03-20.

Row ID: `arow-3b4217ab8e495d4baf7897d7337ade2a`.
Person: `ent-55fd6440755459e3b9eaf68165680ff8`. Event: `evt-a7f697f914545aa08e9f526f6d8293cd`. Membership: `rel-2f45485d6a925aba91b506eaf18f8048`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Chair Gina Cass-Gottlieb)

#### Row 2: Mick Keogh — Accept with caveat

Role: Deputy Chair. Reviewed interval: 2023-05-30 to 2028-05-29.

Deputy role, May 2023 renewal and reported expiry agree. The exact renewal start day remains Directory-only.

Source: [Directory row 2](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[2]`. Original interval: 2023-05-30 to 2028-05-29.

Row ID: `arow-983d8b3e59785ef39541297eff613157`.
Person: `ent-5d972958beed531f94ce9272c3e4d8ea`. Event: `evt-4112e325e9ec503e880131253f39a8d7`. Membership: `rel-a52990a5b59e5399a643067721db013d`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Deputy Chair Mick Keogh); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Mick Keogh)

#### Row 3: Catriona Lowe — Accept

Role: Deputy Chair. Reviewed interval: 2023-01-27 to 2028-01-26.

ACCC biography and annual-report table agree on role and term. Capitalization is normalized without replacing the source cells.

Source: [Directory row 3](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[3]`. Original interval: 2023-01-27 to 2028-01-26.

Row ID: `arow-94b96102932d5e77bf133ffb0c2c39f8`.
Person: `ent-249fc2cba0455d30835985b50fdeefa2`. Event: `evt-011228cecc6b5dc19907754ff760dcc7`. Membership: `rel-7e367d11628b5d34920934c742ab9a15`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Deputy Chair Catriona Lowe); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Catriona Lowe)

#### Row 5: Kate Symons — Keep held

Role: Associate member. No usable interval or canonical target is released.

Expiry differs by one day between Directory and annual report. No evidence establishes that this is merely inclusive/exclusive dating; current-page omission does not resolve it.

Source: [Directory row 5](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[5]`. Original interval: 2024-09-26 to 2029-09-25.

Row ID: `arow-30d0e2337d2d5c15b7ab49e85289a9b8`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Kate Symons)

Release condition: Obtain the ACCC associate-member appointment instrument or official correction establishing the exact last day.

#### Row 6: Jarrod Ball — Accept with caveat

Role: Associate member. Reviewed interval: 2023-05-22 to 2028-05-21.

Annual-report table supports associate status and expiry. Start day is Directory-only; absence from the shorter current structure list is not proof of departure.

Source: [Directory row 6](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[6]`. Original interval: 2023-05-22 to 2028-05-21.

Row ID: `arow-5a9641d6b1995b21a707f9de8f57ab47`.
Person: `ent-357933b5f8975fcc869f21b803dd0941`. Event: `evt-f850a3879f6953d5bbd1286da253685f`. Membership: `rel-fb94128565565ababbb1082bb80b616b`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Jarrod Ball)

#### Row 7: Clare Savage — Accept with caveat

Role: Associate member. Reviewed interval: 2024-10-14 to 2027-10-13.

Annual report supports associate status and expiry, not a new ACCC chair role. Start day is Directory-only; current-page omission remains a limitation.

Source: [Directory row 7](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[7]`. Original interval: 2024-10-14 to 2027-10-13.

Row ID: `arow-aed14dadbfff57ff9b169821139bf7a6`.
Person: `ent-b42588c51bc45f80913ac35d5ad2e3aa`. Event: `evt-ec38f50ab8455143ac9695b135c54222`. Membership: `rel-16ff8214bfb15e62b5c01c53caddf608`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Clare Savage)

#### Row 8: Justin Oliver — Accept with caveat

Role: Associate member. Reviewed interval: 2025-02-03 to 2030-02-02.

Annual report supports associate status and expiry. Directory supplies the exact start; AER deputy chairmanship is a separate role. Current-page omission does not establish resignation.

Source: [Directory row 8](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[8]`. Original interval: 2025-02-03 to 2030-02-02.

Row ID: `arow-f558617384595406a8c9f76c3ffcada4`.
Person: `ent-253a7bc9a8225455b5f559a313fd9fa6`. Event: `evt-069c7f2b4dbb52b19e91b96c1bfbb542`. Membership: `rel-0c4c3828224d56498cee1c9b239bf42c`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Justin Oliver)

#### Row 9: Lynne Gallagher — Keep held

Role: Associate member. No usable interval or canonical target is released.

Directory and annual report give different expiry dates, beyond a one-day boundary issue. Retain both source values and obtain an authoritative reconciliation.

Source: [Directory row 9](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[9]`. Original interval: 2023-06-05 to 2028-06-04.

Row ID: `arow-5d3f0663467a5c57a0c04e0536e932ca`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Lynne Gallagher)

Release condition: Obtain the ACCC associate-member appointment instrument or authoritative correction reconciling both expiry dates.

#### Row 10: Nerida O'Loughlin — Accept with caveat

Role: Associate member. Reviewed interval: 2024-10-24 to 2027-10-13.

Current structure lists the associate and the annual report supports expiry. The exact Directory start has not been independently corroborated.

Source: [Directory row 10](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[10]`. Original interval: 2024-10-24 to 2027-10-13.

Row ID: `arow-aa2eda507e955ca9adabf12c1f6c2db3`.
Person: `ent-b2c0dbb996f854faace458bc5c36a5d6`. Event: `evt-b34f141908be54718ebd37316b734bd0`. Membership: `rel-d3d5d00c9b575f1f8786a2969a5aa8b4`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Nerida O'Loughlin); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 11: Stephen Ridgeway — Accept with caveat

Role: Associate member. Reviewed interval: 2024-06-27 to 2027-06-26.

Current structure and annual report support associate membership, not full commissioner status. The reported start remains Directory-only.

Source: [Directory row 11](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[11]`. Original interval: 2024-06-27 to 2027-06-26.

Row ID: `arow-cfcaf8b789e056dd9b2c145069e938ec`.
Person: `ent-f011257457905414a9e82a0711b352f5`. Event: `evt-63fecf6e14bb54ffa6de5727e4cc8b59`. Membership: `rel-f33c4c81aafc58e8b6d110970be28b81`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Stephen Ridgeway); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 12: Adam Suckling — Accept with caveat

Role: Associate member. Reviewed interval: 2024-06-04 to 2028-07-24.

Current structure and annual report support associate status and expiry; the exact start remains Directory-only.

Source: [Directory row 12](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[12]`. Original interval: 2024-06-04 to 2028-07-24.

Row ID: `arow-a6a7bd90543253bc88f55a80fda4cf8f`.
Person: `ent-19035efaabf652ac8a6cd61bdfa2eaee`. Event: `evt-d93dbb4b74de57f6944ee938b03ae761`. Membership: `rel-65ba39f4d6075c0893cea0ac1d289b1d`.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Adam Suckling); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 13: Luke Woodward — Accept

Role: Commissioner. Reviewed interval: 2025-10-10 to 2030-10-09.

Current commissioner biography gives the appointment start and five-year duration, consistent with the Directory interval.

Source: [Directory row 13](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[13]`. Original interval: 2025-10-10 to 2030-10-09.

Row ID: `arow-7f6efe1970c652259d101c1ae76db688`.
Person: `ent-4096a42d69dd52e0adcb34be4667b943`. Event: `evt-a855193f000a5633b299c5ab965c1ebb`. Membership: `rel-ee42bba2f39a59979791c4349eff43fd`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Luke Woodward)

#### Row 14: Ian Oppermann — Accept

Role: Commissioner. Reviewed interval: 2025-12-10 to 2030-12-09.

Current commissioner biography gives the appointment start and five-year duration, consistent with the Directory interval.

Source: [Directory row 14](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[14]`. Original interval: 2025-12-10 to 2030-12-09.

Row ID: `arow-f8db2561003450a68f3307adf5822330`.
Person: `ent-7b163b4177e25b30af6ce4a26fcfbe62`. Event: `evt-32f479ebd8595b548fee241e1993fd21`. Membership: `rel-a5d4a2c93f385f1aa22cfc779cbc8830`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Ian Oppermann)

#### Row 15: Anna Brakey — Accept with caveat

Role: Commissioner. Reviewed interval: 2025-12-10 to 2030-12-09.

Biography confirms a December 2025 renewal but does not independently establish both exact endpoints. Preserve the declared renewal interval, not the earlier initial term.

Source: [Directory row 15](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[15]`. Original interval: 2025-12-10 to 2030-12-09.

Row ID: `arow-45bd4e5ad77e583bb7bbdc754c188303`.
Person: `ent-b8345badd23256fd92424a907563ed7f`. Event: `evt-f08154f674b457cb9e577f4b87092504`. Membership: `rel-592305696dfd52e79f8dc723a12c605a`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Anna Brakey)

#### Row 16: Philip Williams — Accept

Role: Commissioner. Reviewed interval: 2024-06-27 to 2029-06-26.

Commissioner biography supports start and five-year duration; annual report supports expiry.

Source: [Directory row 16](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board), `table[1]/tbody/tr[16]`. Original interval: 2024-06-27 to 2029-06-26.

Row ID: `arow-a99ef4bdad4a57b4bd57adfabd88c83f`.
Person: `ent-93f9bb7a7a2259e3acddf680e2ae701e`. Event: `evt-5d68ceeff9ae54438fff4a864d42bda2`. Membership: `rel-80aacea421f45b6b81e7521ed349bb44`.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Philip Williams); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Philip Williams)

### APRA Executive Board

#### Row 1: John Lonsdale — Accept with caveat

Role: Chair. Reviewed interval: 2022-10-31 to 2027-10-30.

Current APRA structure confirms the chair; Treasury's 2022 announcement supports commencement. The exact expiry remains Directory-only.

Source: [Directory row 1](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board), `table[1]/tbody/tr[1]`. Original interval: 2022-10-31 to 2027-10-30.

Row ID: `arow-a51bb646d2e851d7b472abf087108a1e`.
Person: `ent-46605cb82ee25bb986b0e0ca1ab8eb41`. Event: `evt-5abf969a887a5461b0a5b61ee25bf796`. Membership: `rel-3fd7bba09c055b9b8ed17a16241ff838`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board; John Lonsdale); [treasury-apra-2022](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments) (Lonsdale appointment and commencement)

#### Row 2: Therese McCarthy Hockey — Accept

Role: Deputy Chair. Reviewed interval: 2026-07-09 to 2031-07-08.

Current board list and Treasury/APRA appointment announcement support deputy chair status, commencement and five-year term.

Source: [Directory row 2](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board), `table[1]/tbody/tr[2]`. Original interval: 2026-07-09 to 2031-07-08.

Row ID: `arow-bbdd1bf040735352a63c54e05ea9ad11`.
Person: `ent-85c8bff4b12e57b0904cfcefcdedbd3f`. Event: `evt-78368de6c64b5e209df553245626cd41`. Membership: `rel-e0e67e5bc1ea5fd087c9d4d28d43e2ab`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [apra-deputies](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs) (Five-year terms; effective dates)

#### Row 3: David Bradbury — Accept

Role: Deputy Chair. Reviewed interval: 2026-09-01 to 2031-08-31.

Current board list and appointment announcement support deputy chair status and five-year term. The earlier announcement's Tax Board chair reference is historical, not evidence of a continuing overlap.

Source: [Directory row 3](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board), `table[1]/tbody/tr[3]`. Original interval: 2026-09-01 to 2031-08-31.

Row ID: `arow-9b4f75d5dede549da9b81fe9526f79b4`.
Person: `ent-453b98a3a20a5673acb9a4e7a0c8fec1`. Event: `evt-be3d91bddbd953eca83d340fa89c75b4`. Membership: `rel-c88b3b34b7f35039b754d90c74822c50`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [apra-deputies](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs) (Five-year terms; effective dates)

#### Row 4: Suzanne Smith — Accept with caveat

Role: Member. Reviewed interval: 2022-10-31 to 2027-10-30.

Current board list and Treasury's 2022 announcement support membership and commencement. The exact expiry remains Directory-only.

Source: [Directory row 4](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board), `table[1]/tbody/tr[4]`. Original interval: 2022-10-31 to 2027-10-30.

Row ID: `arow-a10b9e90e177507dac63d7e3b0953633`.
Person: `ent-3b7543741efc5318a63a9b0e7b0e3bb6`. Event: `evt-1af93c37c31852b898e2f1af77c783b6`. Membership: `rel-7bf1c6f626405631a6608259c28996db`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [treasury-apra-2022](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments) (Smith appointment and commencement)

### Board of Taxation

#### Row 1: Andrea Laing — Accept with caveat

Role: Acting Chair. Reviewed interval: 2026-09-01 to 2026-11-30.

Biography supports acting chair service from September 2026. Only Directory supplies the acting expiry; distinguish this appointment from the same person's ordinary membership.

Source: [Directory row 1](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[1]`. Original interval: 2026-09-01 to 2026-11-30.

Row ID: `arow-06228f79b3535f9f864007e0a5daf5a3`.
Person: `ent-f29f9f2e88aa5cb7bf9f338034ade201`. Event: `evt-e839ca63fdc15bcba042295d0bf478f8`. Membership: `rel-b11046f6e55c569da7bff9b6a90df704`.

[tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (Acting chair appointment)

#### Row 2: Jenny Wilkinson — Keep held

Role: Ex officio member — Treasury Secretary. No usable interval or canonical target is released.

The Secretary's identity and commencement are corroborated, but 2099 is not substantiated as an actual term end. Same-person evidence does not release either held row.

Source: [Directory row 2](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[2]`. Original interval: 2025-06-16 to 2099-01-01.

Row ID: `arow-4f4cc98414175b869a289d90925fd7c7`.

[tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Secretary appointment); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Printed p.7 and Appendix B, p.22); [rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 3: Rob Heferen — Accept with caveat

Role: Ex officio member — Commissioner of Taxation. Reviewed interval: 2024-03-01 to 2031-02-28.

Biography and annual report support ex officio membership and commencement. The Directory expiry is a reported schedule, not an independently established entitlement to remain on the board until that day.

Source: [Directory row 3](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[3]`. Original interval: 2024-03-01 to 2031-02-28.

Row ID: `arow-2df766e989025145960e7126f57f0cca`.
Person: `ent-f1b703773ca85656b285ca0c81476669`. Event: `evt-7d8ffc2118445d71bff1a0b4fcad660c`. Membership: `rel-81c217843bf05a4e8fc822ca4e73e725`.

[tax-rob](https://taxboard.gov.au/node/2211) (Ex officio membership); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

#### Row 4: Meredith Leigh — Keep held

Role: Ex officio member — First Parliamentary Counsel. No usable interval or canonical target is released.

The biography and annual report contradict the Directory commencement, and its 2099 expiry is unresolved. Do not partially correct the interval while releasing the row.

Source: [Directory row 4](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[4]`. Original interval: 2021-02-08 to 2099-01-01.

Row ID: `arow-1d70c86a25bd5415be2557fe239a2cb1`.

[tax-meredith](https://taxboard.gov.au/about/member/board-member/Meredith-Leigh) (Ex officio membership); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Printed pp.10 and 22)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 5: Andrew Mills — Accept

Role: Member. Reviewed interval: 2023-12-08 to 2026-12-07.

Biography and annual report support ordinary membership and the captured term. An earlier acting chair period is historical and not this row's role.

Source: [Directory row 5](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[5]`. Original interval: 2023-12-08 to 2026-12-07.

Row ID: `arow-a4310378bc785b7e88bc77532f3308be`.
Person: `ent-c97d11a6c9215d92a472dba4df2e4ff6`. Event: `evt-a3127804020054dc92ee172adbcb5208`. Membership: `rel-0982bcbd21115fb1aca04718a325d1ad`.

[tax-andrew](https://taxboard.gov.au/node/2201) (Membership appointment; former acting chair); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

#### Row 6: Andrea Laing — Accept

Role: Member. Reviewed interval: 2025-01-21 to 2027-10-20.

The annual report's explicit renewal passage supports the January 2025 start and October 2027 end. The membership table's 2021 date describes initial service, not this renewal.

Source: [Directory row 6](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[6]`. Original interval: 2025-01-21 to 2027-10-20.

Row ID: `arow-b48dee6953815f68800c717aa1d086a4`.
Person: `ent-f29f9f2e88aa5cb7bf9f338034ade201`. Event: `evt-b2c9d1514f8a50d896a51baa7e967f7a`. Membership: `rel-0733495cd55657be8d7dc30c17a95760`.

[tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (January 2025 renewal); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7)

#### Row 7: Ian Kellock — Accept with caveat

Role: Member. Reviewed interval: 2024-08-12 to 2027-08-11.

The biography's May dates remain inconsistent, but the annual report explicitly dates the August renewal and a contemporaneous Treasury announcement supports that reappointment. Prefer those specific renewal sources; do not silently erase the contrary biography.

Source: [Directory row 7](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[7]`. Original interval: 2024-08-12 to 2027-08-11.

Row ID: `arow-ec14ea48be3853c2bdf7dd47a1b93778`.
Person: `ent-904d949c82c5528d9dc0c922e5da6436`. Event: `evt-099be1cf35245b73983654cbb3e354fe`. Membership: `rel-2dc427041e815209bb176efcda8c02d7`.

[tax-ian](https://taxboard.gov.au/about/member/board-member/Ian-Kellock) (Renewal paragraph); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7); [treasury-kellock](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointment-board-taxation) (13 August 2024 announcement)

#### Row 8: Judy O'Connell — Accept

Role: Member. Reviewed interval: 2023-12-08 to 2026-12-07.

Biography and annual report agree on ordinary membership and the captured term.

Source: [Directory row 8](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation), `table[1]/tbody/tr[8]`. Original interval: 2023-12-08 to 2026-12-07.

Row ID: `arow-855de930f1d45a7db1a9998c315d7593`.
Person: `ent-f2af6d226e6c54ca81eae954b6915edd`. Event: `evt-85bee4cfe0b954b1a3eaa451a7a3cca6`. Membership: `rel-cd83cebde53c572ca73f8a38e1e89f06`.

[tax-judy](https://taxboard.gov.au/node/2206) (Membership appointment); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

### RBA Monetary Policy Board

#### Row 1: Bruce Preston — Accept

Role: Non-executive member. Reviewed interval: 2026-03-01 to 2031-02-28.

RBA's named profile supports the exact commencement and expiry, with non-executive role.

Source: [Directory row 1](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[1]`. Original interval: 2026-03-01 to 2031-02-28.

Row ID: `arow-911e28d4a6055abbadec1fc456d11dd0`.
Person: `ent-29808de3ba285989be3534d1ee441583`. Event: `evt-ce7f410107c95e8eb2610c0869824b09`. Membership: `rel-b757cb58cfbe5ae6a1e954bc8b9e4ff2`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Bruce Preston)

#### Row 2: Iain Ross — Accept

Role: Non-executive member. Reviewed interval: 2025-03-01 to 2028-08-31.

RBA's named profile supports the exact term; Treasury's board-formation announcement independently supports expiry.

Source: [Directory row 2](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[2]`. Original interval: 2025-03-01 to 2028-08-31.

Row ID: `arow-247ea42fe1275cc4878643047d7aa019`.
Person: `ent-3352dfee3a595b1f84a5e8d75a36207e`. Event: `evt-aabd12b872d753f7bdd69ac11e1e6bd8`. Membership: `rel-641e3d6d2afa5b0190774e008be9cd02`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Iain Ross)

#### Row 3: Renée Fry-McKibbin — Accept correction

Role: Non-executive member. Reviewed interval: 2025-03-01 to 2030-02-28.

RBA supports Renée Fry-McKibbin and the 2030 expiry; Treasury's term table independently supports that expiry. The incorrect source spelling and 2028 endpoint remain in provenance.

Source: [Directory row 3](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[3]`. Original interval: 2025-03-01 to 2028-02-28.

Row ID: `arow-ea3721e506935b2a9ef1ee6f742bffba`.
Person: `ent-f3f4fd77eaec5bcaac4e0260ab4d2f16`. Event: `evt-a92ff3b6a250595887eab1b044db7ec8`. Membership: `rel-6fef15d236d3586e849904ec42a5d05b`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Renée Fry-McKibbin); [treasury-rba](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards) (Term-conclusion table; Renée Fry-McKibbin)

#### Row 4: Marnie Baker — Accept

Role: Non-executive member. Reviewed interval: 2025-03-01 to 2030-02-28.

RBA's named profile supports the exact term; Treasury's board-formation announcement independently supports expiry.

Source: [Directory row 4](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[4]`. Original interval: 2025-03-01 to 2030-02-28.

Row ID: `arow-ff780ea2845857d7bcf8654dd3b9be0a`.
Person: `ent-83666a327a6d539f9a88297bd16bb7b0`. Event: `evt-09382bebfd75575388c04e00001e8dda`. Membership: `rel-ffe4a54b82e457cfbb2e70e4256ff7cf`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Marnie Baker)

#### Row 5: Carolyn Hewson — Accept

Role: Non-executive member. Reviewed interval: 2025-03-01 to 2027-02-28.

RBA's named profile supports the exact term; Treasury's board-formation announcement independently supports expiry.

Source: [Directory row 5](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[5]`. Original interval: 2025-03-01 to 2027-02-28.

Row ID: `arow-f3303b5910625ab8bb78f42e4eb12041`.
Person: `ent-0a57a87cc5f65caba0e78e7fcb2f56aa`. Event: `evt-39470a2fcc5851e8b2a6584876ad737c`. Membership: `rel-711f904a5ca159c6b22ff0ff84ca60fe`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Carolyn Hewson)

#### Row 6: Melinda Cilento — Accept

Role: Non-executive member. Reviewed interval: 2026-09-01 to 2031-08-31.

RBA's named profile supports the captured term and non-executive role.

Source: [Directory row 6](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[6]`. Original interval: 2026-09-01 to 2031-08-31.

Row ID: `arow-c31560d2e0435740a4878b3b1b5e2cc2`.
Person: `ent-3b01ef57748f53baa062ed4d7a60c105`. Event: `evt-43772546aa9054679df0404e7b188ede`. Membership: `rel-b74a9d9143ad5a4999ce18fff4320751`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Melinda Cilento)

#### Row 7: Jenny Wilkinson — Keep held

Role: Ex officio member — Treasury Secretary. No usable interval or canonical target is released.

RBA confirms Treasury Secretary membership and commencement, and explicitly links Tax Board service. It does not establish the Directory's 2099 endpoint.

Source: [Directory row 7](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia), `table[1]/tbody/tr[7]`. Original interval: 2025-06-16 to 2099-01-01.

Row ID: `arow-7b1c08cf3fff51eb9ffc2ad4a478d427`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson; ex officio composition); [tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Secretary appointment)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

### RBA Payments System Board

#### Row 1: Michele Bullock — Accept

Role: Chair. Reviewed interval: 2023-09-18 to 2030-09-17.

RBA supports the governor's appointment interval and ex officio chair role. This is not a separately inferred corporate directorship.

Source: [Directory row 1](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[1]`. Original interval: 2023-09-18 to 2030-09-17.

Row ID: `arow-4474a8ae49b75528ac4e6dce16fb54cc`.
Person: `ent-5742877b45a35b4b92f21a952c9f3374`. Event: `evt-5db61ad1b07d5632ba869e9bc34e12fc`. Membership: `rel-79ca2166b7635e10a3f8ceeab26992cb`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Michele Bullock)

#### Row 2: Brad Jones — Keep held

Role: Deputy Chair. No usable interval or canonical target is released.

RBA supports deputy chair service and commencement, but does not supply a term end that resolves 2099.

Source: [Directory row 2](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[2]`. Original interval: 2024-01-16 to 2099-01-01.

Row ID: `arow-c982da423c175c9fb4adf5a0d1cf3e99`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Brad Jones)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 3: Ross Buckley — Accept

Role: Non-executive member. Reviewed interval: 2023-08-01 to 2028-07-31.

RBA's named profile supports the exact term and non-executive role.

Source: [Directory row 3](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[3]`. Original interval: 2023-08-01 to 2028-07-31.

Row ID: `arow-c5d96ff4c46e57a3a8a66400b66f0b7a`.
Person: `ent-436a59759d555612a5e4dc756df28965`. Event: `evt-5f30274ced9a51faa2d6295fbd1c806a`. Membership: `rel-1b532d600e21512e8679078ba1847c06`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Ross Buckley)

#### Row 4: Deborah Ralston — Accept with caveat

Role: Non-executive member. Reviewed interval: 2021-12-15 to 2026-12-14.

RBA supports current expiry but reports the initial 2016 appointment. The 2021 renewal start remains Directory-only; do not replace it with first service.

Source: [Directory row 4](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[4]`. Original interval: 2021-12-15 to 2026-12-14.

Row ID: `arow-c81b01e8a52b5dc789160a151185ed09`.
Person: `ent-942d44f1f0ae5549aebe4a695964e61d`. Event: `evt-3d5966b2426958559fa4c4c1860baf93`. Membership: `rel-5eebe179c3105f3b830a8583750cac1f`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Deborah Ralston)

#### Row 5: Gina Cass-Gottlieb — Accept with caveat

Role: Non-executive member. Reviewed interval: 2023-08-01 to 2028-07-31.

RBA supports identity and current expiry, but its earlier appointment history does not independently establish the 2023 renewal start. Keep the ACCC chair interval separate.

Source: [Directory row 5](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[5]`. Original interval: 2023-08-01 to 2028-07-31.

Row ID: `arow-6e2215893f6750edb4d47f16daff5187`.
Person: `ent-55fd6440755459e3b9eaf68165680ff8`. Event: `evt-b88a1c97cd7b5fcd8d9f9c72f3df5ad7`. Membership: `rel-16aa693736075135a74a6b7351c5f60b`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Gina Cass-Gottlieb)

#### Row 6: Michelle Deaker — Accept

Role: Non-executive member. Reviewed interval: 2023-08-01 to 2028-07-31.

RBA's named profile supports the exact term and non-executive role.

Source: [Directory row 6](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[6]`. Original interval: 2023-08-01 to 2028-07-31.

Row ID: `arow-117dfd96a18d5cc29d1d44bea90e6648`.
Person: `ent-733c2d43942451e8963b45b83547ab13`. Event: `evt-e78ab91e54b852fa866b46cc98d766ee`. Membership: `rel-e99827847fd15c94b80c5b5b9abbe91a`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Michelle Deaker)

#### Row 7: John Lonsdale — Accept with caveat

Role: APRA representative / non-executive member. Reviewed interval: 2022-11-01 to 2027-10-30.

RBA explicitly identifies its member as APRA Chair and supports the PSB commencement. The Directory expiry is reported, not a guaranteed duration of representation; do not copy the APRA commencement to this row.

Source: [Directory row 7](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[7]`. Original interval: 2022-11-01 to 2027-10-30.

Row ID: `arow-3214b627cfb75a7fa5d0a7dba3ece132`.
Person: `ent-46605cb82ee25bb986b0e0ca1ab8eb41`. Event: `evt-d4410cbbe48a50dbb251ab6ee584b9d3`. Membership: `rel-7c96c86596ea570ba0c3143f90f5778d`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (John Lonsdale)

#### Row 8: Scott Farrell — Accept

Role: Non-executive member. Reviewed interval: 2022-03-23 to 2027-03-22.

RBA's named profile supports the exact term and non-executive role.

Source: [Directory row 8](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia), `table[1]/tbody/tr[8]`. Original interval: 2022-03-23 to 2027-03-22.

Row ID: `arow-7a4b982d9ab057c6ba61a9d4d8534df1`.
Person: `ent-f8acf4bb963d537b8c0211afebf21430`. Event: `evt-c242dd916d1256ae8000200bd528ea90`. Membership: `rel-5a86d494b6105ed6ac1ae0be728b2a25`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Scott Farrell)

## Vacancies

The ACCC row 4 and APRA row 5 vacancies remain in the original vacancy ledger. Neither becomes a person, appointment, relationship or resolved review item.

## Source register

All entries were reviewed on 1 October 2026. Non-PDF entries mean tool retrieval of available official-page text, not a claim that a new immutable web snapshot was captured. Exact original evidence-source and anchor IDs remain bound in the frozen manifest; the review JSON records the source URLs and per-row source/queue IDs.

| Reference | Method |
| --- | --- |
| [apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) | Available official-page text retrieved |
| [apra-deputies](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs) | Available official-page text retrieved |
| [treasury-apra-2022](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments) | Available official-page text retrieved |
| [accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) | Available official-page text retrieved |
| [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) | Available official-page text retrieved |
| [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) | Archived PDF text plus visual table inspection |
| [tax-home](https://taxboard.gov.au/) | Available official-page text retrieved |
| [tax-members](https://taxboard.gov.au/about/member/board-member) | Available official-page text retrieved |
| [tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) | Available official-page text retrieved |
| [tax-ian](https://taxboard.gov.au/about/member/board-member/Ian-Kellock) | Available official-page text retrieved |
| [tax-andrew](https://taxboard.gov.au/node/2201) | Available official-page text retrieved |
| [tax-judy](https://taxboard.gov.au/node/2206) | Available official-page text retrieved |
| [tax-rob](https://taxboard.gov.au/node/2211) | Available official-page text retrieved |
| [tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) | Available official-page text retrieved |
| [tax-meredith](https://taxboard.gov.au/about/member/board-member/Meredith-Leigh) | Available official-page text retrieved |
| [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) | Archived PDF text plus visual table inspection |
| [treasury-kellock](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointment-board-taxation) | Available official-page text retrieved |
| [rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) | Available official-page text retrieved |
| [rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) | Available official-page text retrieved |
| [treasury-rba](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards) | Available official-page text retrieved |
| [directory-accc-board](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) | Official table text compared with frozen capture |
| [directory-apra-board](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board) | Official table text compared with frozen capture |
| [directory-board-of-taxation](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) | Official table text compared with frozen capture |
| [directory-rba-monetary-policy-board](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) | Official table text compared with frozen capture |
| [directory-rba-payments-system-board](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) | Official table text compared with frozen capture |

PDF filenames and SHA-256 values are recorded in `p-review.json`; no source PDF was altered or re-exported.

## Recommended next step — authority remains separate

Obtain actual user authorization for review-ready manifest `man-7ce393b064855ad498c2c8eee619bbf7` at SHA-256 `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`, explicitly retaining the six holds and the declared-term caveats. If any payload or policy changes, prepare and review a successor instead of editing this locked artifact.

Only after that named authorization should the immutable approved successor be prepared. Present its own exact ID/hash for a separate APPLY confirmation, including the bounded receipt migration. A fresh preflight under transaction locks is still required. This report creates no approved successor and supplies no application token.

Optional evidence-strengthening work can proceed separately: seek the instruments/corrections needed for the six holds, corroborate the Directory-only dates, and archive the institutional reference pages through a versioned successor package. Do not amend the existing evidence locks in place. MCP, HTTP and site deployment remain paused.

