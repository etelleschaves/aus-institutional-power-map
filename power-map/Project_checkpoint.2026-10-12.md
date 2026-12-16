# Government spine and ontology checkpoint

12 October 2026

The government spine has made the power map much more precise about **what a public position is, what a source actually establishes, and what must remain a separate claim**. We now have a substantial, tested research layer for positions, contexts, role classes and joint arrangements. We do **not** yet have a canonical, current map of Australian government offices and their powers.

The most important remaining task is to connect selected positions to evidenced authority, decisions, resources and outcomes, while making the existing research and approvals usable together. More population remains necessary, but another large list of senior Commonwealth titles would not address the largest gaps.

This checkpoint assesses the saved project through the FM1–FM9 approval. It is a planning and status record, not a new ontology release, approval application or current-law assessment. Prior frozen packages remain historical evidence.

## What the spine has changed in our ontology

The [canonical glossary](01-ontology/Canonical_glossary.md) already distinguished office, person, organisation, arrangement and place, and already required evidence and separate valid and recorded times. The spine did not invent those principles. It has tested them against actual government descriptions and exposed the finer distinctions needed to use them reliably.

| Enrichment | What the research now distinguishes | Why it matters |
|---|---|---|
| Positions and categories | Reusable role template, sourced position description, organisational job and bounded pool | A category is not proof of an office; a pool is not one office or a headcount. |
| Positions and capacities | A published job, a statutory capacity, a chair/member role and an actual appointment | One compound title can carry several capacities without establishing several employees or permanent offices. |
| Institutions and contexts | Legal organisation, institutional context, department, provider, internal unit and service site | A hospital site or committee context does not automatically become an independent employer or canonical body. |
| Government and geography | Commonwealth, national scope, state/territory scope, local scope, electoral geography and overseas location | Scope containment is not control. Host geography is not Australian jurisdiction or diplomatic accreditation. |
| Functions and branches | Multiple functions, parliamentary responsibilities, executive offices and independent oversight | A rigid three-branch tree would misclassify overlapping functions and infer powers from labels. |
| Membership and seats | Geographical division, membership description, class, pool and persistent seat identity | The historical House decomposition does not manufacture 150 additional catalogue offices or prove permanent seat continuity. |
| Joint arrangements | Arrangement, participating-government scope, home-office eligibility, role capacity, selection rule and actual assignment | Being a minister does not necessarily establish council membership; chair/member descriptions can overlap. |
| Identity and time | Similar descriptions, descriptive correspondence, continuity, succession, source edition and claim-specific effective dates | A matching title or page update does not prove identity, uninterrupted existence or legal validity. |
| Review and coverage | Accepted claim, broad row status, admission hold, source universe, applicability and completeness | An approved description is not blanket approval of identity, powers or currentness. A sampled cell is not a complete jurisdiction. |

These distinctions are implemented to different depths in the [original model](13-government-positions/spine.v0.1.0/README.md), [coverage foundations](13-government-positions/coverage-foundations.2026-10-07/README.md), [identity safeguards](13-government-positions/identity-implementation.2026-10-07/README.md), [scoped review ledger and temporal safeguard](13-government-positions/review-application.2026-10-07/README.md), and [joint-arrangement prototype](13-government-positions/joint-arrangement-prototype.2026-10-12/README.md).

The practical gain is fewer false equivalences. “This title appears”, “this is the same enduring office”, “this office has a power”, “this person was appointed”, and “this actor influenced a decision” now have clearer, separate evidence requirements.

### Three different implementation states

| Layer | Current state |
|---|---|
| Conceptual understanding | Substantially enriched by the distinctions above and concrete counterexamples. |
| Local research implementation | Catalogue schema v0.1.1, typed supporting files, append-only review/application ledgers, validators and a bounded read-only joint-arrangement query tool. |
| Canonical ontology and database integration | Canonical ontology remains the frozen v0.3.0 baseline. The spine has not created canonical government-position identities, migrated these fields or populated an authority graph. |

All ten ontology components in the canonical release manifest still match their frozen hashes. A future schema release is a possible outcome of this research, not a prerequisite for valuing the research or an automatic consequence of approval.

## What has been completed

