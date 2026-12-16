# Corpus QA and independent-coding checkpoint

**Checkpoint date:** 17 September 2026  
**Scope:** 2026 superannuation performance-test component-position corpus  
**Automated QA:** Passed  
**Independent human coding:** Packet ready; no completed response filed  
**Governance decision:** Coworker approval attested by project owner; ontology frozen with an explicit validation exception  
**MCP deployment:** Paused

## Outcome

The canonical 2026 position corpus passes all 15 automated structural, provenance and correction-lineage checks. The audit covers 51 verified claims from 14 actors across four reform components, supported by 57 claim-evidence links.

The automated result does not certify the substantive interpretation of stance, component assignment or reasons. A blind four-document, 16-cell independent-coding packet is prepared and integrity-checked. The project owner subsequently reported that the coworker approved all reviewed work without requesting corrections and authorized the ontology freeze, but no completed blind response or cell-level adjudication was filed.

## Automated audit result

| Measure | Result |
| --- | ---: |
| Actors | 14 |
| Reform components | 4 |
| Claims | 51 |
| Claim-evidence links | 57 |
| Automated checks | 15 |
| Failed checks | 0 |
| Explicit missing actor/component cells | 5 |

The checks cover verified review state, declared-position semantics, component/reform consistency, claim evidence, anchor/source consistency, anchor precision, submission-event linkage, claimant participation, event/reform linkage, event-backed submission relationships, temporal consistency, semantic duplicates, authoritative-identifier collisions, non-empty declared reasons and successor lineage for any superseded claim.

The audit explicitly recognizes the approved joint-submission model: a document-specific `joint_policy_submission` arrangement participates as `joint_submitter` and does not require a redundant persistent-institution `SUBMITS_TO` edge.

## Distribution and human review queues

- Stances: 17 `supports`, 24 `conditional`, 10 `opposes`.
- Component counts: 13 emerging/alternative benchmark claims, 13 risk-adjusted-return claims, 13 routine-review claims and 12 externally directed coverage claims.
- Evidence depth: 46 claims use one anchor, four use two and one uses three.
- Five blank actor/component cells are retained as “no claim encoded from the reviewed source,” not opposition or neutrality.
- The audit produces an 11-claim stance/component calibration sample, a five-claim multi-anchor queue and a reason-to-anchor review row for every claim.

## Blind independent-coding packet

The packet at `04-validation/double-coding-2026/` contains:

- four hash-verified primary-source PDFs referenced through a blind manifest;
- the four approved component definitions and stance rules;
- a blank machine-readable response form covering all 16 document/component cells;
- an optional Markdown worksheet; and
- a separate adjudication template withheld until the independent response is locked.

The sample covers a professional body, an industry peak body, a superannuation fund and a consumer organisation. It intentionally includes both multi-page reasoning and unaddressed components. The packet validator reports four verified source hashes, 16 expected blank response cells, no forbidden canonical answer-key fields and zero failures.

## Governance disposition

Ontology `0.3.0` is frozen as the implementation baseline under the owner-attested coworker approval recorded in `human-review-and-ontology-freeze.2026-09-17.md`. The formal independent-encoding evidence requirement is retained as a recorded exception rather than silently treated as completed.

The packet remains usable for later calibration: a second researcher can complete and lock all 16 cells, compare component presence, stance, statement meaning, reasons and evidence locators, and adjudicate any material difference through the non-destructive correction workflow. Until that happens, the project must not report an inter-coder agreement statistic.

## Artifacts

- `04-validation/corpus-qa-2026/performance-test-position-corpus-qa.2026-09-17.json`
- `04-validation/corpus-qa-2026/performance-test-position-corpus-qa.2026-09-17.md`
- `04-validation/double-coding-2026/blind-assignment-manifest.json`
- `04-validation/double-coding-2026/SOURCE_FILES.md`
- `04-validation/double-coding-2026/CODER_INSTRUCTIONS.md`
- `04-validation/double-coding-2026/coding-template.json`
- `04-validation/double-coding-2026/coding-worksheet.md`
- `04-validation/double-coding-2026/adjudication-template.md`
- `04-validation/double-coding-2026/packet-validation.2026-09-17.json`
- `04-validation/human-review-and-ontology-freeze.2026-09-17.md`

No MCP configuration was registered, no MCP process was started, and no hosted application was changed or deployed during this checkpoint.
