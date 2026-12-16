# Australian institutional power map — project checkpoint

**Checkpoint date:** 16 September 2026  
**Overall status:** Phase 1 complete; Phase 2 has a working evidence-backed vertical slice but has not yet met its breadth and user-access exit gates.  
**Canonical database:** `postgresql:///maw_aus_power_map`  
**Current canonical schema:** migrations `0001`–`0004` applied

## Executive assessment

The project has moved beyond an ontology prototype. It now has a functioning, reviewed and reproducible data pipeline for one institutional domain: the annual superannuation performance test. The canonical store can represent current institutional structure, the 2021 legal and implementation spine, the proposed 2026 reform, and component-level positions from public submissions with page-specific evidence.

The main constraint is now governed corpus review, not core architecture or acquisition. Nine more official submissions have been acquired, hash-locked and staged alongside the five-source canonical pilot. Their 59 proposals are intentionally non-canonical and remain in the review queue. The earlier ASFA and AustralianSuper access exceptions were resolved through user-supplied browser downloads. Corpus-level quality assurance should follow adjudication of the expansion; the read-only query service, MCP and durable Obsidian research views should be built on that reviewed corpus.

## Phase status

| Phase | Status | Checkpoint finding |
| --- | --- | --- |
| Phase 0 — charter and ontology | Substantively complete; formal gate open | Governance, vocabulary and schemas exist. The independent human double-coding exercise is still required before the ontology is frozen. |
| Phase 1 — canonical store and pipeline | Complete | PostgreSQL and SQLite migrations, immutable snapshots, adapters, review queue, deterministic export and cross-backend tests are operational. |
| Phase 2 — pilot subgraph | Advanced, still in progress | The APRA boundary, 2021/2026 reform spine, consequence layer and five-source canonical claim pilot are live. A nine-source expansion is staged for review. Human adjudication, historical product continuity, correction/supersession demonstration and first stable-ID Obsidian export remain open. |
| Phase 3 — query service and MCP | Not started | Tool concepts are documented, but there is no implemented query API or MCP server. |
| Phase 4 — reform workbench | Prototype only | A standalone actor-position explorer exists, but it is not connected to the canonical query layer and is not yet the full reform pathway/evidence workbench. |
| Phases 5–6 | Not started | The procurement/consulting validation domain, historical replay assessment and monitoring system remain future work. |

## Completed capabilities

### Governance and model

- Reform-centred, evidence-first design with separate observed facts, declared positions, derived relationships and hypotheses.
- Bitemporal-ready entity and relationship records, immutable canonical IDs and external-identifier handling.
- Explicit separation of organisations, arrangements, products, schemes and reforms.
- Claim model with reform components, stance, stated reasons, submission events and page-specific evidence.
- Human review gates for identities, events, relationships and claims; silence in a submission is not encoded as opposition or neutrality.

### Institutional boundary

- The current APRA MySuper scope is reproducible from the 7 September 2026 register material.
- 37 RSEs, 35 trustees/licensees and 50 MySuper products are represented.
- 37 verified `RESPONSIBLE_FOR` relationships and 50 verified `OFFERS` relationships are live.
- Product and RSE identifiers are unique within the scoped snapshot, and every scoped canonical record carries evidence.

### Reform and evidence spine

- The 2021 Your Future, Your Super performance-test reform and the proposed 2026 strengthening process are represented separately.
- The legal, regulation-making, commencement, APRA implementation, first-results and 2026 consultation events are encoded.
- Legal attribution distinguishes obligations created by the Act from notice and reopening rules prescribed by the regulations.
- Source packages are hash-locked, content-addressably archived and validated against page-specific required terms.
- Searchable extracted evidence text is available through the command-line workflow.

### 2026 position pilot

- Four canonical reform components are live.
- Five public institutional submissions are ingested as one governed batch.
- Eighteen verified position claims have eighteen claim-evidence links.
- Position distribution is four `supports`, ten `conditional` and four `opposes` claims.
- The joint CPA Australia/CA ANZ submission is represented once as a time-bounded arrangement.
- The batch validator confirms the package hashes, counts, dependency order and explicit non-completeness boundary.

### Nine-source position expansion staged

- Nine official institutional PDFs, totalling 124 pages, are content-addressably archived across the expansion and access-completion batches.
- The linked manifests validate 8 entities, 9 submission events, 9 submission relationships and 33 page-anchored claim proposals.
- All 59 proposals are unresolved and open for human review; canonical entity, event, relationship and claim counts are unchanged.
- Policy-document adapter `0.3.0` retains multiple page anchors for claims whose reasons span pages; the 13 replaced `0.2.0` access-completion proposals are preserved with `superseded` dispositions.
- Eight draft entity-decision manifests exist, each with one proposed `create` action and no approval.
- AustralianSuper reuses canonical APRA RSE `R1001693` rather than creating a duplicate identity; its submission-event decision is separately staged as a draft.

## Verified system state

As checked against PostgreSQL on 16 September 2026:

| Record class | Count |
| --- | ---: |
| Entities | 132 |
| Events | 14 |
| Relationships | 96 |
| Evidence sources | 24 |
| Evidence anchors | 271 |
| Reform components | 4 |
| Claims | 18 |
| Claim-evidence links | 18 |
| Review items accepted | 260 |
| Review items open | 59 |
| Review items superseded | 13 |

