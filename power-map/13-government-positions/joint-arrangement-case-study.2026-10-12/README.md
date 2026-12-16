# Case studies and recommendations for four joint arrangement roles

12 October 2026

**P recommends accepting the four descriptions at the research level, while retaining all four catalogue-admission holds.** The evidence is sufficient to describe who chairs or participates under the selected sources. It is not sufficient to turn those descriptions into additional offices, verified appointments or a current membership graph.

P is the assistant acting as reviewer. These are recommendations for the user's decision, not an independent human review or an approval already applied. The [structured decisions](recommendations.json) record the proposed acceptance boundaries. The existing catalogue, prototype and prior research remain unchanged.

## What the decision would accomplish

The approved architecture separates a joint arrangement from participating governments, home offices, roles within the arrangement and rules for entering those roles. A home office is the underlying position, such as Prime Minister; a role capacity describes what that office does in another setting, such as chairing a council. An assignment would establish that a particular qualifying appointment or participation actually occurred.

This distinction allows useful descriptive findings without inventing positions. It also avoids making the whole research project wait for current holders, which are outside the office-first scope.

| Case | Recommended acceptance | What remains held |
| --- | --- | --- |
| JI1 National Cabinet chair | Chairing associated with the Prime Minister office class | Separate office admission, accepted home-office identity, assignments and role dates |
| JI2 State and territory first ministers | One plural participation-class description | Expansion into offices or a roster, individual identity links and meeting participation |
| JI3 Basin Council chair | A dated chair rule dependent on the membership appointment rule | Independent post inference, specific Commonwealth office link and actual chair assignment |
| JI4 Basin Council ministers | A dated written-appointment rule and ministerial class | Portfolio-based automatic membership, actual appointments and fixed occupied-post counts |

“Accept” here means accepting the specified descriptive claim in a separately recorded review outcome. It does not mean setting the frozen prototype's `case_admitted` field to true. A later application needs a separate review-status record or version that can express descriptive acceptance and continuing admission holds independently.

## Evidence and dates

The original [joint review](../joint-inquiry-review.2026-10-12/README.md) supplies the four selected fragments. The [prototype](../joint-arrangement-prototype.2026-10-12/README.md) tests how they connect; it is not independent evidence of government practice. All six prototype questions were rerun for this study.

Fresh official-source observations are recorded separately in [the evidence register](source-observations.json). They do not replace the frozen observations. In particular, a website access date is not an effective date, and an arrangement's establishment is not the verified start of every associated role.