The [current catalogue](13-government-positions/population-batch-23.2026-10-12/catalog.json) has grown considerably:

| Measure | Seed on 5 October | Whole-spine baseline on 7 October | Current batch 23 |
|---|---:|---:|---:|
| Source-described positions and pools | 46 | 504 | 675 |
| Identifiable descriptions / pools | 42 / 4 | 447 / 57 | 617 / 58 |
| Institutional contexts | 35 | 265 | 279 |
| Source observations and routes | 55 | 622 | 686 |
| Analytical role templates | 211 | 214 | 217 |
| Templates mechanically used | 26 | 84 | 107 |
| Families mechanically represented | 10 of 20 | 14 of 20 | 19 of 20 |

These are research-record counts, not permanent offices, occupied posts or independent publications. The 686 source records include unavailable attempts and discovery routes. Mechanical family representation is especially weak evidence of completeness: the professional family is represented only through four classification-pending descriptions.

Only six templates were added to the original 211: school associate principal, school assistant principal, emergency operational leader, shadow minister, Executive Council vice-president and deputy parliamentary government/chamber-business leader. Much of the enrichment came from using and testing existing categories, not continually inventing new ones.

The work also delivered bounded ministry and shadow-role reconciliations, historical House membership research, deeper school/clinical/emergency examples, supplied-chart investigations, political-staff and diplomatic pilots, and historical inquiry descriptions. Source-specific limits and rejected or deferred interpretations were retained.

Most recently:

- The approved joint-arrangement design was implemented as a separate prototype for National Cabinet and the Basin Ministerial Council.
- [JI1–JI4 were accepted as narrowly defined research descriptions](13-government-positions/joint-arrangement-review-application.2026-10-12/README.md), without releasing their catalogue-admission holds.
- [FM1–FM9 were recorded as nine accepted descriptive references](13-government-positions/first-minister-reference-application.2026-10-12/README.md): one from JI1 and eight from the single plural JI2 class. They are not nine new offices, canonical identities or appointment findings.
- Reproducible builders, negative tests, evidence pointers and preservation receipts protect the distinctions and earlier versions.

The new acceptance/reference ledgers are not yet consumed by the frozen prototype explorer. That is a real integration gap, not an outstanding approval of FM1–FM9.

## What the numbers reveal about remaining coverage

Since the 7 October baseline, 171 descriptions were added: **152 Commonwealth, seven state, 12 territory and none local**. Over the same interval, sampled coverage cells rose only from 100 to 101.

Current records comprise 326 Commonwealth, 217 state, 60 territory and 72 local descriptions. Of 279 contexts, 149 have only one description. This is useful breadth of examples but generally shallow institutional coverage.

The current 480-cell research matrix contains 101 sampled, 371 not-surveyed and eight route-only cells. Its applicability baseline remains unassessed, with two narrow batch-sixteen applicability proposals still pending. The original seed used a smaller matrix, so its cell counts are not a like-for-like coverage denominator.

The Commonwealth body index remains a bounded 197-label universe: 47 rows linked to sampled positions and 150 awaiting position-level research. Completing that index would still not establish the complete internal position structure of those bodies, let alone all Australia.

There is therefore no defensible national completion percentage. The 110 unused templates are not 110 missing offices. Some may not apply in a particular jurisdiction; some relevant descriptions may use broader classifications. The [coverage checkpoint](13-government-positions/coverage-checkpoint.2026-10-07/README.md) and [foundations](13-government-positions/coverage-foundations.2026-10-07/README.md) explain the distinct counting units.

## The highest priority unfinished work

### 1 Make the existing research readable as one coherent state

The project now has reliable historical packages but a fragmented present-day view. A reader must combine the catalogue, later approvals, descriptive references, holds and superseded recommendations manually. Some older “next steps” have already been completed.

Build a versioned, read-only research view that resolves **the status of each specific claim** without rewriting frozen files. Start with the four JI descriptions and nine FM references, then extend to the current catalogue and open-issue register.

A satisfactory result lets a coworker answer: What is accepted? For which claim? Against which source edition? What remains held? Why? It must show that a description can be accepted while identity and currentness remain unresolved. One blanket “approved” flag per position would lose this distinction.

