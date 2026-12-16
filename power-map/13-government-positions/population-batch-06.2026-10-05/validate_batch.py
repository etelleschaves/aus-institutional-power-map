"""Read-only, fail-closed validation of provisional chart-backed batch six.

Stored sources retain pdf_read. Only after local schema and documentary receipt
checks, a transient compatibility copy is passed to the unchanged legacy core.
The copy is never serialized; validation is neither source truth nor approval.
"""

import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "population-batch-05.2026-10-05"
CORE = HERE.parent / "spine.v0.1.0"
REPO = HERE.parents[2]
RESEARCH_KEYS = ("qld", "south", "nt")
SELECTED = {
    "qld_department_premier_cabinet": ("QLD", "Department of the Premier and Cabinet", "gpb-0118"),
    "qld_treasury": ("QLD", "Queensland Treasury", "gpb-0119"),
    "sa_premier_cabinet": ("SA", "Department of the Premier and Cabinet", "gpb-0122"),
    "sa_treasury_finance": ("SA", "Department of Treasury and Finance", "gpb-0123"),
    "tas_treasury_finance": ("TAS", "Department of Treasury and Finance", "gpb-0125"),
    "nt_cmc": ("NT", "Department of the Chief Minister and Cabinet", "gpb-0127"),
    "nt_dtf": ("NT", "Department of Treasury and Finance", "gpb-0128"),
}
SELECTION_BASIS = "Chart-based deepening and prior-label reconciliation"
FROZEN_DISPOSITIONS = json.loads(r'''{"qld_department_premier_cabinet":{"institution_key":"qld_department_premier_cabinet","label":"Department of the Premier and Cabinet","jurisdiction":"QLD","status":"sampled","source_ids":["b6-qld-dpc-structure","b6-qld-dpc-reports-index","b6-qld-dpc-prior-report-landing","b6-qld-dpc-report-landing","b6-qld-dpc-report"],"seed_keys":["qld_dpc_associate_cabinet_office","qld_dpc_associate_governance_engagement","qld_dpc_associate_implementation","qld_dpc_deputy_corporate","qld_dpc_executive_office_director_general"],"gaps":["Five selected administrative executive jobs added; lower tiers, Parliamentary Counsel, attached institutions and committees remain unenumerated in this pass.","The June 2026 chart is primarily unit-level below the head. Executive role labels come from visually inspected role-list and leadership pages in the same annual report; no head is inferred merely because a unit appears.","Acting and former-holder profiles for Implementation and Corporate are treated as evidence about one underlying job each, not separate jobs or vacancy conclusions.","Printed pages 41-44 are physical PDF pages 85-88 because financial statements interrupt the report's pagination. Locators preserve both schemes.","Source snapshots and the newer report corroborate labels but do not certify an exhaustive October 2026 establishment."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"qld_treasury":{"institution_key":"qld_treasury","label":"Queensland Treasury","jurisdiction":"QLD","status":"sampled","source_ids":["b6-qld-treasury-people","b6-qld-treasury-what-we-do","b6-qld-treasury-report-landing","b6-qld-treasury-report"],"seed_keys":["qld_treasury_deputy_fiscal_economics_commercial","qld_treasury_deputy_industry_budget","qld_treasury_deputy_social_intergovernmental","qld_treasury_deputy_energy_gocs","qld_treasury_deputy_corporate_executive","qld_treasury_deputy_finance_investment"],"gaps":["Six scoped Deputy Under Treasurer jobs selected. The visible Associate Under Treasurer, Commissioner/Registrar, advisory, finance and other lower-level posts remain outside the bounded six-job addition.","The leadership chart is explicitly as at 30 June 2026, not a certified October 2026 roster. No capacity, holder, vacancy or reporting edges are imported.","Chart abbreviation Energy and GOCs is expanded only because the visually inspected leadership heading spells out Energy and Government-owned Corporations.","The annual-report landing page's February 2026 update stamp is inconsistent with its 2025-26 link; document-level chart date is retained separately rather than treating the web stamp as proof of currency."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"tas_treasury_finance":{"institution_key":"tas_treasury_finance","label":"Department of Treasury and Finance","jurisdiction":"TAS","status":"sampled","source_ids":["b6-south-tas-chart-landing","b6-south-tas-chart-pdf"],"seed_keys":["tas_dtf_deputy_economic_financial","tas_dtf_deputy_corporate_governance","tas_dtf_deputy_budget_finance","tas_dtf_deputy_revenue_regulatory","tas_dtf_executive_marinus_transition","tas_dtf_director_budget_management"],"gaps":["Six selected new roles plus inherited Secretary reconciliation; most branch director roles remain unenumerated.","Property shows plural acting-director wording; no seat count or office split is inferred, and no Property record is added.","Associated commission labels at the chart foot are institutional context, not automatically office pools.","The chart provides a dated snapshot only; no post-21-September-2026 continuity, current occupancy or completeness finding."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"sa_premier_cabinet":{"institution_key":"sa_premier_cabinet","label":"Department of the Premier and Cabinet","jurisdiction":"SA","status":"deferred","source_ids":["b6-south-sa-dpc-landing","b6-south-sa-dpc-pdf","b6-south-sa-dpc-head-html"],"seed_keys":[],"gaps":["Chief Executive label is corroborated by official HTML, but PDF chart deepening is deferred after local download failures and lack of a viewable screenshot.","Scoped deputy wording and the inherited policy Executive Director label require visual reconciliation before new records or renaming.","Inherited June 2025 records are preserved without deletion, replacement, currentness certification or vacancy inference.","No office was created solely from branch labels, attached-office labels or extracted PDF layout."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"sa_treasury_finance":{"institution_key":"sa_treasury_finance","label":"Department of Treasury and Finance","jurisdiction":"SA","status":"deferred","source_ids":["b6-south-sa-dtf-landing","b6-south-sa-dtf-pdf","b6-south-sa-dtf-head-html"],"seed_keys":[],"gaps":["Under Treasurer label is corroborated by official HTML, but PDF chart deepening is deferred after local download failures and screenshot cache miss.","Inherited combined Deputy Under Treasurer/COO description may need reconciliation with separate-looking extracted wording; no split is asserted or duplicate components added.","Inherited Accounting and Financial Services and Budget and Performance descriptions await visually verified chart matching.","The inherited annual-report snapshot remains historical evidence; inability to inspect the current chart is not abolition or vacancy evidence."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"nt_cmc":{"institution_key":"nt_cmc","label":"Department of the Chief Minister and Cabinet","jurisdiction":"NT","status":"deferred","source_ids":["b6-nt-cmc-about","b6-nt-cmc-chart"],"seed_keys":[],"gaps":["Chief Executive Officer label corroborated in official HTML; chart-based additions remain deferred after local download and screenshot failures.","Extracted chart text includes administrative executive labels, unit labels and other offices. No new job, reporting edge, title association or chart date is accepted without visual verification.","A failed chart retrieval does not imply office absence, vacancy or abolition."],"selection_basis":"Chart-based deepening and prior-label reconciliation"},"nt_dtf":{"institution_key":"nt_dtf","label":"Department of Treasury and Finance","jurisdiction":"NT","status":"deferred","source_ids":["b6-nt-dtf-about","b6-nt-dtf-chart-2022","b6-nt-dtf-annuals","b6-nt-dtf-report-2025","b6-nt-dtf-nttc-label","b6-nt-dtf-people-route"],"seed_keys":[],"gaps":["Under Treasurer label corroborated by re-reading the official NTTC governance page; no new departmental chart evidence for the inherited role.","The live about page links a January 2022 chart. The 2024-25 annual-report route is newer but neither PDF could be downloaded for visual verification.","Deputy, director and lower administrative roles remain unenumerated; extracted older titles are not treated as current roles.","No date of abolition, vacancy, continuity or valid-from is inferred."],"selection_basis":"Chart-based deepening and prior-label reconciliation"}}''')
READABLE = {"html_read", "pdf_read"}
FROZEN_POSITION_IDS = {"qld_dpc_associate_cabinet_office":"gpo-0260","qld_dpc_associate_governance_engagement":"gpo-0261","qld_dpc_associate_implementation":"gpo-0262","qld_dpc_deputy_corporate":"gpo-0263","qld_dpc_executive_office_director_general":"gpo-0264","qld_treasury_deputy_fiscal_economics_commercial":"gpo-0265","qld_treasury_deputy_industry_budget":"gpo-0266","qld_treasury_deputy_social_intergovernmental":"gpo-0267","qld_treasury_deputy_energy_gocs":"gpo-0268","qld_treasury_deputy_corporate_executive":"gpo-0269","qld_treasury_deputy_finance_investment":"gpo-0270","tas_dtf_deputy_economic_financial":"gpo-0271","tas_dtf_deputy_corporate_governance":"gpo-0272","tas_dtf_deputy_budget_finance":"gpo-0273","tas_dtf_deputy_revenue_regulatory":"gpo-0274","tas_dtf_executive_marinus_transition":"gpo-0275","tas_dtf_director_budget_management":"gpo-0276"}
FROZEN_SOURCES = json.loads(r'''{"b6-qld-dpc-structure":{"id":"b6-qld-dpc-structure","url":"https://www.premiers.qld.gov.au/about-us/our-structure.aspx","title":"Our structure","publisher":"Department of the Premier and Cabinet, Queensland","accessed_on":"2026-10-05","access_state":"html_read","locator":"Our structure main content; update stamp 28 October 2025","scope":"Current-route unit list used to locate institutional structure context.","limits":"Unit headings alone do not identify senior posts. No reporting, portfolio-control or current occupancy inference."},"b6-qld-dpc-reports-index":{"id":"b6-qld-dpc-reports-index","url":"https://www.premiers.qld.gov.au/publications/categories/reports.aspx","title":"Reports","publisher":"Department of the Premier and Cabinet, Queensland","accessed_on":"2026-10-05","access_state":"html_read","locator":"Annual reports navigation","scope":"Navigation to official annual-report landing pages.","limits":"Discovery context only; no role seeds rely on this navigation."},"b6-qld-dpc-prior-report-landing":{"id":"b6-qld-dpc-prior-report-landing","url":"https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2024-2025.aspx","title":"Annual Report 2024-25","publisher":"Department of the Premier and Cabinet, Queensland","accessed_on":"2026-10-05","access_state":"html_read","locator":"Annual reports navigation: Annual Report 2025-2026","scope":"Intermediate official navigation revealing a newer report.","limits":"The 2024-25 PDF was not downloaded or inspected. No 2024-25 role claims are imported."},"b6-qld-dpc-report-landing":{"id":"b6-qld-dpc-report-landing","url":"https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026.aspx","title":"Annual Report 2025-2026","publisher":"Department of the Premier and Cabinet, Queensland","accessed_on":"2026-10-05","access_state":"html_read","locator":"Annual Report 2025-2026 download; update stamp 25 September 2026","scope":"Live official landing page linking the inspected annual-report PDF.","limits":"The page warns that the electronic report is informational rather than the authorised tabled copy. No legal or exhaustive current-structure conclusion."},"b6-qld-dpc-report":{"id":"b6-qld-dpc-report","url":"https://www.premiers.qld.gov.au/publications/categories/reports/annual-reports/2025-2026/assets/dpc-annual-report-2025-2026.pdf?v3=","title":"Department of the Premier and Cabinet Annual Report 2025-2026","publisher":"Department of the Premier and Cabinet, Queensland","accessed_on":"2026-10-05","access_state":"pdf_read","locator":"Physical PDF pp.9, 29, 85-88; printed pp.8, 28, 41-44","scope":"Organisational chart as at 30 June 2026, executive-role list and leadership labels inspected visually.","limits":"Only selected pages inspected. The chart supplies department/unit context; specific lower executive titles are read from the role list and leadership headings, not invented from chart units. Names, biographies, acting occupancy, tenure, reporting lines and committee memberships are excluded. A reporting-period snapshot is not a complete 5 October 2026 roster."},"b6-qld-treasury-people":{"id":"b6-qld-treasury-people","url":"https://www.treasury.qld.gov.au/about-treasury/our-people/","title":"Our ministers and leaders","publisher":"Queensland Treasury","accessed_on":"2026-10-05","access_state":"html_read","locator":"Under Treasurer role heading; updated 16 July 2026","scope":"Read-only head-label context and navigation to the annual report.","limits":"Biographies, names, external board memberships and political positions are excluded; no deputy labels derived from this page."},"b6-qld-treasury-what-we-do":{"id":"b6-qld-treasury-what-we-do","url":"https://www.treasury.qld.gov.au/about-treasury/what-we-do/","title":"What we do","publisher":"Queensland Treasury","accessed_on":"2026-10-05","access_state":"html_read","locator":"What we do main heading and annual-report navigation","scope":"Institutional context and navigation to annual reporting.","limits":"Broad functions are not imported as powers or relationships; no positions inferred from functions."},"b6-qld-treasury-report-landing":{"id":"b6-qld-treasury-report-landing","url":"https://www.treasury.qld.gov.au/about-treasury/what-we-do/annual-report/","title":"Annual report 2025-26","publisher":"Queensland Treasury","accessed_on":"2026-10-05","access_state":"html_read","locator":"Annual report 2025-26 heading and download","scope":"Live official landing page linking the inspected 2025-26 report.","limits":"Landing-page update stamp says 13 February 2026 despite the linked 2025-26 report; freshness is assessed from the inspected PDF's explicit chart date. Electronic-copy disclaimer retained; no authorised legal finding."},"b6-qld-treasury-report":{"id":"b6-qld-treasury-report","url":"https://www.treasury.qld.gov.au/files/Queensland-Treasury-Annual-Report-2025-26.pdf","title":"Queensland Treasury Annual Report 2025-26","publisher":"Queensland Treasury","accessed_on":"2026-10-05","access_state":"pdf_read","locator":"Physical PDF pp.28-31; printed pp.26-29; Leading Treasury and Our leaders","scope":"Two-page chart explicitly as at 30 June 2026 and scoped executive labels inspected visually.","limits":"Only selected pages inspected. Six deputy jobs selected; other leadership and lower tiers remain outside this bounded pass. No persons, acting occupancy, tenure, reporting lines, committee memberships, or statutory powers imported."},"b6-south-tas-chart-landing":{"id":"b6-south-tas-chart-landing","url":"https://www.treasury.tas.gov.au/about-us/who-we-are/organisational-chart","title":"Organisational Chart","publisher":"Department of Treasury and Finance (Tasmania)","accessed_on":"2026-10-05","access_state":"html_read","locator":"Organisational Chart heading and PDF link labelled as at 21 September 2026; landing page last published 30 September 2026.","scope":"Official route to the linked organisation chart and departmental context.","limits":"Division labels are context, not inferred office slots; no names, contacts, powers or reporting edges retained."},"b6-south-tas-chart-pdf":{"id":"b6-south-tas-chart-pdf","url":"https://www.treasury.tas.gov.au/Documents/Department%20of%20Treasury%20and%20Finance%20Organisational%20Chart%20-%20as%20at%2021%20September%202026.pdf","title":"Department of Treasury and Finance Organisational Chart - As at 21 September 2026","publisher":"Department of Treasury and Finance (Tasmania)","accessed_on":"2026-10-05","access_state":"pdf_read","locator":"Page 1, complete chart visually inspected; title date and labelled role boxes.","scope":"Six selected administrative role descriptions and reconciliation of the inherited Secretary label.","limits":"One-page snapshot dated 21 September 2026, not a complete national or departmental roster. Names, staffing annotations and diagram edges excluded. Role-type mappings are provisional. Initial web PDF retrieval timed out; the official PDF was then downloaded and visually read through a local Poppler rendering."},"b6-south-sa-dpc-landing":{"id":"b6-south-sa-dpc-landing","url":"https://www.dpc.sa.gov.au/about-the-department/strategic-direction","title":"Strategic direction","publisher":"Department of the Premier and Cabinet (South Australia)","accessed_on":"2026-10-05","access_state":"html_read","locator":"Organisational structure heading and Download our organisational chart link.","scope":"Official route to the linked chart.","limits":"Landing text is not evidence for executive labels beyond its navigation; chart visual inspection could not be completed."},"b6-south-sa-dpc-pdf":{"id":"b6-south-sa-dpc-pdf","url":"https://www.dpc.sa.gov.au/about-the-department/strategic-direction/DPC-organisational-chart.pdf","title":"Department of the Premier and Cabinet organisational chart","publisher":"Department of the Premier and Cabinet (South Australia)","accessed_on":"2026-10-05","access_state":"discovery_only","locator":"Linked one-page PDF; text retrieval exposed a 10 September 2026 date, but no visual receipt was completed.","scope":"Discovered current-chart route for later visual verification; no new roles adopted from it.","limits":"Two local download attempts returned HTTP 403. Web extraction was readable but screenshot calls returned no viewable image; extraction alone was not used to establish chart labels or box scope. No downloaded PDF or verified content hash available."},"b6-south-sa-dpc-head-html":{"id":"b6-south-sa-dpc-head-html","url":"https://www.dpc.sa.gov.au/about-the-department/our-chief-executive","title":"Our Chief Executive","publisher":"Department of the Premier and Cabinet (South Australia)","accessed_on":"2026-10-05","access_state":"html_read","locator":"Page title and current departmental leadership description; page footer dated 21 September 2026.","scope":"Corroboration of Chief Executive label only.","limits":"Biographical content, names and historical roles excluded; not an organisational chart or current-occupancy certification. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration."},"b6-south-sa-dtf-landing":{"id":"b6-south-sa-dtf-landing","url":"https://www.treasury.sa.gov.au/about/our-branches","title":"Our branches","publisher":"Department of Treasury and Finance (South Australia)","accessed_on":"2026-10-05","access_state":"html_read","locator":"Organisation description and View the DTF Organisational Structure PDF link.","scope":"Official route to the linked chart and departmental branch context.","limits":"Branch functions are not converted into role, reporting or authority claims. The PDF chart could not be visually verified."},"b6-south-sa-dtf-pdf":{"id":"b6-south-sa-dtf-pdf","url":"https://www.treasury.sa.gov.au/__data/assets/pdf_file/0005/1157549/DTF-Organisational-Structure-external-06.07.26.pdf","title":"Department of Treasury and Finance Organisational Structure","publisher":"Department of Treasury and Finance (South Australia)","accessed_on":"2026-10-05","access_state":"discovery_only","locator":"Linked one-page PDF; text retrieval exposed Updated 6 July 2026, but no visual receipt was completed.","scope":"Discovered current-chart route for later visual verification; no new roles adopted from it.","limits":"Two local download attempts returned HTTP 403. Web extraction was readable but screenshot retrieval failed with cache miss; extraction alone was not used to establish chart labels or box scope. No downloaded PDF or verified content hash available."},"b6-south-sa-dtf-head-html":{"id":"b6-south-sa-dtf-head-html","url":"https://www.treasury.sa.gov.au/about/proactive-disclosure/under-treasurer","title":"Under Treasurer","publisher":"Department of Treasury and Finance (South Australia)","accessed_on":"2026-10-05","access_state":"html_read","locator":"Under Treasurer page title and introductory expenditure-by-role sentence; September 2026 page footer.","scope":"Corroboration of the Under Treasurer label only.","limits":"Incidental official public-disclosure context, not a leadership chart or tenure finding. No spending, contact details or linked disclosures collected."},"b6-nt-cmc-about":{"id":"b6-nt-cmc-about","url":"https://cmc.nt.gov.au/about-us","title":"About us — Department of the Chief Minister and Cabinet","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"html_read","locator":"Our management; Organisational structure PDF link.","scope":"Chief Executive Officer label and official chart route.","limits":"Role label only; names and personal information excluded. Functions, shared services and chart links are not authority edges or additional office evidence. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration."},"b6-nt-cmc-chart":{"id":"b6-nt-cmc-chart","url":"https://cmc.nt.gov.au/media/docs/about-us/cmc-org-structure.pdf","title":"Chief Minister and Cabinet organisational structure","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"discovery_only","locator":"Linked one-page chart; extracted text only, no completed visual inspection.","scope":"Route for later chart verification; no new office adopted.","limits":"Local download returned HTTP 403 twice, including standard browser user-agent; web screenshot unavailable. Text extraction exposed roles but layout was not visually verified. No source hash, chart date or full-read status asserted."},"b6-nt-dtf-about":{"id":"b6-nt-dtf-about","url":"https://treasury.nt.gov.au/about-us","title":"About us — Department of Treasury and Finance","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"html_read","locator":"About us main text and department organisation chart link.","scope":"Official route to the organisation chart.","limits":"Page still cites a 1 July 2019 administrative arrangement and links a 2022 chart. Live page availability does not certify current structure. No powers adopted."},"b6-nt-dtf-chart-2022":{"id":"b6-nt-dtf-chart-2022","url":"https://treasury.nt.gov.au/pms/corporate/1-January-2022-Org-Chart.pdf","title":"Department of Treasury and Finance organisation chart — January 2022 route","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"discovery_only","locator":"Linked one-page PDF; extracted text and filename indicate 1 January 2022.","scope":"Historic chart route only; no new positions adopted.","limits":"Local download returned HTTP 403 and web screenshot was unavailable. No visual receipt or source hash. Extracted date is not a verified current-office date; do not use the live landing page as proof of freshness."},"b6-nt-dtf-annuals":{"id":"b6-nt-dtf-annuals","url":"https://treasury.nt.gov.au/publications/annual-reports","title":"Annual reports — Department of Treasury and Finance","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"html_read","locator":"Department of Treasury and Finance heading and 2024-25 report link.","scope":"Official route to a newer reporting-period source than the 2022 chart.","limits":"The latest DTF report link displayed on this inspected page was 2024-25. This is not proof that no newer report exists elsewhere; linked report pages were not visually inspected."},"b6-nt-dtf-report-2025":{"id":"b6-nt-dtf-report-2025","url":"https://treasury.nt.gov.au/__data/assets/pdf_file/0004/1566274/2024-25-dtff-annual-report.pdf","title":"Department of Treasury and Finance Annual Report 2024-25","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"unavailable","locator":"Official annual-report download link.","scope":"Unresolved route to a newer chart; no role claims imported.","limits":"Web retrieval exceeded its content-length limit and local download returned HTTP 403. No PDF pages, chart date, source hash or role boxes visually verified."},"b6-nt-dtf-nttc-label":{"id":"b6-nt-dtf-nttc-label","url":"https://treasury.nt.gov.au/dtf/nttc/about-nttc","title":"About NTTC","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"html_read","locator":"Corporate governance paragraph explicitly naming the Under Treasurer of the Department of Treasury and Finance.","scope":"Corroboration of departmental Under Treasurer label only.","limits":"The same incidental official source route used by the parent was re-read. This is not independent-source corroboration or a current establishment list. Statutory functions, board membership and corporation-sole claims not adopted."},"b6-nt-dtf-people-route":{"id":"b6-nt-dtf-people-route","url":"https://treasury.nt.gov.au/about-us/our-people","title":"Attempted Department of Treasury and Finance people route","publisher":"Northern Territory Government","accessed_on":"2026-10-05","access_state":"unavailable","locator":"Attempted alternative leadership route; tool returned inaccessible.","scope":"Access-gap record only.","limits":"No readable page returned; no role or absence claim based on this route."}}''')
# Documentary facts frozen after this batch's inspection; not fetched at validation time.
FROZEN_SEEDS = json.loads(r'''{"qld_dpc_associate_cabinet_office":{"key":"qld_dpc_associate_cabinet_office","title":"Associate Director-General, The Cabinet Office","body":"Department of the Premier and Cabinet","jurisdiction":"QLD","family_key":"administration","role_type_ids":["associate_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.86 / printed p.42, left-column role heading; physical p.29 / printed p.28 executive-role list","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded.","source_pages":{"b6-qld-dpc-report":[29,86]}},"qld_dpc_associate_governance_engagement":{"key":"qld_dpc_associate_governance_engagement","title":"Associate Director-General, Governance and Engagement","body":"Department of the Premier and Cabinet","jurisdiction":"QLD","family_key":"administration","role_type_ids":["associate_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.85 / printed p.41, right-column role heading; physical p.29 / printed p.28 executive-role list","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded.","source_pages":{"b6-qld-dpc-report":[29,85]}},"qld_dpc_associate_implementation":{"key":"qld_dpc_associate_implementation","title":"Associate Director-General, Implementation","body":"Department of the Premier and Cabinet","jurisdiction":"QLD","family_key":"administration","role_type_ids":["associate_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.29 / printed p.28 executive-role list; physical pp.86-87 / printed pp.42-43 leadership headings","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. Underlying job label is taken from the executive-role list; acting and former-holder profiles are not separate positions.","source_pages":{"b6-qld-dpc-report":[29,86,87]}},"qld_dpc_deputy_corporate":{"key":"qld_dpc_deputy_corporate","title":"Deputy Director-General, Corporate","body":"Department of the Premier and Cabinet","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.29 / printed p.28 executive-role list; physical p.88 / printed p.44 leadership headings","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. Underlying job label is taken from the executive-role list; acting and former-holder profiles are not separate positions.","source_pages":{"b6-qld-dpc-report":[29,88]}},"qld_dpc_executive_office_director_general":{"key":"qld_dpc_executive_office_director_general","title":"Executive Director, Office of the Director-General","body":"Department of the Premier and Cabinet","jurisdiction":"QLD","family_key":"administration","role_type_ids":["division_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.87 / printed p.43, right-column role heading; physical p.29 / printed p.28 executive-role list","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. Division-head template is an analytical mapping of this scoped executive job; it does not assert a formal organisational level.","source_pages":{"b6-qld-dpc-report":[29,87]}},"qld_treasury_deputy_fiscal_economics_commercial":{"key":"qld_treasury_deputy_fiscal_economics_commercial","title":"Deputy Under Treasurer, Fiscal, Economics and Commercial","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.28 / printed p.26 chart; physical p.30 / printed p.28 leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[28,30]}},"qld_treasury_deputy_industry_budget":{"key":"qld_treasury_deputy_industry_budget","title":"Deputy Under Treasurer, Industry and Budget","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.28 / printed p.26 chart; physical p.31 / printed p.29 leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[28,31]}},"qld_treasury_deputy_social_intergovernmental":{"key":"qld_treasury_deputy_social_intergovernmental","title":"Deputy Under Treasurer, Social and Intergovernmental","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.28 / printed p.26 chart; physical p.30 / printed p.28 leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[28,30]}},"qld_treasury_deputy_energy_gocs":{"key":"qld_treasury_deputy_energy_gocs","title":"Deputy Under Treasurer, Energy and Government-owned Corporations","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.29 / printed p.27 Energy and GOCs chart box; physical p.31 / printed p.29 full leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[29,31]}},"qld_treasury_deputy_corporate_executive":{"key":"qld_treasury_deputy_corporate_executive","title":"Deputy Under Treasurer, Corporate and Executive Services","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.29 / printed p.27 chart; physical p.30 / printed p.28 leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[29,30]}},"qld_treasury_deputy_finance_investment":{"key":"qld_treasury_deputy_finance_investment","title":"Deputy Under Treasurer, Finance and Investment","body":"Queensland Treasury","jurisdiction":"QLD","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.29 / printed p.27 chart; physical p.30 / printed p.28 leadership heading","limit":"Existence and label only, within the 2025-26 annual-report evidence. Provisional analytical template mapping; not a legal classification, employment grade, reporting edge or certification of current structure. Holders, acting occupancy, tenure and vacancy are excluded. The department's Under Treasurer label is not replaced with Secretary; this scoped deputy job is counted once.","source_pages":{"b6-qld-treasury-report":[29,30]}},"tas_dtf_deputy_economic_financial":{"key":"tas_dtf_deputy_economic_financial","title":"Deputy Secretary, Economic and Financial Policy","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, dark-blue deputy box for Economic and Financial Policy.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"tas_dtf_deputy_corporate_governance":{"key":"tas_dtf_deputy_corporate_governance","title":"Deputy Secretary, Corporate and Governance","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, dark-blue deputy box for Corporate and Governance.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"tas_dtf_deputy_budget_finance":{"key":"tas_dtf_deputy_budget_finance","title":"Deputy Secretary, Budget and Finance","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, dark-blue deputy box for Budget and Finance.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"tas_dtf_deputy_revenue_regulatory":{"key":"tas_dtf_deputy_revenue_regulatory","title":"Deputy Secretary, Revenue and Regulatory Services","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["deputy_agency_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, rightmost dark-blue deputy box for Revenue and Regulatory Services.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"tas_dtf_executive_marinus_transition":{"key":"tas_dtf_executive_marinus_transition","title":"Executive Director, Marinus Transition and Strategic Advisory","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["division_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, leftmost dark-blue Executive Director box.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"tas_dtf_director_budget_management":{"key":"tas_dtf_director_budget_management","title":"Director, Budget Management","body":"Department of Treasury and Finance","jurisdiction":"TAS","family_key":"administration","role_type_ids":["branch_head"],"cardinality_kind":"singleton","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, first white box in the Budget and Finance column.","limit":"Only published role existence and label are sampled. Organisational mapping is analytical, not a legal office identity, classification grade, holder, occupancy, capacity, authority or reporting-line finding. Chart dated 21 September 2026; not independently certified current after that date. Scope is joined to the job label from the same visually inspected box; personal and staffing annotations excluded.","source_pages":{"b6-south-tas-chart-pdf":[1]}}}''')
FROZEN_OBSERVATIONS = json.loads(r'''{"b6_qld_dpc_head_reconciliation":{"key":"b6_qld_dpc_head_reconciliation","position_id":"gpo-0232","source_ids":["b6-qld-dpc-report"],"locator":"Physical PDF p.9 / printed p.8 chart, Director-General; physical p.85 / printed p.41 heading","observed_title":"Director-General","outcome":"corroborated_label","notes":"The same department-scoped head label appears in the chart explicitly dated 30 June 2026 and in Our leaders. Parent record is preserved unchanged. Corroboration concerns existence/label, not holder, legal identity, current occupancy or complete current structure.","source_pages":{"b6-qld-dpc-report":[9,85]}},"b6_qld_treasury_head_reconciliation":{"key":"b6_qld_treasury_head_reconciliation","position_id":"gpo-0233","source_ids":["b6-qld-treasury-report"],"locator":"Physical PDF p.29 / printed p.27 chart, Under Treasurer; physical p.30 / printed p.28 heading","observed_title":"Under Treasurer","outcome":"corroborated_label","notes":"The same department-scoped head label appears in the two-page chart explicitly dated 30 June 2026 and in Our leaders. Parent record is preserved unchanged. Corroboration does not settle holder, legal identity, current occupancy or completeness.","source_pages":{"b6-qld-treasury-report":[29,30]}},"b6_sa_dpc_chief":{"key":"b6_sa_dpc_chief","position_id":"gpo-0242","source_ids":["b6-south-sa-dpc-head-html"],"locator":"Page title Our Chief Executive and departmental leadership description.","observed_title":"Chief Executive","outcome":"corroborated_label","notes":"Official HTML corroborates the inherited role label only. The new chart remains visually unverified; no holder or current-occupancy claim. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration.","source_pages":{}},"b6_sa_dpc_deputy":{"key":"b6_sa_dpc_deputy","position_id":"gpo-0243","source_ids":["b6-south-sa-dpc-landing","b6-south-sa-dpc-pdf"],"locator":"Linked organisational chart; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"The linked chart's extracted text suggests scoped deputy descriptions, but their relation to the inherited unscoped Deputy Chief Executive is unresolved. No new deputy record is created from unverified extraction. Download failure is not evidence of a vacancy or absent office.","source_pages":{}},"b6_sa_dpc_coo":{"key":"b6_sa_dpc_coo","position_id":"gpo-0244","source_ids":["b6-south-sa-dpc-landing","b6-south-sa-dpc-pdf"],"locator":"Linked organisational chart; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"The linked chart's extracted text includes a COO label, but no visual chart receipt was completed. The inherited dated description remains unchanged, with no fresh chart corroboration asserted. Download failure is not evidence of a vacancy or absent office.","source_pages":{}},"b6_sa_dpc_economic":{"key":"b6_sa_dpc_economic","position_id":"gpo-0245","source_ids":["b6-south-sa-dpc-landing","b6-south-sa-dpc-pdf"],"locator":"Linked organisational chart; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"The linked chart's extracted text includes similar policy-unit wording, but this does not verify a matching Executive Director role box. No renamed, successor or abolished position is inferred. Download failure is not evidence of a vacancy or absent office.","source_pages":{}},"b6_sa_dtf_under_treasurer":{"key":"b6_sa_dtf_under_treasurer","position_id":"gpo-0246","source_ids":["b6-south-sa-dtf-head-html"],"locator":"Page title Under Treasurer and opening role-labelled disclosure sentence.","observed_title":"Under Treasurer","outcome":"corroborated_label","notes":"Official HTML corroborates the inherited role label only; the disclosure page is not a current chart or office-holder record.","source_pages":{}},"b6_sa_dtf_combined_deputy_coo":{"key":"b6_sa_dtf_combined_deputy_coo","position_id":"gpo-0247","source_ids":["b6-south-sa-dtf-landing","b6-south-sa-dtf-pdf"],"locator":"Linked organisational structure; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"Extracted chart text shows separate deputy and COO wording, but chart layout and continuity with the inherited combined description are not visually verified. Neither component is added as a new position. No absence, abolition, legal split or vacancy is inferred.","source_pages":{}},"b6_sa_dtf_accounting":{"key":"b6_sa_dtf_accounting","position_id":"gpo-0248","source_ids":["b6-south-sa-dtf-landing","b6-south-sa-dtf-pdf"],"locator":"Linked organisational structure; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"Extracted chart text suggests Accounting & Financial Services and Director, but the box association has not been visually verified. The inherited record remains unchanged. No absence, abolition, legal split or vacancy is inferred.","source_pages":{}},"b6_sa_dtf_budget":{"key":"b6_sa_dtf_budget","position_id":"gpo-0249","source_ids":["b6-south-sa-dtf-landing","b6-south-sa-dtf-pdf"],"locator":"Linked organisational structure; PDF visual inspection unavailable.","observed_title":null,"outcome":"unresolved","notes":"Extracted chart text suggests Budget & Performance and Executive Director, but the box association has not been visually verified. The inherited record remains unchanged. No absence, abolition, legal split or vacancy is inferred.","source_pages":{}},"b6_tas_dtf_secretary":{"key":"b6_tas_dtf_secretary","position_id":"gpo-0254","source_ids":["b6-south-tas-chart-pdf"],"locator":"Page 1, top central dark-blue box.","observed_title":"Secretary","outcome":"corroborated_label","notes":"The dated chart visibly labels the Secretary box, corroborating the inherited label. No occupancy, tenure or legal continuity claim; parent record is preserved unchanged.","source_pages":{"b6-south-tas-chart-pdf":[1]}},"b6_nt_cmc_head":{"key":"b6_nt_cmc_head","position_id":"gpo-0258","source_ids":["b6-nt-cmc-about"],"locator":"Our management section: Chief Executive Officer role label.","observed_title":"Chief Executive Officer","outcome":"corroborated_label","notes":"Published management label corroborated on official HTML. No new chart verification, holder or October establishment certification; parent record preserved. This re-reads the same URL cited by the parent; it is a same-route label recheck, not independent-source corroboration.","source_pages":{}},"b6_nt_dtf_head":{"key":"b6_nt_dtf_head","position_id":"gpo-0259","source_ids":["b6-nt-dtf-nttc-label"],"locator":"Corporate governance: explicit Under Treasurer of the Department of Treasury and Finance wording.","observed_title":"Under Treasurer","outcome":"corroborated_label","notes":"Existing incidental official route re-read; not an independent source. Label only, not chart confirmation, legal power, office holder, reporting line or current occupancy. Parent record preserved.","source_pages":{}}}''')
FROZEN_RECEIPTS = json.loads(r'''{"b6-qld-dpc-report":{"source_id":"b6-qld-dpc-report","format":"pdf","page_count":103,"inspected_pages":[9,29,85,86,87,88],"document_date":"2026-06-30","date_basis":"Chart at physical PDF p.9 / printed p.8 explicitly states departmental structure as at 30 June 2026; this date denotes the chart snapshot, not publication or retrieval.","sha256":"c4a9a1829fe2c8e2717fcab59e17162d343822f70be5e7437a832d931bc5cf3e","visual_method":"poppler_png","visual_checked":true,"landing_source_id":"b6-qld-dpc-report-landing","notes":"Downloaded official linked PDF to temporary storage only; visually inspected complete rendered chart, executive-role list and selected leadership pages using pdftoppm and view_image. Other pages not visually inspected. Names/photos/biographies and PDF/image bytes are not copied into the vault. Printed versus physical page mismatch is documented."},"b6-qld-treasury-report":{"source_id":"b6-qld-treasury-report","format":"pdf","page_count":130,"inspected_pages":[28,29,30,31],"document_date":"2026-06-30","date_basis":"Leading Treasury at physical PDF p.28 / printed p.26 explicitly states As at 30 June 2026, applying to the two-page chart; this is snapshot date, not publication or retrieval.","sha256":"eaa3ca46e319ac883f4bf44b3a5e082bc6c10f99e6e708793ec0eff9b8c4ee9b","visual_method":"poppler_png","visual_checked":true,"landing_source_id":"b6-qld-treasury-report-landing","notes":"Downloaded official linked PDF to temporary storage only; visually inspected both chart pages and both selected leadership pages using pdftoppm and view_image. Chart and leadership title pairing confirmed visually. Other report pages not visually inspected; personal information and PDF/image bytes are not copied into the vault."},"b6-south-tas-chart-pdf":{"source_id":"b6-south-tas-chart-pdf","format":"pdf","page_count":1,"inspected_pages":[1],"document_date":"2026-09-21","date_basis":"Printed title: As at 21 September 2026; agrees with the official landing-link label. PDF metadata dates were not used.","sha256":"0bcae4c568f2f9ba02e878237f850fc6ce2f16a8fce40a416857e88725c14346","visual_method":"poppler_png","visual_checked":true,"landing_source_id":"b6-south-tas-chart-landing","notes":"Complete page rendered at 140 dpi with pdftoppm and inspected via view_image. Raw PDF and rendered image stay in temporary storage, not the vault; research JSON retains no names, contacts or staffing annotations."}}''')
FROZEN_MANIFEST = json.loads(r'''{"batch_id":"government-positions-batch-06","created_on":"2026-10-05","status":"local_research_unreviewed","holders_included":false,"canonical_import_authorized":false,"national_completeness_claim":false,"parent_files":[{"path":"power-map/13-government-positions/population-batch-05.2026-10-05/catalog.json","sha256":"51b39cb175d9eae50746206efd6880f0df15510ee35e7553751dd3fb77011504"},{"path":"power-map/13-government-positions/population-batch-05.2026-10-05/body-universe.json","sha256":"17198bce2d3090ee9caa192f0bf60a2a9ce18e8ae726a176103e1b4d160a7392"},{"path":"power-map/13-government-positions/population-batch-05.2026-10-05/jurisdiction-sample.json","sha256":"a5e6fb52457992c3d76d950d2b8fa89c28acf0a54c2e1106029e581b4cc58250"},{"path":"power-map/13-government-positions/population-batch-05.2026-10-05/verification.json","sha256":"4f50c0d7714a060d3f719204c6055d025ac5936516ede05f649b4aaa4a049699"},{"path":"power-map/13-government-positions/spine.v0.1.0/schema.json","sha256":"d1618f76913fef9657f8ab69f836ee666018d515e0b734ffe2d77cb534371ab1"},{"path":"power-map/13-government-positions/spine.v0.1.0/validate.py","sha256":"3b00b53c4e87a6896b0a2291e25a99cb84c1d0db303124f7a4e6bb59666fdec8"}],"selected_institution_keys":["qld_department_premier_cabinet","qld_treasury","tas_treasury_finance","sa_premier_cabinet","sa_treasury_finance","nt_cmc","nt_dtf"],"added_position_ids":["gpo-0260","gpo-0261","gpo-0262","gpo-0263","gpo-0264","gpo-0265","gpo-0266","gpo-0267","gpo-0268","gpo-0269","gpo-0270","gpo-0271","gpo-0272","gpo-0273","gpo-0274","gpo-0275","gpo-0276"],"added_source_ids":["b6-qld-dpc-structure","b6-qld-dpc-reports-index","b6-qld-dpc-prior-report-landing","b6-qld-dpc-report-landing","b6-qld-dpc-report","b6-qld-treasury-people","b6-qld-treasury-what-we-do","b6-qld-treasury-report-landing","b6-qld-treasury-report","b6-south-tas-chart-landing","b6-south-tas-chart-pdf","b6-south-sa-dpc-landing","b6-south-sa-dpc-pdf","b6-south-sa-dpc-head-html","b6-south-sa-dtf-landing","b6-south-sa-dtf-pdf","b6-south-sa-dtf-head-html","b6-nt-cmc-about","b6-nt-cmc-chart","b6-nt-dtf-about","b6-nt-dtf-chart-2022","b6-nt-dtf-annuals","b6-nt-dtf-report-2025","b6-nt-dtf-nttc-label","b6-nt-dtf-people-route"],"observed_parent_position_ids":["gpo-0232","gpo-0233","gpo-0242","gpo-0243","gpo-0244","gpo-0245","gpo-0246","gpo-0247","gpo-0248","gpo-0249","gpo-0254","gpo-0258","gpo-0259"],"pdf_source_ids":["b6-qld-dpc-report","b6-qld-treasury-report","b6-south-tas-chart-pdf"],"expected_counts":{"positions":276,"identifiable_positions":246,"position_pools":30,"role_templates":211,"institutional_contexts":128,"sources":205,"added_positions":17,"added_sources":25,"selected_institutions":7,"institutions_deepened":3,"institutions_deferred":4,"parent_observations":13,"corroborated_labels":7,"unresolved_observations":6,"pdf_inspections":3,"sources_by_access":{"html_read":171,"discovery_only":11,"unavailable":20,"pdf_read":3}},"schema_extension":{"base_version":"0.1.0","local_version":"0.1.1","change":"Source access_state permits pdf_read; all other schema fields remain unchanged apart from schema_version.","validation_bridge":"Validate the extended schema and PDF inspection receipts, then pass an in-memory compatibility projection (0.1.0; pdf_read mapped to html_read) to the unchanged legacy validator. The projection is never written or presented as source provenance.","canonical_ontology_changed":false},"historical_indexes":{"body_universe":"Unchanged Commonwealth batch-five copy: 197 rows, 47 linked, 150 unlinked.","jurisdiction_sample":"Unchanged batch-five selected-institution snapshot, not an updated batch-six link index. Research dispositions and the reconciliation register describe this batch."},"limits":"Bounded office-label research, not an exhaustive agency census, current establishment, legal identity reconciliation or human approval. Source dates are evidence snapshot dates, not valid-from dates."}''')

