# Australian institutional power map progress and remaining work

20 October 2026

The project now has a working evidence system, several bounded applications, a substantial government-position research catalogue, and accepted findings about how selected public offices and decision mechanisms operate. It is **not yet an integrated, nationally comprehensive map of Australian institutional power**.

The most important progress since the [12 October checkpoint](Project_checkpoint.2026-10-12.md) is substantive rather than numerical: **33 distinct research decisions have been accepted across four institutional settings**. We have moved beyond titles into conditional authority, legal-office continuity and succession, concurrent capacities, and evidence of particular acts. The catalogue remains at **675 descriptions** because those accepted findings have not been automatically converted into catalogue records, canonical identities or authority relationships.

The priorities remain authority, actual identity and lifecycle questions, and broader operational and jurisdictional coverage. The consolidated explorer remains deferred. The proposed ACT court-and-registry pilot has **not started**; this checkpoint comes first, as requested.

## The purpose we are working towards

The [original institutional map](../Australian_institutional_power_map%20to%20provide.md), particularly sections 25–26, calls for distinguishing formal authority, resource dependence, routine access, personnel circulation and observed action. The [implementation plan](../Australian_institutional_power_map_implementation_plan.md) translates that into six questions: who can decide; who controls relevant resources; who has documented access; what actors did; through which mechanisms; and what evidence supports the explanation.

The government spine supplies better descriptions and potential endpoints for those relationships. It is an enabling layer, not the whole project. A directory of offices cannot by itself explain reform outcomes, private capital, professional gatekeeping, public-service dependence or political access. Nor does inclusion, proximity, common membership or matching positions establish coordination.

## What is already built

| Layer | Delivered capability | Boundary |
| --- | --- | --- |
| Evidence and canonical foundation | PostgreSQL-backed ingestion, identity review, dated entities/events/relationships, claim-level evidence, correction and supersession, exact reviewed applications and reproducible exports. | The canonical ontology remains the frozen **v0.3.0** baseline. Later research does not automatically migrate into it. |
| Canonical pilots | Superannuation reform/product evidence, a bounded Commonwealth procurement population, and appointments to five Treasury-portfolio body arrangements. | These are selected populations, not complete sectors or a current national graph. |
| Research applications | Reform and procurement explorers; an appointments browser with declared-term overlap; APRA and ACCC profiles and a shared offline renderer. | Profile adapters are institution-specific. Term overlap is not proof of actual simultaneous service or influence. |
| Decision explanations | A two-case local Decision Case Workbench with six-question explanations, typed timelines, evidence inspection, request comparisons and a full printable appendix. Usability fixes are implemented. | The performance-test and NDIS cases retain consequential evidence gaps. The full explanatory and independent-user-validation exit is not complete. |
| Government spine | Office-first descriptions, role templates, institutional contexts, coverage accounting, scoped approvals, identity safeguards and a joint-arrangement prototype. | Source-described positions, pools, jobs and capacities are not interchangeable or additive headcounts. |
| Query and workspace interfaces | Ten implemented read-only MCP operations, domain-neutral query contracts and stable-ID Obsidian exports. | MCP remains dormant. Authenticated live services and recurring monitoring are not operating releases. |

The recorded **1 October canonical snapshot** contains 535 entities, 1,162 events, 1,160 relationships, four reform components and 51 claims. Those are historical snapshot counts, not a live-database query on 20 October. They must not be added to the 675 spine descriptions: the populations and counting units differ. [Snapshot and refresh](06-phase3/local-refresh.2026-10-01/README.md)

The existing hosted reform/procurement release is recorded as owner-private and snapshot-based. Appointments, institutional profiles and the Decision Case Workbench are local readers. This checkpoint does not verify hosted uptime or refresh their source populations. [Query/application status](Phase_3_index.md), [shared profiles](apps/institutional-profiles/README.md), [workbench](apps/decision-case-workbench/README.md)

## What the government spine now contains

The following figures were recomputed from the saved catalogue and coverage data for this checkpoint.

| Measure | Recorded state |
| --- | --- |
| Position descriptions and pools | **675: 617 identifiable descriptions and 58 pools** |
| Institutional contexts | **279**, including 149 with only one description |
| Role templates | **217**, of which 107 are used |
| Role families represented | **19 of 20**; military justice remains unpopulated |
| Source observations and routes | **686**, including failed routes and discovery records |
| Direct position-evidence links | **713**, all scoped to `existence_and_label_only` |
| Research coverage cells | **480: 101 sampled, 371 not surveyed, eight route-only** |
| Government-level distribution | 326 Commonwealth, 217 state, 60 territory and 72 local descriptions |
| Spine holds | **Eleven**, unchanged |

These are not national completeness measures. A sampled cell is not a complete jurisdiction, a used template is not full occupational coverage, and 686 source records are not 686 unique publications. The professional family is represented through four classification-pending descriptions, not a substantive professional workforce sample.

