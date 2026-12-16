# Institutional research contract Draft

4 October 2026

## Purpose and decision

This proposed contract defines the research records needed to study institutional power without forcing uncertain evidence into the canonical graph. It addresses the gaps exposed by the Waterloo South trial: formal authority, participation, provision changes, infrastructure obligations, geographic boundaries and conflicting dates. Waterloo is the demonstration case, not the limit of the model. The same distinctions may apply to regulators, councils, charities, public agencies, representative bodies and other institutions in the wider power map.

The recommendation is to adopt a separate, local research layer after reviewing decisions RC1–RC6 below. This packet includes a draft machine-readable schema, transformed examples and offline validation. It does **not** adopt new ontology predicates, approve identities, verify the examples, or provide a canonical import route.

The user authorized this next drafting and investigation step. D1–D8 remain the approval for the original bounded case. RC1–RC6 are new proposed design choices and are not recorded as approved. The [previous model-fit report](power-map/10-housing-planning/capture-model-trial.2026-10-03/Capture_and_model_fit_report.md) remains unchanged.

## What this contributes to the power map

The original [institutional power map](<Australian_institutional_power_map to provide.md>) treats stakeholder rule as a hypothesis to test. This contract helps distinguish an institution's formal powers, documented participation and stated position from evidence that its action changed an outcome. It does not compute ideological alignment, coordination, corruption or an influence score.

A planning report may establish that an authority attributed a change to consultation. It does not automatically establish who caused that change, whether the legal provision was enacted as described, or whether the eventual development delivered the anticipated benefit. Each link needs its own evidence and review.

## Separation from the canonical system

The research layer stores proposals and explicit gaps alongside existing evidence. It is not a second source of verified truth. Its identifiers are local research keys, not canonical entity, event, relationship or claim IDs. Source inventory references identify documents; they cannot stand in for people or institutions.

The draft schema sits inside this review directory, not the frozen ontology or application runtime. The prototype accepts draft, non-importable records only. Its validation demonstrates that an example preserves the trial's evidence and boundaries; passing does not confer substantive verification. There is no database connection, ingestion adapter, migration, export-to-graph command or MCP endpoint in this packet.

Promotion would require a later, separately reviewed mapping to canonical semantics, approved identities, precise evidence, temporal reconciliation, runtime QA and an exact application manifest. Where the current model cannot represent a concept, that mapping must stop rather than borrow a misleading predicate. The existing [identity workflow](power-map/00-governance/Identity_and_review_workflow.md) and [evidence policy](power-map/00-governance/Assertion_and_evidence_policy.md) remain controlling.

## Common evidence and identity rules

Every research record must identify its case, record kind, source context, precise source locator, attribution basis, evidence state, unresolved holds and interpretation limits. A retained-source anchor carries the original snapshot hash. A held source carries a reference and reason, not invented archived bytes, an invented page citation or an extracted observation. Original URLs, identical-byte aliases and distinct document versions remain traceable.

Attribution is explicit: direct source content, an institutional report about someone else's action, a register statement, or a blocked observation are different evidence situations. Draft attribution labels are not the canonical `observed`, `declared`, `derived` or `hypothesis` enum. A later mapping must justify that choice independently.

Identity candidates retain the source's label, proposed type, role and supporting locator. Organisation, statutory office, officeholder, committee, planning role and geographic area remain different candidates. A name match, shared department or repeated acronym is not a merge decision. Public officeholders are included only where necessary to document an act or authority; consequential person-level conclusions still require human review. This contract creates no exemption from external-identifier or reviewed-endpoint rules.

Record when an action reportedly occurred, when an instrument was executed or took effect, when a source was published, when it was retrieved and when the research observation was recorded as different facts. Unknown dates remain null with an explanation. A report published later does not establish what an actor knew earlier. A date attached to one action must not silently date a second action.

## Record families and acceptance rules

The design has six conceptual areas. The executable draft divides them into narrower record kinds so incompatible meanings cannot share a convenient but misleading field. This table is the review standard; the schema and tests implement the bounded example, not a production research engine.

| Area | Information to preserve | Acceptance boundary |
| --- | --- | --- |
| Source context and identity | Source and author context, local actor candidate, role, locator, attribution and separate date meanings | No inferred canonical identity, role inheritance or original-instrument verification from a retrospective report |
| Authority and conditional decisions | Who grants what function to whom, instrument/version, validity, conditions and territorial scope | A request for delegation is not a grant; appointment is not every delegated power; conditional referral is not unconditional support |
| Participation and counts | Source-local item, publication/receipt state, request, attachments/joint/supplement/proforma relations and explicit counting unit | Documents, receipts, forms, organisations and people are different units; unpublished or unencoded is not absent or opposed |
| Provisions and responses | Source-defined provision/version, requested change, response and responding role, reported disposition, old/new locators and explanation | A reported amendment is not an independently verified version difference; sequence or agreement is not causation |
| Obligations places and time | Operative clause, obligor, beneficiary, trigger, extent and valid period, conflicting date assertions | Agreement existence is not performance; similarly named extents are not equivalent; conflicting dates have no automatic winner |
| Evidence derivatives and review | Original hash, derivative method/version, page/region, correction, actual visual reviewer and disposition | OCR cannot replace the original or claim visual verification; technical validity does not close substantive holds |

### Authority and conditional decisions

Keep the request, recommendation, resolution, grant, delegation and exercise of power distinguishable. A reported appointment date belongs to the appointment; an undated delegation remains undated. The actor exercising a power may differ from the institution holding it. Reconstruct a delegation chain only when each link has evidence of its instrument, scope and operative period.

