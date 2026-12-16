# Australian institutional power map — implementation plan

**Status:** Implementation v1.4 — three bounded domains and shared offline APRA/ACCC renderer implemented; live-service deployment paused  
**Updated:** 3 October 2026  
**Source concept:** [[Australian_institutional_power_map to provide]]
**Latest checkpoint:** [[power-map/Project_checkpoint.2026-10-03]]
**Latest application release:** [3 October shared institutional profiles](power-map/06-phase3/shared-profile-release.2026-10-03/README.md)

This roadmap distinguishes completed local/canonical work, the recorded owner-private frozen-site release, and unfinished live-service or research gates. The latest audited evidence basis is the **1 October 2026 frozen snapshot**, not a fresh assertion about today's live database or websites. Prior dated checkpoints remain historical records; they are not current task lists. [Roadmap reconciliation and cross-domain audit](power-map/06-phase3/cross-domain-audit.2026-10-03/README.md).

## 1. Outcome

Build a research system that can answer, for a specified Australian reform, institution, place and date:

1. Who possesses the formal authority to decide?
2. Who controls money, appointments, standards, information or delivery capacity?
3. Who has documented access to the decision process?
4. Who has supported, opposed, modified or implemented the reform?
5. Through which institutional mechanism could each actor affect the outcome?
6. What evidence supports every claim, and how current is it?

The system is not intended to label organisations as members of a single bloc or infer coordination from proximity. It should make competing explanations testable.

## 2. Product principles

1. **Reform-centred, not graph-centred.** Begin with a reform, decision, institution, place or date. Never make a national network “hairball” the primary interface.
2. **Evidence before edges.** No asserted relationship is user-visible without a source, retrieval date and confidence state.
3. **Mechanisms, not generic influence.** Appointment, funding, regulation, ownership, contracting, consultation and observed advocacy remain distinct.
4. **Time is first-class.** Preserve both when a fact was true and when the system learned it. Never overwrite historical roles.
5. **Office, person and organisation are separate.** A persistent office must not collapse into its current occupant.
6. **Observation and inference are separate.** Store documented acts as facts; store analytical interpretations as reviewable hypotheses.
7. **No universal power score.** Measure formal authority, fiscal control, capital, access, delivery dependence, information reach and observed effectiveness separately.
8. **Human review for consequential claims.** Automated extraction may propose nodes and edges but may not silently publish sensitive assertions.
9. **Obsidian is the research workspace, not a second competing database.** Synchronisation must have a declared direction and review workflow.
10. **Completeness is registry-relative.** Report coverage against authoritative sources rather than claiming absolute exhaustiveness.

## 3. Initial scope

### MVP goal

Deliver one reproducible end-to-end vertical slice containing:

- canonical entities and aliases;
- dated, typed relationships;
- source documents and claim-level evidence;
- one historical reform case and one current reform case;
- a read-only Power Graph MCP;
- a reform pathway explorer with evidence drill-down;
- an Obsidian export and review queue;
- a missing-record and stale-evidence audit.

### Recommended pilot subgraphs

1. **Annual superannuation performance test** — begin with the 2021 Your Future, Your Super performance-test implementation and the unresolved 2026 strengthening process. The paired cases reuse one institutional domain while testing law, administration, consultation, capital allocation and temporal change.
2. **Commonwealth procurement and consulting** — add as the second engineering domain because AusTender and agency records provide relatively structured evidence for contracts, panels and suppliers.
3. **Broader industrial relations and superannuation** — expand only after the performance-test pilot has validated the core model.

Housing/planning should be the next expansion after the ingestion, identity and temporal models have survived those pilots. It introduces state, local and place-specific complexity too early for the first slice.