All 675 catalogue rows still have provisional identity and null canonical IDs, validity dates and capacity fields. Their broad review flags remain unchanged. This does **not** mean the user's approvals were lost: scoped acceptance is held in separate ledgers. Equally, an accepted research comparison does not silently fill those catalogue fields. [Catalogue and counting rules](13-government-positions/population-batch-23.2026-10-12/README.md), [coverage foundations](13-government-positions/coverage-foundations.2026-10-07/README.md)

The earlier joint-arrangement work also remains complete within its scope: the prototype distinguishes arrangement, participating government, home office and chair/member capacity; JI1–JI4 have descriptive acceptance; FM1–FM9 supply nine accepted descriptive references. The four admission holds remain, and the frozen prototype does not yet consume those later acceptance/reference ledgers. [Joint prototype](13-government-positions/joint-arrangement-prototype.2026-10-12/README.md), [first-minister references](13-government-positions/first-minister-reference-application.2026-10-12/README.md)

## What has changed since 12 October

Five completed approval cohorts contain **33 distinct decision IDs**: the initial twenty authority/identity dispositions, two NT follow-ups, four court/Albury instrument dispositions, four Albury operational dispositions and three Assembly follow-ups. These are not 33 new offices or independent completed authority chains. All recommendations in these five cohorts are decided.

| Setting | Accepted progress | What remains unresolved or unapplied |
| --- | --- | --- |
| **NT integrity** | Distinguishes agency, office, co-held capacity and staff. Accepts bounded ICAC, Ombudsman, Health Commissioner and Information Commissioner office-continuity conclusions across the transition. Separates the former health Commission body and conditional saved oversight capacities. | Appointments, acting arrangements, administrative/staff succession, delegations, saved matters and actual exercises. No canonical merging or endpoint application. |
| **NSW Local Court** | Settles the bounded Chief Magistrate-to-Chief Judge comparison as **related succession**, not a simple rename. The missing-instrument research gate for that pair is satisfied. Administration, judicial authority, role classes, acting capacity and staff pools remain distinct. | Deputy and other judicial classes, registry functions, particular Commonwealth arrangements and exercises, and a later compilation discrepancy. No successor edge, predecessor admission or validity fields applied. |
| **Albury procurement** | Progresses from reported outcomes to matched historical adoption/terms, separate Council delegation and award decisions, assessment evidence, selected historical legal editions and later amendments. Staff procedures and the Coordinator capacity are distinguished from powers. | Staff grants and financial schedules, Coordinator designation, operative manual/policy, final consolidated grant and conditions, contract/signature/payment evidence and residual edition/source discrepancies. No complete current-authority or transaction-compliance finding. |
| **NSW Assembly** | Separates Speaker office, committee body, membership and chair capacity. Adds a matched **proof-edition** tabling/printing observation, a no-further-action printing counterexample, a **digest-reported** historical reply-publication account, and selected text-only Clerk-duty descriptions. | Nine follow-up gaps remain, including final/corrected-record questions, remaining procedural stages, a direct publication/Hansard chain, referral discrepancy, August rule applicability, visual checks, seniority and actual officer acts. No staff admissions or uninterrupted chair interval. |

Current acceptance records: [initial twenty](13-government-positions/authority-identity-acceptance.2026-10-14/README.md), [NT follow-up](13-government-positions/nt-health-information-acceptance.2026-10-14/README.md), [court and Albury instruments](13-government-positions/court-albury-acceptance.2026-10-14/README.md), [Albury operational](13-government-positions/albury-operational-acceptance.2026-10-14/README.md), [Assembly follow-up](13-government-positions/assembly-exercise-acceptance.2026-10-15/README.md).

### How this enriches the ontology

The research has now tested distinctions that previously existed mainly as modelling rules:

- **Continuity and succession:** continuing functions or similar titles do not alone establish the same legal office; an office can continue while its appointment arrangements change.
- **Office and organisation:** abolishing or changing an administrative body does not automatically decide the identity of each office associated with it.
- **Concurrent capacity and employment:** one officeholder may carry several statutory capacities without creating several employees or merging the offices.
- **Conditional authority:** a rule or delegation must retain its subject, action, conditions, date and limits. A job title is not a blanket power.
- **Authority and exercise:** a general duty differs from a recorded decision; a decision differs from an executed contract, payment or delivered outcome.
- **Evidence levels:** a primary event record, an institution's report of an event and a later digest account support different claim strengths. Acceptance does not erase those differences.

This is genuine conceptual and research progress. The remaining implementation question is how to represent and query these distinctions safely in the canonical model—not whether the research happened.

## What remains of the original power map

The original eight priority subgraphs remain the appropriate wider frame. Government-position coverage and appearances in seed lists do not establish their mechanisms.

