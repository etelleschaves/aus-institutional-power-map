# P usability review of the Decision Case Workbench

5 October 2026

The workbench preserves the important distinctions in both cases, but needs four usability improvements before I recommend it for an unassisted coworker trial. The main problems are losing the reading position during evidence inspection, evidence links that require the reader to know internal IDs, and comparison cards that omit the request author. The print button also understates the length of its output.

Reviewer codename: P. Actual reviewer: assistant acting in P's role, with a separate assistant code review. This is not a human signature, independent blind coding, verification of the original historical sources, or permission to deploy the MCP.

Disposition: **changes requested for usability acceptance**. Existing supervised local exploration can continue. No data-integrity or critical semantic-safety problem was identified within the inspected scope, but fresh hands-on acceptance remains pending.

## What was reviewed

The review covers the unchanged [local workbench](../../apps/decision-case-workbench/index.html), its interface code, both pinned case payloads, the saved desktop landing screenshots, and the saved NDIS 375-pixel inspector screenshot. It also examines the prior browser test and its retained results. The reviewed application hash and other input hashes are recorded in [the machine-readable review](review-results.json).

The browser control tool rejected navigation to the local file under its URL policy. No alternative browser was used to bypass that restriction. Consequently, the journeys below are code and evidence walkthroughs, not newly executed mouse, touch or keyboard sessions. Saved screenshots and the earlier browser report are labelled as prior evidence. There are no measured novice completion times, user error rates, screen-reader results or new print-layout results.

The fresh offline checks passed: 13 presentation-helper tests, nine builder tests, 31 case-format tests and 15 research-packet tests, for **68 tests** in total. The deterministic build check also passed without writing the application. Test success establishes the tested implementation contracts, not ease of use or independent agreement with the research.

## Task walkthrough

“Supported by inspection” below means the required content and route are present in the reviewed files and, where noted, prior screenshots or tests. It does not mean a new participant successfully completed the task.

| Task | Evidence and conclusion | Assessment |
| --- | --- | --- |
| Identify the selected case, dates and limits | Both saved desktop landings show the case title, decision window, research date and a warning that this is not a finding of influence. The NDIS title specifies non-psychology therapy. | Supported by inspection |
| Find the relevant evidence for a question | YFYS Q4 offers 17 record links across requests, rules, comparisons and reported actions. Labels such as Y2 or Y6 do not explain the subject or evidence type before opening. | Changes requested under P-UX02 |
| Trace ASFA's request to its basis | The pinned Y2 row identifies ASFA and gives PDF page 5 / printed page 2, section 6 and recommendation 2. The renderer exposes the statement, limits, source locator, source access limits and original research row. The request author is absent from the comparison card itself. | Traceability supported; P-UX03 applies |
| Distinguish a reported action from its publication date | Y6 retains an unknown action date, a 27 September 2021 deadline and the retrospective report's 24 June 2022 publication date. Its fields distinguish trustees, products and notices and explicitly deny verified universal member receipt. The fresh helper test protects these distinctions. | Supported by inspection, not a new check of ASIC's source |
| Tell what the NDIS outcome establishes | The comparison separates AHPA's request, review recommendation, missing individual response and announced decision. The announcement record explicitly does not establish final Board approval, original instrument text or provider compliance. | Supported by inspection |
| Find the missing evidence and distinguish institutional roles | The NDIS case separately represents Agency, Board and CEO. Final approval, the original July instrument and observed implementation remain gaps. The saved mobile inspector labels October material as version metadata and says original July content is unverified. | Supported by inspection |
| Return to the original question after inspecting a source | Nested inspection replaces the original opener with a button inside the inspector. That button is detached when the inspector is rebuilt. Clear therefore falls back to the case selector; Back only restores inspector history. The earlier browser test explicitly accepts this fallback. | Changes requested under P-UX01; fresh device retest pending |
| Understand what the print action will produce | The button says Print case brief. The guide and retained print QA describe a complete case plus appendix, previously 18 YFYS pages and 14 NDIS pages. No print was generated in this review. | P-UX04 expectation-setting improvement |

## Findings and acceptance criteria

P2 means a medium-priority obstacle to the intended reading task. P3 means a lower-priority clarity improvement. These are usability priorities, not findings that canonical data is wrong.

### P-UX01 Preserve the reading position

**P2.** Open a question's record, follow a source in its inspector, optionally use Back, then choose Clear. The click handler overwrites `lastTrigger` for every inspection. Rebuilding the inspector detaches an internal trigger, so Clear focuses the case selector instead of the original question. At widths of 900 pixels or less, inspection also scrolls to an inspector placed after all case sections. The combination requires the reader to find their place again.

Basis: [nested click handling](../../apps/decision-case-workbench/browser.js:290), [Clear handling](../../apps/decision-case-workbench/browser.js:301), [narrow-screen scrolling](../../apps/decision-case-workbench/browser.js:138), and [the existing fallback expectation](../../apps/decision-case-workbench/tests/browser.cjs:225). This is a weakness in the current accepted navigation contract, not a claim that the existing test failed.