**Implemented scope update, 3 October:** the superannuation reform/product pilot and the bounded Commonwealth procurement pilot are implemented. A separately approved third pilot now covers appointments to five Treasury-portfolio body arrangements, with a local declared-term overlap view. These pilots test different mechanisms; neither superannuation nor appointments defines the system's overall entity or sector boundary. The earlier expansion suggestions above are not automatic authorization to populate another domain. Following the completed linking audit and explicit successor approval, a [bounded local APRA institutional profile](power-map/06-phase3/apra-profile-release.2026-10-03/README.md) now composes existing historical reform and procurement records, with separately labelled non-canonical Board-review context. A separately approved ACCC comparator and [two-pilot reuse assessment](power-map/06-phase3/accc-profile-release.2026-10-03/README.md) are now complete; no new canonical population was added. A [shared offline renderer](power-map/06-phase3/shared-profile-release.2026-10-03/README.md) now presents these two adapters while preserving both original pilots and their exact evidence payloads.

### Explicitly outside the MVP

- exhaustive national coverage;
- predictive claims about secret or undocumented influence;
- automatic publication of personal profiles;
- a single composite ranking of “most powerful Australians”;
- unrestricted natural-language writes to the canonical graph;
- simulations presented as forecasts before historical validation.

## 4. Conceptual architecture

```text
Official registries, disclosures and documents
                    |
                    v
        Acquisition and source snapshots
                    |
                    v
    Parsing, identity resolution and proposals
                    |
                    v
        Human review and validation queue
                    |
                    v
    Canonical time-versioned evidence graph
          |             |             |
          v             v             v
    Query API      Power Graph MCP   Audit jobs
          |             |             |
          +------+------+-------------+
                 |
                 v
  Reform workbench, visual explorers and Obsidian
```

### Recommended implementation shape

- **Canonical store:** PostgreSQL for entity identity, temporal facts, evidence, review state and auditability.
- **Evidence store:** immutable source snapshots plus content hashes and extraction anchors. Local filesystem is adequate initially; object storage can be introduced later.
- **Graph access:** graph-style queries projected from the canonical relational model. Do not introduce a second authoritative graph database until path-query performance demonstrates a need.
- **Backend and ingestion:** a Python service and worker processes, with typed schemas and reproducible source adapters.
- **User interface:** a web application supporting reform pathways, timelines, evidence inspection and review queues.
- **MCP:** a thin, permission-aware interface over the same query and evidence services. It must not maintain its own copy of the graph.
- **Obsidian:** generated or reviewed Markdown views with stable IDs linking back to canonical records.

This shape minimizes split-brain risk. A dedicated graph engine can later be added as a disposable projection if recursive queries become a bottleneck.

## 5. Data model

### Core node types

- `Organisation`
- `Office`
- `Person`
- `GovernmentBody`
- `RepresentativeBody`
- `Company`
- `FundOrAssetOwner`
- `SchemeOrProgram`
- `Product`
- `VenueOrNetwork`
- `Place`
- `Reform`
- `DecisionOrEvent`
- `SourceDocument`

These may share a canonical `Entity` record, but subtype-specific rules must prevent a person, office and organisation from being merged merely because they share a name.

### Event types

Model events explicitly where possible:

- appointment and departure;
- contract award or variation;
- grant award;
- donation or disclosure;
- meeting;
- consultation or advisory appointment;
- submission or public position;
- regulatory decision;
- parliamentary action;
- litigation or review;
- ownership or control change;
- merger, rename, dissolution or succession.

Events preserve chronology and often provide stronger evidence than an abstract edge alone.

### Relationship record

Each relationship should contain at least:

```yaml
edge_id:
subject_id:
predicate:
object_id:
valid_from:
valid_to:
recorded_at:
superseded_at:
jurisdiction:
reform_id:
assertion_type: observed | declared | derived | hypothesis
review_state: proposed | verified | disputed | rejected | superseded
confidence: high | medium | low
source_ids: []
notes:
```

`valid_*` records when the relationship was true. `observed_*` records when the system possessed the evidence. This enables historical reconstruction without hindsight leakage.

### Evidence record

```yaml
source_id:
source_type:
publisher:
title:
canonical_url:
published_at:
retrieved_at:
content_hash:
archived_location:
evidence_anchor:
extracted_claim:
extraction_method:
reviewer:
licence_or_use_notes:
```