| Original priority | Progress so far | Main unfinished work |
| --- | --- | --- |
| Audit and accounting | Relevant institutional seeds and scattered public/private records. | A comparable end-to-end regulatory, professional-standard, firm and client mechanism study. |
| Industrial relations | Selected government/organisational descriptions. | Awards, agreements, bargaining, representation and appointment mechanisms with dated evidence. |
| Superannuation and infrastructure capital | Strong bounded performance-test, product and reform-position work. | Contribution flows, ultimate ownership, investment/stewardship and infrastructure/project dependence; causal and member-outcome evidence. The 39 historical products absent from the later register still need closure, successor or continuity evidence; absence alone establishes none of those outcomes. |
| Housing and planning | Waterloo's partial request-response case and instrument search; broader government/context samples. | Original authority instrument, adopted provisions, implementation, participation effects and the wider state/local/private-finance chain. |
| Human services | NDIS pricing explanation and Redcliffe commissioning/agreement research. | Final approval and original NDIS July instrument; actual implementation; Redcliffe-specific funding schedules, executed provider terms, payments and delivery/participation effects. |
| Energy transition | Seed institutions and selected government descriptions. | A comparable mechanism-level case connecting regulatory, fiscal, capital, delivery and place-based actors. |
| Procurement and consulting | Canonical notice-level pilot, Procurement Landscape and Albury research. | Payments, contract execution and delivery, advice authorship and use, personnel movement, wider panels/periods and state/local coverage. Reported contract value is not expenditure. |
| Policy and media | Seed organisations and selected consultation/research-use evidence. | A traced commissioning, research, communication and policy-uptake chain; competing explanations and observed effects. |

The two-case workbench is already useful for organising explanations, but its existence does not resolve its research gaps. The performance-test case compares requests with final provisions and includes regulator-reported actions; it does not prove who persuaded the decision-maker or member-welfare effects. The NDIS case separates a request, review recommendation and announcement; final approval and actual implementation remain distinct questions. [Two-case evidence](11-institutional-explanations/evidence-sprint.2026-10-05/README.md)

The [historical product work](06-phase3/historical-outcomes-checkpoint.2026-09-21.md) preserves the 39 absent-product cases as non-canonical lineage research, not established cessations or mergers.

Waterloo still lacks the original appointment/delegation instrument and retains source-use and adopted-text gaps. Redcliffe's program architecture and reported award do not prove centre-specific obligations, transfers or service outcomes. Existing enquiry drafts remain unsent historical material: **outreach is excluded from the current work programme**. [Waterloo](10-housing-planning/response-brief.2026-10-04/README.md), [Redcliffe](12-funding-delivery/redcliffe-agreements.2026-10-05/README.md)

## The highest priority unfinished work

### 1 Establish operational authority and observed consequences

Complete small, explicit chains from a role or capacity to its governing rule, any required authorisation/delegation, a specific act and, where available, implementation or outcome. Select the claim and period before searching. A diligently documented missing instrument closes a bounded investigation, not the authority chain.

For existing cases, pursue the precise outstanding documents when a new public lead or user-supplied copy becomes available. Repeating denied retrieval routes or treating a general webpage as the missing instrument is not a completion strategy. The Assembly's rule-PDF visual gap and Albury's staff/execution gaps remain recorded; neither must block research elsewhere.

### 2 Continue actual identity and lifecycle adjudication

The recent NT and NSW conclusions show that real cases can now be decided at the research level. The next cases should test additional forms of change or concurrent capacity and identify the exact layer being compared: institution, office, organisational job, capacity or geography.

For each proposed application, determine the canonical endpoints, the precise relationship and time meaning, competing interpretations and what must remain a research-only description. Do not merge by title similarity, co-holding or shared administration. The original continuity queue remains empty; that is an **application-state fact**, not evidence that no research comparisons have been resolved.

Cross-domain identity also remains unfinished: the Treasury-labelled canonical identities and body–organisation parent relationships need separate reconciliation. The shared profiles expose their context but do not resolve it. [Cross-domain linking audit](06-phase3/cross-domain-audit.2026-10-03/Cross_domain_link_audit.md)

### 3 Rebalance operational, jurisdictional and sector coverage

Coverage remains shallow in many contexts. Prioritise policy, procurement, grants, licensing, inspection, planning, legal, data and delivery roles below institution heads. Extend state, territory and local mechanisms, and compare legislative, executive, judicial and oversight functions without forcing every body into one branch.

Military justice and the eight special-territory scope nodes remain substantive gaps. Schools, health and service institutions need more than leadership samples. Joint secretariats, wider political staff and diplomatic roles also remain unfinished. Nongovernment organisations—firms, unions, professional bodies, providers, charities, Indigenous governance, media and capital allocators—must remain part of the wider programme.

