# Independent encoding test

**Test version:** 0.1  
**Status:** Ready; component-position packet prepared; second researcher not yet assigned

## Purpose

Test whether two researchers using the Phase 0 rules encode the same documents with materially equivalent graph semantics.

This is not a memory or factual-knowledge test. Researchers may use only the designated sources and the Phase 0 glossary, schemas and assertion policy.

## Source packet

1. [Treasury review of Your Future, Your Super measures](https://treasury.gov.au/consultation/c2022-313936), focusing on the background and description of the four measures.
2. [2021 bill explanatory memorandum](https://www.legislation.gov.au/bills/C2021B00008EM_1.pdf), focusing on pages 20–33.
3. [APRA 2021 performance-test results](https://www.apra.gov.au/your-future-your-super-performance-test-accessible-version).
4. [Treasury 2026 consultation](https://consult.treasury.gov.au/c2026-763205).

## Instructions

Each researcher works independently and creates:

- the minimum entities needed to represent the sources;
- dated events for enactment, implementation results and the 2026 consultation;
- relationships for establishment, administration, policy responsibility and proposed change;
- evidence records with precise anchors;
- a list of claims deliberately not encoded and the reason for exclusion.

Do not inspect `phase0-sample-records.v0.1.0.json` until both submissions are complete.

## 2026 component-position supplement

The operational corpus adds a narrower, claim-level calibration exercise using four 2026 primary submissions. The blind handoff is in `04-validation/double-coding-2026/` and contains its own coder instructions, four hash-verified source references, a blank 16-cell response template and a separate adjudication form.

Do not give this file, canonical source packages, generated notes, explorer data or the corpus QA report to the independent coder. The supplement tests component presence, stance, declared reasons, evidence locators and correct handling of silence. Packet integrity passed on 17 September 2026; human coding and adjudication remain pending.

## Expected semantic decisions

These are disclosed only during adjudication:

- The annual performance test is a persistent `scheme`, separate from both reform processes.
- The 2021 performance-test change is a `reform` that `ESTABLISHES` the scheme.
- APRA `ADMINISTERS` the scheme; administration is not ownership.
- Royal Assent, commencement and first test results are different events.
- The 2026 process `PROPOSES_CHANGE_TO` the scheme. It does not `AMEND` it unless authoritative evidence records adoption.
- Treasury running a consultation does not by itself mean Treasury `SUPPORTS_REFORM` in every proposed detail.
- Publishing test outcomes is an observed implementation event, not an ideological position.
- The 2026 consultation close is not an implementation event.

## Comparison matrix

Compare:

| Dimension | Researcher A | Researcher B | Material disagreement? | Resolution |
| --- | --- | --- | --- | --- |
| Canonical entities |  |  |  |  |
| Entity types |  |  |  |  |
| Event boundaries |  |  |  |  |
| Predicates |  |  |  |  |
| Assertion types |  |  |  |  |
| Valid dates |  |  |  |  |
| Evidence anchors |  |  |  |  |
| Deliberate exclusions |  |  |  |  |

## Pass rule

The test passes when:

- there is no unresolved disagreement over top-level entity type, event boundary or predicate meaning;
- differences in date precision are explicitly represented rather than silently normalized;
- both researchers avoid encoding adoption, opposition, causation or influence beyond the sources;
- all verified relationships have supporting evidence;
- any disagreement produces a glossary, policy or schema clarification.

The goal is semantic consistency, not identical IDs or prose.