### Identity

Every canonical entity receives an internal immutable ID. Store external identifiers separately, including ABN, ACN, agency identifiers, register identifiers and stable source URLs. Names and former names are aliases with dates, not identifiers.

## 6. Source and ingestion strategy

### First adapters

1. APRA superannuation register, performance-test results and fund governance disclosures.
2. Treasury consultation pages and their attached documents and submissions.
3. PGPA bodies list, Australian Government Organisations Register and Commonwealth leadership pages.
4. Fair Work Commission registered organisations and officeholders.
5. AusTender contracts, supplier records and Management Advisory Services Panel data.

AEC disclosures, lobbyist registers, GrantConnect, ACNC, state registers and planning systems follow after the first pipeline is stable.

### Adapter contract

Each source adapter must:

- save or reference the raw source snapshot;
- record retrieval time and source metadata;
- emit typed candidate records;
- preserve the source's original identifiers and names;
- propose, rather than silently perform, uncertain identity matches;
- produce a deterministic change set against the prior ingest;
- include parser tests using fixed fixtures;
- report deletions, renames and unexplained schema changes.

### Identity-resolution queue

Automatically accept only exact matches on trustworthy identifiers. Send fuzzy name matches, parent/subsidiary relationships and person matches to review. The queue should show competing candidates and the evidence for each suggestion.

## 7. Power Graph MCP

The tool lists below remain the **conceptual target**, not the installed tool inventory. The implemented dormant contract currently has ten read-only operations, listed in [[power-map/Phase_3_index]], including entity profiles, reform positions, evidence tracing and historical outcomes. General path tracing, snapshot comparison and later analytical operations must not be described as delivered merely because they appear in this plan. MCP registration/activation and authenticated live HTTP deployment remain paused.

### MVP read tools

```text
search_entities(query, types, jurisdiction, as_of)
get_entity(entity_id, as_of)
get_relationships(entity_id, predicates, direction, as_of)
trace_paths(source_id, target_id, predicates, max_hops, as_of)
map_reform(reform_id, jurisdiction, as_of)
get_edge_evidence(edge_id)
compare_snapshots(date_a, date_b, scope)
audit_graph(scope, checks)
```

### Later analytical tools

```text
find_decision_path(reform_id)
find_chokepoints(reform_id, resistance_channels)
compare_access(reform_id, stakeholder_classes)
find_personnel_pipelines(scope, time_range)
trace_funding_or_contract_flow(source_id, target_id)
list_counterevidence(assertion_id)
propose_assertion(evidence_id, subject, predicate, object)
```

### MCP safety model

- Begin read-only.
- Return evidence IDs, dates and review status with every relationship.
- Make hypotheses visually and structurally distinct from verified facts.
- Apply result limits and path constraints to prevent meaningless graph explosions.
- Require an explicit reviewed change set for later write operations.
- Log queries that produce exported dossiers or consequential personal assertions.

## 8. Applications and visualizations

### A. Reform Pathway Explorer — MVP interface

Inputs:

- reform;
- jurisdiction;
- effective date;
- selected resistance channels.

Primary view:

- stages from agenda formation to authorization, funding, regulation, implementation and review;
- actors attached to the stage at which they possess a documented mechanism;
- support, opposition and unknown positions shown separately;
- evidence and uncertainty available on selection.

Avoid force-directed layout as the default. Use a staged pathway with optional local network expansion.

### B. Evidence Inspector — MVP interface

For any node or edge, show:

- exact claim being made;
- source and relevant passage or table row;
- effective and retrieval dates;
- whether the claim is observed, declared, derived or hypothetical;
- reviewer and review status;
- conflicting or superseding evidence.

### C. Institutional Time Machine

Use an as-of-date control to replay officeholders, appointments, ownership and organisational succession without displaying future knowledge.

### D. Money, Mandate and Delivery Explorer

