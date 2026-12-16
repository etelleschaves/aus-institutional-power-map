# Joint arrangement design review

12 October 2026

The recommended design is a **separate local research layer for joint arrangements**, with four distinct concepts: the arrangement, government participation, the underlying office, and the role performed within the arrangement. This would let us examine how an existing office participates in several settings without inventing another office each time.

This is a design proposal for your review. **JI1–JI4 remain admission holds.** The catalogue remains at **675 descriptions, 279 contexts and 686 sources**, under the existing schema and 480-cell coverage matrix. P means the assistant acting as reviewer; the eight recommendations below have not received user approval.

## Why the existing arrangement label is insufficient

The current schema already allows a body to be labelled an `arrangement`. However, it still requires a single jurisdiction for that body, and every attached position must match it. `AU` means the Commonwealth; `AUS` is a national scope container, not an office-bearing government. Neither becomes the proper jurisdiction for a whole joint arrangement merely because the Prime Minister chairs it or a Commonwealth department hosts its website. See the [current schema](../population-batch-16.2026-10-07/schema.json) and [jurisdiction and coverage checks](../spine.v0.1.0/validate.py).

Changing jurisdiction to an array would not solve the underlying problem. It would mix participation with ownership and leave chair/member overlap unresolved, while disrupting the existing coverage rules. Keeping everything in prose is a safe fallback, but would prevent reliable queries across arrangements. A separately versioned research file—often called a sidecar—is the smallest useful next architecture. It would leave the current catalogue untouched.

## The four concepts

| Concept | What it describes | What it must not imply |
| --- | --- | --- |
| Arrangement | A source-described forum or council, such as National Cabinet | A sovereign government, settled legal identity or Commonwealth ownership |
| Government participation | A source-edition statement about participating governments or office classes | A current roster, fixed seats or a government identity established merely by a jurisdiction code |
| Underlying office | The home-office eligibility description, with an optional later-reviewed catalogue reference | A new office, or an accepted identity link based on matching titles |
| Role within the arrangement | A chair/member role under a particular source-described rule | Another independently occupied job or a role mutually exclusive with membership |

The proposed `role_capacity_kind` means the capacity in which an office participates, such as chair or member. It is deliberately different from the catalogue's existing `capacity` field, which concerns numerical establishment and currently must remain null.

Rules and evidence connect these concepts. A rule may describe who is eligible, require an appointment, or make chairing depend on another membership rule. It does **not** prove that a particular assignment happened. Acting substitution, invitation, attendance, accompaniment, observer status and secretariat support need separate claims; none automatically becomes standing membership. The frozen controls establish the importance of these distinctions, not a complete set of detailed rules for every category.

## Decisions for approval

The [structured proposal](model-proposal.json) records the rationale, trade-off, evidence references and approval boundary for each choice.

| Decision | P recommends | Why it matters |
| --- | --- | --- |
| JM1 | Use a separate research layer; retain the current catalogue and schema | Avoids forcing joint arrangements into a single government or changing established counts |
| JM2 | Separate arrangement identity from source-scoped government participation | Distinguishes government scope, office-class mapping, ownership and actual membership |
| JM3 | Separate the home office from chair/member roles, with unresolved office references allowed | Prevents duplicate offices and premature identity links |
| JM4 | Separate selection rules from actual assignments, including dependent rules | A written-appointment requirement is not an appointment; a portfolio title is insufficient |
| JM5 | Keep evidence, dates and identity specific to each claim | Prevents a dated rule or establishment event from becoming current membership or office validity |
| JM6 | Use separate counting units and leave existing coverage unchanged | Chair/member roles can overlap; participant lists and source fragments are not headcounts |
| JM7 | Test the two bounded examples and explicit failure cases before expansion | Exercises the model without treating it as proven for every kind of joint body |
| JM8 | Require separate implementation and case/application gates | Design approval cannot release JI1–JI4 or authorize a schema migration |

Approving JM1–JM8 would accept these design choices. It would not itself implement the proposed research layer, populate a registry, admit the four held descriptions or approve individual office links. The next implementation would need an explicit request and remain a bounded local prototype.

## How the four held descriptions would be represented

The [worked examples](worked-examples.json) are illustrative design fixtures, not new catalogue records or a populated participation registry. They reuse the frozen [joint review](../joint-inquiry-review.2026-10-12/README.md), including its source-edition limitations.

The examples' null approval fields refer to this proposed design treatment. They do not revoke the user's already-recorded approval of the four admission holds in [batch twenty-three](../population-batch-23.2026-10-12/application-ledger.json).

| Held description | Proposed representation | Unresolved boundary |
| --- | --- | --- |
| JI1 National Cabinet chair | A chair-role description with Prime Minister as the home-office eligibility expression | No second Prime Minister office and no accepted link to an existing catalogue identity |
| JI2 State and territory first ministers | One plural role-class description with an explicitly analyst-mapped government scope | No expansion into eight posts, no complete member roster, no seat count |
| JI3 Basin Council chair | A chair-role rule dependent on the Commonwealth minister's appointment under the membership rule | No independent chair post inferred, rotating-chair assumption or Authority-chair conflation |
| JI4 Basin Council ministers | A minister-class description with the written governmental appointment prerequisite in the inspected edition | No automatic water-portfolio membership or actual appointment finding |

