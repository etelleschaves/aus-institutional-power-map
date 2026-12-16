# Source evidence and remaining gaps

5 October 2026 · Batch six

This batch adds 25 source observations: 16 HTML pages read, three PDFs visually inspected, four discovery-only PDF routes and two unavailable routes. The combined catalogue contains 205 source observations: 171 HTML, three PDF, 11 discovery-only and 20 unavailable. A source observation is not necessarily a unique independent source: the same official route can be observed in multiple batches.

HTML-read describes access, not whether a page alone establishes a job. New positions rely only on the three visually inspected PDFs. Navigation pages, extracted but unseen charts and failed routes do not establish new office records. Document dates, access dates and inferred office validity are kept distinct.

## PDF inspection receipts

| Source ID | PDF pages | Physically inspected pages | Snapshot date | Date basis |
| --- | ---: | --- | --- | --- |
| b6-qld-dpc-report | 103 | 9, 29, 85, 86, 87, 88 | 2026-06-30 | Chart at physical PDF p.9 / printed p.8 explicitly states departmental structure as at 30 June 2026; this date denotes the chart snapshot, not publication or retrieval. |
| b6-qld-treasury-report | 130 | 28, 29, 30, 31 | 2026-06-30 | Leading Treasury at physical PDF p.28 / printed p.26 explicitly states As at 30 June 2026, applying to the two-page chart; this is snapshot date, not publication or retrieval. |
| b6-south-tas-chart-pdf | 1 | 1 | 2026-09-21 | Printed title: As at 21 September 2026; agrees with the official landing-link label. PDF metadata dates were not used. |

### b6-qld-dpc-report

Document: [Department of the Premier and Cabinet Annual Report 2025-2026](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026/assets/dpc-annual-report-2025-2026.pdf?v3=). Official landing route: [Annual Report 2025-2026](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026.aspx).

Downloaded bytes SHA-256: `c4a9a1829fe2c8e2717fcab59e17162d343822f70be5e7437a832d931bc5cf3e`.

Method: local Poppler PNG rendering followed by visual inspection. Downloaded official linked PDF to temporary storage only; visually inspected complete rendered chart, executive-role list and selected leadership pages using pdftoppm and view_image. Other pages not visually inspected. Names/photos/biographies and PDF/image bytes are not copied into the vault. Printed versus physical page mismatch is documented.

The hash identifies the bytes inspected during this run. It does not prove the publisher, permanent availability or current legal truth. Temporary files are not an archival dependency of the offline validator.

### b6-qld-treasury-report