Provide separate views for funding, legal authority, ownership and service delivery. Never combine these as a generic influence flow.

### E. Appointment and Personnel-Circulation Tracker

Use career lanes, board-interlock matrices and appointment timelines. Show the documented type of connection rather than implying agreement from co-membership.

### F. Consultation Representation Auditor

Compare invited participants, submissions, reserved seats, affected populations and absent stakeholder categories for a selected consultation.

### G. Place Atlas

For a council, region or postcode, assemble the relevant local, state, Commonwealth, health, planning, water, Indigenous, service-delivery and representative systems.

### H. Institutional Change Monitor

Generate reviewable alerts for appointments, machinery changes, contracts, grants, ownership changes, lobbyist clients, consultations and stale assertions.

## 9. Obsidian integration

### Initial approach

Generate human-readable Markdown views from canonical records. Each generated note should contain:

- immutable entity ID;
- canonical and former names;
- node type and tags;
- current and historical roles;
- reform-specific relationships;
- sources and verification dates;
- link back to the evidence record;
- a clear generated-content marker.

Keep free-form researcher commentary in a separate protected section or companion note so regeneration cannot overwrite it.

### Later reviewed write-back

The Obsidian MCP may propose structured changes discovered in notes, but the user should approve a diff before those changes enter the canonical store.

## 10. Validation strategy

### Golden case studies

Choose:

- one completed reform with a well-documented sequence and outcome;
- one current reform whose outcome is not yet known.

Construct the historical case using only information available at each simulated date. Test whether the graph would have identified the actors and mechanisms that later proved consequential.

### Required checks

- every asserted edge has evidence;
- current roles have validity dates and a verification date;
- every ingested registry record is matched or appears in an unmatched report;
- names, aliases and organisational successions do not create duplicate canonical entities;
- graph queries are reproducible at a fixed snapshot date;
- a user can distinguish fact, declared position, derived relationship and analyst hypothesis;
- contradictory evidence can coexist without being silently discarded;
- centrality or path calculations never appear without explaining the relationship types included.

### Falsification workflow

For each important analytical claim, record:

1. the claimed mechanism;
2. predicted observable actions;
3. supporting observations;
4. contrary observations;
5. plausible alternative explanations;
6. what additional evidence would change the assessment.

## 11. Delivery phases

### Phase 0 — Charter and ontology

Status: ontology `0.3.0` frozen as the implementation baseline on 17 September 2026 under owner-attested coworker approval. The blind independent-coding response was not filed, so the freeze records a validation exception and makes no agreement-rate claim. See [[power-map/Phase_0_index]].

Deliverables:

- scope and governance charter;
- canonical glossary;
- node, event, edge and evidence schemas;
- fact-versus-hypothesis rules;
- initial source inventory;
- selected pilot reforms.

Exit criterion: two researchers can independently encode the same sample documents without materially different graph semantics.

### Phase 1 — Canonical store and source pipeline

Status: complete; migrations and the full application ingest/review/export path verified on PostgreSQL 18.6 and the SQLite execution mirror on 12 September 2026. See [[power-map/Phase_1_index]].

Deliverables:

- database schema and migrations;
- immutable source snapshot convention;
- identity and alias system;
- review queue;
- first two source adapters;
- reproducible snapshot export.

Exit criterion: a clean rebuild produces the same canonical snapshot and a complete match/unmatched report.

### Phase 2 — Pilot subgraph

Status: implementation exit passed on 21 September 2026 with the existing independent-coding validation exception retained. **At that historical exit**, PostgreSQL contained 178 entities, 103 events, 105 relationships, four reform components and 51 verified claims, with zero open reviews. All 15 claim-corpus checks and all 10 Phase 2 exit checks passed. The 80 approved product outcomes are queryable through a versioned read model and 39 absent PUIs have a non-canonical, evidence-first lineage research register. These counts are not current totals: the 1 October snapshot has 535 entities, 1,162 events, 1,160 relationships, four components and 51 claims; its companion audit has 29 open review items. See [[power-map/Phase_2_index]] and [[power-map/Project_checkpoint.2026-10-03]].