Also consolidate the current deferred queue. The original 45 triage records mix overlapping selection, classification, identity and freshness issues; they are not 45 missing offices and should not remain the sole current task list.

### 2 Consolidate the model before deciding on a canonical migration

Write one integration specification mapping each local concept to its intended long-term representation:

- Reuse an existing canonical concept where its meaning fits.
- Keep source descriptions, classifications and review decisions as research records where appropriate.
- Propose new typed records, fields or predicates only where an actual use case requires them.
- State which local records must not be promoted or counted as canonical entities.

The strict canonical schema cannot accept the local catalogue fields unchanged. More importantly, existing predicates have specific meanings. `HOLDS_OFFICE` records person-to-office occupancy; `MEMBER_OF` does not express office-class eligibility or a jurisdiction code; `APPOINTS` describes authority exercised, not merely a selection rule. None is a safe substitute for the FM descriptive correspondence.

This specification should cover dated labels and institutional attachments, office/job/capacity distinctions, pools and their decomposition, joint roles, geographical editions, evidence and scoped approval. It must include query examples and prohibited interpretations. A large new class hierarchy is not itself a success criterion. See the [canonical vocabulary](01-ontology/controlled-vocabulary.v0.2.0.json) and [entity schema](01-ontology/schemas/entity.schema.v0.2.0.json).

### 3 Move from position descriptions to evidenced mechanisms

This is the largest substantive gap relative to the original power-map purpose.

All 713 direct position-evidence links in the current catalogue are scoped to `existence_and_label_only`. They support descriptions, not a national power graph. Associated research contains additional bounded rules and context, but no power should be inherited from a title.

The next mechanism pilot should distinguish:

1. The office or capacity and its institutional setting.
2. The instrument or rule conferring a particular power.
3. The action permitted or required, its object, conditions and limits.
4. Any delegation, nomination, approval, removal or review route.
5. A separately evidenced exercise of that power.
6. The decision or reform stage and any observed implementation or outcome.

A useful first sample would contain approximately six to ten already described positions/capacities across a Commonwealth institution and a state or local decision setting, with a joint-arrangement case as a modelling control. That is a proposed research scope, not a claim that those powers are already established.

The exit criterion is a small number of traceable, well-qualified authority explanations—not a target number of new edges. The work should expose missing instruments and competing interpretations rather than fill them by inference.

### 4 Resolve actual identities and lifecycle cases

Approving identity rules was necessary, but it did not decide individual identities. The actual continuity proposal queue is still empty.

Every catalogue row retains a provisional identity and a null canonical entity ID. Validity dates and capacity remain null; currentness and vacancy remain unassessed. Broad classification and review flags also remain unchanged. These fields do not cancel the user's scoped approvals, which reside in separate ledgers.

A small identity pilot should reconcile both positions and their contexts against existing canonical records, and test at least one genuinely difficult change: rename, transfer, split, recreation, changed institutional attachment or concurrent capacity. It needs dated before/after evidence and alternatives. A department's continuity does not establish the continuity of each job inside it.

The same discipline is needed for the historical House sidecar, which contains 150 geographical contexts and 150 derived membership descriptions. These are non-additive to the catalogue; boundary editions, membership continuity and permanent seats remain separate questions.

### 5 Broaden coverage by mechanism and jurisdiction

| Area needing work | What remains |
|---|---|
| Professional and operational work | Policy, procurement, grants, planning, licensing, inspection, legal, economic, data and delivery roles need substantive samples. Four placeholder-classified records do not provide occupational coverage. |
| State and territory institutions | Parliamentary machinery, opposition/staff roles, internal executive structures, regulators and operational units need comparable depth to the Commonwealth work. |
| Local government and regional interfaces | Move beyond sampled leaders to bounded councils, wards, committees, planning decisions, procurement, service roles and regional arrangements. Preserve the ACT's combined functions. |
| Military justice and public defence/security roles | Military justice has no descriptions. Other public command, police, corrections and security roles remain thin; civilian emergency coverage does not fill these categories. |
| Schools, health and other public institutions | Extend beyond heads to publicly distinguished teaching, clinical, operational and professional roles; assess TAFE/university and delegated-body boundaries explicitly. |
| Special territories | All eight Jervis Bay/external-territory scope nodes have no descriptions. Begin with the governing arrangements, not copied assumptions about parliaments, councils or courts. |
| Political staff and diplomacy | The pilots contain four and seven descriptions respectively. Wider jurisdictions/posts, detailed duties, staff categories, accreditation and temporal qualifications remain open. |
| Joint arrangements and inquiries | Expand beyond two arrangements and historical inquiry examples to secretariats, workforce, other councils/authorities and state inquiries; retain legal-edition, appointment and lifecycle gaps. |