There is one material update: the [Federal Register's latest-version page](https://www.legislation.gov.au/C2007A00137/latest/details) identifies Water Act compilation 38, dated **5 September 2026**, registered **16 September 2026**. The prototype still uses compilation 34, dated **1 July 2025**. A narrow comparison of the newer volume confirms the selected membership and chair clauses and associated controls. It does not establish that the whole Agreement is unchanged, settle all commencement or modification questions, or verify any appointment. The historical recommendations below retain their original edition; newer corroboration has its own record.

## JI1 National Cabinet chair

### Evidence and the question to decide

Paragraph 1 of the [National Cabinet Terms of Reference](https://federation.gov.au/national-cabinet/terms-of-reference) states: “National Cabinet comprises the Prime Minister (Chair), the State Premiers and the Territory Chief Ministers.” The [official overview](https://federation.gov.au/national-cabinet) independently identifies Prime Minister chairing and reports the forum's establishment on 13 March 2020. Neither inspected HTML page displays an edition or effective date.

The question is whether this supports another office in the spine, or a chair role associated with an existing office class. P favours the latter. The source describes more than eligibility: it expressly associates chairing with the Prime Minister. However, a source can establish that association without establishing a separately occupied position or a resolved catalogue identity.

### Choices and their consequences

**Choice A is to create a separate chair office.** This would make the role easy to display in an office list, but it would introduce a new unit before the evidence establishes that unit. A future count could then treat Prime Minister and National Cabinet chair as two independently occupied positions. That is an avoidable modelling risk, not a finding that a distinct legal office could never exist.

**Choice B is to accept a chair description associated with the Prime Minister office class in the separate research layer.** This is P's recommendation. The chair role remains discoverable under National Cabinet, while its reference to a specific home-office record stays unresolved. It preserves the useful institutional connection without disguising a title match as an identity decision.

**Choice C is to withhold even descriptive acceptance until a named incumbent is researched.** This would conflate an institutional rule with an assignment. It adds work from the deferred holder layer without answering the present modelling question. It is unnecessary for the claim proposed here.

### What the prototype demonstrates

Question Q1 returns the office-class description and an empty accepted reference. This is the right result for descriptive acceptance: the role is represented, but the system cannot claim that it has resolved a particular catalogue identity. The existing [catalogue](../population-batch-23.2026-10-12/catalog.json) already contains `gpo-0002`, Prime Minister. That is a promising reconciliation candidate, not an approved link and not a reason to create a duplicate.

### Evidence needed for stronger claims

A home-office link needs a bounded comparison of the candidate record, its underlying source and the intended identity scope. A claim about when this role began needs dated adoption or equivalent historical evidence; the forum's establishment date should not simply populate role validity. A claim about who exercised chair functions at a meeting needs evidence specific to that occasion.

There is also a succession boundary. Paragraph 10 of the Terms concerns representation by a formally acting minister, with the required approvals. It does not expressly resolve the transfer of every chair function. P would not encode automatic acting-chair succession from that paragraph alone.

### P recommendation

**Accept JI1 as an observed chair description associated with the Prime Minister office class, with high confidence in that narrow reading.** Keep the source-observation date separate from unknown rule-effect dates. Retain the catalogue-admission hold, unresolved office reference, empty assignments and null numerical capacity. Next, review `gpo-0002` as an office-reference candidate without investigating holders.

## JI2 State and territory first ministers

### Evidence and the question to decide

The same Terms paragraph supports a plural first-minister class. Other paragraphs distinguish annual ALGA invitation, expert invitation, formally acting representation, accompanying First Secretaries and secretariat support; these are not interchangeable relationships. Paragraph 3 preserves the participating governments' authority and implementation responsibilities. See [Terms paragraphs 3, 5 and 8–11](https://federation.gov.au/national-cabinet/terms-of-reference).

The question is how to preserve the class without transforming it into a set of additional offices or treating every attendee as a member. This is principally a granularity decision: the source fragment and a later office-by-office mapping are different research products.

### Choices and their consequences

**Choice A is to expand the fragment into eight new member-office records.** It would offer a convenient jurisdictional display, but would mix the analyst's decomposition with what the selected fragment actually enumerates. It would also risk duplicating the existing Premier and Chief Minister descriptions. P does not recommend it.

**Choice B is to accept one participation-class description and review home-office references separately.** This preserves the original observation and allows later navigation to verified office records. It is P's recommendation. A display could eventually show the source class and its individually reviewed mappings without pretending that each mapping was an independently observed new office.

**Choice C is to treat attendance and support categories as standing membership.** This should be rejected. The model should require the relationship type to be stated rather than infer it from presence at a meeting, organisational proximity or support activity. The office-first spine becomes less reliable if attendance silently becomes office creation.

Withholding the whole descriptive claim until a current named roster is available is also unnecessary. That would answer a different question from the one JI2 poses.

### What the prototype demonstrates

Question Q2 returns one selected class fragment. Its government scope is an analyst mapping, not a source-enumerated membership graph. Separating the Prime Minister text into JI1 is an extraction choice; it is not a finding that the chair is excluded from membership.

The practical next step is small. Existing office descriptions provide the following candidates for later review:

| Home-office description | Existing candidate |
| --- | --- |
| Premier of New South Wales | `gpo-0091` |
| Premier of Victoria | `gpo-0025` |
| Premier of Queensland | `gpo-0027` |
| Premier of Western Australia | `gpo-0092` |
| Premier of South Australia | `gpo-0093` |
| Premier of Tasmania | `gpo-0094` |
| Chief Minister of the Australian Capital Territory | `gpo-0038` |
| Chief Minister of the Northern Territory | `gpo-0095` |

These are local candidates from batch twenty-three, all with provisional identity and currentness unassessed. Listing them here neither approves the links nor re-verifies their original external sources. Together with JI1, they define a bounded nine-office reconciliation exercise.

### Evidence needed for stronger claims

Each mapping needs an office-specific identity check and explicit temporal scope. A meeting-specific participation claim needs an appropriate meeting record; an acting substitution additionally needs evidence of the qualifying acting status and approvals. A staffing inventory needs sources identifying actual posts. None of those questions is settled by counting the class description or its government-scope labels.

### P recommendation

**Accept JI2 as one source-observed participation class, with high confidence in the classification.** Preserve its original granularity and the distinction between standing participation, representation, invitation, accompaniment and support. Keep office links, actual participation records, numerical capacity and catalogue admission held. Do not count the selected class as eight new jobs or as the forum's whole roster.

## JI3 Murray–Darling Basin Ministerial Council chair

### Evidence and the question to decide

In the [1 July 2025 compilation, Schedule 1 clause 13(7)](https://www.legislation.gov.au/C2007A00137/2025-07-01/2025-07-01/text/original/epub/OEBPS/document_2/document_2.html), chairing attaches to the Commonwealth minister appointed under clause 8. The [5 September 2026 compilation, volume 2, printed page 45](https://www.legislation.gov.au/C2007A00137/2026-09-05/2026-09-05/text/original/pdf/2) retains that wording.

The analytical question is whether to model the chair independently or make the description depend on the membership rule. This is the strongest example of why the prototype needs rule dependencies. Matching a familiar ministerial title would skip the qualifying step.

### Choices and their consequences

**Choice A is to infer a free-standing chair position, or a generic rotating chair.** Neither is justified by this selected evidence. Such a record could become detached from the condition that supports it and could later be counted in addition to the relevant membership. P rejects those inferences, while leaving any independently evidenced alternative arrangement open to future review.

**Choice B is to accept a chair rule whose dependency points to JI4.** This is P's recommendation. The prototype can explain the dependency before it knows any particular appointee. This gives the research system something useful to query without converting a rule into an appointment.

**Choice C is to link the chair directly to a water-portfolio office or to the Authority chair.** That would substitute title or organisational proximity for qualifying evidence. It should not be done. The Council context and Authority context must remain separately identifiable in any later navigation or graph.

### What the prototype demonstrates

Question Q4 follows `ja-rule-3` to `ja-rule-4`. It does not create an actual office link or infer another occupied post. That is the desired behaviour. Two role descriptions can be useful for different questions without being additive units in an office count.

There is an important confidence distinction here. Confidence in the textual dependency can be high while confidence in any specific assignment remains unassessed. A single confidence score for the whole case would conceal that distinction.

### Evidence needed for stronger claims

An assignment finding needs the qualifying Commonwealth appointment evidence and its applicable dates, not just evidence that a portfolio exists. It would then need a separately reviewed mapping to the underlying office or, if the project later opens that layer, the appointee. A claim about an acting chair would require interpretation and evidence specific to that claim; the general dependency is not a substitute for that work.

For a present-day legal assertion, choose the as-of date and review the relevant edition, commencement, modifications and transitional material to the degree that the proposed claim requires. The new compilation comparison strengthens the textual observation, but does not silently update the frozen prototype or supply the missing assignment.

### P recommendation

**Accept JI3 as a historical, appointment-dependent chair-rule description.** Preserve its dependency on JI4, its overlap warning and its original edition. Retain the newer corroboration as separate evidence. Keep the specific office link, actual chair assignment, numerical capacity and catalogue admission unresolved. Do not require holder research simply to accept the rule itself.

## JI4 Ministers appointed by contracting governments

### Evidence and the question to decide

The [2025 compilation, Schedule 1 clause 8(1)](https://www.legislation.gov.au/C2007A00137/2025-07-01/2025-07-01/text/original/epub/OEBPS/document_2/document_2.html) requires written governmental appointment. Subclauses 8(2)–(3) address acting replacement and cessation or substitution; 8(4) says acts are not invalid merely because of an appointment defect or irregularity. Clauses 13(2)–(6) qualify quorum and voting by issue. These controls prevent a simple portfolio list from doing the work of appointment and decision-participation evidence.

The newer compilation preserves those selected controls. Its opening parties are Commonwealth, NSW, Victoria, Queensland, South Australia and ACT; that source scope is not an observed roster. See [2026 volume 2, printed pages 30, 42–43 and 45](https://www.legislation.gov.au/C2007A00137/2026-09-05/2026-09-05/text/original/pdf/2).

### Choices and their consequences

**Choice A is to populate membership automatically from water portfolios.** This is convenient but unreliable as an admission rule: it bypasses the specific qualifying event. Even a plausible match remains a research lead until the evidence supports the required relationship. P rejects automatic population.

**Choice B is to accept the ministerial class and selection rule, while leaving actual assignments empty.** This is P's recommendation. It captures the institutional mechanism and preserves a clear test for future evidence. It also fits the user's office-first scope; a rule can be represented without retaining names.

**Choice C is to treat missing public appointment evidence as proof of non-membership or invalidity.** This should be rejected. The study has not established either proposition. “Not verified” is a statement about the record's evidential state, not an adverse legal finding. A public-source research system must be able to express that difference.

**Choice D is to turn the government scope into fixed seats and universal decision-power edges.** This would answer questions about establishment, occupancy and issue-specific participation with the wrong unit. The research layer should preserve those as separate questions rather than compute them from a count of government labels.

### What the prototype demonstrates

Question Q3 reports the prerequisite and zero qualifying assignment-evidence items in the fixture. That zero does not mean zero real members. The absence of assignments is deliberate: the prototype represents rules, not an exhaustive appointment register. The selected JI4 class also must not be mistaken for a complete account of substitutes, observers or related institutions.

The supporting distinctions remain important for future expansion. The newer volume treats observer attendance, the Officials Committee and Authority administrative support separately in clauses 16(2), 17 and 29(1)(d). See [volume 2, printed pages 47 and 55](https://www.legislation.gov.au/C2007A00137/2026-09-05/2026-09-05/text/original/pdf/2). P would require distinct relationship types before adding any of them; they are not extra Council membership records in this review.

### Evidence needed for stronger claims

A later appointment finding needs a public appointment instrument or other authoritative evidence that actually establishes the qualifying written appointment, its government and relevant dates. Acting and replacement claims need their own evidence. A proposed end date needs evidence of a qualifying cessation or substitution event; disappearance from a webpage is insufficient.

If the necessary public evidence cannot be obtained, retain an unresolved assignment rather than manufacture one or infer that none exists. No outreach is proposed. If an instrument requires named-person information, any retention or population of that layer remains a separate scope decision.

### P recommendation

**Accept JI4 as a historical written-appointment rule and ministerial class, with high confidence in the selected textual reading.** Keep actual appointments unverified, include the acting/cessation/irregularity cautions, and preserve issue-specific participation as future research. Retain catalogue admission and the office/assignment links as holds. Review JI4 before any attempt to instantiate JI3 because the chair rule depends on it.

## The Basin Directory discrepancy

The [Australian Government Directory entry](https://www.directory.gov.au/portfolios/climate-change-energy-environment-and-water/murray-darling-basin-authority/murray-darling-basin-ministerial-council), last updated 26 June 2024, gives a 29 September 1993 creation date and cites clause 8 for establishment. In both inspected compilations, establishment is clause 7 and membership clause 8. Its short composition summary also omits the Commonwealth.

For the selected clause claims, P recommends relying on the dated legislative text and retaining the Directory as a separately qualified observation. The mismatch does **not** require rejecting the clear rule descriptions. Nor does selecting the appropriate source resolve the history of the organisation, prove why the Directory differs or establish an unbroken identity from 1993. Those are separate continuity questions. The Directory's hierarchy and identifiers should not be imported as identity or ownership evidence without their own review.

## Overall recommendation and next sequence

Approve the four narrow descriptive recommendations together, with JI3 explicitly dependent on JI4. Do not use a blanket “release all holds” instruction: that would erase distinctions the architecture was built to preserve.

If approved, the next application should record the four accepted claim scopes in a new, versioned review record, attach the fresh observations and keep the original research and prototype frozen. It should not add catalogue positions, change currentness, populate assignments or modify coverage. Descriptive acceptance is meaningful progress even when these stronger claims remain open.

Then prioritise **the nine existing first-minister office candidates** for a bounded reference review. It is the most direct next office-first improvement and can make National Cabinet navigable without adding people. Keep each approved reference limited to its intended source-description scope; it would not certify permanent identity or current occupancy.

For the Basin cases, first decide whether a later application should remain historical or adopt a separately reviewed newer-edition rule record. Appointment research should follow only when an actual-assignment question is needed. It is not a prerequisite for the present descriptive acceptance. Leave broad powers, continuity, secretariat posts, military justice and other arrangements in their respective research queues.

## Verification and unchanged boundaries

The prototype's full release gate and all **82 tests** pass. The six review questions return the expected bounded results. The [verification receipt](verification.json) records checks of the study, source locators, candidate IDs, local links and preservation hashes. These checks demonstrate consistency and preservation, not legal certification.

The preservation baseline covers **516 prior package files, 36 receipts, 480 immutable receipt references and five canonical files**. Only the government-positions navigation note changes outside this study package. The catalogue remains at **675 descriptions, 279 contexts and 686 sources**; its 480 coverage cells remain unchanged. All eleven holds remain in force, including JI1–JI4. No new office, holder, assignment, accepted identity link, government-membership or authority edge, database write, schema migration, outreach or MCP deployment is applied.

**Decision requested:** approve, amend or deny the descriptive treatment of each of JI1–JI4 above. Approval would concern these claims, not the stronger assertions listed as held.