Deliverables:

- annual superannuation performance-test entities, events and responsible offices;
- the 2021 historical case and 2026 current case;
- evidence review and correction workflow;
- first Obsidian export.

Exit criterion: every pathway step can be inspected back to evidence, including uncertainties and missing data.

### Phase 3 — Query service and MCP

Status: in progress. A domain-neutral read-only query contract, the reform-position and historical-outcome application contracts, and ten local MCP tools are implemented and verified on SQLite and PostgreSQL. The MCP uses the canonical store directly and supports local STDIO plus loopback-only streamable HTTP, but remains unregistered, unstarted and undeployed. Remote authentication, least-privilege deployment controls, audit logging and live workbench integration remain open. See [[power-map/Phase_3_index]].

Subsequent delivery includes canonical procurement queries/read models, 3,193 stable-ID Obsidian notes, the owner-private frozen reform/procurement site with its domain directory, and a local appointments browser with a non-canonical shared-appointee comparison. The 3 October linking audit found no exact-ID overlap across the three primary application populations and one APRA connection between procurement and historical reform context. A separately authorized APRA-only profile now presents that existing evidence and explicitly non-canonical Board-review context; it adds no MCP operation or canonical relationship. The subsequent ACCC comparator tests empty sections, associate roles and two held-row exclusions. The approved shared-renderer successor preserves both complete payloads and original apps. Latest acceptance records 260 Python and 32 JavaScript tests, 15 offline browser groups and 737 evidence-card renderings across both profiles.

Deliverables:

- stable query API;
- read-only MCP tools;
- authentication and query limits;
- temporal and evidence-aware integration tests.

Exit criterion: an agent cannot return an asserted path without also returning its typed edges, dates and evidence status.

### Phase 4 — Reform workbench

Status: partially implemented. The reform-position explorer provides component-level positions and evidence inspection; historical outcomes and continuity have versioned local views; the owner-private site also includes Procurement Landscape and a domain directory. The appointments browser and shared APRA/ACCC institutional-profile renderer are local only; original pilot apps remain preserved. A complete staged reform pathway, general cross-domain profile workbench, historical replay and exportable integrated research brief have not been delivered. The six-question exit criterion remains open; application availability alone does not establish it.

Deliverables:

- reform selection and definition;
- staged pathway visualization;
- evidence inspector;
- timeline and snapshot comparison;
- exportable research brief.

Exit criterion: a researcher can answer the six outcome questions in §1 without writing a database query.

### Phase 5 — Second subgraph and model validation

Status: the bounded procurement implementation, reviewed application and recorded private publication are complete; broader model validation remains in progress. The FY2025–26 `SON3751667` source has 1,028 contract notices. The exact approved manifest was applied on 26 September: 319 organisations created, one APRA identity reused, 1,023 contract events and 1,019 relationships added. Of 321 source identities, 320 are resolved; the held National Environmental Protection Agency identity and its five event/five relationship proposals remain 11 open source/review items. Four pairs of notices share relationships while retaining distinct events. Reported value is not expenditure. [Procurement status and receipts](power-map/08-procurement-consulting/README.md).

The subsequent appointments pilot added 33 people, five distinct bodies, 36 appointment events and 36 memberships after separate exact-hash confirmation on 1 October. Six appointment holds remain 18 open review items. Its local overlap application is complete. The 3 October cross-domain audit documents a remaining Treasury identity gap, contextual-only body-parent references and no direct link across the three primary application populations; those are validation findings, not authority to merge or create records.

Deliverables:

- Commonwealth procurement/consulting expansion;
- current reform tracking;
- historical replay;
- counter-evidence workflow;
- assessment of false positives and missing mechanisms.

Exit criterion: the project documents where its initial model was wrong or incomplete, not only where it appeared correct.

### Phase 6 — Monitoring and expansion