For Waterloo, the report-backed PPA and LPMA descriptions remain attributed observations. H1 stays open until the original operative instruments are found and reviewed; any alternative evidentiary basis would require a separately approved exception, not this contract approval. Existing `RESPONSIBLE_FOR` may eventually describe a supported responsibility, but it does not encode an unseen delegation instrument.

### Participation and denominator discipline

A resident contribution receives a source-local document key, not a person profile. Before coding a bundle, account for its pages and distinguish submissions, covers, attachments, joint items, supplements and duplicates. A published item's identifier must be checked for reuse. Proforma membership needs a documented grouping rule and item links; matching text does not establish distinct authors or coordination.

Reported receipt totals, published-item totals and encoded-item totals remain separate. Each count assertion retains its source wording, unit, time/population boundary and known inclusion relationships. Unknown overlap prevents a combined total or percentage. Do not turn 2,342 form submissions into 2,342 people or add them to a reported unique total without a supported disjointness rule.

The draft prohibits resident names, contacts, private addresses, signatures and inferred sensitive traits in the research records. It cannot guarantee that arbitrary free text is free of personal data; manual privacy review remains necessary before any display or export. No participant's position is imputed to a community or constituency merely because they claim to represent it.

### Provisions and request response comparisons

The four Waterloo issue families are analytical filters, not automatically canonical reform components. A component candidate must identify a stable part of a source-defined reform. Each request retains its own meaning and disposition, even when several requests fall within the same issue family or document.

Separate the requester from the responding authority and the author reporting their exchange. Record whether a response reports support, a partial change, no change proposed, deferral or an unresolved outcome, with conditions intact. These are local research dispositions, not new canonical event statuses. A response table can support an attributed account; verifying the adopted provision requires its own exact locator. Never treat the result of one request as the disposition of an entire submission.

### Obligations geographic extent and conflicting dates

An obligation record needs the executed instrument and clause, identified obligor and beneficiary, required act or benefit, trigger, deadline or sequencing condition, relevant land and dependencies. Nulls are appropriate when the register only summarizes benefits. Do not fabricate duties for every party named on an agreement. Evidence of execution, obligation, payment, land transfer and completion must remain distinct.

A geographic extent needs its defining document or map and version/date. Proposal boundary, legal subarea, agreement subject land and local government area are separate even when their labels overlap. No geometry or equivalence assertion is created by this prototype. A later spatial comparison needs explicit source and coordinate/extent rules.

Keep each conflicting date with its source and event meaning. A later resolution needs a reasoned evidence decision that preserves the alternatives. Majority vote, recency and apparent chronological convenience are not resolution rules. The historical Waterloo exhibition conflict remains open.

### Derivatives and source rights

Original bytes remain immutable. OCR, rendered pages, corrected transcripts and redactions are distinct derivatives with their own provenance. A future OCR anchor must identify the original hash, page, region if needed, extraction tool/version, correction and actual visual check. A confidence score alone is not verification. The synthetic OCR helper test does not validate the held Waterloo scans.

Archival permission, lawful acquisition method, privacy treatment, technical retrieval and evidentiary adequacy are separate checks. Manual supply of a document can solve an acquisition-method obstacle without clearing republication or sensitive-content reuse. Current-pair HTML similarity cannot establish that a historical unretained response differed only in formatting. A rebaseline must be explicit and append a new receipt; it must not rewrite the sealed 3 October record.

## Proposed review decisions

| Decision | Recommended choice | Consequence of approval |
| --- | --- | --- |
| RC1 Research layer | Adopt the separate draft-record approach and evidence envelope | Authorizes use of the reviewed local contract, not canonical imports or a parallel verified graph |
| RC2 Identity and authority | Use typed local candidates and instrument-specific authority chains | No name merges, resident profiles or reuse of the appointments endpoint exception |
| RC3 Participation | Retain source-local items, explicit units and independent population reconciliations | No unique-person denominator, representation score or complete-population claim without evidence |
| RC4 Provisions and responses | Keep provision versions, individual requests and reported dispositions separate | No causal influence score or invented claim/submission linkage |
| RC5 Obligations place and dates | Require operative clauses, distinct extents and source-specific time assertions | No obligation-to-delivery conversion, geographic merge or silent date resolution |
| RC6 Evidence and release gate | Preserve rights/privacy holds, derivative lineage and staged review | Complete the missing trial examples after permissible acquisition; no full extraction, ontology change, application release or MCP deployment yet |

All six decisions are pending. Their approval would settle the research design, not verify existing rows or clear source rights. The next bounded implementation after approval should complete the rights-resolved model examples and present the remaining evidence gaps before any full extraction.

## Review procedure

For each example, the reviewer should read the cited source or the explicit hold, check the actor and source context, verify every date's role, then compare the encoded payload with the interpretation limit. A blocked row should contain no invented observation. Check that neither a successful schema test nor a source-rights finding has been mistaken for substantive verification.

The assistant may perform P's review when asked, but the receipt must identify that as agent-assisted review. Independent human approval must be recorded only when actually supplied. Changes to this packet after review require a successor version or an explicit delta, not edits to a sealed approved basis.

The executable example remains the same twelve trial slots: ten source-backed but partial and two blocked. It is a representation test, not twelve newly researched events. Any new source finding belongs in a separate investigation or successor capture receipt before it changes these examples.