Integrity checks returned zero for:

- claims without evidence;
- claimant-to-submission-event link gaps;
- reform-to-submission-event link gaps; and
- claim/component reform mismatches.

The full test suite passes: **50 tests**, including PostgreSQL/SQLite migration, deterministic cross-backend workflow coverage, multi-page PDF evidence, versioned snapshot replay, audited proposal supersession and submission-coverage register checks. The legacy Phase 0 fixture validator also passes with five entities, four events, four evidence records and four relationships. The canonical export dated 14 September 2026 has SHA-256 `122e6d2b2da86e551a7f4ed059cdd4b571ebfcad3a2c50dffc4f3d3ba7b259bc`; it predates the non-canonical expansion staging and remains the current canonical export.

## Open work and risks

### 1. Submission-universe coverage — nine-source review pending

The 16 September register documents the observable public-source boundary but remains explicitly discovery-led because Treasury did not expose a complete submission list. It contains five canonically ingested submissions, nine acquired and staged submissions, one officially confirmed submission without a located public copy, and three selected negative search leads. The current canonical five-source set remains useful for model validation but not for population-level conclusions, coalition claims or representativeness claims.

Required next deliverables:

- inspect and explicitly approve or revise the eight draft entity identity decisions and the draft AustralianSuper event decision;
- apply later event, relationship and claim batches in dependency order only after their prerequisites are canonical;
- reassess the observable coverage boundary before corpus-level interpretation.

### 2. Corpus-level quality assurance

After the next batch, check inter-reviewer consistency, component assignment, stance calibration, actor double-counting, claim granularity, evidence-anchor quality and unexplained missing components. Complete Phase 0's independent double-coding gate as part of this work before freezing the ontology. The Phase 0 validator must also be extended to exercise the `0.3.0` reform-component and claim schemas; it currently validates only the earlier core fixture. Its `jsonschema` dependency is available in the host Python but is not declared in the project environment.

### 3. Historical product continuity

The 2021 APRA results workbook lacks durable product and RSE identifiers. The current exact-name crosswalk contains review leads only and correctly creates no canonical identity links. An identifier-bearing historical source is required before claiming continuity between 2021 and current products.

### 4. Research access layer

The data can be inspected through PostgreSQL, exports and command-line evidence search, but there is no stable query service or read-only MCP. The intended first MCP surface remains:

- reform and component retrieval;
- actor-position retrieval and comparison;
- position clustering as an explicitly derived view;
- claim-to-evidence tracing; and
- submission-coverage reporting.

Every response must retain canonical IDs, dates, review state and evidence references.

### 5. Obsidian and workbench integration

The first stable-ID generated Obsidian views and evidence drill-down notes have not been produced. The standalone actor-position explorer demonstrates the interaction model, but it is not yet driven by a canonical query API and does not constitute the full Reform Pathway Explorer.

### 6. Correction, operations and durability

- The schema can represent superseded records, but a complete non-destructive correction/supersession workflow still needs to be demonstrated end to end.
- Multi-user authentication, least-privilege database roles, backups, encryption and deployment controls are deferred appropriately while the system remains local and private.
- No Git repository metadata is present at the vault root or under `power-map`. The checkpoint and exports are therefore local-file artifacts rather than a version-controlled release. Source control or another tested backup/versioning mechanism should be established before the corpus expands materially.

## Recommended implementation sequence

1. ~~Build and validate the 2026 submission coverage register and discovery/import workflow.~~ Completed 16 September 2026.
2. ~~Acquire, hash, package and stage the nine located submissions.~~ Completed 16 September 2026, including user-supplied browser downloads for ASFA and AustralianSuper.
3. Review and apply the nine-source expansion using the existing entity → event → relationship → claim batch path.
4. Run corpus-level QA and the independent double-coding exercise; revise and freeze the ontology only after adjudication.
5. Implement the evidence-aware read-only query service and MCP over the reviewed corpus.
6. Generate stable-ID Obsidian notes and connect the reform/position workbench to the same query layer.
7. Pursue identifier-bearing historical data and then add defensible 2021–2026 longitudinal comparison.
8. Only after this vertical slice is validated, begin the Commonwealth procurement/consulting subgraph.

## Checkpoint artifacts

- [[Phase_0_index]]
- [[Phase_1_index]]
- [[Phase_2_index]]
- `05-phase2/reform/submission-position-pilot-report.2026-09-14.md`
- `05-phase2/reform/submission-position-pilot.v0.1.0.json`
- `05-phase2/reform/submission-position-expansion-report.2026-09-16.md`
- `05-phase2/reform/submission-position-expansion.v0.1.0.json`
- `05-phase2/reform/submission-position-access-completion-report.2026-09-16.md`
- `05-phase2/reform/submission-position-access-completion.v0.1.0.json`
- `05-phase2/reform/canonical-export.2026-09-14/`
- Standalone interactive prototype: `<local-codex>/visualizations/2026/09/10/01a08cca-bc8f-7721-abdd-507e3dd14d21/australian-performance-test-position-map.html`