Status: not claimed complete. Recorded refreshes and audits are bounded manual workflows; no recurring source-monitoring service or automatic expansion was started by the latest work. New domains and scheduled monitoring require separate scope and authority.

Deliverables:

- scheduled source refreshes;
- reviewable change alerts;
- stale-evidence reports;
- additional Commonwealth, state and place-based adapters;
- housing/planning and human-services applications.

Exit criterion: source changes produce bounded, reviewable updates rather than manual full-map rewrites.

## 12. Major risks and controls

| Risk | Control |
| --- | --- |
| Graph proximity is interpreted as collusion | Typed edges, evidence drill-down and explicit inference states |
| Stale officeholders or ownership | Bitemporal fields, scheduled checks and snapshot queries |
| False identity matches | Stable external IDs and human review for fuzzy matches |
| National or metropolitan selection bias | Registry-relative coverage reports and place-based audits |
| Visually compelling but meaningless networks | Reform-centred views and constrained relationship types |
| Defamation or reputational harm | Public evidence, neutral language, review gates and allegation/outcome distinctions |
| Two competing sources of truth | Canonical database with controlled Obsidian export/write-back |
| Scraper breakage or source redesign | Source snapshots, fixtures, schema-change alerts and deterministic diffs |
| Centrality mistaken for causal power | Separate power dimensions and historical outcome validation |
| Endless ontology expansion | MVP edge vocabulary and formal change-control process |

## 13. Phase 0 decisions

1. Historical pilot: the 2021 Your Future, Your Super annual performance-test implementation.
2. Current pilot: the 2026 process to strengthen the annual superannuation performance test.
3. First deployment: local and private; public publication is deferred.
4. Current controlled vocabulary: version `0.2.0`, adding canonical products and the `OFFERS` predicate while retaining the `0.1.0` pilot fixture for compatibility testing. The broader ontology is version `0.3.0`, adding reform components and claims.
5. Source archiving: reference first; archive only after source-specific rights and technical review.
6. Person nodes: permitted when required for a pilot, but bulk person ingestion is deferred.
7. Canonical authority: PostgreSQL (the originally planned database is now implemented); Obsidian remains the research workspace and reviewed interchange surface.

## 14. Immediate next sprint

