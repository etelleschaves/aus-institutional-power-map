# Appointments pilot — researched decisions

Date: 1 October 2026

Status: researched recommendations, awaiting human approval. No canonical records changed. MCP deployment remains paused.

## Outcome

All 42 occupied rows and two vacancies accounted for. Recommend 38 people and five distinct governing/advisory bodies. Dispositions: {'recommend_retain': 35, 'hold': 6, 'recommend_correction': 1}.

Retain means retain the register-declared term, not that every day has a second source. The notes distinguish exact corroboration, first appointment versus renewed term, and remaining single-source dates. Corrections remain proposals. Held rows have no usable interval in the plan; their original cells remain in the capture.

This is a bounded Directory cohort, not a complete board census: the RBA lists nine Monetary Policy Board members, while the captured Directory table has seven. The omitted Governor and Deputy Governor are not silently added. No person-to-person influence, coordination or shared-director claim is made.

## Body identity recommendations

### ACCC Commission (decision-making body)

Model the Commission's membership as an internal decision-making arrangement, distinct from the existing authority's organisation record. Do not invent a corporate board of directors or a separate legal person. The Directory's Board label includes associate members: preserve their role qualifiers and do not grant full commissioner powers to all members. This distinction is an explicit ontology choice for human approval.

Proposed type: `arrangement`. Proposed ID: `ent-a18cc45239c55f06863bd18f441af86c`. Parent context only: `ent-6c4ca66180de59919755e0b34b3c695b`.

[accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Organisation structure; Commission members); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165)

### APRA Executive Board

Create a distinct internal governing arrangement, not a second APRA legal entity. APRA explicitly names its Executive Board and identifies its four members. Keep the existing regulator as contextual parent; do not copy its ABN or regulatory powers onto the board. Arrangement is a modelling recommendation for this collective decision structure, not a source classification.

Proposed type: `arrangement`. Proposed ID: `ent-c8c185f2313b5cc5b6af6c3d5c7d3be1`. Parent context only: `ent-2fce6be6cb3557e0b5e94ebe91d9c61c`.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (APRA’s Executive Leadership Team)

### Board of Taxation

Create a non-statutory advisory arrangement. Do not merge it with Treasury or the ATO. Three Treasury-labelled organisation records exist in the baseline, so leave canonical parent unresolved rather than silently choosing among them; parent linking is not necessary for this membership cohort.

Proposed type: `arrangement`. Proposed ID: `ent-bbde1b0f027859059ccfb0067ad89da0`. Parent context only: `None`.

[tax-home](https://taxboard.gov.au/) (The Board of Taxation); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix A: Charter; Appendix B: Membership)

### RBA Monetary Policy Board

Create a distinct statutory-board arrangement commencing 1 March 2025, not an alias for the former Reserve Bank Board. Preserve separation from the Payments System Board and Governance Board. No RBA parent was found in the baseline.

Proposed type: `arrangement`. Proposed ID: `ent-632ecda81da25a949c1833ef0722497f`. Parent context only: `None`.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Members; relationship with the RBA’s other boards); [treasury-rba](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards) (Board commencement; term-conclusion table)

### RBA Payments System Board

Create a distinct statutory-board arrangement, not the RBA organisation, Monetary Policy Board or a corporate directorship. The RBA explains different composition and responsibilities. No RBA parent entity was found in the baseline; do not expand this pilot to create one.

Proposed type: `arrangement`. Proposed ID: `ent-59bcf1f3a5ff59d3a3bcfa514f95907d`. Parent context only: `None`.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Members; relationship with the RBA’s other boards)

## Repeated identities

- Andrea Laing: Same Directory profile, plus the Tax Board biography expressly distinguishes membership renewal and acting chair service. Recommend one person with two role-bearing records, not two people or a cross-body link. [tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (Renewal and acting-chair paragraphs); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7)
- Gina Cass-Gottlieb: Both institutions explicitly identify her role at the other, and Directory uses the same person profile. Recommend one person, two memberships; this does not imply coordination. [rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Gina Cass-Gottlieb); [accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Chair Gina Cass-Gottlieb)
- Jenny Wilkinson: RBA explicitly identifies the Treasury Secretary and Tax Board ex officio role; Tax Board identifies the same Secretary and start. Recommend one person; both 2099 intervals stay held. [rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson); [tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Treasury Secretary appointment)
- John Lonsdale: RBA explicitly identifies its member as APRA Chair, corroborated by APRA's board list and shared Directory profile. Recommend one person with distinct role dates; not a shared-director assertion. [rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (John Lonsdale); [apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board)