For each expansion, define a dated source universe, the counting unit, inclusion rules and dispositions before claiming completion. The four universe kinds—institutions, units/sites, office/membership classes and published positions—must remain separate. Research the 150 unlinked Commonwealth index entries in selected batches, but do not let that queue crowd out state, local and operational work.

The [political-staff](13-government-positions/political-staff-review.2026-10-11/gaps.json), [diplomatic](13-government-positions/diplomacy-review.2026-10-11/gaps.json), and [joint/inquiry](13-government-positions/joint-inquiry-review.2026-10-12/gaps.json) gap registers preserve detailed leads. Their completed design/population steps are superseded by later applications; their unresolved evidence questions are not.

### 6 Close specific holds without treating every hold as the same problem

All eleven spine holds continue:

| Hold group | What is still unresolved |
|---|---|
| C3 | The newer policy-unit/chart evidence does not establish a corresponding Executive Director post, abolition or succession; the historical description remains supported and retained. |
| R10 | Shadow Assistant Treasurer's eligibility under the narrow shadow-role classification. |
| R11 | Explicit secretary-role evidence and shared committee-secretariat allocation. |
| gpo-0648, gpo-0650, gpo-0651, gpo-0652 | Classification of four accepted source descriptions, including the compound services/data title and Territory Coordinator-related positions. |
| JI1–JI4 | Catalogue admission remains held despite accepted descriptive scopes and a working local prototype. |

These are not eleven rejected records. Some need classification decisions, others identity or role evidence, and others a separate admission/integration decision. Approving more descriptions cannot resolve missing facts. The ACT date discrepancy and Basin source discrepancy also remain evidence cautions; they are not silently repaired by descriptive acceptance.

No further approval of FM1–FM9 is pending. Further work concerns new questions and integration choices, not reopening that decision.

### 7 Connect the spine to the wider institutional power map

The original goal distinguishes **formal authority, resource dependence, routine access, personnel circulation and observed action**. The spine improves the potential endpoints for those relationships. It does not establish the relationships by itself.

The wider project already has canonical superannuation, procurement and appointments pilots; APRA/ACCC institutional profiles; and a [two-case Decision Case Workbench](apps/decision-case-workbench/README.md). The workbench includes an evidence inspector, typed timelines, request comparisons and a full printable evidence appendix. Those are delivered bounded applications, not future ideas.

Remaining integration must respect identity and evidence boundaries:

| Existing work | What the spine could add | What remains unresolved |
|---|---|---|
| Procurement and appointments | Better office/body/context distinctions and decision-maker research | Treasury/body identity questions, held records, evidenced authority, and contracts versus actual payments; overlap is not influence. |
| Performance-test and NDIS cases | More precise responsible capacities and decision stages | Official responses to requests, final NDIS approval/original July instrument, actual NDIS implementation and broader outcome evidence. Selected regulator-reported performance-test actions already exist. Five of six answers remain partial in each case. |
| Waterloo planning | Office/delegation and state/local responsibility distinctions | Original delegation instrument, adopted provisions, source-use restrictions and outcomes. |
| Redcliffe funding/delivery | Distinct funder, commissioner, decision capacity and provider roles | Centre-specific schedules, executed provider terms, actual payments, service delivery and participation effects. |
| Nongovernment institutional systems | A consistent interface to public decision roles | Ownership/capital, unions/employers, professional accreditation, political finance/lobbying, media/research, philanthropy, Indigenous governance and delegated delivery require their own evidence and coverage. |

