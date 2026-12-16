# Approved first-minister descriptive references

12 October 2026

The user's instruction **“FM1-FM9 approved”** accepts all nine recommendations from the [frozen first-minister reference review](../first-minister-reference-review.2026-10-12/README.md). This application records them in a separate [reference ledger](reference-ledger.json). It does not modify the catalogue, prototype or earlier review packages.

## What is now accepted

Each reference connects an accepted National Cabinet office-class description to an existing jurisdiction-qualified catalogue description for research navigation. It is an `office_class_correspondence`, not a claim that the class and office are the same entity.

| Decision | Accepted class | Existing catalogue description | Target |
|---|---|---|---|
| FM1 | JI1 — Prime Minister | Prime Minister (AU) | gpo-0002 |
| FM2 | JI2 — State Premiers | Premier of New South Wales | gpo-0091 |
| FM3 | JI2 — State Premiers | Premier of Victoria | gpo-0025 |
| FM4 | JI2 — State Premiers | Premier of Queensland | gpo-0027 |
| FM5 | JI2 — State Premiers | Premier of Western Australia | gpo-0092 |
| FM6 | JI2 — State Premiers | Premier of South Australia | gpo-0093 |
| FM7 | JI2 — State Premiers | Premier of Tasmania | gpo-0094 |
| FM8 | JI2 — Territory Chief Ministers | Chief Minister of the Australian Capital Territory | gpo-0038 |
| FM9 | JI2 — Territory Chief Ministers | Chief Minister of the Northern Territory | gpo-0095 |

There is one JI1 reference and eight JI2 references. JI2 remains one plural source-class fragment: this application does not split it into eight new offices or source occurrences. The home-office jurisdiction does not assign ownership of National Cabinet to that jurisdiction, and the comparison makes no chair-exclusion inference.

P's recommendations were prepared by the assistant acting as P, not an independent human reviewer. The **user** is the approval actor. The [approval record](approval.json) preserves the user's exact instruction and binds each decision to the reviewed proposal.

## Evidence and limits carried forward

Each accepted scope is an exact projection of its frozen proposal, with decision metadata removed and `proposed_reference` renamed `reference`. It retains the catalogue, context and original-source pointers, accepted JI description, prototype class and role pointers, evidence IDs, reasoning, temporal limits and source cautions. Hash-bound references attach the review's source observations and the ACT discrepancy. No fresh source retrieval was performed for this approval application.

In particular:

- Commonwealth Cabinet material is not used to transfer powers or arrangements into National Cabinet. The separate National Cabinet sources ground that comparison.
- State-context labels remain jurisdiction-qualified. Deputies, additional portfolios, departments and supporting positions are not included.
- Tasmania's government-members page is not treated as a complete ministerial-office census.
- The ACT page's conflicting 1985/1989 history remains quarantined from office-validity claims. The controls do not establish permanent continuity or a publisher-issued correction.
- Page updates, unclassified footers, copyright years and historical events remain distinct from office-validity dates.

All nine frozen catalogue rows retain their provisional identity, analyst-proposed classification, unreviewed broad review status and unassessed currentness. Approval is scoped to the correspondence, not those broader fields. No holder, actual participation, acting substitution, tenure, authority or permanent office identity is asserted.

## What remains unchanged

The catalogue remains at **675 descriptions, 279 contexts and 686 sources**, with **480 coverage cells**. This is not a count of distinct enduring or independently occupied offices.

All **11 holds** remain: C3, R10, R11, gpo-0648, gpo-0650, gpo-0651, gpo-0652 and JI1–JI4. The separate acceptance of JI1–JI4 as research descriptions does not release their catalogue-admission holds.

The frozen prototype retains empty `candidate_references`, null `accepted_reference` and `resolution_status: not_reviewed`. Its accepted underlying-office links, actual assignments and government-membership edges remain empty. The original review's pending statuses remain historical records; this later ledger records the approval without rewriting them.

**The existing prototype query and explorer do not consume the new ledger.** No schema migration, canonical import, database write, outreach or MCP deployment is included.

## Verification and next step

The [verification receipt](verification.json) records projection checks, evidence and hash-pointer checks, the prototype release gate, independent assistant audit and preservation results. The [preservation baseline](preservation-baseline.json) protects 531 prior package files, 39 receipts and five canonical files. Only the [area navigation note](../README.md) changes outside this new package.

The recommended next task is a separately versioned read-only explorer that shows the accepted JI descriptions and these nine references alongside their evidence and continuing holds. That would make the approved research easier to use without promoting it to canonical identity or actual appointments. It is not implemented by this approval application.