Each batch needs a declared source universe and disposition for every selected occurrence. Finishing one institution's selected documents is not finishing its jurisdiction or sector.

### 4 Apply selected findings and integrate the research when reprioritised

The user has deferred the consolidated explorer. That remains a legitimate later task, not an immediate prerequisite for research.

Eventually, the project needs a semantic integration specification and a read-only view that combines frozen evidence with later accepted dispositions and holds. This is not merely a UI problem: existing canonical predicates must not be repurposed to mean office eligibility, descriptive correspondence or an unexercised selection rule.

A small admission/reconciliation proposal can precede a broad migration. It should identify supported candidates, duplicates, pools, capacities and out-of-scope records; then present exact changes for approval. Accepted research alone is not an import manifest.

### 5 Finish independent validation and sustainable operations

The ontology freeze retains the exception that the blind independent-coding response was not filed. Assistant-as-P reviews and automated tests do not supply independent human coding or an uncoached coworker usability trial. Historical replay, counter-evidence and comparison of alternative explanations remain necessary to demonstrate the six-question outcome.

Later operational work includes source freshness, reproducible retention where permitted, reviewed change alerts, least-privilege access, authentication and query/export auditing. Ten implemented MCP operations do not mean deployed MCP. Live services, monitoring and deployment remain paused and require their own authority. [Ontology release](01-ontology/releases/ontology-release.v0.3.0.json), [remaining query-service gates](Phase_3_index.md)

## Holds and decisions that must not be conflated

All eleven spine holds remain:

| Hold group | Outstanding issue |
| --- | --- |
| C3 | The newer policy-unit/chart evidence does not settle the post's continuity, abolition or succession. |
| R10–R11 | Shadow-role classification and secretary/shared-secretariat evidence. |
| Four classification-pending descriptions | Classification of the services/data and Territory Coordinator-related descriptions. |
| JI1–JI4 | Catalogue admission, despite accepted descriptive research and references. |

Other project holds are separate populations: the recorded procurement hold concerns one identity and ten dependent proposals; six held appointment rows correspond to 18 review items in the historical audit. They are not part of the eleven spine holds, and queue-item counts are not counts of institutions or people. [Procurement](08-procurement-consulting/README.md), [appointments](apps/appointments-browser/README.md)

No further approval of the 33 recent research decisions is pending. What remains is missing evidence, distinct classification/admission decisions, canonical application and broader coverage—not repeating those approvals.

## Recommended sequence after this checkpoint

1. **Undertake the bounded ACT court-and-registry pilot**, when authorised to proceed: resolve the two proposed concurrent-capacity comparisons and trace one registry function through its actual legal basis and conditions. Seek a public exercise example where available, without collecting private case material.
2. **Prepare a small admission/reconciliation proposal** from adequately supported candidates across the completed studies. Keep description admission, legal identity and authority application as separate decisions.
3. **Move to a contrasting sector and jurisdiction.** Select one state executive/service-delivery or special-territory mechanism through a short source-feasibility check. Do not allow courts and the current four institutions to become the permanent boundary.
4. **Return to integration and broader validation at the chosen priority point.** Consolidate accepted claims without overwriting history; demonstrate how the resulting explanations answer the original questions.

The ACT step is still a recommendation, not research performed by this checkpoint. Existing evidence gaps remain available for targeted follow-up when circumstances change. No holders, outreach or MCP deployment are part of this sequence.

## How to read older project documents

Older packets are preserved evidence of their date, not always current task lists. In particular:

- The master plan and several phase summaries predate the workbench, government spine and later authority/identity findings.
- Earlier proposals to build the shared profiles, case format or workbench are superseded by their delivered releases.
- NT4's two Commissioner comparisons and LC2's Chief-office missing-instrument gate have later accepted resolutions within their specific scopes.
- Earlier “pending” fields in frozen research packets are resolved by later acceptance ledgers, not by editing the original evidence.
- Old enquiry suggestions do not override the current no-outreach instruction.

This checkpoint provides a current synthesis of the saved work without rewriting those historical records.

## Verification and scope

The [checkpoint verification record](checkpoint.2026-10-20/verification.json) binds this report to its local inputs. Catalogue and coverage metrics and the 33-decision count were recomputed. **646 tracked prior spine files and all 14 canonical release components** matched their recorded hashes. These are bounded preservation checks, not an audit of every workspace file.

The latest acceptance validation and **103 focused tests** passed again. The Decision Case Workbench's read-only build check confirmed that both unchanged case payloads reproduce the saved output. The whole historical application suite, browser usability trial and live database were not rerun or inspected.

This is a checkpoint of the saved project state as reviewed on **20 October**, principally incorporating work completed through **15 October**. It does not freshly verify government sources, legal currency, officeholders or external services. Only this report and its verification record are added; no catalogue, canonical data, application, approval, hold, navigation, source archive or deployment is changed.
