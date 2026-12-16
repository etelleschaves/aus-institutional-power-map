# P acceptance — bounded APRA institutional profile

**Date:** 3 October 2026  
**Reviewer codename:** P  
**Actual actor:** assistant  
**Independent human sign-off:** no  
**Disposition:** accepted for the approved local-only scope; zero blocking findings

## Review basis

This is an agent-assisted implementation review against the preserved audit, exact frozen records and approved scope. It does not claim a separate coworker reviewed this release, independently recode its sources, establish present-day facts, or authorize canonical/deployment changes. User scope approval is recorded separately in [the authorization](../apra-profile-approval.2026-10-03.json).

The canonical evidence basis is the 1 October 2026 snapshot (`764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`). The deterministic builder validates the preserved input locks and schema; Python tests check record joins and refusal of ineligible or drifted records. Offline browser tests reconcile the rendered records with the validated read model. Final screenshots were visually inspected for legibility and layout.

## Record-by-record reconciliation

The organisation is exactly `ent-2fce6be6cb3557e0b5e94ebe91d9c61c`. Existing identity evidence and identifiers are retained without adding an ABN. The Executive Board remains the distinct arrangement `ent-c8c185f2313b5cc5b6af6c3d5c7d3be1`; no canonical parent edge exists or is created.

The two historical relationships (`ADMINISTERS` and `IMPLEMENTS`) preserve their exact targets, functions, dates and individual evidence. Both explicit APRA event participations are retained: the 6 August 2021 consequence-rules commencement and 31 August 2021 first performance-test results. Open ends are described as unrecorded, not proof of current validity. None is rendered as a 2026 submission stance.

For every procurement row below, the browser check reconciled supplier, reported value and contract dates, then inspected the notice event, contractual relationship and supplier identity evidence separately. The builder also checks exact APRA/supplier endpoints and the relationship's backing event.

| Notice | Supplier | Reported AUD value | Contract dates | Result |
| --- | --- | ---: | --- | --- |
| CN4178763 | BENDELTA PTY LTD | 148,764.00 | 18 Jul 2025–16 Jan 2026 | Pass |
| CN4193553 | DELOITTE TOUCHE TOHMATSU | 76,076.00 | 7 Aug 2025–19 Aug 2026 | Pass |
| CN4197853 | 1 AND ONE PTY LTD | 77,000.00 | 30 Sep 2025–23 Dec 2025 | Pass |
| CN4209107 | DELOITTE TOUCHE TOHMATSU | 74,250.00 | 26 Nov 2025–5 Feb 2026 | Pass |
| CN4213671 | GRIFFIN LEGAL PTY LIMITED | 27,500.00 | 17 Dec 2025–16 Mar 2026 | Pass |
| CN4220704 | PROTIVITI PTY LIMITED | 143,000.00 | 6 Feb 2026–31 Dec 2026 | Pass |
| CN4220711 | The Trustee for KM UNIT TRUST | 60,500.00 | 21 Jan 2026–1 May 2026 | Pass |
| CN4233895 | BDO SERVICES PTY LTD | 88,000.00 | 1 Apr 2026–30 Nov 2026 | Pass |
| CN4233905 | KPMG | 69,656.73 | 24 Mar 2026–30 Jun 2026 | Pass |
| CN4249628 | DELOITTE TOUCHE TOHMATSU | 266,521.20 | 10 Jun 2026–1 Dec 2026 | Pass |

These are the included APRA notices in the bounded frozen `SON3751667` cohort, not all APRA contracting. Reported notice value is not actual expenditure. The displayed contract dates are not the source report's publish-date selection window. No connection to the reform or individual Board members is asserted.

For each separately labelled Board row, the browser check reconciled the declared term, all original source cells, exact appointment-note target and independent person/event/membership evidence groups. The builder checks the membership endpoints and approved row population.

| Reviewed row | Person / role | Declared term | Result |
| --- | --- | --- | --- |
| `arow-9b4f75d5dede549da9b81fe9526f79b4` | David Bradbury / Deputy Chair | 1 Sep 2026–31 Aug 2031 | Pass |
| `arow-a51bb646d2e851d7b472abf087108a1e` | John Lonsdale / Chair | 31 Oct 2022–30 Oct 2027 | Pass |
| `arow-a10b9e90e177507dac63d7e3b0953633` | Suzanne Smith / Member | 31 Oct 2022–30 Oct 2027 | Pass |
| `arow-bbdd1bf040735352a63c54e05ea9ad11` | Therese McCarthy Hockey / Deputy Chair | 9 Jul 2026–8 Jul 2031 | Pass |

Directory-only expiry caveats and historical-versus-current-role qualifications remain visible. Declared terms do not guarantee actual tenure. The parent reference is explicitly attributed to the preserved body review, not promoted to a canonical edge.

The 2026 section states exactly: “No verified position claim for this canonical ID in the selected 2026 corpus.” It neither infers support/opposition nor claims that APRA has no position outside this corpus.

## Behaviour, evidence and preservation checks

- [Regression record](test-verification.json): all 228 Python tests and 18 JavaScript tests passed, with PostgreSQL tests enabled on the isolated verification database and zero skips. No canonical database connection was required.
- [Final browser record](browser-final/browser-acceptance.json): six scenario groups passed; 352 evidence-card renderings checked for exact record/anchor/source IDs, source URLs, locators, registration status and archived content hash or its absence. Repeated source cards are not counted as unique evidence sources.
- Exact note links were checked during record inspection for 46 unique targets; the final rendered state contained another measurement of 28 note-link occurrences, all resolving locally. This is file existence and exact-target verification, not a claim that every external source was refetched or every note was manually reread.
- Search, clear and no-match states preserve the ten-notice cohort. Keyboard selection focuses the notice inspector; Board navigation focuses its exact card. Narrow layouts at 375px and 320px show no horizontal overflow. Final desktop/procurement/mobile captures are retained under `browser-final/`.
- Zero JavaScript errors and zero automatic HTTP requests were observed in the offline run. External source links remain deliberate reader navigation.
- Deterministic generation and the release preservation check retain all 3,285 protected baseline files. No canonical records, old applications, frozen projections, researcher notes, held decisions or prior sealed packets are changed.
- Six held appointments (18 review items), two vacancies and 11 procurement source/review items remain explicit exclusions. All 29 open review items remain open. No source status is promoted merely because a backed record is verified.

## Residual limits and next gate

This acceptance is only for the bounded APRA application. No fresh source verification, universal institution template, ACCC comparator, Treasury merge, cross-domain temporal query, causal path, exportable dossier or hosted/MCP deployment is approved by this report. The optional comparator and broader research questions require successor scope and review. There are no blocking findings within the released scope.
