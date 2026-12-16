# Review of parliamentary identity and source dates

7 October 2026 · Recommendations awaiting user decision

The five proposals from batch sixteen are sound in direction. Adopt the shadow-role boundary as proposed, and adopt the other four with the refinements below. The important changes are to keep electoral geography separate from a parliamentary place, separate a described change from an identity decision, and distinguish reading evidence from attempting to retrieve it.

This is a substantive assistant review, not a recorded decision by the human coworker P. No taxonomy extension, position, division inventory, merge, validity date or canonical record has been applied. The catalogue remains at 587 descriptions and 214 templates. The original proposals and snapshots are unchanged.

## Five recommendations

| Proposal | Recommendation | What approval would establish |
| --- | --- | --- |
| 1 · Shadow-role boundary | Adopt | An opposition shadow role is not an executive ministerial office or an adviser job merely because its title resembles one. |
| 2 · Shadow-role taxonomy | Adopt with conditions | A dedicated shadow_minister template within parliamentary membership, restricted to explicitly evidenced parliamentary opposition roles. |
| 3 · House membership and geography | Adopt with refinements | Versioned electoral geography, a separately described House membership place and an explicit election scope; no automatic identity across elections. |
| 4 · Redistribution continuity | Adopt with refinements | A change category and an independently reviewed identity outcome, supported by before and after evidence. |
| 5 · Claim-specific dates | Adopt with corrections | Separate access attempts, substantive reads and dated claims; each substantive date carries its own meaning and evidence locator. |

Approval would settle these modelling choices for a subsequent local implementation. It would not approve individual identities, certify current officeholders, resolve the two pending applicability observations, or authorise canonical import or MCP deployment.

## Shadow roles belong in the parliamentary model

