# Assertion and evidence policy

**Policy version:** 0.2  
**Applies to schema:** 0.3.0

## Purpose

This policy prevents a network connection from being mistaken for proof of influence, agreement, corruption or causation.

Every graph relationship is an assertion with a type, review state, confidence, time bounds and evidentiary basis.

## Assertion types

### `observed`

A source documents an act or event: an appointment, contract, payment, meeting, vote, submission, decision, ownership change or published test result.

### `declared`

An actor or authoritative document states a mandate, position, membership, policy objective or formal responsibility. Declaration proves that the statement was made, not that it was acted upon or effective.

### `derived`

The system deterministically computes the assertion from verified facts. Examples include a shared-director relationship derived from two dated board appointments or a registry-coverage result derived from canonical identifiers.

The derivation rule and input record IDs must be preserved.

### `hypothesis`

An analyst proposes an interpretation that is not directly entailed by the evidence. It must include a rationale, a falsification condition and plausible alternative explanations.

A hypothesis is never silently rendered as a verified fact.

## Review states

- `proposed`: encoded but not substantively checked;
- `verified`: evidence supports the predicate, identity and dates;
- `disputed`: credible evidence or interpretation conflicts with the assertion;
- `rejected`: evidence does not support the assertion;
- `superseded`: historically retained but replaced for a later period or by a corrected record.

Review state and confidence answer different questions. `Verified` means the record passed review. Confidence expresses the remaining uncertainty in the evidence or identity.

## Confidence

- `high`: direct authoritative evidence, unambiguous identity and dates;
- `medium`: credible evidence with a bounded ambiguity, incomplete dates or indirect official confirmation;
- `low`: plausible but materially incomplete or dependent on a secondary account.

Low-confidence records may remain useful, but the interface must not visually equate them with high-confidence facts.

## Evidence tiers

### Tier 1 — authoritative primary records

Legislation, regulations, court and tribunal decisions, official registers, parliamentary records, audited reports, procurement and grant records, statutory appointment notices and official election disclosures.

### Tier 2 — primary institutional statements

Agency pages, organisation governance pages, consultation submissions, press releases, speeches, published policies and self-reported memberships.

### Tier 3 — independent analysis

Credible journalism, academic research and specialist datasets. These may establish reported claims or guide further research; consequential assertions should seek primary corroboration where available.

Authority is claim-specific. An organisation is authoritative about what it publicly declared, but not necessarily about the effects or motives of that declaration.

## Minimum evidence rules

- A verified non-hypothesis relationship requires at least one evidence record.
- A verified claim requires a precise evidence anchor and a canonical claimant, reform and reform component.
- When a claim's statement or declared reasons span pages or sections, retain every supporting anchor; each encoded reason must be supported by at least one of the claim's anchors.
- Consequential assertions about living people require a precise source anchor and human review.
- `SUPPORTS_REFORM` and `OPPOSES_REFORM` require a dated public position or documented action concerning the specific reform, not a general ideological reputation.
- `CAN_VETO_BY` requires a named legal, regulatory, fiscal, contractual or operational mechanism. General prestige is insufficient.
- `LOBBIES_FOR` requires a register entry, declared representation, documented contact or attributable advocacy activity.
- `SHARES_DIRECTOR_WITH` must be derived from two verified and overlapping appointment periods.
- `FORMER_ROLE_AT` must include the role and the best available start and end dates.
- Absence from a consultation or register is not evidence of absence from influence unless the relevant source defines a complete reporting universe.

## Prohibited inferences

Do not infer:

- coordination from co-attendance or co-membership;
- control from receipt of a grant or contract;
- ideological alignment from sector, profession or employer;
- current influence from a former role alone;
- opposition from silence;
- causation from sequence alone;
- a family, factional or personal relationship from a shared surname or unsourced description;
- corruption from institutional relevance or network centrality.

## Reform positions

Positions are time-bounded and reform-specific. Record:

- actor;
- reform;
- position: `supports`, `opposes`, `mixed`, `conditional`, `neutral`, `unclear`;
- the component of the reform addressed;
- declared reasons;
- observed actions;
- effective dates;
- source evidence.

Do not compress a conditional or component-specific position into binary support or opposition.

Canonical component positions are stored as claims, not inferred from general graph proximity. A claim records one actor's stated position on one component in one source context. It may link to the submission event that carried it. `SUPPORTS_REFORM` and `OPPOSES_REFORM` relationships remain optional coarse summaries and must never erase a claim's conditions or reasons.

Use `conditional` when support or resistance depends on design, safeguards, sequencing or scope. Use `mixed` when the actor simultaneously favours and rejects material parts of the same component. Use `unclear` only when the source addresses the component ambiguously. If a source does not address a component, create no claim: an empty matrix cell means “not encoded from this source,” not opposition or neutrality.

A jointly authored submission may be represented as one time-bounded arrangement so its shared position is not double-counted. The source proves that the position was declared; it does not prove influence, implementation or policy effect.

## Conflicts and corrections

- Preserve contradictory sources as separate evidence records.
- Mark the assertion `disputed` when the conflict affects its meaning.
- Use a successor assertion for changed facts; do not rewrite history.
- Corrections must retain an audit trail and explanation.
- A corrected verified claim receives a new canonical claim ID. The predecessor remains stored with `superseded` review status, its original fields and evidence links remain inspectable, and an approved correction record links it to the verified successor.
- Claim corrections require a reviewer, authorization note, reason code, rationale and a drift hash over the predecessor and its evidence. Application must be atomic and explicitly confirmed.
- Normal position queries exclude superseded claims. Historical evidence tracing may include one only when the caller explicitly requests superseded records.
- A removed web page does not erase a previously archived fact, but its continuing validity must be checked.

## Agent behavior

An automated agent may extract, normalize, match and propose. It may mark a deterministic schema or identifier match as technically valid. It may not independently verify a sensitive hypothesis, infer intent or publish a consequential person-level conclusion.