1. ~~Build the machine-readable 2026 submission coverage register and its discovery/import validation workflow.~~ Completed 16 September 2026: 18 classified entries, linked-batch validation and a 13-item deterministic, non-approving import queue.
2. ~~Ingest and review the next diverse public submissions through the existing entity → event → relationship → claim dependency order.~~ Completed 17 September 2026: nine additional submissions applied, producing a 14-submission corpus with 51 verified claims.
3. ~~Complete the ontology approval gate.~~ Completed 17 September 2026: ontology `0.3.0` frozen under owner-attested coworker approval, with the missing cell-level blind-coding response retained as an explicit validation exception.
4. ~~Demonstrate evidence correction and supersession operations without destructive overwrites.~~ Completed 17 September 2026 for canonical claims, with approved manifests, drift hashes, atomic rollback, preserved predecessor evidence and explicit successor lineage.
5. ~~Implement the evidence-aware read-only query service and first Power Graph MCP tools.~~ Completed 17 September 2026 for trusted local use.
6. ~~Generate stable-ID Obsidian views.~~ Completed 17 September 2026. The versioned explorer read model is also ready; connecting the hosted application remains paused at the authenticated HTTP/MCP deployment gate.
7. ~~Review and apply the 80 historical result-to-PUI candidates.~~ Completed 20 September 2026: 41 existing products reused, 39 historical products created and 80 evidence-backed `test_result` events applied.
8. ~~Build a historical outcome/continuity read model for CLI, Obsidian and the explorer contract without activating the MCP.~~ Completed 21 September 2026 with a checked `0.1.0` schema, 80-outcome payload, two Obsidian application views and two dormant read-only MCP operations.
9. ~~Run the Phase 2 exit audit and open the second engineering domain.~~ Completed 21 September 2026: 10/10 checks passed with the independent-coding exception retained, and the FY2025–26 `SON3751667` procurement scope was frozen.
10. ~~Capture and hash-lock the real AusTender report, freeze its physical columns, and build the deterministic contract-notice adapter and fixtures before any canonical procurement ingest.~~ Completed 21 September 2026: 1,028 unique CN IDs, 321 identity candidates, 1,028 held events and 1,028 held `PROCURES_FROM` proposals, with zero canonical procurement writes.
11. ~~Review procurement identities, prepare the exact manifest and apply after separate confirmation.~~ Completed 26 September 2026: 320 resolved identities, 1,023 events and 1,019 relationships; one identity and ten dependent proposals remain held. Approved receipts and post-ingest checks are preserved.
12. ~~Build and review Procurement Landscape and the shared multi-domain application layer.~~ Completed 26–27 September: coworker-approved frozen application, owner-private site routes `/`, `/domains` and `/procurement`; MCP remained paused.
13. ~~Apply the approved appointments pilot, refresh local projections and build its dedicated browser.~~ Completed 1 October after exact-hash APPLY confirmation; 36 reviewed appointments and six holds remain separately represented.
14. ~~Implement the approved shared-appointee view and conduct agent-assisted P acceptance.~~ Completed 3 October: matrix, pair-specific declared-term timelines, backing evidence, 216 Python/13 JavaScript tests and the P-01 warning correction; no canonical writes or deployment.
15. ~~Reconcile the roadmap and audit existing cross-domain links.~~ Completed 3 October: 372 primary entity records audited across appointments, procurement and 2026 position claimants; zero primary exact-ID/direct typed connections; one APRA procurement–historical-reform-context connection. Ten audit tests pass. [Audit and proposed next scope](power-map/06-phase3/cross-domain-audit.2026-10-03/README.md).
16. ~~Implement and review the bounded local APRA institutional-profile prototype after scope approval.~~ Completed 3 October: two historical relationships, two events, ten procurement notices/relationships, an honest zero-claim 2026 section and four separately labelled Board appointments. All 228 Python/18 JavaScript tests and six offline browser scenario groups pass; agent-assisted P acceptance is recorded. No canonical writes or deployment. [Release checkpoint](power-map/06-phase3/apra-profile-release.2026-10-03/README.md).
17. ~~Build the bounded local ACCC comparator, conduct P acceptance and assess reuse across both pilots.~~ Completed 3 October after successor approval: 18 notices/relationships, 13 reviewed Commission appointments, two held rows excluded, explicit empty reform/position sections; 244 Python/24 JavaScript tests and six browser scenario groups pass. The completed assessment recommends shared presentation with explicit institution-specific adapters, not a generic board model. [Release and assessment](power-map/06-phase3/accc-profile-release.2026-10-03/README.md).
18. ~~Implement the shared offline renderer with APRA/ACCC adapters and preserve both sealed pilots.~~ Completed 3 October after successor approval: one selector/renderer with exact payload parity, institution-specific rules and no combined totals. All 260 Python/32 JavaScript tests and 15 browser groups pass; P acceptance is agent-assisted. No canonical changes or deployment. [Shared release](power-map/06-phase3/shared-profile-release.2026-10-03/README.md).

The independent-coding packet remains available for later calibration, and the correction workflow is ready if that exercise changes a claim. Historical product lineage research is explicitly separate from current-register absence. The explorer and MCP live connections remain behind the paused authenticated deployment gate. Agreement and procurement patterns must remain descriptive until coverage and alternative explanations have been assessed.

Other open work is separate from the completed APRA/ACCC prototypes and reuse assessment: six appointment holds; 11 procurement source/review items; Treasury identity reconciliation; canonical body–organisation semantics and evidence if such links are later needed; source archival gaps; and the full Phase 4 research-question exit. Do not treat contextual metadata, repeated names or a missing result as an approved identity or relationship. Two Commonwealth-regulator cases do not establish coverage across the wider project's institution types or jurisdictions.