The Parliamentary Education Office distinguishes executive ministers from opposition shadow ministers. That distinction supports keeping their role types separate; it does not confer executive powers on a shadow role. [PEO explanation](https://peo.gov.au/understand-our-parliament/parliament-and-its-people/people-in-parliament/ministers-and-shadow-ministers).

Use the existing parliament_membership family, whose scope already includes recognised parliamentary party roles. A new family would add migration work without resolving a demonstrated classification problem. The candidate template is shadow_minister, with the parliamentary function facet. Its office form would mean a publicly described parliamentary role, not a certification that it is a statutory office or an employment position. Never place it in the Australian Government context merely because it shadows a government portfolio.

The inclusion rule must require an exact published title, a dated source edition and an explicit parliamentary opposition context. Retain the full title and distinguish the role from its portfolio, chamber membership, party organisation and any later occupant. A title such as Shadow Treasurer can qualify through source context; a keyword parser alone cannot decide the classification.

Shadow assistant ministers, shadow secretaries, whips, party leadership and internal party staff are not automatically instances of this template. Ambiguous assisting titles need their own evidence. Changing from opposition to government creates a separate ministerial description or assignment; it does not justify relabelling the shadow record.

The opposition's announcement dated 17 February 2026 provides a primary title source, but its prose and table contain repetitions and wording differences. Reconcile those before population, retaining unresolved variants instead of silently selecting a preferred spelling or counting them twice. A subsequent 16 March announcement describes further arrangements; the February article therefore cannot establish the October roster. Neither publication date establishes every role's validity. No political assessments in the announcements are adopted. [February announcement](https://www.liberal.org.au/2026/02/17/shadow-ministerial-arrangements) and [March announcement](https://www.liberal.org.au/2026/03/16/appointments-to-shadow-ministry).

## Separate electoral geography from parliamentary membership

The AEC distinguishes a geographic division from the member elected to represent it. The proposed model should therefore hold at least three separate references: the chamber, the relevant electoral-division edition and the election or parliamentary scope of the description. The occupant remains a later layer. [AEC glossary](https://www.aec.gov.au/footer/Glossary.htm).

Keep the House as the institutional context. A division is geographic scope, not a new government employer or institution. Use a typed supplementary context record until an explicitly reviewed schema change can represent that distinction. Do not force a division into an institutional-body field or infer its exact territory from a state label alone.

Use opaque, immutable local identifiers. If an external division code is later inspected, record its issuing system and edition; do not assume the code proves continuity of a parliamentary place. An election provides a dated observation context, not a rule that an office must either persist forever or be recreated at every election.

The AEC's 2025 federal-election statistics table is a suitable candidate for a bounded division-label universe. It has 150 division rows across eight state and territory blocks, with a displayed update date of 10 April 2025. Those are geographic source rows for that election, not 150 new position records or a denominator for all Australian government positions. A separately reviewed derivation is needed before treating them as office or membership classes; this review adds no fifth foundation universe kind. Use only the state and division fields for this proposed task; neither individual electoral-roll data nor enrolment counts are needed. [AEC 2025 table](https://aec.gov.au/Enrolling_to_vote/Enrolment_stats/national/2025-fe.htm).

Retain gpo-0005 as the historical aggregate. A later decomposition must record which descriptions refine it and prevent the pool and its components being added together in the same count. Do not clone this design into Senate seats, multi-member constituencies or council wards without their own membership rules. Territory attachments and boundary editions require separate evidence before geographic assertions.

## Record changes and identity outcomes separately

The foundation's continuity vocabulary mixes descriptions of changes, such as a split or rename, with an unresolved status. The earlier proposal also offers identity outcomes such as continue or distinct. These should be two fields, not competing vocabularies or an automatic conversion table.

Record the proposed change category first. Separately record whether the evidence supports the same identity, a distinct identity, a related successor, or an unresolved result. Preserve the original foundation values when linking historical proposals; do not silently rewrite them. A rename observation is not itself permission to merge IDs, and a split may involve several before and after records rather than one pair.

Require before and after descriptions, source editions, claim-specific evidence, temporal purpose, alternatives and an explicit reviewer decision. Matching names, overlapping boundaries or repeated external codes can raise candidates, but none should decide identity alone. AEC naming guidance is expressly non-binding and cannot substitute for this review. [AEC naming guidance](https://www.aec.gov.au/Electorates/Redistributions/guidelines.htm).

Electoral use also needs its own time context. The AEC distinguishes determination and enrolment changes from use at the next federal election, and explains that an intervening by-election uses the existing divisions. Consequently, a single generic effective date would lose a material distinction. [AEC redistribution guidance](https://www.aec.gov.au/faqs/Redistributions.htm).

## Correct the meaning of source dates before expansion

Two concrete issues need an append-only follow-up to batch sixteen:

1. Its temporal records summarise a source. Several date meanings can occur on one source, so a source ID and a general pointer are not enough for a future claim-level model. Each asserted date needs a specific subject, meaning, purpose and evidence locator.
2. Nine unavailable-source rows carry observed_on even though the foundation describes that field as the date evidence was read. For those rows, the recorded date establishes an access attempt, not a substantive read. Their read date must remain unknown.

Neither issue adds unsupported position evidence: the new positions cite readable HTML, unavailable sources remain unavailable, and role validity remains null. Nevertheless, future consumers must not interpret the failed-attempt dates as completed reads. The [local model review](research-model.json) identifies the affected rows and exact fields.

The next local implementation should append a versioned interpretation or migration ledger, preserving the original row and hash. Record retrieval observations separately from dated claims. A retrieval observation needs its outcome, attempted date and substantive-read date if known. A dated claim needs its subject, date meaning, purpose, precision, source locator, event status and review status. Unknown values need a reason; an event description may be retained when no exact date is established.

The ACT announcement illustrates the distinction: on this review's 7 October observation date, the determination scheduled for 8 October 2026 is still planned. The passage of time alone must not mark it completed, and an announcement cannot become an office's commencement date. A later completion claim needs its own evidence. [AEC ACT announcement](https://www.aec.gov.au/media/2026/07-08.htm).

## Implementation after approval

First, add and test the local retrieval and claim-date records and the two-axis continuity decision structure. Preserve the old snapshots and all unknown role-validity fields. Then introduce the narrowly scoped shadow template in a new batch and reconcile a dated shadow-title source. Separately, prepare the 2025 House division-label universe and its membership-context links without importing holders or asserting cross-election identity.

The six deferred ministry roles and the Senate secretary question remain a separate research queue. This review does not resolve them or the two pending applicability proposals. No legal powers, appointment edges, reporting relationships or geographic geometries are inferred from these recommendations.

## Review records

- [Five decision recommendations](decisions.json), retaining the original proposal identifiers.
- [Shadow-role evidence](research-shadow.json) and [electoral evidence](research-electoral.json).
- [Local schema and temporal review](research-model.json).
- [Original proposals](../population-batch-16.2026-10-07/Identity_and_time_review.md) and [foundations](../coverage-foundations.2026-10-07/README.md).
- [Verification record](verification.json), [read-only checker](validate_review.py) and [packet tests](test_review.py).

All five user decisions remain pending. The verification record distinguishes mechanical checks from substantive approval and records the preservation checks. Markdown content and links are checked; rendered layout is not certified.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/identity-review.2026-10-07/validate_review.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/identity-review.2026-10-07 -p 'test_*.py'
```

These tests check the review packet and its safeguards. The 50 research acceptance scenarios describe requirements for future implementation; they are not a claim that the new temporal or membership model has already been implemented and tested.
