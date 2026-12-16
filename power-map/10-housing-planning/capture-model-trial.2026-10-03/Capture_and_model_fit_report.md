# Waterloo South: capture and model-fit review

3 October 2026

## Outcome

D1–D8 are recorded as approved. The controlled capture and noncanonical trial have reached the model-fit review gate, with material evidence gaps. **This is a partial result, not permission for production extraction or canonical import.**

Five of the 46 selected source references were retained as four distinct restricted snapshots. The trial contains twelve examples: ten source-backed partial observations and two blocked examples. None is import-ready. No database, ontology, app, MCP or deployment was changed.

The existing model can represent decisions, publication, commencement and institutional submissions, subject to identity and evidence review. It does not yet adequately represent the relationships between requests, responses and changed provisions; delegation instruments; resident participation; operative infrastructure obligations; or versioned geographic extents. Those need a reviewed research contract before further extraction.

## Approval and scope

The [approval receipt](power-map/10-housing-planning/capture-model-trial.2026-10-03/approval-receipt.json) records the user's exact message, “D1-D8 approved”, against the frozen scope packet. Its six files remain unchanged, including the earlier README and proposed scope. Their historical pending-approval labels are preserved intentionally; the separate receipt supplies the subsequent approval.

The case remains PP-2021-3265, Waterloo South, 12 May 2020–28 February 2023, with selected antecedent and retrospective context. Later development outcomes and the separate 2026 proposal remain excluded. The four issue families are analytical classifications, not approved canonical components. Approval did not remove H1–H6 or authorize new identity exceptions, full extraction, publication or deployment.

## Capture reconciliation

| Disposition | References | Meaning |
| --- | ---: | --- |
| Restricted originals retained | 5 | W01, W12, W115, X06, X13 |
| Rights review pending | 34 | No archival basis confirmed for this run; includes W14's additional size hold |
| Access-method review pending | 5 | City sources X02–X05 and X11 |
| Content-drift hold | 2 | X12 and X14 changed between in-memory preflight and capture |
| Total | 46 | All 42 primary and four context selections accounted for |

W12 and W115 are byte-identical Gateway reports. Both URL aliases are preserved against one snapshot; they are not two independent sources. The other snapshots are the finalisation report W01, agreement register X06 and August 2022 departmental update X13. Context selection and archival status are separate concepts.

Original bytes are outside app assets in the dedicated `.restricted-evidence` area. Directories are `0700`; files and manifests are `0600`. Hashes, sizes, paths and modes were checked. This is local filesystem restriction, not encryption or a claim about the machine's wider backup/sync policy. HTML snapshots are unaltered single responses, with no linked scripts, images or other assets fetched or executed. They are not sanitized browser views.

