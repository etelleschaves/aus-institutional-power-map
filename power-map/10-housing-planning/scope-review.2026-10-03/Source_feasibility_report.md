# Waterloo South source feasibility report

**Date:** 3 October 2026  
**Result:** Conditional go for a scoped capture and model trial, subject to approval of the companion scope packet.  
**Work completed:** Public-source access checks, limited document inspection and a proposed inventory. No canonical records, evidence archive, ontology changes or application release.

## Why this case is feasible

The evidence needed to start the two research outputs is accessible: the exhibited and final planning proposals, finalisation report, amendment explanations, published submission bundle, legal amendment, council records and infrastructure agreement. The recommendation is to retain Waterloo South rather than switch to a fallback.

An especially useful source is the amendment schedule: its first page links a design-guide clarification to a landowner submission. This makes it possible to test explicit official attribution, not just chronological association. It is an attributed explanation to examine against the underlying records, not independent proof of broader influence. [Attachment G – Schedule of post-exhibition amendments](<https://shared-drupal-s3fs.s3.ap-southeast-2.amazonaws.com/master-test/fapub_pdf/Keelie+Drupal+Documents/Attachment+G+-+Schedule+of+post-exhibition+amendments.PDF>) — PDF page 1, printed page 2.

## Access checks and their limits

The historical index yielded **119 distinct document URLs**, retained with exact published spelling in [the source inventory](source-inventory.proposed.json). This is a URL count, not a verified count of distinct publications. Only the first title/group is retained when a URL appears more than once.

Of these, **41 selected candidate links passed direct HTTP HEAD checks**, all with PDF content types. **Seven portal PDFs also passed direct GET and PDF parsing checks**, with selected pages inspected. Other PDFs are header-verified only and are clearly labelled. Supplementary legal, council and agreement sources were separately checked; not every page or assertion has been reviewed.

The earlier apparent S3 failures were reproducible URL-transformation failures: the published address with literal plus signs returned 200, while a tested version with percent-encoded plus signs returned 404. Preserve the source href; do not rewrite it or label the underlying record unavailable.

No official source bytes were retained in the project. Inspection used memory and disposable temporary files. HTTP access, page counts and source hashes recorded for comparison are feasibility metadata, not archived evidence or verified canonical facts.

| Evidence need | Inspection result | Remaining work |
| --- | --- | --- |
| Final decision reasoning | Finalisation report: 42 pages, searchable opening pages | Review full reasoning and exact passages after capture |
| Exhibited and final proposals | Both retrieved and parsed; 85 pages each, different byte lengths | Compare versions rather than assume page-count equality means identical content |
| Amendment explanations | Eight-page schedule; first page visually checked | Trace each in-scope explanation to submission and final provision |
| Published participation | June 2022 bundle: 554 pages; July Keylan report: 29 pages | Segment items and reconcile their different coverage |
| Legal endpoint | Amendment No 83: seven pages, readable; clause 2 specifies commencement | Review operative powers, maps and authority chain |
| Infrastructure agreement | Executed agreement: 79 pages; draft: 78; side deed: eight; note: four | OCR and visual anchors for scanned pages; inspect obligations and triggers |
| Council and committee decisions | Council minutes readable; six-page CSPC minutes direct GET verified | Review relevant passages without attributing one meeting's speakers to another |

Source URLs and item-level access methods are recorded in the inventory. A PDF being accessible does not make every statement in it authoritative.

## Proposed historical and geographic boundary

Use **12 May 2020 to 28 February 2023**, inclusive. The start is the lodgement date reported by the Independent Advisory Group, not independently checked against an original lodgement receipt. The endpoint is the commencement specified in Amendment No 83. Publication of that amendment on 11 November 2022 is a different event. [Official alternate endpoint for Independent Advisory Group report](<https://apps.planningportal.nsw.gov.au/prweb/PRRestService/DocMgmt/v1/PublicDocuments/DATA-WORKATTACH-FILE%20PEC-DPE-EP-WORK%20PP-2021-3265!20210629T080037.767%20GMT>) — PDF page 8; [Sydney Local Environmental Plan 2012 Amendment No 83](<https://legislation.nsw.gov.au/view/pdf/asmade/epi-2022-679>) — cover and clause 2.

Keep the planning-proposal boundary, the LEP's Area 1 and Area 2, and agreement subject land distinct. The case is not all of Waterloo and does not include the separate 2026 concept proposal or subsequent delivery outcomes. Map and parcel reconciliation remains a model-trial requirement.

The executed agreement is dated 23 February 2023 on its parties page; this must not be conflated with its exhibition, publication, commencement of planning controls or fulfilment of obligations. [Executed planning agreement for Waterloo Estate South](<https://apps.planningportal.nsw.gov.au/prweb/PRRestService/DocMgmt/v1/PublicDocuments/DATA-WORKATTACH-FILE%20PEC-DPE-EP-WORK%20SVPA2023-4!20230228T004002.358%20GMT>) — PDF page 5; [Waterloo planning agreement executed register SVPA2023-4](<https://www.planningportal.nsw.gov.au/svpa/executed/209-cope-street-waterloo-2017-nsw-land-and-housing-corporation-planning-agreement>).

## Participation findings that require reconciliation

Keylan reports 165 unique submissions, with Table 2 listing 134 public, 17 organisation and 14 authority submissions. Its narrative instead gives 16 organisation submissions. It treats 2,342 form emails collectively as one unique submission; these numbers must not be added as if they described different people. The report includes late and informal feedback, while the published bundle is dated June. [Attachment D – Submissions report (Keylan) – Waterloo](<https://shared-drupal-s3fs.s3.ap-southeast-2.amazonaws.com/master-test/fapub_pdf/Keelie+Drupal+Documents/Attachment+D+-+Submissions+report+(Keylan)+-+Waterloo.PDF>) — pages 6, 8, 9 and 12.

The report also distinguishes agency referrals from responses. Its authority table includes an entry stating that the agency does not provide a submission or comment; the underlying record still needs inspection before classifying its response. Invitations, receipt, substantive participation, publication and unique people need separate units. Notification addresses cannot measure readership or representation. [Attachment D – Submissions report (Keylan) – Waterloo](<https://shared-drupal-s3fs.s3.ap-southeast-2.amazonaws.com/master-test/fapub_pdf/Keelie+Drupal+Documents/Attachment+D+-+Submissions+report+(Keylan)+-+Waterloo.PDF>) — pages 6, 8 and 25.

The bundle has not been segmented row by row. Automated matches to submission identifiers are parser diagnostics, not a validated item count. The audit must cover all pages, including wrappers and attachments, before publishing corpus totals.

The raw bundle contains personal contact information. Public availability does not justify reproducing that information in the graph or app. Restricted originals, minimal extracted fields and source-local resident document keys are necessary. No resident identity list is included in this packet.

## Open verification holds

| Hold | What is unresolved | How it limits the next work |
| --- | --- | --- |
| H1 Authority instruments | Original appointment and subdelegation instruments have not been located and reviewed | Keep reported authority attributable to its source; do not claim a fully verified delegation chain |
| H2 Exhibition interval | Some current pages conflict with contemporaneous sources | Retain each assertion; use 3 March to 29 April 2022 only as the research recommendation pending adjudication |
| H3 Participation population | Received, published, proforma and informal populations do not yet reconcile | No completeness, unique-person or representativeness percentage |
| H4 Scanned documents | Agreement and Gateway letter lack adequate text extraction | OCR is a derivative; verify cited pages visually |
| H5 Geographic extent | Proposal, LEP subareas and agreement land are not yet reconciled | No interchangeable place identity or polygon |
| H6 Rights and privacy | Per-source archival treatment is not yet recorded | Complete that check before retaining each original; no raw submission-bundle app export |

For H2, the 11 April 2022 council resolution and 4 April report support 3 March to 29 April. The historical portal's structured field says 30 April, while its narrative says 29 April; the council project chronology gives a different interval. No standalone original exhibition notice was found in this bounded search. These discrepancies remain visible, not silently corrected. [Council resolution 11 April 2022 on Waterloo proposal and DCP](<https://meetings.cityofsydney.nsw.gov.au/ieDecisionDetails.aspx?AIId=12774>); [Council committee report 4 April 2022](<https://meetings.cityofsydney.nsw.gov.au/documents/s60935/Public%20Exhibition%20-%20Draft%20Waterloo%20Estate%20South%20Development%20Control%20Plan%20and%20Submission%20-%20Waterloo.pdf>) — PDF page 6, paragraph 8; [Waterloo South historical planning register PP-2021-3265](<https://www.planningportal.nsw.gov.au/ppr/finalisation/waterloo-estate-south>); [City of Sydney project chronology](<https://www.cityofsydney.nsw.gov.au/nsw-government-projects/planning-proposal-waterloo-estate-south>).

The prior proposed fallback cases have not been re-audited: this audit establishes enough access to retain Waterloo. None of these holds authorises substitution of sources or a different case without recording a scope change.

## Recommended next authorization

Review [the scope decision packet](Waterloo_scope_decisions.md). Approval should authorize only the listed capture population, source-specific rights/privacy checks, reconciliation and an 8–12-example non-canonical model trial.

Full production extraction, ontology changes, identity exceptions, canonical application, application release and deployment remain later decisions. This feasibility result is not the project's final substantive research finding.
