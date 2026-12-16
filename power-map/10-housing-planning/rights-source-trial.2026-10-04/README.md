# Waterloo authority evidence and document permission checkpoint

4 October 2026

The next bounded step produced a precise lead for the missing delegation instrument, but did not clear the two held documents for archival retention. The authority example now points to a named attachment in an already-retained report. The provision comparison and legal-commencement verification remain incomplete. There are no new source snapshots, database changes, releases or MCP deployment.

## Authority evidence advanced

The Gateway determination report lists an inner Attachment H titled **Planning Proposal Authority Delegation** on PDF page 56, printed page 53. The primary assistant visually checked the complete rendered page; a second assistant checked the retained text. The [new T02 supplement](model-supplement.json) binds this finding to the original hash and exact row.

This is a useful acquisition lead, not verification of the delegation. The report ends at its attachment index and does not contain that listed instrument. No entry in the approved inventory explicitly names an appointment or delegation. That title check does not establish that every unretained document lacks one. The attachment's URL, date, identifier and operative scope remain unknown.

There is a naming trap: the inner Attachment H named in the report is not the outer Attachment H label under which the Gateway report itself appears in the finalisation package. The Gateway letter to the PPA is also a different document. The LEP amendment concerns legal provisions and timing; it cannot by itself settle the appointment or delegation chain. H1 stays open.

## Rights checks reached concrete blockers

The [rights review](rights-review.json) records the actual checks, not a blanket finding that copying is prohibited.

For W75, all five pages of the February 2022 explanatory summary were read in memory and inspected in a contact sheet. Its bytes match the earlier preflight. Its old copyright URL redirects to a page that now returns 404. The current [portal copyright page](https://www.planningportal.nsw.gov.au/copyright-and-disclaimer) describes a general CC BY 4.0 licence with exclusions. However, a successful read of [section 6 of the portal terms](https://www.planningportal.nsw.gov.au/support/terms-and-conditions) found a CC BY 3.0 Australia provision that excludes material hosted on a different site. W75 is served from an S3 hostname. Whether that storage object is covered as part of the portal needs authoritative clarification; it is not assumed here. No substantive provision assertions or retained PDF were added.

For X01, the current legislation copyright page returned HTTP 403. The official 1996 authorisation PDF was also blocked with HTTP 403 in a direct, bounded request. The full 2001 variation was not obtained. Search excerpts and council references cannot supply the missing conditions. We stopped without bypassing those restrictions or treating another department's licence as permission for legislation.

The current source state remains seven retained references representing six originals, 34 rights holds and five City acquisition-method holds. Earlier packets are unchanged, including the unresolved 29/30 April date conflict. The research design is already approved; these are evidence and permission gaps, not another design-approval checklist.

## Exact material needed to continue

1. **For the delegation example:** locate the original document named Planning Proposal Authority Delegation in the Gateway report's inner attachment list. Direct evidence of the appointment is also needed; it may be contained in the same or another instrument. Supply its official URL or a legitimately obtained copy with its provenance. Do not substitute the report or Gateway letter merely because their attachment letters or titles look similar.
2. **For the exhibited provisions summary:** obtain an applicable official licence or written rights-holder confirmation covering the exact W75 document and restricted local retention. The document is [Explanation of provisions for Waterloo Estate South](https://shared-drupal-s3fs.s3.ap-southeast-2.amazonaws.com/master-test/fapub_pdf/Keelie+Drupal+Documents/Exhibited+documents+-+Waterloo+South/Exhibited+documents+-+49/Explanation+of+provisions+-+Waterloo+Estate+(South).PDF). Ownership identification alone does not settle the hosting exclusion.
3. **For the enacted amendment:** supply the complete official legislation copyright policy and its linked operative terms, or explicit permission applicable to [Sydney LEP 2012 Amendment No 83](https://legislation.nsw.gov.au/view/pdf/asmade/epi-2022-679). A copy of the amendment alone does not clear this recorded rights gap.

No request has been sent to a public agency or rights holder. External contact would need the user's direction. New document discovery must preserve the bounded case and receive its own source review before retention or substantive use. Once the permission basis is resolved, the next implementation is a qualified explanation-to-enacted-provision comparison, not a claim that the plain-language summary is the verbatim draft legislation.

## Verification and limitations

The [validator](tools/validate_checkpoint.py) checks the four earlier locks, the unchanged originals, the new source anchor, unresolved authority fields and no-retention boundaries. The saved result is in [validation-results.json](validation-results.json). Automated checks cannot grant permission or verify an unseen instrument. This is assistant-assisted research, not independent human signoff or legal advice.

Three new test methods pass, including 14 negative mutation cases. The 14 prior activation tests and 61 contract tests also pass. The [review receipt](review-results.json) records two corrections from a delegated assistant review: appointment and delegation need not be separate documents, and all authority and identity holds must survive validation.

The writing review kept the document lead, permission findings and proposed next actions separate. Temporary PDF inspection images are not new archived evidence; the retained original remains the authority for the cited row. No source bodies or research records have been published to an app.