## Row-by-row decisions

### ACCC Commission (decision-making body)

#### Row 1: Gina Cass-Gottlieb — recommend_retain

Source: [Ms. Gina Cass-Gottlieb](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Chair; 2022-03-21 to 2027-03-20. Anchor: `table[1]/tbody/tr[1]`; row ID `arow-3b4217ab8e495d4baf7897d7337ade2a`.

Recommended role: Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Five-year appointment from 21 March 2022 corroborated. Keep the captured term.

Recommended interval: {'from': '2022-03-21', 'to': '2027-03-20'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Chair Gina Cass-Gottlieb)

#### Row 2: Mick Keogh — recommend_retain

Source: [Mr. Mick Keogh](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Deputy Chair; 2023-05-30 to 2028-05-29. Anchor: `table[1]/tbody/tr[2]`; row ID `arow-983d8b3e59785ef39541297eff613157`.

Recommended role: Deputy Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

May 2023 renewal and 2028 expiry corroborated; exact renewal day remains Directory-sourced.

Recommended interval: {'from': '2023-05-30', 'to': '2028-05-29'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Deputy Chair Mick Keogh); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Mick Keogh)

#### Row 3: Catriona Lowe — recommend_retain

Source: [Ms. Catriona LOWE](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Deputy Chair; 2023-01-27 to 2028-01-26. Anchor: `table[1]/tbody/tr[3]`; row ID `arow-94b96102932d5e77bf133ffb0c2c39f8`.

Recommended role: Deputy Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Five-year appointment and current expiry supported. Normalize capitalization, preserving the source spelling.

Recommended interval: {'from': '2023-01-27', 'to': '2028-01-26'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Deputy Chair Catriona Lowe); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Catriona Lowe)

#### Row 5: Kate Symons — hold

Source: [Ms. Kate Symons](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2024-09-26 to 2029-09-25. Anchor: `table[1]/tbody/tr[5]`; row ID `arow-30d0e2337d2d5c15b7ab49e85289a9b8`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Directory expiry 25 September 2029 conflicts with annual-report 26 September 2029. Do not assume inclusive/exclusive dating explains it. The current structure webpage omits this associate; omission alone does not establish resignation.

Recommended interval: HELD; no interval emitted.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Kate Symons)

Release condition: Obtain the ACCC associate-member appointment instrument or official correction establishing the exact last day.

#### Row 6: Jarrod Ball — recommend_retain

Source: [Mr. Jarrod Ball](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2023-05-22 to 2028-05-21. Anchor: `table[1]/tbody/tr[6]`; row ID `arow-5a9641d6b1995b21a707f9de8f57ab47`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Associate role and expiry corroborated. Exact start remains Directory-sourced. The current structure webpage omits this associate; omission alone does not establish resignation.

Recommended interval: {'from': '2023-05-22', 'to': '2028-05-21'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Jarrod Ball)

#### Row 7: Clare Savage — recommend_retain

Source: [Ms. Clare Savage](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2024-10-14 to 2027-10-13. Anchor: `table[1]/tbody/tr[7]`; row ID `arow-aed14dadbfff57ff9b169821139bf7a6`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Associate role and expiry corroborated. Do not confuse her AER chair role with ACCC chairmanship. The current structure webpage omits this associate; omission alone does not establish resignation.

Recommended interval: {'from': '2024-10-14', 'to': '2027-10-13'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Clare Savage)

#### Row 8: Justin Oliver — recommend_retain

Source: [Mr. Justin Oliver](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2025-02-03 to 2030-02-02. Anchor: `table[1]/tbody/tr[8]`; row ID `arow-f558617384595406a8c9f76c3ffcada4`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Associate role and expiry corroborated. AER deputy chairmanship is a different appointment. The current structure webpage omits this associate; omission alone does not establish resignation.

Recommended interval: {'from': '2025-02-03', 'to': '2030-02-02'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Justin Oliver)

#### Row 9: Lynne Gallagher — hold

Source: [Ms. Lynne Gallagher](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2023-06-05 to 2028-06-04. Anchor: `table[1]/tbody/tr[9]`; row ID `arow-5d3f0663467a5c57a0c04e0536e932ca`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Directory expiry 4 June 2028 conflicts with annual-report 31 May 2028. Neither source is silently overwritten. The current structure webpage omits this associate; omission alone does not establish resignation.

Recommended interval: HELD; no interval emitted.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Lynne Gallagher)

Release condition: Obtain the ACCC associate-member appointment instrument or authoritative correction reconciling both expiry dates.

#### Row 10: Nerida O'Loughlin — recommend_retain

Source: [Ms. Nerida O'Loughlin PSM](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2024-10-24 to 2027-10-13. Anchor: `table[1]/tbody/tr[10]`; row ID `arow-aa2eda507e955ca9adabf12c1f6c2db3`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Associate role corroborated by current structure and annual report; retain reported start and expiry.

Recommended interval: {'from': '2024-10-24', 'to': '2027-10-13'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Nerida O'Loughlin); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 11: Stephen Ridgeway — recommend_retain

Source: [Mr. Stephen Ridgeway](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2024-06-27 to 2027-06-26. Anchor: `table[1]/tbody/tr[11]`; row ID `arow-cfcaf8b789e056dd9b2c145069e938ec`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Current associate role, not full commissioner. Annual-report expiry agrees; retain Directory start.

Recommended interval: {'from': '2024-06-27', 'to': '2027-06-26'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Stephen Ridgeway); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 12: Adam Suckling — recommend_retain

Source: [Mr. Adam Suckling](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Other; 2024-06-04 to 2028-07-24. Anchor: `table[1]/tbody/tr[12]`; row ID `arow-a6a7bd90543253bc88f55a80fda4cf8f`.

Recommended role: Associate member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Current associate role corroborated; annual-report expiry agrees. Exact start remains Directory-sourced.

Recommended interval: {'from': '2024-06-04', 'to': '2028-07-24'}.

[accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Adam Suckling); [accc-structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure) (Associate members)

#### Row 13: Luke Woodward — recommend_retain

Source: [Mr. Luke Woodward](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Member; 2025-10-10 to 2030-10-09. Anchor: `table[1]/tbody/tr[13]`; row ID `arow-7f6efe1970c652259d101c1ae76db688`.

Recommended role: Commissioner. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Five-year appointment from 10 October 2025 corroborated.

Recommended interval: {'from': '2025-10-10', 'to': '2030-10-09'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Luke Woodward)

#### Row 14: Ian Oppermann — recommend_retain

Source: [Dr. Ian Oppermann](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Member; 2025-12-10 to 2030-12-09. Anchor: `table[1]/tbody/tr[14]`; row ID `arow-f8db2561003450a68f3307adf5822330`.

Recommended role: Commissioner. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Five-year appointment from 10 December 2025 corroborated.

Recommended interval: {'from': '2025-12-10', 'to': '2030-12-09'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Ian Oppermann)

#### Row 15: Anna Brakey — recommend_retain

Source: [Ms. Anna Brakey](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Member; 2025-12-10 to 2030-12-09. Anchor: `table[1]/tbody/tr[15]`; row ID `arow-45bd4e5ad77e583bb7bbdc754c188303`.

Recommended role: Commissioner. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

December 2025 reappointment corroborated. Exact start and expiry remain Directory-sourced; do not substitute the initial 2020 start.

Recommended interval: {'from': '2025-12-10', 'to': '2030-12-09'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Anna Brakey)

#### Row 16: Philip Williams — recommend_retain

Source: [Dr. Philip Williams](https://www.directory.gov.au/portfolios/treasury/australian-competition-and-consumer-commission/australian-competition-and-consumer-commission-board) — Member; 2024-06-27 to 2029-06-26. Anchor: `table[1]/tbody/tr[16]`; row ID `arow-a99ef4bdad4a57b4bd57adfabd88c83f`.

Recommended role: Commissioner. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Five-year appointment from 27 June 2024 and expiry corroborated.

Recommended interval: {'from': '2024-06-27', 'to': '2029-06-26'}.

[accc-commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners) (Commissioner Philip Williams); [accc-annual](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf) (Table 4.1, printed p.158 / PDF p.165; Philip Williams)

### APRA Executive Board

#### Row 1: John Lonsdale — recommend_retain

Source: [Mr. John Lonsdale PSM](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board) — Chair; 2022-10-31 to 2027-10-30. Anchor: `table[1]/tbody/tr[1]`; row ID `arow-a51bb646d2e851d7b472abf087108a1e`.

Recommended role: Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Chair identity and start corroborated; expiry remains Directory-sourced. Payments appointment starts one day later; preserve both.

Recommended interval: {'from': '2022-10-31', 'to': '2027-10-30'}.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board; John Lonsdale); [treasury-apra-2022](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments) (Lonsdale appointment and commencement)

#### Row 2: Therese McCarthy Hockey — recommend_retain

Source: [Ms. Therese McCarthy Hockey](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board) — Deputy Chair; 2026-07-09 to 2031-07-08. Anchor: `table[1]/tbody/tr[2]`; row ID `arow-bbdd1bf040735352a63c54e05ea9ad11`.

Recommended role: Deputy Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

2026 deputy-chair term corroborated; do not reuse the earlier member appointment.

Recommended interval: {'from': '2026-07-09', 'to': '2031-07-08'}.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [apra-deputies](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs) (Five-year terms; effective dates)

#### Row 3: David Bradbury — recommend_retain

Source: [The Hon. David Bradbury](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board) — Deputy Chair; 2026-09-01 to 2031-08-31. Anchor: `table[1]/tbody/tr[3]`; row ID `arow-9b4f75d5dede549da9b81fe9526f79b4`.

Recommended role: Deputy Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

2026 deputy-chair term corroborated. July's reference to his Tax Board chairmanship is historical, not a new current interlock.

Recommended interval: {'from': '2026-09-01', 'to': '2031-08-31'}.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [apra-deputies](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs) (Five-year terms; effective dates)

#### Row 4: Suzanne Smith — recommend_retain

Source: [Ms. Suzanne Smith](https://www.directory.gov.au/portfolios/treasury/australian-prudential-regulation-authority/australian-prudential-regulation-authority-board) — Member; 2022-10-31 to 2027-10-30. Anchor: `table[1]/tbody/tr[4]`; row ID `arow-a10b9e90e177507dac63d7e3b0953633`.

Recommended role: Member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Member identity and start corroborated; expiry remains Directory-sourced.

Recommended interval: {'from': '2022-10-31', 'to': '2027-10-30'}.

[apra-structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure) (Executive Board); [treasury-apra-2022](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments) (Smith appointment and commencement)

### Board of Taxation

#### Row 1: Andrea Laing — recommend_retain

Source: [Ms. Andrea Laing](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Chair; 2026-09-01 to 2026-11-30. Anchor: `table[1]/tbody/tr[1]`; row ID `arow-06228f79b3535f9f864007e0a5daf5a3`.

Recommended role: Acting Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Recommend qualifying Chair as Acting Chair. Start corroborated; 30 November expiry is Directory-only. Preserve the separate member term.

Recommended interval: {'from': '2026-09-01', 'to': '2026-11-30'}.

[tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (Acting chair appointment)

#### Row 2: Jenny Wilkinson — hold

Source: [Ms. Jenny Wilkinson PSM](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Other; 2025-06-16 to 2099-01-01. Anchor: `table[1]/tbody/tr[2]`; row ID `arow-4f4cc98414175b869a289d90925fd7c7`.

Recommended role: Ex officio member — Treasury Secretary. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Identity and 16 June 2025 commencement supported. The 2099 end has no established meaning.

Recommended interval: HELD; no interval emitted.

[tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Secretary appointment); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Printed p.7 and Appendix B, p.22); [rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 3: Rob Heferen — recommend_retain

Source: [Mr. Rob Heferen](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Other; 2024-03-01 to 2031-02-28. Anchor: `table[1]/tbody/tr[3]`; row ID `arow-2df766e989025145960e7126f57f0cca`.

Recommended role: Ex officio member — Commissioner of Taxation. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Start and ex officio status corroborated. Retain 2031 only as the Directory-reported scheduled limit, not guaranteed service or an independent fixed-term board entitlement.

Recommended interval: {'from': '2024-03-01', 'to': '2031-02-28'}.

[tax-rob](https://taxboard.gov.au/node/2211) (Ex officio membership); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

#### Row 4: Meredith Leigh — hold

Source: [Ms  Meredith Leigh](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Other; 2021-02-08 to 2099-01-01. Anchor: `table[1]/tbody/tr[4]`; row ID `arow-1d70c86a25bd5415be2557fe239a2cb1`.

Recommended role: Ex officio member — First Parliamentary Counsel. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Recommend 11 October 2021 as corrected start, supported by biography and report, instead of 8 February 2021. Entire interval remains held because the 2099 end is unresolved.

Recommended interval: HELD; no interval emitted.

[tax-meredith](https://taxboard.gov.au/about/member/board-member/Meredith-Leigh) (Ex officio membership); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Printed pp.10 and 22)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 5: Andrew Mills — recommend_retain

Source: [Mr. Andrew Mills](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Member; 2023-12-08 to 2026-12-07. Anchor: `table[1]/tbody/tr[5]`; row ID `arow-a4310378bc785b7e88bc77532f3308be`.

Recommended role: Member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Term corroborated. Do not retain his former acting-chair role as current.

Recommended interval: {'from': '2023-12-08', 'to': '2026-12-07'}.

[tax-andrew](https://taxboard.gov.au/node/2201) (Membership appointment; former acting chair); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

#### Row 6: Andrea Laing — recommend_retain

Source: [Ms. Andrea Laing](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Member; 2025-01-21 to 2027-10-20. Anchor: `table[1]/tbody/tr[6]`; row ID `arow-b48dee6953815f68800c717aa1d086a4`.

Recommended role: Member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Exact January 2025 renewal corroborated. Initial October 2021 service does not contradict the renewed term.

Recommended interval: {'from': '2025-01-21', 'to': '2027-10-20'}.

[tax-andrea](https://taxboard.gov.au/about/member/board-member/andrea-laing) (January 2025 renewal); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7)

#### Row 7: Ian Kellock — recommend_retain

Source: [Mr. Ian Kellock](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Member; 2024-08-12 to 2027-08-11. Anchor: `table[1]/tbody/tr[7]`; row ID `arow-ec14ea48be3853c2bdf7dd47a1b93778`.

Recommended role: Member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Retain August dates: explicit annual-report renewal agrees with Directory and Treasury's announcement. Preserve the biography's conflicting May 2027 end as a source discrepancy, not an unresolved name.

Recommended interval: {'from': '2024-08-12', 'to': '2027-08-11'}.

[tax-ian](https://taxboard.gov.au/about/member/board-member/Ian-Kellock) (Renewal paragraph); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Reappointments, printed p.7); [treasury-kellock](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointment-board-taxation) (13 August 2024 announcement)

#### Row 8: Judy O'Connell — recommend_retain

Source: [Ms. Judy O'Connell](https://www.directory.gov.au/portfolios/treasury/department-treasury/board-taxation) — Member; 2023-12-08 to 2026-12-07. Anchor: `table[1]/tbody/tr[8]`; row ID `arow-855de930f1d45a7db1a9998c315d7593`.

Recommended role: Member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Term corroborated.

Recommended interval: {'from': '2023-12-08', 'to': '2026-12-07'}.

[tax-judy](https://taxboard.gov.au/node/2206) (Membership appointment); [tax-annual](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf) (Appendix B, printed p.22)

### RBA Monetary Policy Board

#### Row 1: Bruce Preston — recommend_retain

Source: [Prof. Bruce Preston](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2026-03-01 to 2031-02-28. Anchor: `table[1]/tbody/tr[1]`; row ID `arow-911e28d4a6055abbadec1fc456d11dd0`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Named profile and exact term corroborated.

Recommended interval: {'from': '2026-03-01', 'to': '2031-02-28'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Bruce Preston)

#### Row 2: Iain Ross — recommend_retain

Source: [Dr. Iain Ross AO](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2025-03-01 to 2028-08-31. Anchor: `table[1]/tbody/tr[2]`; row ID `arow-247ea42fe1275cc4878643047d7aa019`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Named profile and exact term corroborated.

Recommended interval: {'from': '2025-03-01', 'to': '2028-08-31'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Iain Ross)

#### Row 3: Renée Fry-McKibbin — recommend_correction

Source: [Prof. Renee Fry-McKibbon](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2025-03-01 to 2028-02-28. Anchor: `table[1]/tbody/tr[3]`; row ID `arow-ea3721e506935b2a9ef1ee6f742bffba`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Recommend correcting source McKibbon to McKibbin and expiry to 28 February 2030. RBA and Treasury independently agree; preserve the original 2028 value in provenance.

Recommended interval: {'from': '2025-03-01', 'to': '2030-02-28'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Renée Fry-McKibbin); [treasury-rba](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards) (Term-conclusion table; Renée Fry-McKibbin)

#### Row 4: Marnie Baker — recommend_retain

Source: [Ms. Marnie Baker](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2025-03-01 to 2030-02-28. Anchor: `table[1]/tbody/tr[4]`; row ID `arow-ff780ea2845857d7bcf8654dd3b9be0a`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Named profile and exact term corroborated.

Recommended interval: {'from': '2025-03-01', 'to': '2030-02-28'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Marnie Baker)

#### Row 5: Carolyn Hewson — recommend_retain

Source: [Ms. Carolyn Hewson AO](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2025-03-01 to 2027-02-28. Anchor: `table[1]/tbody/tr[5]`; row ID `arow-f3303b5910625ab8bb78f42e4eb12041`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Named profile and exact term corroborated.

Recommended interval: {'from': '2025-03-01', 'to': '2027-02-28'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Carolyn Hewson)

#### Row 6: Melinda Cilento — recommend_retain

Source: [Ms. Melinda Cilento](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2026-09-01 to 2031-08-31. Anchor: `table[1]/tbody/tr[6]`; row ID `arow-c31560d2e0435740a4878b3b1b5e2cc2`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Named profile and exact term corroborated.

Recommended interval: {'from': '2026-09-01', 'to': '2031-08-31'}.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Melinda Cilento)

#### Row 7: Jenny Wilkinson — hold

Source: [Ms. Jenny Wilkinson PSM](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/monetary-policy-board-reserve-bank-australia) — Member; 2025-06-16 to 2099-01-01. Anchor: `table[1]/tbody/tr[7]`; row ID `arow-7b1c08cf3fff51eb9ffc2ad4a478d427`.

Recommended role: Ex officio member — Treasury Secretary. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Same person as Tax Board member supported by explicit cross-role biography. Start supported; 2099 end unresolved. Do not compute a verified overlap.

Recommended interval: HELD; no interval emitted.

[rba-monetary](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/) (Jenny Wilkinson; ex officio composition); [tax-jenny](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury) (Secretary appointment)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

### RBA Payments System Board

#### Row 1: Michele Bullock — recommend_retain

Source: [Ms. Michele Bullock](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Chair; 2023-09-18 to 2030-09-17. Anchor: `table[1]/tbody/tr[1]`; row ID `arow-4474a8ae49b75528ac4e6dce16fb54cc`.

Recommended role: Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Governor's stated term corroborates this chair term; retain the source interval.

Recommended interval: {'from': '2023-09-18', 'to': '2030-09-17'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Michele Bullock)

#### Row 2: Brad Jones — hold

Source: [Mr. Brad Jones](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Deputy Chair; 2024-01-16 to 2099-01-01. Anchor: `table[1]/tbody/tr[2]`; row ID `arow-c982da423c175c9fb4adf5a0d1cf3e99`.

Recommended role: Deputy Chair. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Deputy-chair identity and commencement corroborated; no fixed end stated. 2099 remains unresolved.

Recommended interval: HELD; no interval emitted.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Brad Jones)

Release condition: Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim.

#### Row 3: Ross Buckley — recommend_retain

Source: [Prof. Ross Buckley](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2023-08-01 to 2028-07-31. Anchor: `table[1]/tbody/tr[3]`; row ID `arow-c5d96ff4c46e57a3a8a66400b66f0b7a`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Exact term corroborated.

Recommended interval: {'from': '2023-08-01', 'to': '2028-07-31'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Ross Buckley)

#### Row 4: Deborah Ralston — recommend_retain

Source: [Prof. Deborah Ralston](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2021-12-15 to 2026-12-14. Anchor: `table[1]/tbody/tr[4]`; row ID `arow-c81b01e8a52b5dc789160a151185ed09`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Current expiry corroborated; biography's 2016 first service does not invalidate a 2021 renewed term. Renewal start remains Directory-sourced.

Recommended interval: {'from': '2021-12-15', 'to': '2026-12-14'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Deborah Ralston)

#### Row 5: Gina Cass-Gottlieb — recommend_retain

Source: [Ms. Gina Cass-Gottlieb](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2023-08-01 to 2028-07-31. Anchor: `table[1]/tbody/tr[5]`; row ID `arow-6e2215893f6750edb4d47f16daff5187`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Current expiry and ACCC chair identity corroborated. Biography describes earlier service; the 2023 renewed-term start remains Directory-sourced.

Recommended interval: {'from': '2023-08-01', 'to': '2028-07-31'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Gina Cass-Gottlieb)

#### Row 6: Michelle Deaker — recommend_retain

Source: [Dr. Michelle Deaker](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2023-08-01 to 2028-07-31. Anchor: `table[1]/tbody/tr[6]`; row ID `arow-117dfd96a18d5cc29d1d44bea90e6648`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Exact term corroborated.

Recommended interval: {'from': '2023-08-01', 'to': '2028-07-31'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Michelle Deaker)

#### Row 7: John Lonsdale — recommend_retain

Source: [Mr. John Lonsdale PSM](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2022-11-01 to 2027-10-30. Anchor: `table[1]/tbody/tr[7]`; row ID `arow-3214b627cfb75a7fa5d0a7dba3ece132`.

Recommended role: APRA representative / non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

APRA chair identity and November commencement corroborated; expiry remains Directory-sourced. APRA chair starts in October; preserve the separate dates.

Recommended interval: {'from': '2022-11-01', 'to': '2027-10-30'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (John Lonsdale)

#### Row 8: Scott Farrell — recommend_retain

Source: [Dr. Scott Farrell](https://www.directory.gov.au/portfolios/treasury/reserve-bank-australia/payments-system-board-reserve-bank-australia) — Member; 2022-03-23 to 2027-03-22. Anchor: `table[1]/tbody/tr[8]`; row ID `arow-7a4b982d9ab057c6ba61a9d4d8534df1`.

Recommended role: Non-executive member. Recommend one person identity using the captured Directory profile and the anchored institutional role evidence; no name-only automatic match.

Exact term corroborated.

Recommended interval: {'from': '2022-03-23', 'to': '2027-03-22'}.

[rba-payments](https://www.rba.gov.au/about-rba/boards/payments-system-board/) (Scott Farrell)

## Vacancies

- accc-board, row 4: retained in ledger; no person or membership.
- apra-board, row 5: retained in ledger; no person or membership.

## Source register and limits

Institutional HTML pages were inspected through the web research service; citations are references and analyst summaries, not archived original HTML. Two annual reports were downloaded and relevant pages visually checked; their hashes are in the research lock. Annual reports provide historical corroboration, not independent evidence of continued service after their reporting date. Current Directory rows supply the current register declaration.

- [apra-structure: APRA organisation structure](https://www.apra.gov.au/about-us/our-accountabilities-and-governance/apras-organisation-structure): Structure dated 1 September 2026 identifies an Executive Board and lists all four captured APRA members and their roles.
- [apra-deputies: APRA welcomes new Deputy Chairs](https://www.apra.gov.au/news-and-publications/apra-welcomes-new-deputy-chairs): 3 July 2026 announcement: McCarthy Hockey from 9 July and Bradbury from 1 September, each for five years.
- [treasury-apra-2022: APRA appointments](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/apra-appointments): 28 October 2022 announcement identifies Lonsdale as Chair and Smith as Member, commencing 31 October.
- [accc-commissioners: ACCC Chair and Commissioners](https://www.accc.gov.au/about-us/accc-role-and-structure/accc-chair-and-commissioners): Profiles corroborate the seven full commissioners and distinguish first appointments from reappointments.
- [accc-structure: ACCC organisation structure](https://www.accc.gov.au/about-us/accc-role-and-structure/organisation-structure): Describes the Commission within the authority; lists Ridgeway, O'Loughlin and Suckling as associate members. Five other Directory associates are omitted; absence alone does not establish cessation.
- [accc-annual: ACCC and AER Annual Report 2024–25](https://www.accc.gov.au/system/files/accc-aer-annual-report-2024-25_0.pdf): Table 4.1 (printed p.158, PDF p.165) distinguishes commissioners and associates. Gallagher ends 31 May 2028; Symons ends 26 September 2029. The captured Directory disagrees. Historical report is not proof of current tenure.
- [tax-home: Board of Taxation](https://taxboard.gov.au/): Describes a non-statutory advisory body, distinct from its supporting department.
- [tax-members: Board of Taxation members](https://taxboard.gov.au/about/member/board-member): Lists seven people, with Andrea Laing as Acting Chair and three office-holder members.
- [tax-andrea: Andrea Laing – Acting Chair](https://taxboard.gov.au/about/member/board-member/andrea-laing): Current biography distinguishes January 2025 membership renewal from acting chair service beginning 1 September 2026.
- [tax-ian: Ian Kellock](https://taxboard.gov.au/about/member/board-member/Ian-Kellock): Biography says renewal to 12 May 2027; conflicts with the annual report's explicit August 2024–August 2027 renewal and Treasury's August announcement.
- [tax-andrew: Andrew Mills](https://taxboard.gov.au/node/2201): Three-year membership from 8 December 2023. Acting chair service ended 31 March 2026; do not carry it into October.
- [tax-judy: Judy O'Connell](https://taxboard.gov.au/node/2206): Three-year membership from 8 December 2023.
- [tax-rob: Rob Heferen](https://taxboard.gov.au/node/2211): Ex officio membership from 1 March 2024 as Commissioner of Taxation; biography gives no board end date.
- [tax-jenny: Jenny Wilkinson](https://taxboard.gov.au/about/member/board-member/jenny-wilkinson-secretary-treasury): Treasury Secretary from 16 June 2025; institutional biography corroborates identity.
- [tax-meredith: Meredith Leigh](https://taxboard.gov.au/about/member/board-member/Meredith-Leigh): First Parliamentary Counsel; ex officio board service from 11 October 2021, unlike the Directory's February date.
- [tax-annual: Board of Taxation Annual Report 2024–25](https://taxboard.gov.au/sites/taxboard.gov.au/files/2025-10/2024-25-bot-ar.pdf): Printed p.7 specifies Kellock's 12 August 2024–11 August 2027 and Laing's 21 January 2025–20 October 2027 renewals. Appendix B, p.22 distinguishes initial starts and ex officio service; Leigh starts 11 October 2021; Mills and O'Connell end 7 December 2026.
- [treasury-kellock: Appointment to Board of Taxation](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointment-board-taxation): 13 August 2024 announces Kellock's three-year reappointment; supports the dated annual-report renewal over the biography.
- [rba-payments: Payments System Board](https://www.rba.gov.au/about-rba/boards/payments-system-board/): Eight current members. Lonsdale is also APRA Chair; Cass-Gottlieb is also ACCC Chair. Jones's start is specified, but no fixed end. Ralston and Cass-Gottlieb biographies distinguish earlier service from current-term expiry.
- [rba-monetary: Monetary Policy Board](https://www.rba.gov.au/about-rba/boards/monetary-policy-board/): Nine members; Directory captures seven. Renée Fry-McKibbin's term ends 28 February 2030. Wilkinson is Treasury Secretary and an ex officio member of both this board and the Board of Taxation; no fixed end stated.
- [treasury-rba: Appointments to the Reserve Bank's Boards](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/appointments-reserve-banks-boards): 16 December 2024 announcement: new boards commence 1 March 2025; term-conclusion table gives Fry-McKibbin 28 February 2030.

Based on the Board of Taxation, 2024–25 Annual Report, and the ACCC and AER Annual Report 2024–25. The Commonwealth of Australia does not necessarily endorse this work. Report text is CC BY 4.0, subject to each publication's listed exclusions; logos, photographs and signatures are not reused in this decision report.

## Next gate

Approve or amend the five body modelling choices, four same-person recommendations and row dispositions. Held records stay excluded. This research plan deliberately has no apply command, reviewer signature, ingest-run ID or review-queue ID. After approval, implement the ingest and exact canonical-ID-bound manifest against the live queue; application requires separate explicit confirmation. Do not pass this plan to the existing batch applier.