For National Cabinet, the selected chair and first-minister fragments do not establish additive jobs. Excluding the Prime Minister text from JI2's selected fragment does not establish that the chair is legally outside membership. For the Basin Council, the inspected rule connects chairing with the appointed Commonwealth minister; chair and member descriptions cannot be summed as independently occupied posts. These interpretations are bounded by [the frozen recommendations](../joint-inquiry-review.2026-10-12/recommendations.json) and their cited source locators.

The examples contain two arrangement descriptions, two participant-scope assertions and four held role-class examples. Those are **different units, not an eight-record expansion of the spine**. Actual assignments, accepted office links and government-membership edges are empty. No position or body IDs are allocated.

## Evidence time and identity

Every substantive example points to a frozen source record, locator and source-universe edition. National Cabinet's government list remains an analyst mapping from office classes. The Basin list remains the contracting-government scope in the inspected **1 July 2025 compilation**, not a contemporary membership finding. File hashes bind the curated research records; they do not archive or authenticate the remote HTML edition. No fresh source retrieval is claimed by this design review.

Observation dates, source updates, compilation dates, arrangement events, rule-effect claims and role validity must stay distinct. The National Cabinet establishment event does not set the beginning of every role. The Directory's Basin creation-date claim and its clause-8 establishment reference do not resolve continuity or override the inspected compilation's distinction between establishment and membership. Both source claims remain visible in the [source register](../joint-inquiry-review.2026-10-12/sources.json).

Arrangement identity, government identity, office identity and role identity are separate questions. The existing [continuity safeguards](../review-application.2026-10-07/README.md) provide useful principles, but their approved parliamentary target layers and purpose-specific rules cannot be silently extended. Their actual case queue remains unchanged and empty. A missing mention in a later source would not by itself establish termination, vacancy or non-membership.

## What a first prototype should answer

The first useful application would be a read-only explorer showing an arrangement, its source-scoped participation rules, its role descriptions and their evidence. An unresolved home-office reference should appear as unresolved, not as a broken link or an automatic title match. Each answer should identify its unit, source edition, review scope and unknowns.

The six query examples cover duplicate offices, the first-minister fragment, portfolio-based membership, chair/member overlap, government ownership and currentness. Sixteen negative acceptance cases specify what a later prototype must reject or leave unknown. For example, “Is every water minister automatically a Basin Council member?” should return the dated written-appointment rule and the lack of an actual assignment finding—not an inferred member list.

A prototype would not yet require a new graph database, canonical entity type, MCP or deployment. A local typed file, strict validation and a small read-only query interface would test whether the distinctions are useful before wider integration.

## Implementation and release gates

1. **Approve or amend the design.** Decide JM1–JM8; retain all admission holds.
2. **Authorize the local prototype.** Implement its separate typed contract, bounded fixtures, validators and read-only queries. Do not modify the catalogue, existing schema or continuity queue.
3. **Review evidence and held cases.** Choose an explicit edition or as-of question. Historical rule descriptions can be reviewed without investigating current holders; actual assignment claims need matching qualifying evidence and separate approval.
4. **Decide whether integration is needed.** If it is, review the versioned migration, consumers, counting, coverage, preservation and rollback before seeking explicit application approval. The sidecar may remain separate permanently.

A bounded scan found no direct government-spine references in the current apps and system code. That does not establish the absence of indirect consumers; an integration review must inventory exporters, displays, validators, manifests and future API mappings rather than assume compatibility.

## Verification and remaining scope

The preservation baseline covers **497 prior package files, 34 receipts, 463 earlier receipt artifact references and five canonical files**. Only the government-positions navigation note changes outside this design package. The [verification receipt](verification.json) records design checks, independent reviews and artifact hashes. These checks establish internal consistency and preservation, not legal currentness or approval of the proposed architecture.

All **37 design-check tests pass**, including the full current-catalogue release gate. Independent conceptual, compatibility, evidence and prose reviews found no unresolved blocking issues. The six query examples and sixteen negative acceptance cases are requirements for a later prototype, not claims that a query engine has already been built.

All seven frozen gaps remain open. JI-G1 now has a proposed design to review, not a closure finding. Source discrepancies, office-specific appointment evidence, lifecycle questions, secretariat roles and wider jurisdictions remain separate work. Military justice and substantive professional/operational coverage are outside this design review. The seven earlier holds and JI1–JI4 remain unchanged.

No schema migration, catalogue admission, holder layer, identity decision, authority or appointment edge, database write, outreach or MCP deployment is included.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-design.2026-10-12/validate_design.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/joint-arrangement-design.2026-10-12 -p 'test_*.py'
```

**Next decision: approve, deny or amend JM1–JM8.** Implementation remains the following step.