spec = importlib.util.spec_from_file_location("spine_batch6_legacy_core", CORE / "validate.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)


def read_json(path):
    return json.loads(path.read_text())


def load_bundle():
    return {
        "schema": read_json(HERE / "schema.json"),
        "catalog": read_json(HERE / "catalog.json"),
        "universe": read_json(HERE / "body-universe.json"),
        "sample": read_json(HERE / "jurisdiction-sample.json"),
        "manifest": read_json(HERE / "batch-manifest.json"),
        "research": {k: read_json(HERE / f"research-{k}.json") for k in RESEARCH_KEYS},
    }


def obj(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def array(items, minimum=0):
    return {"type": "array", "items": items, "minItems": minimum, "uniqueItems": True}


def strings(minimum=0):
    return array({"type": "string", "minLength": 1}, minimum)


def expected_catalog_schema():
    schema = read_json(CORE / "schema.json")
    schema["properties"]["schema_version"]["const"] = "0.1.1"
    schema["properties"]["sources"]["items"]["properties"]["access_state"]["enum"].append("pdf_read")
    return schema


def contract_schema(catalog_schema):
    text = {"type": "string", "minLength": 1}
    date = {"type": "string", "format": "date"}
    pages = array({"type": "integer", "minimum": 1}, 1)
    source_pages = {"type": "object", "additionalProperties": pages,
                    "propertyNames": {"type": "string", "minLength": 1}}
    seed = obj({
        "key": text, "title": text, "body": text,
        "jurisdiction": {"enum": ["QLD", "TAS"]},
        "family_key": {"const": "administration"}, "role_type_ids": strings(1),
        "cardinality_kind": {"const": "singleton"}, "source_ids": strings(1),
        "source_pages": source_pages, "locator": text, "limit": text,
    })
    disposition = obj({
        "institution_key": {"enum": list(SELECTED)}, "label": text,
        "jurisdiction": {"enum": ["QLD", "TAS", "SA", "NT"]},
        "status": {"enum": ["sampled", "deferred"]}, "source_ids": strings(1),
        "seed_keys": strings(), "gaps": strings(1),
        "selection_basis": {"const": SELECTION_BASIS},
    })
    observation = obj({
        "key": text, "position_id": text, "source_ids": strings(1),
        "source_pages": source_pages, "locator": text,
        "observed_title": {"anyOf": [text, {"type": "null"}]},
        "outcome": {"enum": ["corroborated_label", "label_variant", "not_located", "unresolved"]},
        "notes": text,
    })
    receipt = obj({
        "source_id": text, "format": {"const": "pdf"},
        "page_count": {"type": "integer", "minimum": 1}, "inspected_pages": pages,
        "document_date": {"anyOf": [date, {"type": "null"}]}, "date_basis": text,
        "sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
        "visual_method": {"const": "poppler_png"}, "visual_checked": {"const": True},
        "landing_source_id": text, "notes": text,
    })
    research = obj({
        "sources": array(catalog_schema["properties"]["sources"]["items"], 1),
        "position_seeds": array(seed), "institution_dispositions": array(disposition, 1),
        "observations": array(observation, 1), "document_inspections": array(receipt),
    })
    return obj({
        "schema": {"const": catalog_schema}, "catalog": catalog_schema,
        "universe": {"const": read_json(PARENT / "body-universe.json")},
        "sample": {"const": read_json(PARENT / "jurisdiction-sample.json")},
        "manifest": {"const": FROZEN_MANIFEST},
        "research": obj({k: research for k in RESEARCH_KEYS}),
    })


def legacy_projection(data):
    """Private compatibility copy only; never persist or report its source states."""
    projected = copy.deepcopy(data)
    projected["schema_version"] = "0.1.0"
    for source in projected["sources"]:
        if source["access_state"] == "pdf_read":
            source["access_state"] = "html_read"
    return projected


def validate_bundle(bundle):
    try:
        return _validate_bundle(bundle)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [f"input:{type(exc).__name__}:{exc}"]


def _validate_bundle(bundle):
    # Strict local schema validation happens before the compatibility projection.
    catalog_schema = expected_catalog_schema()
    schema = contract_schema(catalog_schema)
    Draft202012Validator.check_schema(schema)
    errors = [f"schema:{'/'.join(map(str, e.absolute_path))}:{e.validator}"
              for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(bundle)]
    if errors:
        return errors
    data = bundle["catalog"]
    parent = read_json(PARENT / "catalog.json")
    manifest = bundle["manifest"]
    for filename in ("body-universe.json", "jurisdiction-sample.json"):
        if (HERE / filename).read_bytes() != (PARENT / filename).read_bytes():
            errors.append(f"inheritance:historical-bytes-changed:{filename}")
    if data["bodies"] != parent["bodies"]:
        errors.append("inheritance:body-contexts-changed")
    for table in ("positions", "sources"):
        if data[table][:len(parent[table])] != parent[table]:
            errors.append(f"inheritance:non-additive:{table}")
    for key in set(data) | set(parent):
        if key not in {"schema_version", "positions", "sources", "coverage"} and data.get(key) != parent.get(key):
            errors.append(f"inheritance:metadata-or-taxonomy-changed:{key}")
    for entry in manifest["parent_files"]:
        if hashlib.sha256((REPO / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
            errors.append(f"parent:changed:{entry['path']}")
    for name in ("sources", "positions", "bodies", "role_types"):
        ids = [r["id"] for r in data[name]]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate:{name}")
    if errors:
        return errors
    positions = {r["id"]: r for r in data["positions"]}
    bodies = {r["id"]: r for r in data["bodies"]}
    sources = {r["id"]: r for r in data["sources"]}
    roles = {r["id"]: r for r in data["role_types"]}
    new_positions = data["positions"][len(parent["positions"]):]
    new_sources = data["sources"][len(parent["sources"]):]
    new_ids = [p["id"] for p in new_positions]
    new_source_ids = [s["id"] for s in new_sources]
    if new_ids != manifest["added_position_ids"] or new_source_ids != manifest["added_source_ids"]:
        errors.append("manifest:appended-row-order")
    selected_bodies = {v[2] for v in SELECTED.values()}
    inherited_selected = {p["id"] for p in parent["positions"] if p["body_id"] in selected_bodies}
    if len(new_positions) != 17 or len(data["positions"]) != 276 or len(data["bodies"]) != 128:
        errors.append("counts:position-or-body-total")
    if sum(p["record_kind"] == "identifiable_position" for p in data["positions"]) != 246:
        errors.append("counts:identifiable-total")
    if sum(p["record_kind"] == "position_pool" for p in data["positions"]) != 30:
        errors.append("counts:pool-total")
    for field, actual in (("added_position_ids", new_ids), ("added_source_ids", new_source_ids),
                          ("observed_parent_position_ids", sorted(inherited_selected)),
                          ("selected_institution_keys", sorted(SELECTED))):
        if set(manifest[field]) != set(actual):
            errors.append(f"manifest:incorrect-set:{field}")
    if data["created_on"] != manifest["created_on"]:
        errors.append("date:batch-snapshot-mismatch")
    seeds, research_sources, dispositions, observations, receipts = [], [], [], [], []
    source_owners = {}
    seed_institutions = {}
    for group, research in bundle["research"].items():
        seeds.extend(research["position_seeds"])
        research_sources.extend(research["sources"])
        dispositions.extend(research["institution_dispositions"])
        observations.extend(research["observations"])
        receipts.extend(research["document_inspections"])
        local_seeds = {s["key"]: s for s in research["position_seeds"]}
        local_sources = {s["id"] for s in research["sources"]}
        assigned_seeds, assigned_sources = [], set()
        for disposition in research["institution_dispositions"]:
            institution = disposition["institution_key"]
            jur, label, _ = SELECTED[institution]
            if (disposition["jurisdiction"], disposition["label"]) != (jur, label):
                errors.append(f"research:institution-identity:{institution}")
            if disposition["status"] != ("sampled" if disposition["seed_keys"] else "deferred"):
                errors.append(f"research:deepening-status:{institution}")
            assigned_seeds.extend(disposition["seed_keys"])
            assigned_sources.update(disposition["source_ids"])
            if not set(disposition["source_ids"]).issubset(local_sources):
                errors.append(f"research:foreign-source:{institution}")
            for sid in disposition["source_ids"]:
                source_owners.setdefault(sid, set()).add(institution)
            for key in disposition["seed_keys"]:
                seed_institutions[key] = institution
                seed = local_seeds.get(key)
                if seed is None or (seed["jurisdiction"], seed["body"]) != (jur, label):
                    errors.append(f"research:seed-institution:{key}")
                elif not set(seed["source_ids"]).issubset(disposition["source_ids"]):
                    errors.append(f"research:seed-source-institution:{key}")
        if Counter(assigned_seeds) != Counter(local_seeds.keys()):
            errors.append(f"research:seed-accounting:{group}")
        if assigned_sources != local_sources:
            errors.append(f"research:source-accounting:{group}")
        if any(not set(o["source_ids"]).issubset(local_sources) for o in research["observations"]):
            errors.append(f"research:foreign-observation-source:{group}")
        if any(r["source_id"] not in local_sources or r["landing_source_id"] not in local_sources
               for r in research["document_inspections"]):
            errors.append(f"research:foreign-receipt-source:{group}")
    for label, rows, field in (("seed", seeds, "key"), ("source", research_sources, "id"),
                               ("institution", dispositions, "institution_key"),
                               ("observation", observations, "key"),
                               ("receipt", receipts, "source_id")):
        values = [r[field] for r in rows]
        if len(values) != len(set(values)):
            errors.append(f"research:duplicate-{label}")
    if Counter(r["institution_key"] for r in dispositions) != Counter(SELECTED.keys()):
        errors.append("research:selected-institution-accounting")
    if {r["institution_key"]: r for r in dispositions} != FROZEN_DISPOSITIONS:
        errors.append("research:documented-disposition-facts-changed")
    if Counter(r["id"] for r in research_sources) != Counter(new_source_ids):
        errors.append("research:new-source-set")
    if any(sources.get(r["id"]) != r for r in research_sources):
        errors.append("research:catalog-source-mismatch")
    if {r["id"]: r for r in research_sources} != FROZEN_SOURCES:
        errors.append("research:documented-source-facts-changed")
    receipt_by_source = {r["source_id"]: r for r in receipts}
    pdf_ids = {s["id"] for s in sources.values() if s["access_state"] == "pdf_read"}
    if set(receipt_by_source) != pdf_ids or pdf_ids != set(FROZEN_RECEIPTS):
        errors.append("pdf:receipt-source-accounting")
    if set(manifest["pdf_source_ids"]) != pdf_ids:
        errors.append("manifest:pdf-source-set")
    expected_counts = {
        "positions": len(data["positions"]),
        "identifiable_positions": sum(p["record_kind"] == "identifiable_position" for p in data["positions"]),
        "position_pools": sum(p["record_kind"] == "position_pool" for p in data["positions"]),
        "role_templates": len(data["role_types"]), "institutional_contexts": len(data["bodies"]),
        "sources": len(sources), "added_positions": len(new_positions), "added_sources": len(new_sources),
        "selected_institutions": len(dispositions),
        "institutions_deepened": sum(d["status"] == "sampled" for d in dispositions),
        "institutions_deferred": sum(d["status"] == "deferred" for d in dispositions),
        "parent_observations": len(observations),
        "corroborated_labels": sum(o["outcome"] == "corroborated_label" for o in observations),
        "unresolved_observations": sum(o["outcome"] == "unresolved" for o in observations),
        "pdf_inspections": len(receipts),
        "sources_by_access": dict(Counter(s["access_state"] for s in sources.values())),
    }
    if manifest["expected_counts"] != expected_counts:
        errors.append("manifest:computed-counts-mismatch")
    for sid, receipt in receipt_by_source.items():
        frozen = FROZEN_RECEIPTS.get(sid)
        if frozen is None or any(receipt[k] != v for k, v in frozen.items()):
            errors.append(f"pdf:documentary-receipt-drift:{sid}")
        if any(p > receipt["page_count"] for p in receipt["inspected_pages"]):
            errors.append(f"pdf:page-out-of-bounds:{sid}")
        landing = sources.get(receipt["landing_source_id"])
        if not landing or landing["access_state"] != "html_read":
            errors.append(f"pdf:landing-unread:{sid}")
        if source_owners.get(sid) != source_owners.get(receipt["landing_source_id"]):
            errors.append(f"pdf:landing-institution:{sid}")
        if receipt["document_date"] and receipt["document_date"] > data["created_on"]:
            errors.append(f"pdf:future-document-date:{sid}")

    def check_pages(row, require_readable):
        context = row["key"]
        if any(sid not in sources for sid in row["source_ids"]):
            errors.append(f"evidence:unknown-source:{context}")
            return
        expected = {sid for sid in row["source_ids"] if sources[sid]["access_state"] == "pdf_read"}
        if set(row["source_pages"]) != expected:
            errors.append(f"pdf:evidence-page-map:{context}")
        for sid, pages in row["source_pages"].items():
            receipt = receipt_by_source.get(sid)
            if not receipt or not set(pages).issubset(receipt["inspected_pages"]):
                errors.append(f"pdf:evidence-page-not-inspected:{context}:{sid}")
        if require_readable and any(sources[sid]["access_state"] not in READABLE for sid in row["source_ids"]):
            errors.append(f"evidence:unread-source:{context}")

    for seed in seeds:
        check_pages(seed, True)
    if Counter(o["position_id"] for o in observations) != Counter(inherited_selected):
        errors.append("observations:parent-accounting")
    for observation in observations:
        check_pages(observation, observation["outcome"] in {"corroborated_label", "label_variant"})
        pid = observation["position_id"]
        old = next((p for p in parent["positions"] if p["id"] == pid), None)
        if old is None or pid not in inherited_selected:
            errors.append(f"observations:unknown-parent:{pid}")
            continue
        institution = next(k for k, v in SELECTED.items() if v[2] == old["body_id"])
        if any(institution not in source_owners.get(sid, set()) for sid in observation["source_ids"]):
            errors.append(f"observations:source-institution:{pid}")
        confirmed = observation["outcome"] in {"corroborated_label", "label_variant"}
        if confirmed != (observation["observed_title"] is not None):
            errors.append(f"observations:title-outcome:{pid}")
        if observation["outcome"] == "corroborated_label" and observation["observed_title"] != old["title"]:
            errors.append(f"observations:corroborated-label-mismatch:{pid}")
        if observation["outcome"] == "label_variant" and observation["observed_title"] == old["title"]:
            errors.append(f"observations:variant-not-variant:{pid}")
        frozen = FROZEN_OBSERVATIONS.get(observation["key"])
        if frozen is None or any(observation[k] != v for k, v in frozen.items()):
            errors.append(f"observations:documented-facts-changed:{pid}")
    # Fail before legacy projection if any PDF, source, reconciliation or inheritance check failed.
    if errors:
        return errors
    errors.extend(core.validate_catalog(legacy_projection(data), read_json(CORE / "schema.json")))
    if errors:
        return errors
    appended = {p["key"]: p for p in new_positions}
    if Counter(s["key"] for s in seeds) != Counter(appended.keys()) or set(appended) != set(FROZEN_SEEDS):
        errors.append("research:seed-position-accounting")
    for seed in seeds:
        key = seed["key"]
        position = appended.get(key)
        frozen = FROZEN_SEEDS.get(key)
        if frozen is None or any(seed[k] != v for k, v in frozen.items()):
            errors.append(f"research:documented-seed-facts-changed:{key}")
        if position is None:
            continue
        expected = {
            "id": FROZEN_POSITION_IDS.get(key),
            "title": seed["title"], "jurisdiction_id": seed["jurisdiction"],
            "government_level": "state", "role_type_ids": seed["role_type_ids"],
            "function_facets": ["administration"], "position_form": "organisational_job",
            "record_kind": "identifiable_position", "limitations": seed["limit"],
            "pool_boundary": None, "valid_from": None, "valid_to": None, "capacity": None,
            "observed_on": data["created_on"], "existence_basis": "public_source_description",
            "classification_status": "analyst_proposed", "identity_status": "provisional",
            "canonical_entity_id": None, "current_status": "not_assessed",
            "vacancy_status": "not_assessed", "review_status": "unreviewed",
            "evidence": [{"source_id": sid, "locator": seed["locator"],
                          "claim_scope": "existence_and_label_only"} for sid in seed["source_ids"]],
        }
        if any(position[k] != value for k, value in expected.items()):
            errors.append(f"research:position-projection-mismatch:{key}")
        institution = seed_institutions.get(key)
        if institution is None or position["body_id"] != SELECTED[institution][2]:
            errors.append(f"research:body-identity:{key}")
        if any(roles.get(r, {}).get("family_id") != "administration" for r in seed["role_type_ids"]):
            errors.append(f"research:non-administration-template:{key}")
        if not set(seed["source_ids"]).issubset(new_source_ids):
            errors.append(f"research:seed-source-not-new:{key}")
    title_counts = Counter((p["body_id"], " ".join(p["title"].casefold().split()))
                           for p in data["positions"])
    for position in new_positions:
        if title_counts[(position["body_id"], " ".join(position["title"].casefold().split()))] != 1:
            errors.append(f"identity:duplicate-body-title:{position['id']}")
    expected_coverage = copy.deepcopy(parent["coverage"])
    for cell in expected_coverage:
        if cell["jurisdiction_id"] not in {"QLD", "TAS"} or cell["domain"] != "public_administration":
            continue
        additions = [p for p in new_positions if p["jurisdiction_id"] == cell["jurisdiction_id"]]
        cell["record_ids"].extend(p["id"] for p in additions)
        cell["source_ids"] = list(dict.fromkeys(cell["source_ids"] + [
            e["source_id"] for p in additions for e in p["evidence"]]))
    if data["coverage"] != expected_coverage:
        errors.append("coverage:non-additive-or-unexpected-change")
    return errors


def summary(bundle):
    result = core.summary(bundle["catalog"])
    result.update({
        "new_positions": len(bundle["manifest"]["added_position_ids"]),
        "selected_institutions": len(SELECTED),
        "reconciliation_observations": sum(len(r["observations"]) for r in bundle["research"].values()),
        "pdf_receipts": sum(len(r["document_inspections"]) for r in bundle["research"].values()),
        "historical_universe_and_sample_unchanged": True,
        "approval": "unreviewed; internal validation is not human approval",
    })
    return result


def main():
    try:
        bundle = load_bundle()
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "errors": [f"input:{exc}"], "summary": None}))
        return 1
    errors = validate_bundle(bundle)
    print(json.dumps({"ok": not errors, "errors": errors,
                      "summary": summary(bundle) if not errors else None}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