Document: [Queensland Treasury Annual Report 2025-26](https://www.treasury.qld.gov.au/files/Queensland-Treasury-Annual-Report-2025-26.pdf). Official landing route: [Annual report 2025-26](https://www.treasury.qld.gov.au/about-treasury/what-we-do/annual-report/).

Downloaded bytes SHA-256: `eaa3ca46e319ac883f4bf44b3a5e082bc6c10f99e6e708793ec0eff9b8c4ee9b`.

Method: local Poppler PNG rendering followed by visual inspection. Downloaded official linked PDF to temporary storage only; visually inspected both chart pages and both selected leadership pages using pdftoppm and view_image. Chart and leadership title pairing confirmed visually. Other report pages not visually inspected; personal information and PDF/image bytes are not copied into the vault.

The hash identifies the bytes inspected during this run. It does not prove the publisher, permanent availability or current legal truth. Temporary files are not an archival dependency of the offline validator.

### b6-south-tas-chart-pdf

Document: [Department of Treasury and Finance Organisational Chart - As at 21 September 2026](https://www.treasury.tas.gov.au/Documents/Department%20of%20Treasury%20and%20Finance%20Organisational%20Chart%20-%20as%20at%2021%20September%202026.pdf). Official landing route: [Organisational Chart](https://www.treasury.tas.gov.au/about-us/who-we-are/organisational-chart).

Downloaded bytes SHA-256: `0bcae4c568f2f9ba02e878237f850fc6ce2f16a8fce40a416857e88725c14346`.

Method: local Poppler PNG rendering followed by visual inspection. Complete page rendered at 140 dpi with pdftoppm and inspected via view_image. Raw PDF and rendered image stay in temporary storage, not the vault; research JSON retains no names, contacts or staffing annotations.

The hash identifies the bytes inspected during this run. It does not prove the publisher, permanent availability or current legal truth. Temporary files are not an archival dependency of the offline validator.

## New source observations

### b6-qld-dpc-structure

[Our structure](https://www.premiers.qld.gov.au/about-us/our-structure.aspx) · Department of the Premier and Cabinet, Queensland · Access: `html_read` · Observed 2026-10-05

Locator: Our structure main content; update stamp 28 October 2025

Use: Current-route unit list used to locate institutional structure context.

Limit: Unit headings alone do not identify senior posts. No reporting, portfolio-control or current occupancy inference.

### b6-qld-dpc-reports-index

[Reports](https://www.premiers.qld.gov.au/publications/categories/reports.aspx) · Department of the Premier and Cabinet, Queensland · Access: `html_read` · Observed 2026-10-05

Locator: Annual reports navigation

Use: Navigation to official annual-report landing pages.

Limit: Discovery context only; no role seeds rely on this navigation.

### b6-qld-dpc-prior-report-landing

[Annual Report 2024-25](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2024-2025.aspx) · Department of the Premier and Cabinet, Queensland · Access: `html_read` · Observed 2026-10-05

Locator: Annual reports navigation: Annual Report 2025-2026

Use: Intermediate official navigation revealing a newer report.

Limit: The 2024-25 PDF was not downloaded or inspected. No 2024-25 role claims are imported.

### b6-qld-dpc-report-landing

[Annual Report 2025-2026](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026.aspx) · Department of the Premier and Cabinet, Queensland · Access: `html_read` · Observed 2026-10-05

Locator: Annual Report 2025-2026 download; update stamp 25 September 2026

Use: Live official landing page linking the inspected annual-report PDF.

Limit: The page warns that the electronic report is informational rather than the authorised tabled copy. No legal or exhaustive current-structure conclusion.

### b6-qld-dpc-report

[Department of the Premier and Cabinet Annual Report 2025-2026](https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026/assets/dpc-annual-report-2025-2026.pdf?v3=) · Department of the Premier and Cabinet, Queensland · Access: `pdf_read` · Observed 2026-10-05

Locator: Physical PDF pp.9, 29, 85-88; printed pp.8, 28, 41-44

Use: Organisational chart as at 30 June 2026, executive-role list and leadership labels inspected visually.

Limit: Only selected pages inspected. The chart supplies department/unit context; specific lower executive titles are read from the role list and leadership headings, not invented from chart units. Names, biographies, acting occupancy, tenure, reporting lines and committee memberships are excluded. A reporting-period snapshot is not a complete 5 October 2026 roster.

### b6-qld-treasury-people

[Our ministers and leaders](https://www.treasury.qld.gov.au/about-treasury/our-people/) · Queensland Treasury · Access: `html_read` · Observed 2026-10-05

Locator: Under Treasurer role heading; updated 16 July 2026

Use: Read-only head-label context and navigation to the annual report.

Limit: Biographies, names, external board memberships and political positions are excluded; no deputy labels derived from this page.

### b6-qld-treasury-what-we-do

[What we do](https://www.treasury.qld.gov.au/about-treasury/what-we-do/) · Queensland Treasury · Access: `html_read` · Observed 2026-10-05

Locator: What we do main heading and annual-report navigation

Use: Institutional context and navigation to annual reporting.

Limit: Broad functions are not imported as powers or relationships; no positions inferred from functions.

### b6-qld-treasury-report-landing

[Annual report 2025-26](https://www.treasury.qld.gov.au/about-treasury/what-we-do/annual-report/) · Queensland Treasury · Access: `html_read` · Observed 2026-10-05

Locator: Annual report 2025-26 heading and download

Use: Live official landing page linking the inspected 2025-26 report.

Limit: Landing-page update stamp says 13 February 2026 despite the linked 2025-26 report; freshness is assessed from the inspected PDF's explicit chart date. Electronic-copy disclaimer retained; no authorised legal finding.

### b6-qld-treasury-report

[Queensland Treasury Annual Report 2025-26](https://www.treasury.qld.gov.au/files/Queensland-Treasury-Annual-Report-2025-26.pdf) · Queensland Treasury · Access: `pdf_read` · Observed 2026-10-05

Locator: Physical PDF pp.28-31; printed pp.26-29; Leading Treasury and Our leaders

Use: Two-page chart explicitly as at 30 June 2026 and scoped executive labels inspected visually.

Limit: Only selected pages inspected. Six deputy jobs selected; other leadership and lower tiers remain outside this bounded pass. No persons, acting occupancy, tenure, reporting lines, committee memberships, or statutory powers imported.

### b6-south-tas-chart-landing

[Organisational Chart](https://www.treasury.tas.gov.au/about-us/who-we-are/organisational-chart) · Department of Treasury and Finance (Tasmania) · Access: `html_read` · Observed 2026-10-05

Locator: Organisational Chart heading and PDF link labelled as at 21 September 2026; landing page last published 30 September 2026.

Use: Official route to the linked organisation chart and departmental context.

Limit: Division labels are context, not inferred office slots; no names, contacts, powers or reporting edges retained.

### b6-south-tas-chart-pdf

[Department of Treasury and Finance Organisational Chart - As at 21 September 2026](https://www.treasury.tas.gov.au/Documents/Department%20of%20Treasury%20and%20Finance%20Organisational%20Chart%20-%20as%20at%2021%20September%202026.pdf) · Department of Treasury and Finance (Tasmania) · Access: `pdf_read` · Observed 2026-10-05

Locator: Page 1, complete chart visually inspected; title date and labelled role boxes.

Use: Six selected administrative role descriptions and reconciliation of the inherited Secretary label.

Limit: One-page snapshot dated 21 September 2026, not a complete national or departmental roster. Names, staffing annotations and diagram edges excluded. Role-type mappings are provisional. Initial web PDF retrieval timed out; the official PDF was then downloaded and visually read through a local Poppler rendering.

### b6-south-sa-dpc-landing

[Strategic direction](https://www.dpc.sa.gov.au/about-the-department/strategic-direction) · Department of the Premier and Cabinet (South Australia) · Access: `html_read` · Observed 2026-10-05

Locator: Organisational structure heading and Download our organisational chart link.

Use: Official route to the linked chart.

Limit: Landing text is not evidence for executive labels beyond its navigation; chart visual inspection could not be completed.

### b6-south-sa-dpc-pdf

[Department of the Premier and Cabinet organisational chart](https://www.dpc.sa.gov.au/about-the-department/strategic-direction/DPC-organisational-chart.pdf) · Department of the Premier and Cabinet (South Australia) · Access: `discovery_only` · Observed 2026-10-05

Locator: Linked one-page PDF; text retrieval exposed a 10 September 2026 date, but no visual receipt was completed.

Use: Discovered current-chart route for later visual verification; no new roles adopted from it.

Limit: Two local download attempts returned HTTP 403. Web extraction was readable but screenshot calls returned no viewable image; extraction alone was not used to establish chart labels or box scope. No downloaded PDF or verified content hash available.

### b6-south-sa-dpc-head-html

[Our Chief Executive](https://www.dpc.sa.gov.au/about-the-department/our-chief-executive) · Department of the Premier and Cabinet (South Australia) · Access: `html_read` · Observed 2026-10-05

Locator: Page title and current departmental leadership description; page footer dated 21 September 2026.

Use: Corroboration of Chief Executive label only.

Limit: Biographical content, names and historical roles excluded; not an organisational chart or current-occupancy certification. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration.

### b6-south-sa-dtf-landing

[Our branches](https://www.treasury.sa.gov.au/about/our-branches) · Department of Treasury and Finance (South Australia) · Access: `html_read` · Observed 2026-10-05

Locator: Organisation description and View the DTF Organisational Structure PDF link.

Use: Official route to the linked chart and departmental branch context.

Limit: Branch functions are not converted into role, reporting or authority claims. The PDF chart could not be visually verified.

### b6-south-sa-dtf-pdf

[Department of Treasury and Finance Organisational Structure](https://www.treasury.sa.gov.au/__data/assets/pdf_file/0005/1157549/DTF-Organisational-Structure-external-06.07.26.pdf) · Department of Treasury and Finance (South Australia) · Access: `discovery_only` · Observed 2026-10-05

Locator: Linked one-page PDF; text retrieval exposed Updated 6 July 2026, but no visual receipt was completed.

Use: Discovered current-chart route for later visual verification; no new roles adopted from it.

Limit: Two local download attempts returned HTTP 403. Web extraction was readable but screenshot retrieval failed with cache miss; extraction alone was not used to establish chart labels or box scope. No downloaded PDF or verified content hash available.

### b6-south-sa-dtf-head-html

[Under Treasurer](https://www.treasury.sa.gov.au/about/proactive-disclosure/under-treasurer) · Department of Treasury and Finance (South Australia) · Access: `html_read` · Observed 2026-10-05

Locator: Under Treasurer page title and introductory expenditure-by-role sentence; September 2026 page footer.

Use: Corroboration of the Under Treasurer label only.

Limit: Incidental official public-disclosure context, not a leadership chart or tenure finding. No spending, contact details or linked disclosures collected.

### b6-nt-cmc-about

[About us — Department of the Chief Minister and Cabinet](https://cmc.nt.gov.au/about-us) · Northern Territory Government · Access: `html_read` · Observed 2026-10-05

Locator: Our management; Organisational structure PDF link.

Use: Chief Executive Officer label and official chart route.

Limit: Role label only; names and personal information excluded. Functions, shared services and chart links are not authority edges or additional office evidence. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration.

### b6-nt-cmc-chart

[Chief Minister and Cabinet organisational structure](https://cmc.nt.gov.au/media/docs/about-us/cmc-org-structure.pdf) · Northern Territory Government · Access: `discovery_only` · Observed 2026-10-05

Locator: Linked one-page chart; extracted text only, no completed visual inspection.

Use: Route for later chart verification; no new office adopted.

Limit: Local download returned HTTP 403 twice, including standard browser user-agent; web screenshot unavailable. Text extraction exposed roles but layout was not visually verified. No source hash, chart date or full-read status asserted.

### b6-nt-dtf-about

[About us — Department of Treasury and Finance](https://treasury.nt.gov.au/about-us) · Northern Territory Government · Access: `html_read` · Observed 2026-10-05

Locator: About us main text and department organisation chart link.

Use: Official route to the organisation chart.

Limit: Page still cites a 1 July 2019 administrative arrangement and links a 2022 chart. Live page availability does not certify current structure. No powers adopted.

### b6-nt-dtf-chart-2022

[Department of Treasury and Finance organisation chart — January 2022 route](https://treasury.nt.gov.au/pms/corporate/1-January-2022-Org-Chart.pdf) · Northern Territory Government · Access: `discovery_only` · Observed 2026-10-05

Locator: Linked one-page PDF; extracted text and filename indicate 1 January 2022.

Use: Historic chart route only; no new positions adopted.

Limit: Local download returned HTTP 403 and web screenshot was unavailable. No visual receipt or source hash. Extracted date is not a verified current-office date; do not use the live landing page as proof of freshness.

### b6-nt-dtf-annuals

[Annual reports — Department of Treasury and Finance](https://treasury.nt.gov.au/publications/annual-reports) · Northern Territory Government · Access: `html_read` · Observed 2026-10-05

Locator: Department of Treasury and Finance heading and 2024-25 report link.

Use: Official route to a newer reporting-period source than the 2022 chart.

Limit: The latest DTF report link displayed on this inspected page was 2024-25. This is not proof that no newer report exists elsewhere; linked report pages were not visually inspected.

### b6-nt-dtf-report-2025

[Department of Treasury and Finance Annual Report 2024-25](https://treasury.nt.gov.au/__data/assets/pdf_file/0004/1566274/2024-25-dtff-annual-report.pdf) · Northern Territory Government · Access: `unavailable` · Observed 2026-10-05

Locator: Official annual-report download link.

Use: Unresolved route to a newer chart; no role claims imported.

Limit: Web retrieval exceeded its content-length limit and local download returned HTTP 403. No PDF pages, chart date, source hash or role boxes visually verified.

### b6-nt-dtf-nttc-label

[About NTTC](https://treasury.nt.gov.au/dtf/nttc/about-nttc) · Northern Territory Government · Access: `html_read` · Observed 2026-10-05

Locator: Corporate governance paragraph explicitly naming the Under Treasurer of the Department of Treasury and Finance.

Use: Corroboration of departmental Under Treasurer label only.

Limit: The same incidental official source route used by the parent was re-read. This is not independent-source corroboration or a current establishment list. Statutory functions, board membership and corporation-sole claims not adopted.

### b6-nt-dtf-people-route

[Attempted Department of Treasury and Finance people route](https://treasury.nt.gov.au/about-us/our-people) · Northern Territory Government · Access: `unavailable` · Observed 2026-10-05

Locator: Attempted alternative leadership route; tool returned inaccessible.

Use: Access-gap record only.

Limit: No readable page returned; no role or absence claim based on this route.

## Selected institutions and remaining work

### QLD Department of the Premier and Cabinet

Institution key: `qld_department_premier_cabinet`. Chart-deepening disposition: **sampled**. New position descriptions: 5. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Five selected administrative executive jobs added; lower tiers, Parliamentary Counsel, attached institutions and committees remain unenumerated in this pass.
- The June 2026 chart is primarily unit-level below the head. Executive role labels come from visually inspected role-list and leadership pages in the same annual report; no head is inferred merely because a unit appears.
- Acting and former-holder profiles for Implementation and Corporate are treated as evidence about one underlying job each, not separate jobs or vacancy conclusions.
- Printed pages 41-44 are physical PDF pages 85-88 because financial statements interrupt the report's pagination. Locators preserve both schemes.
- Source snapshots and the newer report corroborate labels but do not certify an exhaustive October 2026 establishment.

### QLD Queensland Treasury

Institution key: `qld_treasury`. Chart-deepening disposition: **sampled**. New position descriptions: 6. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Six scoped Deputy Under Treasurer jobs selected. The visible Associate Under Treasurer, Commissioner/Registrar, advisory, finance and other lower-level posts remain outside the bounded six-job addition.
- The leadership chart is explicitly as at 30 June 2026, not a certified October 2026 roster. No capacity, holder, vacancy or reporting edges are imported.
- Chart abbreviation Energy and GOCs is expanded only because the visually inspected leadership heading spells out Energy and Government-owned Corporations.
- The annual-report landing page's February 2026 update stamp is inconsistent with its 2025-26 link; document-level chart date is retained separately rather than treating the web stamp as proof of currency.

### TAS Department of Treasury and Finance

Institution key: `tas_treasury_finance`. Chart-deepening disposition: **sampled**. New position descriptions: 6. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Six selected new roles plus inherited Secretary reconciliation; most branch director roles remain unenumerated.
- Property shows plural acting-director wording; no seat count or office split is inferred, and no Property record is added.
- Associated commission labels at the chart foot are institutional context, not automatically office pools.
- The chart provides a dated snapshot only; no post-21-September-2026 continuity, current occupancy or completeness finding.

### SA Department of the Premier and Cabinet

Institution key: `sa_premier_cabinet`. Chart-deepening disposition: **deferred**. New position descriptions: 0. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Chief Executive label is corroborated by official HTML, but PDF chart deepening is deferred after local download failures and lack of a viewable screenshot.
- Scoped deputy wording and the inherited policy Executive Director label require visual reconciliation before new records or renaming.
- Inherited June 2025 records are preserved without deletion, replacement, currentness certification or vacancy inference.
- No office was created solely from branch labels, attached-office labels or extracted PDF layout.

### SA Department of Treasury and Finance

Institution key: `sa_treasury_finance`. Chart-deepening disposition: **deferred**. New position descriptions: 0. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Under Treasurer label is corroborated by official HTML, but PDF chart deepening is deferred after local download failures and screenshot cache miss.
- Inherited combined Deputy Under Treasurer/COO description may need reconciliation with separate-looking extracted wording; no split is asserted or duplicate components added.
- Inherited Accounting and Financial Services and Budget and Performance descriptions await visually verified chart matching.
- The inherited annual-report snapshot remains historical evidence; inability to inspect the current chart is not abolition or vacancy evidence.

### NT Department of the Chief Minister and Cabinet

Institution key: `nt_cmc`. Chart-deepening disposition: **deferred**. New position descriptions: 0. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Chief Executive Officer label corroborated in official HTML; chart-based additions remain deferred after local download and screenshot failures.
- Extracted chart text includes administrative executive labels, unit labels and other offices. No new job, reporting edge, title association or chart date is accepted without visual verification.
- A failed chart retrieval does not imply office absence, vacancy or abolition.

### NT Department of Treasury and Finance

Institution key: `nt_dtf`. Chart-deepening disposition: **deferred**. New position descriptions: 0. This status applies to the bounded chart-deepening task, not to the existence or completeness of the institution.

- Under Treasurer label corroborated by re-reading the official NTTC governance page; no new departmental chart evidence for the inherited role.
- The live about page links a January 2022 chart. The 2024-25 annual-report route is newer but neither PDF could be downloaded for visual verification.
- Deputy, director and lower administrative roles remain unenumerated; extracted older titles are not treated as current roles.
- No date of abolition, vacancy, continuity or valid-from is inferred.

## Cross-cutting gaps

No complete body universe exists here for any state or territory. The unchanged 16-institution batch-five selection and this seven-institution revisit must not be used as jurisdiction denominators. No completion percentages are calculated.

New bodies, position seats, legal appointment powers, reporting relationships, office-holders and tenure remain separate research layers. Integrity institutions, electoral offices, courts and tribunals, service departments, public institutions, ordinary organisational positions, local government and special territories need further enumeration. The Commonwealth 150-row unlinked queue is unchanged.

No outreach is proposed or required by this research record.