Recommendation: retain the initiating control outside the inspector independently of inspector history. Provide a clearly labelled return-to-reading action, or make Clear restore that original control and location. Keep a safe case-selector fallback when the originating control truly no longer exists.

Acceptance: on both cases, opening a record from a question, following a source or actor, using Back and returning to reading restores the original question control and visible reading context. Test direct and nested journeys with keyboard and pointer at desktop, 375-pixel and 320-pixel widths. Case switching must still discard obsolete history and openers.

### P-UX02 Explain evidence links before opening them

**P2.** Question cards use record IDs as their entire link label. YFYS Q4 includes 17 links such as Y2, Y2-rule, Y2-comparison, Y6 and Y7. The complete record index adds the kind, but not the subject. A new reader has to open records to discover which evidence answers their question.

Basis: [shared evidence buttons](../../apps/decision-case-workbench/browser.js:34), [question rendering](../../apps/decision-case-workbench/browser.js:140), and [the record index](../../apps/decision-case-workbench/browser.js:212).

Recommendation: show a concise human-readable subject and evidence kind, keeping the exact ID secondary. For example, a proposed label for Y2 is “ASFA two-year trial request — stated request — Y2.” Any short label must remain a presentation aid; the original statement and qualifications remain unchanged and accessible.

Acceptance: from Q4 and the record index, a reader can distinguish a request, enacted rule, analyst comparison and regulator-reported action without opening each one. Labels wrap at narrow widths, their accessible names are descriptive, and the linked record IDs and source payloads remain unchanged.

### P-UX03 Name the author on each request comparison

**P2.** The YFYS comparison cards show request text but do not render the request's actor links. Comparison 2 displays “Two-year test trial without failure consequences” without identifying ASFA. All five YFYS request statements omit their author, although each request row has a case-local actor association. The reader cannot identify whose position is being compared from the card alone.

Basis: [comparison rendering](../../apps/decision-case-workbench/browser.js:176) and [the pinned Y2 request](../case-format.2026-10-05/cases/yfys-2021.case.json:676).

Recommendation: display linked request authors from the existing case-local actor associations beside the stated request. Do not infer a new identity, merge institutions, attach an actor to an unattributed analyst comparison, or imply that the whole reform reflects that actor's position.

Acceptance: each of the five YFYS request comparisons and the NDIS comparison names the recorded request author or authors without opening the inspector. Missing individual responses and the warning that causal influence is not established remain visible. Actor links open the correct case-local record.

### P-UX04 Describe the print output accurately

**P3.** Print case brief suggests a short handout, while the action prints the complete selected case and evidence appendix. The retained QA produced 18 and 14 pages respectively; those are historical test results, not a guaranteed current page count.

Basis: [the print button](../../apps/decision-case-workbench/template.html:16), [the guide](../../apps/decision-case-workbench/README.md), and [retained print QA](../../apps/decision-case-workbench/verification/review-results.json).

Recommendation: label the existing action “Print full case and evidence appendix” and explain beside it that printing ignores the timeline filter and inspector selection. A separate short-summary export would be a new feature, not necessary to close this finding.

Acceptance: the output scope is clear before activation. Full evidence, qualifications and source details remain in print; no content is removed merely to shorten it. Recheck the longer button label at narrow widths.

## What should remain unchanged

The interface already separates requests, recommendations, rules, announcements, reported actions and analyst comparisons. Date roles and partial precision are explicit. Missing official responses are not converted into rejection or proof of influence. The source inspector retains inspection limits, and the actor inspector distinguishes case-local labels from canonical references.

The proposed changes should preserve those strengths. They do not resolve any underlying research gap. Final NDIS approval, the original July document, observed implementation, historical individual official responses, source visual checks and independent coding remain separate work.

No application, fixture, sealed packet, canonical or staging data was changed by this review. Only this review directory was added. No database connection, source acquisition, enquiry, new source archive, identity merge or deployment was performed. MCP deployment and Phase 4 exit remain unapproved.

## Recommended next sequence

1. Implement the four presentation and navigation changes in a bounded workbench-only patch, retaining the pinned case payloads.
2. Add tests for the original-opener return journey, descriptive record labels and request-author attribution. Change the existing fallback expectation so it tests fallback only when the original external opener is genuinely unavailable.
3. Rerun the 68 offline tests, deterministic build check, browser acceptance and affected mobile and print checks. Fresh interactive checks must use an authorised available surface; do not treat this review's saved images as a rerun.
4. Have a coworker attempt the eight tasks above without being shown the answer column first. Record their answers, difficulty and navigation errors. This is a usability trial, not independent blind research coding; design that research exercise separately.

The current review requests these changes; it does not claim that they have been implemented or accepted.