Sources: [cross-domain audit](06-phase3/cross-domain-audit.2026-10-03/Cross_domain_link_audit.md), [appointments status](09-appointments-interlocks/STATUS.overlap.2026-10-03.md), [case research](11-institutional-explanations/evidence-sprint.2026-10-05/README.md), [shared case format](11-institutional-explanations/case-format.2026-10-05/README.md), [Waterloo brief](10-housing-planning/response-brief.2026-10-04/README.md) and [Redcliffe research](12-funding-delivery/redcliffe-agreements.2026-10-05/README.md).

The original eight priority subgraphs are still much broader than the implemented pilots. Audit/accounting, industrial relations, capital/ownership chains, energy and policy/media pathways particularly need mechanism-level work. Their organisations may appear in seeds or samples without their relationships being mapped.

This also prevents government-spine work from narrowing the whole project into a government directory. Private, delegated, community and adversarial actors remain central to the [original purpose](../Australian_institutional_power_map%20to%20provide.md).

### 8 Validate the research and make later operations sustainable

Automated tests and assistant-as-P reviews establish useful consistency and challenge interpretations. They do not replace genuinely independent source coding or a coworker's uncoached usability trial.

Remaining validation includes independent coding/adjudication, systematic counter-evidence, alternative explanations, historical replay using evidence available at each cutoff, and demonstrations that the six project questions can be answered with explicit limits. A clear interface or completed schema is not that demonstration.

Before any canonical migration, require explicit mappings, identity decisions, preservation of counts and source meanings, consumer compatibility, dry runs, negative tests, an exact reviewed manifest and rollback. Not every local record needs to become canonical.

Holder research remains deliberately later for this spine. The wider project already has an appointments pilot; the missing step is carefully extending/reconciling that capability, not inventing it anew.

Repeatable registry refreshes, staleness review, lawful source retention and change detection remain future operational work. No recurring monitoring starts with this checkpoint. MCP and live-service activation remain paused. **Emails and other outreach are excluded from the work plan**; old unsent enquiry drafts are historical artefacts. Use public evidence or lawfully supplied documents and retain gaps where access remains unavailable.

## Recommended next sequence

| Step | Deliverable | Completion criterion |
|---|---|---|
| 1 Consolidate | A single semantic integration specification and a read-only view of accepted claims, descriptive references and current recorded holds, beginning with JI/FM | A coworker can trace the effective status to its exact evidence and approval without reading successive frozen packets. |
| 2 Test explanatory value | A small office-to-authority pilot using existing descriptions across more than one government setting | Each power/rule and any exercise are separately supported; unknown identities, dates and instruments remain explicit. |
| 3 Rebalance population | Bounded professional/operational and state/local universes, plus a planned military-justice/special-territory research track | Every selected source row has a disposition and no sample is presented as a national census. |
| 4 Evaluate integration | A small identity/continuity pilot and a migration decision informed by the earlier results | We know what genuinely belongs in the canonical model, what stays research-only, and which existing applications can safely consume it. |
| 5 Extend and validate | Further mechanisms, independent research replication, historical replay and, later, reviewed holder/operational capabilities | Analytical usefulness is demonstrated beyond the original sectors without relaxing evidence rules or deployment boundaries. |

Steps 2 and 3 can proceed in parallel once their scopes are defined. They need not wait for a wholesale ontology redesign. The immediate recommendation is to consolidate and connect what exists, while shifting new evidence collection toward powers and underrepresented tiers rather than maximizing row count.

## Checkpoint verification and boundaries

The numerical comparisons were recomputed from the three saved catalogues. The latest catalogue's 713 direct evidence scopes, broad row statuses and eleven holds were checked. All 14 components of the canonical release manifest, including the ten ontology components, match their recorded hashes. The latest FM preservation baseline and application artifact hashes were checked without altering their inputs.

The [checkpoint verification record](13-government-positions/ontology-checkpoint.2026-10-12/verification.json) binds the assessment to local source files and records the checks. This checkpoint does not freshly verify government websites, current officeholders, legal currency or the live database, and does not rerun every historical test suite.

Only this checkpoint and its verification record are new. No research description, approval, hold, catalogue, canonical schema, database or application is changed. Earlier dated summaries and frozen “next step” statements remain intact; the completed work identified above should not be mistaken for pending work simply because an older package predates it.
