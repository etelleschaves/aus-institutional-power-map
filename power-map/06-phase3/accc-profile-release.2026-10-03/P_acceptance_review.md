# P acceptance — bounded ACCC institutional profile

**Date:** 3 October 2026  
**Reviewer codename:** P  
**Actual actor:** assistant  
**Independent human sign-off:** no  
**Disposition:** accepted for the approved local-only scope; zero blocking findings

## Basis and method

This is an agent-assisted implementation review against the existing reviewed frozen evidence, not new source research or independent recoding. The [user's successor authorization](../accc-profile-approval.2026-10-03.json) is separate from this acceptance. No external source was retrieved and no new factual identity or relationship decision is made.

The 1 October snapshot and predecessor locks were verified before generation. The builder joins exact canonical IDs and checks record status, evidence, notice/event/relationship correspondence, appointment terms, source rows, role qualifiers and absence of a canonical organisation–Commission edge. Sixteen new Python tests include adverse cases for scope drift, missing evidence, held-row promotion, role rewriting, fabricated positions and new parent links.

The [offline browser ledger](browser/browser-acceptance.json) records every notice and reviewed appointment inspected, including exact backing IDs. It checks rendered values against the validated model, while builder and regression checks establish the model's consistency with the frozen basis. Final desktop/mobile screenshots were visually inspected; their purpose is layout QA, not a claim of separate human source verification.

## Identity, scope and empty states

The organisation is `ent-6c4ca66180de59919755e0b34b3c695b`, with its existing AGOR identifier `O-000929`. The separate Commission arrangement is `ent-a18cc45239c55f06863bd18f441af86c`, without an external identifier. The contextual parent reference is cited to the preserved body review and expressly non-canonical.

There are no matching verified reform-context records for ACCC's organisation ID under the audited rules across the two selected reforms, and no verified position claim for that ID in the selected 2026 corpus. Both empty states are explicitly bounded. They do not establish lack of statutory powers, activity, participation elsewhere or a policy view.

## All 18 procurement notices

For each row, event, contractual relationship and supplier identity evidence were inspected separately. Exact supplier ID, notice value, contract dates, event ID and relationship ID are in the machine-readable browser ledger. Displayed dates below are contract dates, not publish dates. Values are reported AUD notice values, not expenditure or a measure of influence.

| Notice | Supplier | Reported AUD | Contract dates | Result |
| --- | --- | ---: | --- | --- |
| CN4172569 | SEC NEWGATE PTY LIMITED | 55000.00 | 2025-07-17–2025-10-29 | Pass |
| CN4183962 | FRONTIER ECONOMICS PTY LTD | 142500.00 | 2025-08-21–2026-03-31 | Pass |
| CN4183965 | ENERGY MARKET CONSULTING ASSOCIATES PTY LTD | 117392.00 | 2025-08-25–2025-12-10 | Pass |
| CN4187040 | ACIL ALLEN PTY LIMITED | 257450.00 | 2025-09-04–2026-06-30 | Pass |
| CN4187709 | Oakley Greenwood Pty Ltd | 200000.00 | 2025-08-05–2026-04-30 | Pass |
| CN4191750 | ERNST & YOUNG | 111430.00 | 2025-09-15–2026-03-31 | Pass |
| CN4198096 | AGORA CONSULTING PTY LTD | 519808.00 | 2025-10-21–2026-10-30 | Pass |
| CN4205795 | ORIMA RESEARCH PTY LTD | 83644.00 | 2025-11-26–2026-04-24 | Pass |
| CN4206553 | BLUEBIRD ADVISORY PTY LTD | 434511.30 | 2025-11-26–2026-04-30 | Pass |
| CN4207236 | ENERGY MARKET CONSULTING ASSOCIATES PTY LTD | 54450.00 | 2025-12-08–2026-03-10 | Pass |
| CN4228029 | HOUSTON KEMP PTY LTD | 49846.50 | 2026-03-12–2026-06-30 | Pass |
| CN4228870 | BASTION INSIGHTS PTY LTD | 129965.00 | 2026-03-19–2026-06-30 | Pass |
| CN4231808 | PROTIVITI PTY LIMITED | 112000.00 | 2026-03-04–2027-09-01 | Pass |
| CN4234392 | O'CONNOR MARSDEN & ASSOCIATES PTY LIMITED | 119350.00 | 2026-04-07–2027-04-06 | Pass |
| CN4235610 | FRONTIER ECONOMICS PTY LTD | 10064.21 | 2026-04-14–2026-12-31 | Pass |
| CN4238744 | BASTION INSIGHTS PTY LTD | 59400.00 | 2026-04-24–2026-06-30 | Pass |
| CN4240722 | KPMG | 198227.70 | 2026-05-13–2026-06-30 | Pass |
| CN4255695 | Baringa Partners LLP | 316531.00 | 2026-06-12–2026-06-30 | Pass |

The selection is the existing ACCC contracting-organisation cohort in the frozen `SON3751667` report, not all ACCC procurement. Descriptions that mention another body do not create a new contracting endpoint or attribute the contract to a person.

## All 13 reviewed Commission appointment rows

For each row, the browser checked the reviewed role, exact declared term, original source cells, review assessment, exact appointment-note target and separate person/event/membership evidence. The reviewed population is one Chair, two Deputy Chairs, four Commissioners and six Associate members. An associate is not assigned full commissioner powers. These terms are reviewed register declarations, not guaranteed actual tenure.

| Person / reviewed role | Exact row ID | Declared term | Preserved qualification | Result |
| --- | --- | --- | --- | --- |
| Adam Suckling / Associate member | `arow-a6a7bd90543253bc88f55a80fda4cf8f` | 2024-06-04–2028-07-24 | Current structure and annual report support associate status and expiry; the exact start remains Directory-only. | Pass |
| Anna Brakey / Commissioner | `arow-45bd4e5ad77e583bb7bbdc754c188303` | 2025-12-10–2030-12-09 | Biography confirms a December 2025 renewal but does not independently establish both exact endpoints. Preserve the declared renewal interval, not the earlier initial term. | Pass |
| Catriona Lowe / Deputy Chair | `arow-94b96102932d5e77bf133ffb0c2c39f8` | 2023-01-27–2028-01-26 | ACCC biography and annual-report table agree on role and term. Capitalization is normalized without replacing the source cells. | Pass |
| Clare Savage / Associate member | `arow-aed14dadbfff57ff9b169821139bf7a6` | 2024-10-14–2027-10-13 | Annual report supports associate status and expiry, not a new ACCC chair role. Start day is Directory-only; current-page omission remains a limitation. | Pass |
| Gina Cass-Gottlieb / Chair | `arow-3b4217ab8e495d4baf7897d7337ade2a` | 2022-03-21–2027-03-20 | Current ACCC biography supports the chair role and five-year term; the RBA independently identifies the same person on its Payments System Board. | Pass |
| Ian Oppermann / Commissioner | `arow-f8db2561003450a68f3307adf5822330` | 2025-12-10–2030-12-09 | Current commissioner biography gives the appointment start and five-year duration, consistent with the Directory interval. | Pass |
| Jarrod Ball / Associate member | `arow-5a9641d6b1995b21a707f9de8f57ab47` | 2023-05-22–2028-05-21 | Annual-report table supports associate status and expiry. Start day is Directory-only; absence from the shorter current structure list is not proof of departure. | Pass |
| Justin Oliver / Associate member | `arow-f558617384595406a8c9f76c3ffcada4` | 2025-02-03–2030-02-02 | Annual report supports associate status and expiry. Directory supplies the exact start; AER deputy chairmanship is a separate role. Current-page omission does not establish resignation. | Pass |
| Luke Woodward / Commissioner | `arow-7f6efe1970c652259d101c1ae76db688` | 2025-10-10–2030-10-09 | Current commissioner biography gives the appointment start and five-year duration, consistent with the Directory interval. | Pass |
| Mick Keogh / Deputy Chair | `arow-983d8b3e59785ef39541297eff613157` | 2023-05-30–2028-05-29 | Deputy role, May 2023 renewal and reported expiry agree. The exact renewal start day remains Directory-only. | Pass |
| Nerida O'Loughlin / Associate member | `arow-aa2eda507e955ca9adabf12c1f6c2db3` | 2024-10-24–2027-10-13 | Current structure lists the associate and the annual report supports expiry. The exact Directory start has not been independently corroborated. | Pass |
| Philip Williams / Commissioner | `arow-a99ef4bdad4a57b4bd57adfabd88c83f` | 2024-06-27–2029-06-26 | Commissioner biography supports start and five-year duration; annual report supports expiry. | Pass |
| Stephen Ridgeway / Associate member | `arow-cfcaf8b789e056dd9b2c145069e938ec` | 2024-06-27–2027-06-26 | Current structure and annual report support associate membership, not full commissioner status. The reported start remains Directory-only. | Pass |

## Two local holds remain excluded

| Source row | Unresolved issue in the preserved review | Disposition |
| --- | --- | --- |
| Kate Symons — `arow-30d0e2337d2d5c15b7ab49e85289a9b8` | Directory expiry 25 September 2029 versus annual-report 26 September 2029; no evidence establishes a mere inclusive/exclusive boundary issue. | Maintain hold; obtain official appointment instrument or authoritative correction. |
| Lynne Gallagher — `arow-5d3f0663467a5c57a0c04e0536e932ca` | Directory expiry 4 June 2028 versus annual-report 31 May 2028. | Maintain hold; obtain authoritative reconciliation of both dates. |

The profile lists only their excluded source-row IDs, without rendering an accepted term, person/event/membership record or including them in the 13 reviewed appointments. Detailed source conflicts remain in the unchanged appointments browser and review packet. Current-page omissions do not establish resignation. No hold was released.

## Verification and preservation

- [Full regression](test-verification.json): **244 Python tests**, PostgreSQL enabled on isolated `maw_aus_phase1_verify`, zero skips; **24 JavaScript tests**. This includes 16 new Python and six new JavaScript tests for ACCC.
- Six browser scenario groups passed in offline Chrome 154.0.8037.93. All 18 notices and 13 reviewed appointment rows are enumerated as passing in the ledger.
- **385 evidence-card renderings** were checked for exact record/anchor/source IDs, URLs, locators, registration/capture status, retrieval date and archived content hash or explicit absence. These are renderings, not a count of unique sources.
- **92 unique inspected record-note targets** were checked for exact links and local existence. The final rendered state contained **58 note-link occurrences**, also checked; these two measurements are not additive.
- Search, clear and no-match states preserve the full cohort. Keyboard activation focuses the notice inspector and the selected Commission card. 1440px desktop and 375px/320px narrow layouts passed; inspected captures are in `browser/`.
- Zero JavaScript errors and zero automatic HTTP requests were observed. The first browser test attempt stopped on a test-harness `keybody` typo before keyboard checks; it produced no accepted report. The corrected harness passed the complete rerun. No application or source change was needed for that correction.
- Deterministic rebuild and preservation checks retain all 3,285 baseline-protected files. The APRA sealed packet and all non-navigation APRA implementation files are also checked unchanged. Only current roadmap/navigation receives a successor update; the APRA release's archived copies remain intact.
- The six global appointment holds (18 review items), two vacancies and 11 procurement source/review items remain unchanged: 29 open review items in total. No source status is promoted by displaying verified backing records.

## Conclusion and residual limits

No blocking findings remain for this local release. The [reuse assessment](Reusable_template_assessment.md) supports shared presentation/evidence primitives with explicit institution-specific adapters; it does not implement or authorize a universal engine. APRA and ACCC remain frozen research slices, not complete live registers.

No canonical write, identity merge, parent-edge creation, source acquisition, held-record release, global temporal/causal analysis, hosted registration, publication, HTTP deployment or MCP activation was performed. This acceptance grants none of those permissions.