W01/W12/W115 explicitly permit attributed downloading on PDF page 2. Those notices were read, not merely accepted from regex flags. Their website republication and modification restrictions remain relevant. Native departmental HTML was assessed against the [department policy](https://www.planning.nsw.gov.au/copyright-and-disclaimer) and [Portal copyright policy](https://www.planningportal.nsw.gov.au/copyright-and-disclaimer). The Portal's [terms](https://www.planningportal.nsw.gov.au/support/terms-and-conditions) and copyright page name different Creative Commons versions; the discrepancy remains recorded, not resolved by assumption. No third-party or public republication clearance is implied.

The [City terms](https://www.cityofsydney.nsw.gov.au/terms-conditions) restrict automated acquisition. No City endpoint was downloaded in this run and no alternate endpoint was used to bypass that restriction. Consultant reports, submissions, the legislation and agreement attachments remain rights-held pending source-specific review. A hold means clearance has not been established, not that copying is necessarily prohibited. W08 has a document-specific restriction signal. W14 exceeded the 80 MiB inspection bound; this is not an access-unavailable finding.

See the complete [policies](power-map/10-housing-planning/capture-model-trial.2026-10-03/archive-policies.json) and [capture receipt](power-map/10-housing-planning/capture-model-trial.2026-10-03/capture-receipt.json). No personal contact details, signatures or resident profiles were copied into the trial packet.

## Twelve-example trial

All page references below are one-based PDF pages. Observations describe what retained sources report; they do not silently promote reported events into independently verified facts. Exact hashes and locators are in the [trial records](power-map/10-housing-planning/capture-model-trial.2026-10-03/model-trial.json).

| Row | Source-backed observation or hold | Model result |
| --- | --- | --- |
| T01 Conditional referral | W01 p11 reports Council's infrastructure condition. | Decision event can fit; retain condition and obtain original resolution. |
| T02 Authority | W12 p7 and W01 p11 distinguish PPA appointment, delegation and LPMA. | Report attribution only; original instruments and role identities remain unresolved. |
| T03 Commencement | W01 p40 recommends delayed effect; X06 reports agreement execution separately. | Recommendation, execution, publication and legal effect must stay distinct. X01 legal clause remains held. |
| T04 Provision change | W01 pp7,34 describes post-exhibition clarifications. | Reported change is not a verified old/new clause comparison; use a separate comparison record. |
| T05 No change proposed | W01 p25 records no proposed change for Council's floor-space request. | Preserve request-specific disposition; do not call the whole submission rejected. |
| T06 Resident item | W65 not segmented or retained. | Blocked. Source-local document identity is needed; no invented resident entity. |
| T07 Counts | W01 p12 and X13 use differently described submission totals. | Keep source-specific units and inclusion rules; no combined or unique-person total. |
| T08 Supported request | W01 p26 attributes a solar-access change to a supported request. | Request/response/change links needed; official attribution is not independent causal proof. |
| T09 Infrastructure | X06 describes benefits and reports execution. | Register summary cannot establish operative clauses, triggers or completed delivery. |
| T10 Exhibition dates | W01 p12 and X13 agree; previously identified conflicting comparators remain held. | H2 unresolved. Agreement of two sources does not justify overwriting alternatives. |
| T11 Scanned anchor | W119 not retained or OCR-reviewed. | Blocked. OCR lineage and visual verification remain untested on the actual scan. |
| T12 Geography | W12 p7 and W01 p5 distinguish land categories and LGA context. | No equivalence of proposal area, LEP subareas, agreement land or LGA; no geometry created. |

The count issue warrants care: W01 reports 135 individual, 16 non-government organisation, 14 authority and 2,342 form submissions. X13 describes 165 unique submissions with 2,342 forms included. These statements do not establish distinct people or disjoint categories. W08's earlier feasibility observations still require reconciliation after rights review; W65 has no validated item inventory.

## Model findings and checks

The [technical findings](power-map/10-housing-planning/capture-model-trial.2026-10-03/Model_semantics_findings.md) explain the schema/runtime distinction. In particular, claim JSON allows a null submission event while current corpus QA requires one for position claims. A council decision must not be disguised as a submission to pass QA. Canonical participants and claimants cannot be replaced by anonymous document keys. `AMENDS` does not accept document/provision endpoints; no generic delegation, obligation or spatial predicate exists.

Validation completed:

- 24 offline capture-safety tests passed, including approval completeness, redirect refusal, private-path protections, duplicate aliases and drift holds.
- 27 trial guardrail tests passed, including rejection of fabricated resident observations, counts, resolved conflicts, canonical IDs and completion claims: 51 unit tests in total.
- 13 compatibility expectations passed using synthetic fixtures only; three of these verify frozen schema/vocabulary hashes. This is not thirteen verified Waterloo assertions or database QA.
- Packet checks reconciled all 46 dispositions, original hashes and modes, twelve trial rows, approved scope hashes and explicit non-importability.
- Six W01 pages were rendered and visually checked: 11, 12, 25, 26, 34 and 40. Other cited PDF passages were text-reviewed only.
- The local OCR helper passed a synthetic two-line image test. No actual Waterloo scanned document was OCR-validated. No source uploads or new OCR installation were required.

See [validation results](power-map/10-housing-planning/capture-model-trial.2026-10-03/validation-results.json) and [compatibility results](power-map/10-housing-planning/capture-model-trial.2026-10-03/model-compatibility-results.json). Review was assistant/agent-assisted; no independent human P signoff is claimed. The writing workflow kept observations, interpretations and approvals separate; the PDF workflow added page-level visual checks without claiming the scanned-source test was complete.

## Recommended next gate

Review this partial model-fit result before expanding extraction. The recommended next deliverable is a **proposed noncanonical research contract**, covering:

1. Source contexts, institutional identity candidates and original authority instruments.
2. Source-local participation items, proforma membership and count reconciliation without resident profiles.
3. Source-defined provisions and separate request–response–disposition/version comparisons.
4. Clause-level obligations with triggers and fulfilment evidence kept distinct.
5. Versioned place extents and source-specific conflicting dates.
6. OCR/derivative lineage and explicit evidence-review states.

In parallel, resolve document rights and City acquisition method, inspect X12/X14 drift, and acquire the original legal/authority and agreement material. Manual supply of City documents may resolve the acquisition-method issue but does not itself clear downstream reuse. Do not contact rights holders or publish sources without separate authority.

H1 authority, H2 dates, H3 population, H4 scans, H5 geography and H6 rights/privacy remain open. Full production extraction, ontology changes and canonical application remain outside this approval. MCP remains paused.
